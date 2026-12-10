#!/usr/bin/env python3
"""Exact regressions for pure versus ultimately-periodic pair drift (stdlib)."""
from fractions import Fraction
from itertools import product


def reachable(delta, seeds):
    seen = set(seeds)
    todo = list(seen)
    while todo:
        for target in delta[todo.pop()]:
            if target not in seen:
                seen.add(target)
                todo.append(target)
    return seen


def comparable_pairs(delta, initial=0):
    reach = [reachable(delta, [q]) for q in range(len(delta))]
    live = reach[initial]
    return {(s, t) for s in live for t in live if t in reach[s] or s in reach[t]}


def pair_graph(delta, weights):
    n = len(delta)
    edges = {}
    for s, t in product(range(n), repeat=2):
        edges[s, t] = [((delta[s][a], delta[t][a]), weights[t][a] - weights[s][a])
                       for a in range(len(delta[0]))]
    return edges


def closure(edges, seeds):
    return reachable({v: [t for t, _ in es] for v, es in edges.items()}, seeds)


def slope(edges, seed, word):
    """Observe the actual deterministic state-and-input-phase orbit."""
    seen = {}
    v, phase, steps, total = seed, 0, 0, 0
    while (v, phase) not in seen:
        seen[v, phase] = steps, total
        v, increment = edges[v][word[phase]]
        total += increment
        steps += 1
        phase = (phase + 1) % len(word)
    old_steps, old_total = seen[v, phase]
    return Fraction(total - old_total, steps - old_steps)


def simple_cycle_means(edges, vertices):
    """Small witnesses only; each cycle is rooted at its least vertex."""
    values = set()
    for root in sorted(vertices):
        def visit(v, seen, total):
            for target, weight in edges[v]:
                if target == root:
                    values.add(Fraction(total + weight, len(seen)))
                elif target in vertices and target > root and target not in seen:
                    visit(target, seen | {target}, total + weight)
        visit(root, {root}, 0)
    return values


def check_witness(delta, weights, expected_pure, expected_induced, expected_closed):
    pairs = comparable_pairs(delta)
    edges = pair_graph(delta, weights)
    closed = closure(edges, pairs)
    observed = set()
    words = 0
    for length in range(1, 11):
        for word in product(range(2), repeat=length):
            words += 1
            observed.update(slope(edges, seed, word) for seed in pairs)
    assert observed == expected_pure, (observed, expected_pure)
    assert simple_cycle_means(edges, pairs) == expected_induced
    assert simple_cycle_means(edges, closed) == expected_closed
    assert (2, 3) not in pairs and (2, 3) in closed
    assert edges[0, 1][0][0] == (2, 3)
    return words, len(pairs), len(closed)


def rle1(q):
    # 0=S, 1=P, then (c,1),(c,2),(c,3) for each c.
    delta = [[2 + 3*c for c in range(q)], [0]*q]
    for c in range(q):
        for run in range(1, 4):
            delta.append([((1 if run == 3 else 2 + 3*c + run)
                           if a == c else 2 + 3*a) for a in range(q)])
    return delta


def main():
    first = check_witness(
        [(2, 1), (3, 2), (2, 2), (3, 3)],
        [(0, 0), (0, 0), (0, 0), (1, 1)],
        {Fraction(-1), Fraction(0), Fraction(1)}, {Fraction(0)},
        {Fraction(-1), Fraction(0), Fraction(1)})
    print('Original induced-graph counterexample:', first,
          'pure={-1,0,1}; induced cycles={0}')
    second = check_witness(
        [(2, 1), (3, 4), (4, 2), (4, 3), (4, 4)],
        [(0, 1), (0, 1), (0, 0), (0, 2), (0, 1)],
        {Fraction(-1), Fraction(0), Fraction(1)},
        {Fraction(-1), Fraction(0), Fraction(1)},
        {Fraction(-2), Fraction(-1), Fraction(0), Fraction(1), Fraction(2)})
    print('Closure-only repair counterexample:', second,
          'pure={-1,0,1}; closed cycles={-2,-1,0,1,2}')
    for q in range(2, 9):
        delta = rle1(q)
        n = len(delta)
        assert all(len(reachable(delta, [s])) == n for s in range(n))
        assert len(comparable_pairs(delta)) == n*n
    print('RLE1: all state pairs comparable for q=2..8')
    print('PASS: 4092 binary periods, exact rational drift, and 7 RLE1 alphabets')


if __name__ == '__main__':
    main()
