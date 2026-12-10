#!/usr/bin/env python3
"""Finite oracle for the byte-equation theorem; standard library only."""
import itertools
import json


def roots_and_cycles(source):
    """Return rho for rooted vertices, None for unrooted; count directed cycles."""
    rho = {}
    cycles = set()
    for start in range(len(source)):
        path = []
        x = start
        while source[x] != -1 and x not in path:
            path.append(x)
            x = source[x]
        if source[x] == -1:
            rho[start] = x
        else:
            cycles.add(frozenset(path[path.index(x):]))
            rho[start] = None
    return rho, len(cycles)


def partial_resolve(source, bases, start):
    """Bases are explicit; absence from the partial source map means unknown."""
    seen = set()
    x = start
    while x not in bases:
        if x in seen:
            return ("cycle", None)
        if x not in source:
            return ("unresolved", None)
        seen.add(x)
        x = source[x]
    return ("root", x)


def check_all(n):
    maps = rooted = assignments_checked = publication_orders = 0
    for source in itertools.product(range(-1, n), repeat=n):
        maps += 1
        bases = [x for x, p in enumerate(source) if p == -1]
        holes = [x for x, p in enumerate(source) if p != -1]
        rho, cycles = roots_and_cycles(source)
        counts = {b: 0 for b in itertools.product(range(2), repeat=len(bases))}
        for values in itertools.product(range(2), repeat=n):
            assignments_checked += 1
            if all(values[x] == values[source[x]] for x in holes):
                counts[tuple(values[x] for x in bases)] += 1
        assert set(counts.values()) == {2 ** cycles}, (source, counts, cycles)
        assert (cycles == 0) == all(rho[x] is not None for x in holes)
        if n <= 4:
            for arrival in itertools.permutations(holes):
                publication_orders += 1
                partial = {}
                prior_roots = {}
                for x in arrival:
                    partial[x] = source[x]
                    for y in range(n):
                        status, root = partial_resolve(partial, set(bases), y)
                        if status == "root":
                            assert root == rho[y]
                            if y in prior_roots:
                                assert root == prior_roots[y]
                            prior_roots[y] = root
                        elif status == "cycle":
                            assert rho[y] is None
                for y in range(n):
                    status, root = partial_resolve(partial, set(bases), y)
                    assert status != "unresolved"
                    assert (status == "root") == (rho[y] is not None)
        if cycles == 0:
            rooted += 1
            # Immutable-root execution, checked for every binary root labelling.
            for base_values in itertools.product(range(2), repeat=len(bases)):
                known = dict(zip(bases, base_values))
                orders = itertools.permutations(holes) if n <= 4 else [holes, holes[::-1]]
                for order in orders:
                    out = [known.get(x) for x in range(n)]
                    for x in order:
                        out[x] = out[rho[x]]
                    assert all(out[x] == out[source[x]] for x in holes)
                    assert all(out[x] == known[x] for x in bases)
    return dict(n=n, maps=maps, rooted_maps=rooted, binary_assignments=assignments_checked, publication_orders=publication_orders)


def witnesses():
    # Smallest rooted inter-job dependency requires one base and two holes.
    source = (-1, 0, 1)
    out = [7, None, None]
    for x in [2, 1]:
        out[x] = out[source[x]]
    assert out == [7, 7, None]
    rho, cycles = roots_and_cycles(source)
    assert cycles == 0 and rho == {0: 0, 1: 0, 2: 0}
    # A single overlapping interval copy dst[1:3] <- src[0:2].
    snapshot = [7, None, None]
    snapshot[1:3] = snapshot[0:2]
    assert snapshot == [7, 7, None]
    # Unknown metadata is not evidence of an ordinary base.
    partial_source = {2: 1}
    known_bases = {0: 7}
    assert partial_resolve(partial_source, set(known_bases), 2) == ("unresolved", None)
    # The final definition 1 -> 0 makes the system rooted; arrival order changes none.
    completed_source = {**partial_source, 1: 0}
    assert partial_resolve(completed_source, set(known_bases), 2) == ("root", 0)
    # Minimal self-loop and minimal cycle with distinct endpoints are underdetermined.
    assert roots_and_cycles((0,))[1] == 1
    assert roots_and_cycles((1, 0))[1] == 1
    return dict(raw_reverse_chain=out, overlapping_snapshot=snapshot,
                self_loop_completions_binary=2, two_cycle_completions_binary=2,
                incomplete_metadata_status="unresolved, never implicit base")


if __name__ == '__main__':
    print(json.dumps(dict(exhaustive=[check_all(n) for n in range(7)],
                          witnesses=witnesses()), indent=2, sort_keys=True))
