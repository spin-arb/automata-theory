#!/usr/bin/env python3
"""Exhaustive structural copy scheduling checks; no external dependencies."""
import itertools
import math
import sys
import json
from pathlib import Path

POISON = None


def cells(interval):
    return set(range(*interval))


def edges(jobs):
    return {(j, i) for i, (dst, src) in enumerate(jobs)
            for j, (other_dst, _) in enumerate(jobs)
            if cells(src) & cells(other_dst)}


def replay(n, jobs, order):
    holes = set().union(*(cells(d) for d, _ in jobs))
    # A uniform true word makes every geometric certificate valid; poison is
    # outside the word alphabet, so premature reads cannot accidentally pass.
    buf = [POISON if p in holes else 1 for p in range(n)]
    for i in order:
        d, s = jobs[i]
        buf[d[0]:d[1]] = buf[s[0]:s[1]]
    return all(x == 1 for x in buf)


def respects(order, graph):
    rank = {job: i for i, job in enumerate(order)}
    return all(rank[j] < rank[i] for j, i in graph)


def byte_rooted(n, jobs):
    parent = {d[0] + k: s[0] + k for d, s in jobs
              for k in range(d[1] - d[0])}
    for start in parent:
        seen, p = set(), start
        while p in parent:
            if p in seen:
                return False
            seen.add(p)
            p = parent[p]
    return True


def enumerate_scalar():
    instances = orders = 0
    for n in range(1, 6):
        for k in range(n + 1):
            for holes in itertools.combinations(range(n), k):
                for sources in itertools.product(range(n), repeat=k):
                    jobs = [((d, d + 1), (s, s + 1))
                            for d, s in zip(holes, sources)]
                    graph = edges(jobs)
                    successes = 0
                    for order in itertools.permutations(range(k)):
                        actual = replay(n, jobs, order)
                        assert actual == respects(order, graph), (jobs, order)
                        successes += actual
                        orders += 1
                    assert bool(successes) == byte_rooted(n, jobs)
                    assert (successes == math.factorial(k)) == (not graph)
                    instances += 1
    return {'instances': instances, 'orders': orders, 'max_positions': 5}


def enumerate_two_intervals():
    instances = orders = 0
    first_granularity = None
    for n in range(1, 6):
        intervals = [(a, b) for a in range(n) for b in range(a + 1, n + 1)]
        for d0, d1 in itertools.combinations(intervals, 2):
            if cells(d0) & cells(d1):
                continue
            for s0 in intervals:
                if s0[1] - s0[0] != d0[1] - d0[0]:
                    continue
                for s1 in intervals:
                    if s1[1] - s1[0] != d1[1] - d1[0]:
                        continue
                    jobs = [(d0, s0), (d1, s1)]
                    graph = edges(jobs)
                    for order in [(0, 1), (1, 0)]:
                        assert replay(n, jobs, order) == respects(order, graph)
                        orders += 1
                    if (first_granularity is None and (0, 0) not in graph
                            and (1, 1) not in graph and {(0, 1), (1, 0)} <= graph
                            and byte_rooted(n, jobs)):
                        first_granularity = {'n': n, 'jobs': jobs}
                    instances += 1
    assert first_granularity['n'] == 4
    return {'instances': instances, 'orders': orders,
            'first_rooted_byte_graph_with_cyclic_job_graph': first_granularity}


def witnesses():
    chain = [((1, 2), (0, 1)), ((2, 3), (1, 2))]
    assert replay(3, chain, [0, 1]) and not replay(3, chain, [1, 0])
    future = [((1, 2), (2, 3)), ((2, 3), (0, 1))]
    assert not replay(3, future, [0, 1]) and replay(3, future, [1, 0])
    ordinary_late = [((0, 1), (2, 3)), ((1, 2), (2, 3))]
    assert all(replay(3, ordinary_late, o) for o in [(0, 1), (1, 0)])
    overlap = [((1, 3), (0, 2))]
    assert not replay(3, overlap, [0])
    # Forward scalar expansion of the same interval succeeds. Snapshot copy
    # (including memmove) does not manufacture the missing source byte.
    buf = [1, POISON, POISON]
    for k in range(2):
        buf[1 + k] = buf[k]
    assert buf == [1, 1, 1]
    cycle = [((0, 1), (1, 2)), ((1, 2), (0, 1))]
    assert not any(replay(2, cycle, o) for o in [(0, 1), (1, 0)])
    granularity = [((1, 3), (3, 5)), ((3, 5), (0, 2))]
    assert byte_rooted(5, granularity)
    assert not any(replay(5, granularity, o) for o in [(0, 1), (1, 0)])
    return {'reverse_issue_fails': chain, 'future_donor_needs_reverse': future,
            'later_text_ordinary_donor': ordinary_late,
            'overlap_snapshot_fails': overlap, 'unrooted_cycle': cycle,
            'interval_granularity_cycle': granularity}


if __name__ == '__main__':
    result = {'scalar': enumerate_scalar(), 'interval': enumerate_two_intervals(),
              'witnesses': witnesses()}
    rendered = json.dumps(result, indent=2, sort_keys=True) + '\n'
    if '--write' in sys.argv:
        Path(__file__).with_name('checked.json').write_text(rendered)
    else:
        assert Path(__file__).with_name('checked.json').read_text() == rendered
    print(json.dumps({k: v for k, v in result.items() if k != 'witnesses'}, sort_keys=True))
