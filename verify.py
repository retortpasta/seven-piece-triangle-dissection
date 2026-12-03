"""Verify the seven polygon pairs and the area bounds using exact rational arithmetic."""

from fractions import Fraction as F
from itertools import combinations

HEIGHT = F(1, 1_000_000)


def point(x, v):
    """Use display coordinates (x,v), representing the physical point (x,hv)."""
    return F(x), F(v)


# Build the pieces in auxiliary right triangles in coordinates (u,v), then
# shear both diagrams. The target receives a further half-turn about (2,0).
def shear(vertices):
    return tuple((u + v / 2, v) for u, v in vertices)


O, A, B = point(0, 0), point(1, 0), point(0, 1)
L, M, N, P, Q, R = [point(0, v) for v in ("1/16", "1/4", "3/8", "1/2", "11/16", "3/4")]
E, F1, G, J, K = [point(u, v) for u, v in (
    ("3/4", "1/4"), ("2/3", "1/3"), ("1/2", "1/2"), ("1/3", "2/3"), ("1/4", "3/4")
)]
SOURCE = shear((O, A, B))
TARGET = (O, point(4, 0), point("31/8", "-1/4"))
SOURCE_PIECES = tuple(map(shear, (
    (O, A, L),
    (A, E, M, L),
    (M, E, F1, N),
    (N, F1, G, P),
    (P, G, J, Q),
    (Q, J, K, R),
    (R, K, B),
)))

# In the auxiliary right triangles the map is z -> sign*z + (du,dv).
# In the final diagrams it becomes z -> -sign*z + (4-du-dv/2, -dv).
AUX_MOVES = (
    (1, 3, 0), (-1, 1, F(1, 4)), (1, 2, -F(1, 4)),
    (-1, 2, F(1, 2)), (1, 1, -F(1, 2)), (-1, 3, F(3, 4)),
    (1, 0, -F(3, 4)),
)
MOVES = tuple((-sign, 4 - du - F(dv) / 2, -dv) for sign, du, dv in AUX_MOVES)


def check(condition, error):
    if not condition:
        raise ValueError(error)


def move(vertices, motion):
    sign, dx, dv = motion
    check(sign in (-1, 1), "unexpected motion")
    return tuple((sign * x + dx, sign * v + dv) for x, v in vertices)


TARGET_PIECES = tuple(move(piece, motion) for piece, motion in zip(SOURCE_PIECES, MOVES, strict=True))


def edges(poly):
    return zip(poly, poly[1:] + poly[:1])


def cross(a, b, v):
    return (b[0] - a[0]) * (v[1] - a[1]) - (b[1] - a[1]) * (v[0] - a[0])


def counterclockwise(poly):
    turns = [cross(a, b, v) for a, b in edges(poly) for v in poly if v not in (a, b)]
    check(turns and len(set(poly)) == len(poly), "degenerate polygon")
    if all(t < 0 for t in turns):
        return poly[::-1]
    check(all(t > 0 for t in turns), "polygon is not strictly convex")
    return poly


def area(poly):
    return HEIGHT * abs(sum(x * w - v * u for (x, v), (u, w) in edges(poly))) / 2


def clip(poly, a, b):
    """Intersect a convex polygon with the closed half-plane to the left of ab."""
    result = []
    for p, q in edges(poly):
        start, end = cross(a, b, p), cross(a, b, q)
        if start >= 0:
            result.append(p)
        if start * end < 0:
            t = start / (start - end)
            result.append(tuple(x + t * (y - x) for x, y in zip(p, q)))
    return result


def squared_length(p, q):
    return (p[0] - q[0]) ** 2 + (HEIGHT * (p[1] - q[1])) ** 2


def verify_tiling(board, pieces):
    boundary = counterclockwise(board)
    shapes = tuple(map(counterclockwise, pieces))
    for shape in shapes:
        check(all(cross(a, b, v) >= 0 for a, b in edges(boundary) for v in shape),
              "a piece extends outside its triangle")
    for first, second in combinations(shapes, 2):
        overlap = first
        for a, b in edges(second):
            overlap = clip(overlap, a, b)
        check(area(overlap) == 0, "positive-area intersection between two pieces")
    areas = tuple(map(area, shapes))
    check(sum(areas) == area(board) == HEIGHT / 2, "the pieces do not fill the triangle")
    return areas


