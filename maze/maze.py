"""Random maze generation and shortest-path solving.

Generation keeps the original 2017 approach, which is randomized Kruskal's
algorithm in disguise:

1. Lay out a (2W+1) x (2H+1) grid. Odd/odd squares are cells, each starting
   with its own label. Everything else is wall.
2. Visit the interior walls between two cells in random order. If the two
   cells carry different labels, knock the wall down and relabel the merged
   region with the smaller label.

The result is a *perfect* maze: exactly one path between any two cells.

Solving uses breadth-first search, which returns the shortest path. The
original used recursive flood-fill numbering, which hits Python's recursion
limit on mazes larger than about 30 x 30.

Usage:  python maze.py 25 15 --seed 4 -o maze.png
"""

from __future__ import annotations

import argparse
import random
from collections import deque

WALL, OPEN = 1, 0
Grid = list[list[int]]
Point = tuple[int, int]  # (row, col)


def generate(width: int, height: int, seed: int | None = None) -> Grid:
    if width < 1 or height < 1:
        raise ValueError("maze must be at least 1 x 1 cells")
    rng = random.Random(seed)
    rows, cols = 2 * height + 1, 2 * width + 1
    grid = [[WALL] * cols for _ in range(rows)]
    label: dict[Point, int] = {}
    for r in range(1, rows, 2):
        for c in range(1, cols, 2):
            grid[r][c] = OPEN
            label[(r, c)] = len(label)
    members: dict[int, list[Point]] = {v: [k] for k, v in label.items()}

    walls = [(r, c) for r in range(1, rows - 1) for c in range(1, cols - 1)
             if (r % 2) != (c % 2)]  # between two cells, horizontally or vertically
    rng.shuffle(walls)
    for r, c in walls:
        a, b = ((r, c - 1), (r, c + 1)) if r % 2 else ((r - 1, c), (r + 1, c))
        la, lb = label[a], label[b]
        if la == lb:
            continue  # would create a loop
        grid[r][c] = OPEN
        keep, drop = min(la, lb), max(la, lb)
        for p in members.pop(drop):  # union: relabel the smaller region
            label[p] = keep
            members[keep].append(p)
    return grid


def solve(grid: Grid, start: Point, goal: Point) -> list[Point]:
    """Shortest path from start to goal (inclusive), or [] if unreachable."""
    for p in (start, goal):
        if grid[p[0]][p[1]] != OPEN:
            raise ValueError(f"{p} is a wall")
    prev: dict[Point, Point | None] = {start: None}
    q = deque([start])
    while q:
        cur = q.popleft()
        if cur == goal:
            path = []
            node: Point | None = cur
            while node is not None:
                path.append(node)
                node = prev[node]
            return path[::-1]
        r, c = cur
        for nxt in ((r + 1, c), (r - 1, c), (r, c + 1), (r, c - 1)):
            nr, nc = nxt
            if (0 <= nr < len(grid) and 0 <= nc < len(grid[0])
                    and grid[nr][nc] == OPEN and nxt not in prev):
                prev[nxt] = cur
                q.append(nxt)
    return []


def to_text(grid: Grid, path: list[Point] = ()) -> str:
    on_path = set(path)
    return "\n".join(
        "".join("██" if v == WALL else "··" if (r, c) in on_path else "  "
                for c, v in enumerate(row))
        for r, row in enumerate(grid))


def render(grid: Grid, path: list[Point], out: str) -> None:
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt

    h, w = len(grid), len(grid[0])
    fig, ax = plt.subplots(figsize=(w / 6, h / 6))
    ax.imshow(grid, cmap="Greys", interpolation="nearest", vmin=0, vmax=1.4)
    if path:
        ys, xs = zip(*path)
        ax.plot(xs, ys, color="#cf222e", linewidth=2.2)
        ax.plot([xs[0]], [ys[0]], "o", color="#1a7f37", markersize=6)
        ax.plot([xs[-1]], [ys[-1]], "s", color="#2f6feb", markersize=6)
    ax.axis("off")
    fig.savefig(out, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def main() -> None:
    p = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    p.add_argument("width", type=int)
    p.add_argument("height", type=int)
    p.add_argument("--seed", type=int)
    p.add_argument("-o", "--out", help="write a PNG instead of printing")
    args = p.parse_args()
    g = generate(args.width, args.height, args.seed)
    path = solve(g, (1, 1), (len(g) - 2, len(g[0]) - 2))
    if args.out:
        render(g, path, args.out)
        print(f"shortest path: {len(path)} squares -> {args.out}")
    else:
        print(to_text(g, path))


if __name__ == "__main__":
    main()
