#!/usr/bin/env python3
"""64-Maze Blitz solver: shortest 4-directional path from S to E per maze.

Reads a batch of mazes and writes one answer line per maze.
File mode (grading): reads the single /input/<id>.in file and writes
/output/<id>.out. Pipe mode: reads stdin, writes stdout.
Python 3.13, standard library only.
"""

import os
import sys

WALL = 35  # ord('#')


def solve_maze(rows, nrows, ncols):
    """Shortest S -> E steps in one maze, or -1 if unreachable."""
    width = ncols + 2
    pad = b'#' * width
    grid = bytearray(pad)
    for row in rows:
        grid += b'#'
        grid += row
        grid += b'#'
    grid += pad
    start = grid.find(b'S')
    end = grid.find(b'E')
    # No interior walls: every straight move is open, so the answer is
    # the Manhattan distance between S and E.
    if grid.count(WALL) == 2 * width + 2 * nrows:
        sr, sc = divmod(start, width)
        er, ec = divmod(end, width)
        return abs(sr - er) + abs(sc - ec)
    return _bidir_bfs(grid, width, start, end)


def _bidir_bfs(grid, width, start, end):
    """Bidirectional BFS on a flat wall-padded grid.

    dist[v] > 0: reached from S, value = steps from S + 1.
    dist[v] < 0: reached from E, value = -(steps from E + 1).
    Each step expands one layer from the side whose frontier is smaller.
    The padding ring of walls means neighbours never need bounds checks.
    """
    dist = [0] * len(grid)
    dist[start] = 1
    dist[end] = -1
    qs = [start]
    qe = [end]
    qs_append = qs.append
    qe_append = qe.append
    hs = 0
    he = 0
    g = grid
    w = width
    while hs < len(qs) and he < len(qe):
        if len(qs) - hs <= len(qe) - he:
            # One layer from the S side.
            layer_end = len(qs)
            while hs < layer_end:
                u = qs[hs]
                hs += 1
                du = dist[u] + 1
                v = u - 1
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qs_append(v)
                    elif dv < 0:
                        return du - dv - 2
                v = u + 1
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qs_append(v)
                    elif dv < 0:
                        return du - dv - 2
                v = u - w
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qs_append(v)
                    elif dv < 0:
                        return du - dv - 2
                v = u + w
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qs_append(v)
                    elif dv < 0:
                        return du - dv - 2
        else:
            # One layer from the E side.
            layer_end = len(qe)
            while he < layer_end:
                u = qe[he]
                he += 1
                du = dist[u] - 1
                v = u - 1
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qe_append(v)
                    elif dv > 0:
                        return dv - du - 2
                v = u + 1
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qe_append(v)
                    elif dv > 0:
                        return dv - du - 2
                v = u - w
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qe_append(v)
                    elif dv > 0:
                        return dv - du - 2
                v = u + w
                if g[v] != WALL:
                    dv = dist[v]
                    if dv == 0:
                        dist[v] = du
                        qe_append(v)
                    elif dv > 0:
                        return dv - du - 2
    return -1


def solve_all(data):
    """Solve every maze in one input batch; returns answer strings."""
    toks = data.split()
    if not toks:
        return []
    total = int(toks[0])
    pos = 1
    answers = []
    for _ in range(total):
        r = int(toks[pos])
        c = int(toks[pos + 1])
        pos += 2
        rows = toks[pos:pos + r]
        pos += r
        answers.append(str(solve_maze(rows, r, c)))
    return answers


def main():
    # The grader mounts the case input at /input and the outputs at
    # /output; under the kit's process driver those arrive as env vars
    # (MAKEFUN_INPUT_DIR / MAKEFUN_OUTPUT_DIR) pointing at host dirs,
    # so honour them with /input and /output as the fallback.
    in_dir = os.environ.get('MAKEFUN_INPUT_DIR', '/input')
    out_dir = os.environ.get('MAKEFUN_OUTPUT_DIR', '/output')
    in_file = None
    if os.path.isdir(in_dir):
        for name in os.listdir(in_dir):
            if name.endswith('.in'):
                in_file = name
                break
    if in_file is not None:
        with open(os.path.join(in_dir, in_file), 'rb') as f:
            data = f.read()
        answers = solve_all(data)
        out_id = in_file[:-3]
        os.makedirs(out_dir, exist_ok=True)
        with open(os.path.join(out_dir, out_id + '.out'), 'wb') as f:
            f.write(('\n'.join(answers) + '\n').encode())
    else:
        data = sys.stdin.buffer.read()
        answers = solve_all(data)
        sys.stdout.write('\n'.join(answers) + ('\n' if answers else ''))


if __name__ == '__main__':
    main()
