import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]
for sub in ("lsystem", "maze", "bezier"):
    sys.path.insert(0, str(ROOT / sub))

import bezier  # noqa: E402
import lsystem  # noqa: E402
import maze  # noqa: E402


# ---------------------------------------------------------------- L-system

def test_koch_expansion_length():
    ls = lsystem.LSystem("a", {"a": "a+a--a+a"}, 60, 1, 3)
    assert ls.expand().count("a") == 4 ** 3


def test_rules_apply_simultaneously():
    ls = lsystem.LSystem("ab", {"a": "b", "b": "a"}, 90, 1, 1)
    assert ls.expand() == "ba"


@pytest.mark.parametrize("cfg", sorted((ROOT / "lsystem" / "examples").glob("*.lsconfig")))
def test_all_examples_parse_and_draw(cfg):
    ls = lsystem.parse(cfg.read_text())
    assert lsystem.segments(ls)


def test_parse_errors_are_readable():
    with pytest.raises(ValueError, match="missing keyword"):
        lsystem.parse('axiome = "a"\nangle = 60\n')
    with pytest.raises(ValueError, match="positive"):
        lsystem.parse('axiome = "a"\nregles =\n "a=aa"\nangle = 60\ntaille = -1\nniveau = 1\n')


def test_square_closes():
    ls = lsystem.LSystem("a+a+a+a", {}, 90, 1, 0)
    *_, (x0, y0, x1, y1, _) = lsystem.segments(ls)
    assert (round(x1, 9), round(y1, 9)) == (0, 0)


# -------------------------------------------------------------------- maze

@pytest.mark.parametrize("seed", range(5))
def test_maze_is_perfect(seed):
    w, h = 12, 8
    g = maze.generate(w, h, seed)
    cells = [(r, c) for r in range(1, 2 * h, 2) for c in range(1, 2 * w, 2)]
    # every cell reachable from the first one
    reach = {p for p in cells if maze.solve(g, cells[0], p)}
    assert reach == set(cells)
    # a perfect maze is a spanning tree: openings between cells == cells - 1
    openings = sum(1 for r in range(1, 2 * h) for c in range(1, 2 * w)
                   if (r % 2) != (c % 2) and g[r][c] == maze.OPEN)
    assert openings == len(cells) - 1


def test_border_is_solid():
    g = maze.generate(6, 4, seed=1)
    assert all(v == maze.WALL for v in g[0] + g[-1])
    assert all(row[0] == maze.WALL and row[-1] == maze.WALL for row in g)


def test_solve_returns_contiguous_shortest_path():
    g = maze.generate(10, 10, seed=2)
    path = maze.solve(g, (1, 1), (19, 19))
    assert path[0] == (1, 1) and path[-1] == (19, 19)
    assert all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1 for a, b in zip(path, path[1:]))


def test_large_maze_no_recursion_limit():
    g = maze.generate(120, 120, seed=0)
    assert maze.solve(g, (1, 1), (239, 239))


# ------------------------------------------------------------------ Bézier

CURVES = [
    [(0, 0), (10, 5)],
    [(0, 0), (5, 10), (10, 0)],
    bezier.EXAMPLE,
    [(0, 0), (1, 3), (4, 4), (6, 1), (8, 5), (10, 0)],
]


@pytest.mark.parametrize("ctrl", CURVES)
@pytest.mark.parametrize("t", [0, 0.1, 0.37, 0.5, 0.9, 1])
def test_bernstein_matches_de_casteljau(ctrl, t):
    assert bezier.bernstein(ctrl, t) == pytest.approx(bezier.de_casteljau(ctrl, t))


@pytest.mark.parametrize("ctrl", CURVES)
def test_curve_starts_and_ends_on_endpoints(ctrl):
    c = bezier.curve(ctrl)
    assert c[0] == pytest.approx(ctrl[0]) and c[-1] == pytest.approx(ctrl[-1])


def test_original_formula_only_right_for_straight_lines():
    line, quad = CURVES[0], CURVES[1]
    assert bezier.original_2017(line, 0.3) == pytest.approx(bezier.bernstein(line, 0.3))
    assert bezier.original_2017(quad, 0.3) != pytest.approx(bezier.bernstein(quad, 0.3))
