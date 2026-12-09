"""64-Maze Blitz: shortest path in grid mazes.

Reads one batch file from the input directory, writes one answer per maze
to the output directory. File I/O only: standard input is closed and
standard output is not read by the grader.

Method: breadth-first search, layer by layer, over one flat grid padded
with a ring of walls, so neighbour lookups never need a bounds check.
Cells are addressed by a single integer index; walls are pre-marked in
the visited array, so the inner loop tests one byte per neighbour.

Before the main search, a bounded probe runs from E: if E's whole
connected component is tiny (a pocket, at most _PROBE_CAP cells), the
probe alone settles the maze -- it either reaches S at the true
distance or exhausts the pocket, proving -1 -- without ever scanning
the large component S may sit in. If the probe hits its cap, it is
abandoned and the main search runs exactly as it would without it.

Optimization pass, 9 Dec 2026: bit-parallel BFS (per-row integers and
one whole-grid bigint), bidirectional BFS, and density-dispatched A*
were each built and A/B-measured against this solver on identical
inputs; all lost or tied (bit-parallel up to 18x slower on serpentine
batches, A* tied everywhere), so this solver is retained unchanged.
"""

import os

_WALL = 35  # ord('#')
_TABLE = bytes(1 if i == _WALL else 0 for i in range(256))
_PROBE_CAP = 96


def _probe(grid, seen, start, goal, width):
    """Bounded BFS from goal. Returns distance, -1, or None (cap hit)."""
    seen[goal] = 1
    frontier = [goal]
    dist = 0
    made = 1
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for u in frontier:
            v = u - 1
            if not seen[v]:
                seen[v] = 1
                if v == start:
                    return dist
                append(v)
                made += 1
                if made > _PROBE_CAP:
                    return None
            v = u + 1
            if not seen[v]:
                seen[v] = 1
                if v == start:
                    return dist
                append(v)
                made += 1
                if made > _PROBE_CAP:
                    return None
            v = u - width
            if not seen[v]:
                seen[v] = 1
                if v == start:
                    return dist
                append(v)
                made += 1
                if made > _PROBE_CAP:
                    return None
            v = u + width
            if not seen[v]:
                seen[v] = 1
                if v == start:
                    return dist
                append(v)
                made += 1
                if made > _PROBE_CAP:
                    return None
        frontier = nxt
    return -1


def _shortest(grid, seen, start, goal, width):
    """Fewest steps from start to goal, or -1. `seen` marks walls as 1."""
    seen[start] = 1
    frontier = [start]
    dist = 0
    while frontier:
        dist += 1
        nxt = []
        append = nxt.append
        for u in frontier:
            v = u - 1
            if not seen[v]:
                seen[v] = 1
                if v == goal:
                    return dist
                append(v)
            v = u + 1
            if not seen[v]:
                seen[v] = 1
                if v == goal:
                    return dist
                append(v)
            v = u - width
            if not seen[v]:
                seen[v] = 1
                if v == goal:
                    return dist
                append(v)
            v = u + width
            if not seen[v]:
                seen[v] = 1
                if v == goal:
                    return dist
                append(v)
        frontier = nxt
    return -1


def solve(data):
    toks = data.split()
    if not toks:
        return b""
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        rows = int(toks[pos])
        cols = int(toks[pos + 1])
        pos += 2
        width = cols + 2
        grid = bytearray(b"#" * (width * (rows + 2)))
        base = width + 1
        for r in range(rows):
            row = toks[pos]
            pos += 1
            grid[base + r * width:base + r * width + cols] = row
        start = grid.find(b"S")
        goal = grid.find(b"E")
        probe = _probe(grid, bytearray(grid.translate(_TABLE)),
                       start, goal, width)
        if probe is None:
            probe = _shortest(grid, bytearray(grid.translate(_TABLE)),
                              start, goal, width)
        answers.append(probe)
    return b"\n".join(b"%d" % a for a in answers) + b"\n"


def main():
    in_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    in_name = None
    for name in os.listdir(in_dir):
        if name.endswith(".in"):
            in_name = name
            break
    if in_name is None:
        return
    with open(os.path.join(in_dir, in_name), "rb") as f:
        data = f.read()
    result = solve(data)
    with open(os.path.join(out_dir, in_name[:-3] + ".out"), "wb") as f:
        f.write(result)


if __name__ == "__main__":
    main()
