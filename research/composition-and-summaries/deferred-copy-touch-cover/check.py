#!/usr/bin/env python3
"""Exhaustive static rank-copy checks; no production schedule or cache model."""

import json
from itertools import combinations


def components(n, mask):
    start = 0
    result = []
    for x in range(n - 1):
        if not (mask >> x) & 1:
            result.append((start, x))
            start = x + 1
    return result + [(start, n - 1)]


def greedy(intervals):
    chosen, dual = [], []
    for a, b in sorted(intervals, key=lambda p: p[1]):
        if not chosen or chosen[-1] < a:
            chosen.append(b)
            dual.append((a, b))
    return chosen, dual


def min_cover(intervals):
    lines = sorted({x for a, b in intervals for x in range(a, b + 1)})
    for k in range(len(lines) + 1):
        feasible = [s for s in combinations(lines, k)
                    if all(any(a <= x <= b for x in s) for a, b in intervals)]
        if feasible:
            return k, feasible
    raise AssertionError("finite intervals always have a cover")


def max_disjoint(intervals):
    best = 0
    for k in range(1, len(intervals) + 1):
        for selected in combinations(intervals, k):
            if all(b < c or d < a for (a, b), (c, d)
                   in combinations(selected, 2)):
                best = max(best, k)
    return best


def forest(parts, ordinary):
    if any(not any(x in ordinary for x in range(a, b + 1)) for a, b in parts):
        return None
    parent = {}
    for a, b in parts:
        root = min(x for x in ordinary if a <= x <= b)
        for x in range(a, b + 1):
            if x not in ordinary:
                parent[x] = x + (1 if x < root else -1)
    return parent


def check_forest(n, mask, parts, ordinary, parent):
    value = {x: i for i, (a, b) in enumerate(parts) for x in range(a, b + 1)}
    depths = {}
    for x in range(n):
        seen, y = set(), x
        while y not in ordinary:
            assert y not in seen
            seen.add(y)
            z = parent[y]
            assert abs(z - y) == 1 and (mask >> min(y, z)) & 1
            assert value[z] == value[y]
            y = z
        depths[x] = len(seen)
    out = {x: value[x] for x in ordinary}
    for x in sorted(parent, key=depths.get):
        assert parent[x] in out
        out[x] = out[parent[x]]
    assert out == value


def run():
    counts = dict(graphs=0, line_configurations=0, root_subsets=0,
                  rooted_forests=0, minimum_cover_forests=0)
    first_collective = None
    for n in range(1, 10):
        for mask in range(1 << (n - 1)):
            parts = components(n, mask)
            counts["graphs"] += 1
            for root_mask in range(1 << n):
                ordinary = {x for x in range(n) if (root_mask >> x) & 1}
                parent = forest(parts, ordinary)
                counts["root_subsets"] += 1
                meets_all = all(any(x in ordinary for x in range(a, b + 1))
                                for a, b in parts)
                assert (parent is not None) == meets_all
                if parent is not None:
                    check_forest(n, mask, parts, ordinary, parent)
                    counts["rooted_forests"] += 1
            for width in range(1, 5):
                for offset in range(width):
                    line = lambda x: (x + offset) // width
                    intervals = [(line(a), line(b)) for a, b in parts]
                    chosen, dual = greedy(intervals)
                    optimum, covers = min_cover(intervals)
                    assert len(chosen) == optimum == max_disjoint(intervals)
                    assert all(any(a <= h <= b for h in chosen) for a, b in intervals)
                    assert all(b < c for (_, b), (c, _) in zip(dual, dual[1:]))
                    counts["line_configurations"] += 1
                    for cover in covers:
                        ordinary = {next(x for x in range(a, b + 1) if line(x) in cover)
                                    for a, b in parts}
                        parent = forest(parts, ordinary)
                        check_forest(n, mask, parts, ordinary, parent)
                        assert len({line(x) for x in ordinary}) == optimum
                        counts["minimum_cover_forests"] += 1
                    # A line is avoidable iff no component is confined to it.
                    for ell in range(line(0), line(n - 1) + 1):
                        forced = any(a == b == ell for a, b in intervals)
                        roots_outside = {x for x in range(n) if line(x) != ell}
                        assert (forest(parts, roots_outside) is None) == forced
                    if (first_collective is None and width == 2 and offset == 0
                            and optimum >= 2 and all(a < b for a, b in intervals)):
                        first_collective = dict(n=n, mask=mask, components=parts,
                                                intervals=intervals, minimum=optimum)

    assert first_collective["n"] == 7
    n = 7
    forward = [(x + 2) % n for x in range(n)]
    words = "AAABBCC"
    good = sum(1 << x for x in range(n - 1)
               if words[x] == words[x + 1] and forward[x + 1] == forward[x] + 1)
    assert components(n, good) == [(0, 2), (3, 4), (5, 6)]
    visited, x = set(), 0
    while x not in visited:
        visited.add(x)
        x = forward[x]
    assert len(visited) == n and x == 0
    assert len(greedy([(0, 1), (1, 2), (2, 3)])[0]) == 2

    # Two internally disjoint copies can leave every byte ungrounded.
    holes = [None, None]
    jobs = [(0, 1), (1, 0)]
    assert all(dst != src and holes[src] is None for dst, src in jobs)
    assert all(src == jobs[1 - i][0] for i, (_, src) in enumerate(jobs))
    # Rootedness allows a destination first encounter before the donor access.
    parent = {0: 1}
    assert forest([(0, 1)], {1}) == parent
    events = [("issue", 0), ("ordinary", 1), ("repair", 0)]
    assert {x for kind, x in events if kind == "ordinary"} == {1}
    assert events.index(("issue", 0)) < events.index(("ordinary", 1))

    return dict(bounds=dict(max_ranks=9, widths=[1, 2, 3, 4],
                            all_alignment_offsets=True), counts=counts,
                smallest_collective_width2_aligned=first_collective,
                witnesses=dict(ungrounded_cycle_ranks=2, future_root_ranks=2,
                               single_cycle_collective_ranks=7),
                scope="static rank-copy relaxation; no lane or cache simulation")


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("run without -O: assertions are required")
    print(json.dumps(run(), indent=2, sort_keys=True))
