# Early engineering projects (2017)

[![tests](https://github.com/cessacpenelope/early-engineering-projects/actions/workflows/tests.yml/badge.svg)](https://github.com/cessacpenelope/early-engineering-projects/actions/workflows/tests.yml)

Three first-year projects from my computer-engineering degree at
**CY Tech (formerly EISTI)**, Cergy, France. In 2026 I rewrote them in clean
Python 3 with English comments and added tests. The original student code is
kept next to each rewrite so you can see where I started.

| Project | What it shows | Run it |
|---|---|---|
| [L-system fractals](lsystem/) | Parsing a small config language, string rewriting, turtle geometry | `python lsystem/lsystem.py lsystem/examples/fern.lsconfig -o fern.png` |
| [Maze generator + solver](maze/) | Randomized Kruskal (union of regions), BFS shortest path | `python maze/maze.py 30 18 --seed 4 -o maze.png` |
| [Bézier curves](bezier/) | Bernstein polynomials vs. de Casteljau, finding a bug by cross-checking | `python bezier/bezier.py -o bezier.png` |

```bash
pip install -r requirements.txt
pytest          # 46 tests
```

## L-system fractals

![Four L-system figures: a fern, a bush, a Koch island and a Koch-curve variant](img/lsystem.png)

A plain-text config defines an axiom, rewrite rules, a turn angle and a depth.
The program expands the string and walks it with turtle-graphics rules,
including branching with `[` `]` and colour commands. The examples are the
configs from the original assignment.

**What changed in the rewrite:** rules are applied simultaneously (the
original mutated its input list while reading it), the axiom check now looks
at every character instead of only the first, and the program renders straight
to PNG instead of generating and importing a Python file.

## Maze generator and solver

![A 30 x 18 maze with its shortest path drawn in red](img/maze.png)

The grid starts as isolated cells, each with its own label. Walls are knocked
down in random order only when they separate two differently labelled regions.
That is Kruskal's algorithm, so the result is a perfect maze: exactly one route
between any two cells. The tests check that property directly (openings =
cells − 1, and every cell is reachable).

**What changed in the rewrite:** the solver is breadth-first search instead of
recursive flood-fill. The original hit Python's recursion limit on mazes
beyond roughly 30 × 30, and the BFS version solves 120 × 120 instantly.

*Original co-authored with Delphine Lubineau.*

## Bézier curves

![Correct Bézier curve in blue vs. the curve from the original formula in red](img/bezier.png)

The rewrite computes curves of any degree two independent ways, the
closed-form Bernstein polynomial and de Casteljau's algorithm, and the tests
require them to agree.

That cross-check found a bug in my 2017 code. It used `k` instead of the
binomial coefficient C(k, i) and paired each weight with the wrong control
point, so only straight lines came out right. The red curve above is the
original formula, kept as `original_2017()` so the test documents the bug.

## Why keep these

They're small, but they show the habits I still rely on as a program manager:
define the rules precisely, check results two independent ways, and make
problems visible instead of trusting that things look right.

---

Licensed under MIT · [penelopecessac.fr](https://penelopecessac.fr)
