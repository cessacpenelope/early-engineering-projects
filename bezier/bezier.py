"""Bézier curves of any degree, two ways.

* ``bernstein`` evaluates the closed form
      B(t) = Σ C(n, i) · (1 − t)^(n−i) · t^i · P_i
* ``de_casteljau`` repeatedly interpolates between neighbouring control
  points. It is slower but numerically stable, and it is how the curve is
  usually drawn by hand.

Both must agree, and the tests check that they do.

Note on the original (2017): the middle terms used ``k`` instead of the
binomial coefficient C(k, i), and paired each weight with the next control
point (P[i] where P[i-1] was meant). Only straight lines (degree 1) came out
right. Comparing it against de Casteljau in the tests is how the bug was
found.

Usage:  python bezier.py -o bezier.png
"""

from __future__ import annotations

import argparse
from math import comb

Point = tuple[float, float]


def bernstein(ctrl: list[Point], t: float) -> Point:
    n = len(ctrl) - 1
    x = y = 0.0
    for i, (px, py) in enumerate(ctrl):
        w = comb(n, i) * (1 - t) ** (n - i) * t ** i
        x += w * px
        y += w * py
    return x, y


def de_casteljau(ctrl: list[Point], t: float) -> Point:
    pts = list(ctrl)
    while len(pts) > 1:
        pts = [((1 - t) * a[0] + t * b[0], (1 - t) * a[1] + t * b[1])
               for a, b in zip(pts, pts[1:])]
    return pts[0]


def curve(ctrl: list[Point], samples: int = 100, method=bernstein) -> list[Point]:
    if len(ctrl) < 2:
        raise ValueError("need at least two control points")
    return [method(ctrl, i / samples) for i in range(samples + 1)]


def original_2017(ctrl: list[Point], t: float) -> Point:
    """Faithful port of the original formula, kept to document the bug."""
    k = len(ctrl) - 1
    x = ctrl[0][0] * (1 - t) ** k + ctrl[k][0] * t ** k
    y = ctrl[0][1] * (1 - t) ** k + ctrl[k][1] * t ** k
    for i in range(2, k + 1):  # loop bounds and indices as in the original
        x += k * (1 - t) ** (k - i + 1) * t ** (i - 1) * ctrl[i][0]
        y += k * (1 - t) ** (k - i + 1) * t ** (i - 1) * ctrl[i][1]
    return x, y


def render(ctrl: list[Point], out: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    fig, ax = plt.subplots(figsize=(6, 4))
    cx, cy = zip(*ctrl)
    ax.plot(cx, cy, "--o", color="#8c959f", linewidth=1, markersize=5, label="control polygon")
    bx, by = zip(*curve(ctrl))
    ax.plot(bx, by, color="#2f6feb", linewidth=2.5, label="Bézier curve (correct)")
    ox, oy = zip(*curve(ctrl, method=original_2017))
    ax.plot(ox, oy, color="#cf222e", linewidth=1.5, alpha=0.8, label="2017 formula (bug)")
    ax.set_aspect("equal")
    ax.invert_yaxis()  # screen coordinates, as in the original Tkinter canvas
    ax.legend(frameon=False, fontsize=9, loc="lower right")
    ax.axis("off")
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


# control points from the original assignment
EXAMPLE: list[Point] = [(1, 2), (10, 11), (20, 95), (85, 31), (50, 50)]

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("-o", "--out", default="bezier.png")
    render(EXAMPLE, p.parse_args().out)
