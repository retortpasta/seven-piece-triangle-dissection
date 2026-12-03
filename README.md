# Two triangles at dissection distance seven

**Yusuke Saito** · 3 December 2026 · Research note, not peer reviewed  
[Illustrated paper (PDF, 4 pages)](paper/main.pdf) · [日本語解説と切断座標](README.ja.md) · [Exact verifier](verify.py)

An isosceles triangle can be cut along six segments and rearranged into a triangle with four times its base length. **The minimum for this pair is exactly seven pieces**, even when pieces may be reflected. This gives an explicit case of the prescribed-minimum question posed in 2020. [Original question and discussion](https://mathoverflow.net/questions/350735/on-dissecting-a-triangle-into-another-triangle)

Set $h=10^{-6}$. Both triangles have area $h/2$.

| Triangle | Vertices in physical coordinates |
|---|---|
| Source | $(0,0),(1,0),(1/2,h)$ |
| Target | $(0,0),(4,0),(31/8,-h/4)$ |

![The same seven numbered pieces in the source and target. Vertical dimensions are exaggerated.](figures/dissection.png)

## Construction

In display coordinates $(x,v)=(x,y/h)$ cut at $v=1/4,1/2,3/4$. Split the bottom layer from $(1/32,1/16)$ to $(1,0)$, the second from $(3/16,3/8)$ to $(5/6,1/3)$, and the third from $(11/32,11/16)$ to $(2/3,2/3)$. A half-turn on each odd-numbered piece and a translation on each even-numbered piece give the target. Section 2 of the paper specifies all motions and verifies that the images tile the target.

## Lower bound

Suppose six pieces suffice. A narrow vertical band about the source apex has enough area to impose location constraints on all six pieces in the target. Those constraints leave three intervals that can receive material only from the two ends of the source. The two ends have total area $2h/25$, but the three intervals cut off target area at least $16881h/193750$. The strict inequality excludes six pieces. Subdividing matched pieces excludes every smaller count as well.

## Reproduction

Run `python3 -B verify.py` with Python 3.10 or later. The script uses exact fractions from the standard library to check congruence, both tilings, and the numerical estimates in the proof. To rebuild the paper, run `pdflatex main.tex` twice from `paper/`. To regenerate the dissection figure, run `python3 figures/make_figure.py` with Inkscape installed. [LaTeX source](paper/main.tex) · [Six-piece case](https://github.com/retortpasta/six-piece-triangle-dissection)

Code is licensed under the MIT License. The paper, figures and expository text are licensed under CC BY 4.0. [Code license](LICENSE) · [Document license](LICENSE-docs)
