#!/usr/bin/env python3
"""Root-copy interval normal forms; standard library only, no external source."""
from itertools import permutations, product
import json

BASE, UNKNOWN = -1, -2


def roots(parent):
    """Resolve each source chain, rejecting unknown terminals or cycles."""
    result = []
    for start in range(len(parent)):
        x, seen = start, set()
        while parent[x] >= 0:
            if x in seen:
                return None
            seen.add(x)
            x = parent[x]
        if parent[x] != BASE:
            return None
        result.append(x)
    return result


def closure_oracle(parent):
    """Independent synchronous symbolic propagation from base positions."""
    known = {x: x for x, p in enumerate(parent) if p == BASE}
    for _ in parent:
        known.update({x: known[p] for x, p in enumerate(parent)
                      if p >= 0 and p in known})
    return [known[x] for x in range(len(parent))] if len(known) == len(parent) else None


def normal_form(parent, root):
    """Maximal target runs with consecutive base origins: (dest, source, size)."""
    pieces = []
    for x, p in enumerate(parent):
        if p == BASE:
            continue
        if pieces and pieces[-1][0] + pieces[-1][2] == x and pieces[-1][1] + pieces[-1][2] == root[x]:
            d, s, size = pieces[-1]
            pieces[-1] = d, s, size + 1
        else:
            pieces.append((x, root[x], 1))
    return pieces


def minimum_cover(parent, root):
    """Independent DP: try all valid base intervals, not just adjacent roots."""
    n = len(parent)
    best = [n + 1] * (n + 1)
    best[n] = 0
    for d in range(n - 1, -1, -1):
        if parent[d] == BASE:
            best[d] = best[d + 1]
            continue
        for s in range(n):
            for size in range(1, min(n - d, n - s) + 1):
                if any(parent[d + k] == BASE or parent[s + k] != BASE or root[d + k] != s + k
                       for k in range(size)):
                    break
                best[d] = min(best[d], 1 + best[d + size])
    return best[0]


def summary(parent, root, lo, hi):
    if lo == hi:
        return None
    count = sum(parent[x] != BASE and
                (x == lo or parent[x - 1] == BASE or root[x] != root[x - 1] + 1)
                for x in range(lo, hi))
    return count, parent[lo] != BASE, root[lo], parent[hi - 1] != BASE, root[hi - 1]


def combine(a, b):
    if a is None:
        return b
    if b is None:
        return a
    joined = a[3] and b[1] and b[2] == a[4] + 1
    return a[0] + b[0] - joined, a[1], a[2], b[3], b[4]


def from_jobs(n, jobs):
    parent = [BASE] * n
    for d, s, size in jobs:
        assert size > 0 and 0 <= d <= n - size and 0 <= s <= n - size
        for k in range(size):
            assert parent[d + k] == BASE, "destinations must have one owner"
            parent[d + k] = s + k
    return parent


def repair(initial, jobs):
    result = initial[:]
    for d, s, size in jobs:
        result[d:d + size] = result[s:s + size]
    return result


def exhaustive():
    count = dict(maps=0, rooted_maps=0, base_assignments=0, cell_orders=0,
                 minimum_covers=0, nonrooted_maps=0, cut_glue_checks=0)
    for n in range(1, 6):
        for parent in product(range(UNKNOWN, n), repeat=n):
            count['maps'] += 1
            root = roots(parent)
            assert root == closure_oracle(parent)
            if root is None:
                count['nonrooted_maps'] += 1
                continue
            count['rooted_maps'] += 1
            pieces = normal_form(parent, root)
            assert len(pieces) == minimum_cover(parent, root)
            count['minimum_covers'] += 1
            for i in range(n + 1):
                for j in range(i, n + 1):
                    a, b, c = (summary(parent, root, 0, i), summary(parent, root, i, j),
                               summary(parent, root, j, n))
                    assert combine(combine(a, b), c) == combine(a, combine(b, c)) == summary(parent, root, 0, n)
                    count['cut_glue_checks'] += 1
            base = [x for x, p in enumerate(parent) if p == BASE]
            holes = [x for x, p in enumerate(parent) if p != BASE]
            for bits in product(range(2), repeat=len(base)):
                count['base_assignments'] += 1
                initial = [None] * n
                for b, bit in zip(base, bits):
                    initial[b] = bit
                expected = [initial[r] for r in root]
                assert repair(initial, pieces) == expected
                for order in permutations(holes):
                    got = initial[:]
                    for x in order:
                        got[x] = got[root[x]]
                    assert got == expected
                    count['cell_orders'] += 1
    return count


def expansion():
    doubling = []
    for m in range(1, 11):
        n = 2 ** (m + 1)
        jobs = [(2 ** i, 0, 2 ** i) for i in range(1, m + 1)]
        parent = from_jobs(n, jobs)
        root = roots(parent)
        assert root == [x % 2 for x in range(n)]
        pieces = normal_form(parent, root)
        assert len(pieces) == 2 ** m - 1
        assert all(size == 2 for _, _, size in pieces)
        doubling.append(dict(jobs=m, bytes=n, root_pieces=len(pieces)))
    for n in range(2, 258):
        parent = from_jobs(n, [(1, 0, n - 1)])
        root = roots(parent)
        assert root == [0] * n
        assert len(normal_form(parent, root)) == n - 1
    return dict(doubling=doubling, overlap_shift_sizes_tested=256)


def paired_witness():
    # Exact rejected schedule in mibz2 440cdb3a's second nine-byte example.
    jobs = [(5, 0, 2), (1, 4, 3)]
    parent = from_jobs(9, jobs)
    root = roots(parent)
    pieces = normal_form(parent, root)
    assert pieces == [(1, 4, 1), (2, 0, 1), (3, 4, 1), (5, 0, 1), (6, 4, 1)]
    column = [int(c) for c in '101111000']
    psi = sorted(range(9), key=lambda i: (column[i], i))
    first, row, text, orbit = sorted(column), 1, [], []
    for _ in column:
        orbit.append(row)
        text.append(first[row])
        row = psi[row]
    assert row == 1 and len(set(orbit)) == 9
    assert all(text[d:d + size] == text[s:s + size] for d, s, size in jobs)
    initial = [text[x] if p == BASE else None for x, p in enumerate(parent)]
    assert all(repair(initial, order) != text for order in permutations(jobs))
    for order in permutations(pieces):
        assert repair(initial, order) == text
    return dict(column='101111000', primary=1, text=''.join(map(str, text)),
                jobs=jobs, root_pieces=pieces, flat_orders=120,
                failed_whole_job_orders=2)


if __name__ == '__main__':
    print(json.dumps(dict(exhaustive=exhaustive(), expansion=expansion(),
                         paired_witness=paired_witness()), indent=2, sort_keys=True))
