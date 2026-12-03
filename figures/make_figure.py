"""Rebuild the numbered dissection figure. Requires Inkscape on PATH."""

from pathlib import Path
import subprocess
import sys
from xml.etree import ElementTree as ET

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent))
from verify import MOVES, SOURCE_PIECES, TARGET_PIECES, move, point, shear

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
COLORS = ("#efab65", "#a0c9e0", "#a7d2ad", "#cab9df", "#eac96c", "#87c9c5", "#e8a4a8")
INK = "#192f39"
MUTED = "#4d626d"


def element(parent, tag, **attributes):
    attrs = {key.replace("_", "-"): str(value) for key, value in attributes.items()}
    return ET.SubElement(parent, f"{{{NS}}}{tag}", attrs)


def label(svg, x, y, message, size=16, anchor="start", color=INK, weight="normal"):
    element(svg, "text", x=x, y=y, fill=color, font_family="DejaVu Sans, sans-serif",
            text_anchor=anchor, font_size=size, font_weight=weight).text = message


def draw(svg, polys, centers, transform, outside):
    for index, poly in enumerate(polys):
        points = " ".join(f"{x:.6f},{y:.6f}" for x, y in map(transform, poly))
        element(svg, "polygon", points=points, fill=COLORS[index], stroke=INK,
                stroke_width=1.8, stroke_linejoin="round")
    for index, center in enumerate(centers):
        x, y = transform(center)
        if index in outside:
            dx, dy = outside[index]
            element(svg, "line", x1=x, y1=y, x2=x + dx, y2=y + dy, stroke=INK, stroke_width=1.3)
            element(svg, "circle", cx=x, cy=y, r=2.1, fill=INK)
            x, y = x + dx, y + dy + (11 if dy > 0 else -11)
        label(svg, x, y + 5.6, str(index + 1), 18, "middle", weight="bold")


def main():
    svg = ET.Element(f"{{{NS}}}svg", width="1650", height="530", viewBox="0 0 1650 530")
    element(svg, "rect", width=1650, height=530, fill="#ffffff")
    label(svg, 50, 40, "Source triangle", 26, weight="bold")
    label(svg, 560, 40, "Reassembled triangle", 26, weight="bold")
    label(svg, 50, 71, "Coordinates are (x, y/h). Vertical distances are enlarged in both panels.", 17, color=MUTED)

    def source_screen(z):
        x, v = map(float, z)
        return 66 + 395 * x, 467 - 355 * v

    def target_screen(z):
        x, v = map(float, z)
        return 575 + 247 * x, 150 - 1140 * v

    centers = shear([point(u, v) for u, v in (
        (".32", ".019"), (".34", ".14"), (".25", ".305"), (".23", ".416"),
        (".17", ".587"), (".08", ".711"), (".07", ".819")
    )])
    landed = [move((center,), motion)[0] for center, motion in zip(centers, MOVES, strict=True)]
    draw(svg, SOURCE_PIECES, centers, source_screen, {0: (-7, 29)})
    draw(svg, TARGET_PIECES, landed, target_screen, {})
    label(svg, 65, 491, "(0, 0)", anchor="middle")
    label(svg, 460, 491, "(1, 0)", anchor="middle")
    label(svg, 264, 98, "(1/2, 1)", anchor="middle")
    label(svg, 575, 137, "(0, 0)", anchor="middle")
    label(svg, 1563, 137, "(4, 0)", anchor="middle")
    label(svg, 1530, 466, "(31/8, −1/4)", anchor="middle")
    output = HERE / "dissection.png"
    subprocess.run(["inkscape", "--pipe", "--export-type=png", "--export-width=2475",
                    f"--export-filename={output}"], input=ET.tostring(svg), check=True)


if __name__ == "__main__":
    main()