def verify_upper_bound():
    source_areas = verify_tiling(SOURCE, SOURCE_PIECES)
    target_areas = verify_tiling(TARGET, TARGET_PIECES)
    expected = (F(1, 32), F(3, 16), F(7, 96), F(1, 12), F(7, 96), F(1, 48), F(1, 32))
    check(tuple(a / HEIGHT for a in source_areas) == expected, "unexpected piece areas")
    check(target_areas == source_areas, "area changed during reassembly")
    for original, moved in zip(SOURCE_PIECES, TARGET_PIECES, strict=True):
        for i, j in combinations(range(len(original)), 2):
            check(squared_length(original[i], original[j]) == squared_length(moved[i], moved[j]),
                  "physical distance changed during reassembly")
    print("Seven matching pieces tile both triangles. Area of each triangle:", HEIGHT / 2)


def central_band(width):
    left = (1 - width) / 2
    right = (1 + width) / 2
    band = clip(counterclockwise(SOURCE), point(right, 0), point(right, 1))
    return clip(band, point(left, 1), point(left, 0))


def target_thickness(x):
    """Compute the normalized thickness at x from the actual target edges."""
    levels = [y + (x - a) * (v - y) / (b - a)
              for (a, y), (b, v) in edges(TARGET) if min(a, b) <= x <= max(a, b)]
    return max(levels) - min(levels)


def verify_lower_bound():
    # F(x) = 31/2 times the target section height divided by h. The two affine
    # sections are determined by their values at the three vertex abscissae.
    factor = F(31, 2)
    peak = F(31, 8)
    abscissae = sorted(x for x, _ in TARGET)
    check(abscissae == [0, peak, 4], "unexpected breakpoints of the target profile")
    check([factor * target_thickness(x) for x in abscissae] == [0, peak, 0],
          "unexpected target profile")
    check(max(squared_length(p, q) for p, q in combinations(SOURCE, 2)) == 1,
          "source diameter must be one")

    band_width, span = F(".001"), F(".001000001")
    band = central_band(band_width)
    band_area = area(band) / HEIGHT
    check(band_area == F(".0009995"), "central band area")
    check(band_width**2 + HEIGHT**2 < span**2, "band diameter")
    sum_lower = F(".9994")
    check(band_area / span > sum_lower, "sum of six anchor heights")
    reach = F(".501")
    check((F(1, 2) + band_width/2)**2 + HEIGHT**2 < reach**2,
          "distance from the central band to any point in the source")

    # Left endpoints of the six target pieces, sorted by x, are at most i-1
    # for i=1,...,4. Moving an anchor from its left endpoint adds < reach.
    anchor_caps = [i + reach for i in range(4)]
    check(sum(anchor_caps) == F("8.004") and anchor_caps[-1] < peak,
          "first four anchor bounds")
    deficit = F(".264")
    total_deficit = sum(anchor_caps) + 2*peak - factor*sum_lower
    check(total_deficit == F(".2633") < deficit < min(anchor_caps),
          "anchor deficit or exclusion of empty portions")
    check(peak - deficit == F("3.611"), "leftmost possible position of the last two anchors")

    wide = F(".6")
    radius = F(".301")
    check(((wide + band_width)/2)**2 + HEIGHT**2 < radius**2,
          "distance between the two bands")
    tails = (area(SOURCE) - area(central_band(wide))) / HEIGHT
    check(tails == F(2, 25), "combined area of the two source ends")
    nominal_gap = 1 - 2*radius
    check(nominal_gap == F(".398") > deficit, "all three gaps must be nonempty")
    rightmost_gap = anchor_caps[-1] - radius
    check(rightmost_gap == F("3.2") < peak - deficit - radius,
          "the fifth and sixth anchors cannot reach the gaps")

    # Gap midpoints equal the neighboring nominal-anchor midpoint, reduced by
    # half the sum of their two deficits. Use the slightly weaker i - deficit.
    weights = [F(i) - deficit for i in range(1, 4)]
    for i, weight in enumerate(weights):
        midpoint_floor = (anchor_caps[i] + anchor_caps[i+1])/2 - deficit
        check(midpoint_floor >= weight > 0, "gap midpoint bound")
    # Sum w_i(delta_i-delta_{i+1}); only its last coefficient is negative.
    check(all(b > a for a, b in zip(weights, weights[1:])), "gap midpoint weights")
    check(sum(weights) == F("5.208") and weights[-1] == F("2.736"), "gap weights")
    gaps = (nominal_gap * sum(weights) - weights[-1] * deficit) / factor
    check(gaps == F(16881, 193750) > tails, "target gaps could be filled by source ends")
    print("Area of the two source ends / h:", tails)
    print("Six-piece lower bound on the three target gaps' area / h:", gaps)


if __name__ == "__main__":
    verify_upper_bound()
    verify_lower_bound()
