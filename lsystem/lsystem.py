"""L-system fractal generator.

Reads a small config file (the format from the original 2017 assignment):

    axiome = "-a++a++a"
    regles =
        "a=a-ga+c+ga-ac"
    angle = 60
    taille = 10
    niveau = 3

expands the axiom ``niveau`` times with the rewrite rules, then draws the
result with turtle-graphics semantics.

Drawing alphabet
    a, c  move forward, pen down        b  move forward, pen up
    +     turn right by ``angle``       -  turn left by ``angle``
    *     turn around (180°)            [ ]  push / pop position and heading
    g m r l y n   pen colour: green, brown, red, blue, yellow, black

Usage:  python lsystem.py examples/fern.lsconfig -o fern.png
"""

from __future__ import annotations

import argparse
import math
import re
from dataclasses import dataclass
from pathlib import Path

COLOURS = {"g": "#2da44e", "m": "#8b5a2b", "r": "#cf222e", "l": "#2f6feb",
           "y": "#d4a72c", "n": "#1f2328"}


@dataclass
class LSystem:
    axiom: str
    rules: dict[str, str]
    angle: float
    step: float
    level: int

    def expand(self) -> str:
        s = self.axiom
        for _ in range(self.level):
            # every symbol is rewritten simultaneously, as L-systems require
            s = "".join(self.rules.get(ch, ch) for ch in s)
        return s


def parse(text: str) -> LSystem:
    """Parse the config format. Raises ValueError with a readable message."""
    values: dict[str, str] = {}
    rules: dict[str, str] = {}
    in_rules = False
    for raw in text.splitlines():
        line = raw.strip()
        if not line:
            continue
        if line.startswith('"'):  # continuation line of "regles ="
            if not in_rules:
                raise ValueError(f"rule outside 'regles' block: {line}")
            body = line.strip('"')
            key, _, repl = body.partition("=")
            if len(key) != 1 or not repl:
                raise ValueError(f"rule must look like \"x=...\": {line}")
            rules[key] = repl
            continue
        key, _, val = line.partition("=")
        key = key.strip()
        in_rules = key == "regles"
        if not in_rules:
            values[key] = val.strip().strip('"')

    missing = {"axiome", "angle", "taille", "niveau"} - values.keys()
    if missing or not rules:
        raise ValueError(f"missing keyword(s): {', '.join(sorted(missing | ({'regles'} if not rules else set())))}")
    axiom = values["axiome"]
    if not re.fullmatch(r"[abc+\-*\[\]gmrlyn]+", axiom):
        raise ValueError(f"invalid axiom: {axiom!r}")
    step = float(values["taille"])
    angle = float(values["angle"])
    if step <= 0:
        raise ValueError("taille (step size) must be positive")
    if angle == 0:
        raise ValueError("angle must be non-zero")
    return LSystem(axiom, rules, angle, step, int(values["niveau"]))


def segments(ls: LSystem) -> list[tuple[float, float, float, float, str]]:
    """Turtle-walk the expanded string; return drawn segments with colour."""
    x = y = 0.0
    heading = 90.0  # start pointing up, like the original turtle drawing
    colour = COLOURS["n"]
    stack: list[tuple[float, float, float, str]] = []
    out = []
    for ch in ls.expand():
        if ch in "abc":
            nx = x + ls.step * math.cos(math.radians(heading))
            ny = y + ls.step * math.sin(math.radians(heading))
            if ch != "b":
                out.append((x, y, nx, ny, colour))
            x, y = nx, ny
        elif ch == "+":
            heading -= ls.angle
        elif ch == "-":
            heading += ls.angle
        elif ch == "*":
            heading += 180
        elif ch == "[":
            stack.append((x, y, heading, colour))
        elif ch == "]":
            x, y, heading, colour = stack.pop()
        elif ch in COLOURS:
            colour = COLOURS[ch]
    return out


def render(ls: LSystem, out: str | Path, size: float = 6.0) -> int:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    from matplotlib.collections import LineCollection

    segs = segments(ls)
    fig, ax = plt.subplots(figsize=(size, size))
    ax.add_collection(LineCollection([((a, b), (c, d)) for a, b, c, d, _ in segs],
                                     colors=[col for *_, col in segs], linewidths=0.8))
    ax.autoscale()
    ax.set_aspect("equal")
    ax.axis("off")
    fig.savefig(out, dpi=150, bbox_inches="tight", transparent=False, facecolor="white")
    plt.close(fig)
    return len(segs)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("config")
    p.add_argument("-o", "--out", default="lsystem.png")
    args = p.parse_args()
    ls = parse(Path(args.config).read_text())
    n = render(ls, args.out)
    print(f"{n} segments drawn -> {args.out}")


if __name__ == "__main__":
    main()
