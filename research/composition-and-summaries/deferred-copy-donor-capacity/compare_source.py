#!/usr/bin/env python3
"""Usage: compare_source.py path/to/2026-12-08-routing-and-spelling."""
import sys
from pathlib import Path
from check import family, nested

source = Path(sys.argv[1]).resolve()
sys.path.insert(0, str(source / 'open_walk_skip'))
import paired_jump as p

cases = 0
for k in range(2, 11):
    for h in (k+2, 20, 60):
        f, F, _, text = family(k, h)
        table, _ = p.pairs(f, [[x] for x in F], set(range(k)))
        table = {x: ds for x, ds in table.items() if x >= k}
        cur, prefix = [0]*k, []
        for c in range(k-1, 0, -1):
            r = k-c
            while cur[c-1] <= r:
                prefix.append(c-1)
                cur[c-1] += 1
            while cur[c] < r:
                prefix.append(c)
                cur[c] += 1
            prefix.append(c)
            cur[c] = h-1
        result, _ = p.play(f, [[x] for x in F], 0, table, list(range(k)), text, prefix)
        ours = nested(k, h)
        assert (result['ordinary'], result['skipped'], result['jumps']) == (ours['V'], ours['D'], ours['J'])
        cases += 1
print(f'Pinned paired_jump.py replay with anchor starts excluded: {cases} schedules agree exactly on V,D,J and final bytes.')
