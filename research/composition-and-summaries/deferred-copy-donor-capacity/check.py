#!/usr/bin/env python3
"""Independent finite witnesses; no imports from the source checker."""
from collections import Counter
from itertools import product
import json


def psi_from_l(L):
    order = sorted(range(len(L)), key=lambda i: (L[i], i))
    return order, sorted(L)


def family(k, h):
    assert k >= 2 and h >= k + 2
    F = []
    for r in range(h):
        if r == h - 1:
            F.extend([k+c for c in range(k)])
        elif r < k-1:
            split = k-1-r
            F.extend([r + (c >= split) for c in range(k)])
        else:
            F.extend([k-1]*k)
    f = [x+k if x < k*(h-1) else (x % k + 1) % k for x in range(k*h)]
    L = [None]*len(F)
    for x, y in enumerate(f):
        L[y] = F[x]
    assert psi_from_l(L) == (f, F)
    orbit, x = [], 0
    for _ in f:
        orbit.append(x)
        x = f[x]
    assert x == 0 and len(set(orbit)) == len(f)
    text = [F[x] for x in orbit]
    # Independent rotation-sort BWT cross-check on the smaller members.
    if len(text) <= 120:
        rotations = sorted(range(len(text)), key=lambda p: text[p:]+text[:p])
        assert len({tuple(text[p:]+text[:p]) for p in rotations}) == len(text)
        assert [text[(p-1) % len(text)] for p in rotations] == L
        assert rotations.index(0) == 0
    return f, F, L, text


def nested(k, h):
    f, F, L, expected = family(k, h)
    buf, cur, jobs, offers = [[None]*h for _ in range(k)], [0]*k, [], set()
    ordinary = set()
    def walk(c):
        r = cur[c]
        assert r < h
        x = r*k+c
        ordinary.add(x)
        offers.add(x)
        buf[c][r] = F[x]
        cur[c] += 1
    for c in range(k-1, 0, -1):
        r = k-c
        while cur[c-1] <= r:
            walk(c-1)
        while cur[c] < r:
            walk(c)
        s, d = r*k+c-1, h-1-r
        assert s in offers and d >= 2
        # Maximal good path starts at the image of an intrinsic cut.
        prev = (r-1)*k+c-1
        assert F[prev] != F[prev+1] and f[prev] == s
        u, v = s, s+1
        for _ in range(d):
            assert F[u] == F[v] and f[v] == f[u]+1
            assert u//k > 0 and v//k > 0  # no anchor inside
            u, v = f[u], f[v]
        assert (u, v) == ((h-1)*k+c-1, (h-1)*k+c)
        assert F[u] != F[v]
        # At issue there is no existing donor hole; future suffix is unwritten.
        assert all(buf[c-1][i] is not None for i in range(r, cur[c-1]))
        assert not any(a == c-1 and max(r,b) < min(h-1,e) for a,b,e,_ in jobs)
        jobs.append((c, r, h-1, c-1))
        cur[c] = h-1
    for c in range(k):
        while cur[c] < h:
            walk(c)
    holes_after_walk = sum(any(buf[src][r:e][i] is None for i in range(e-r))
                           for _,r,e,src in jobs)
    for c,r,e,src in reversed(jobs):
        assert all(v is None for v in buf[c][r:e])
        assert all(v is not None for v in buf[src][r:e])
        buf[c][r:e] = buf[src][r:e]
    assert sum(buf, []) == expected
    D = sum(e-r for _,r,e,_ in jobs)
    V, J, m = len(ordinary), len(jobs), k*h
    assert D == (k-1)*(h-1) - k*(k-1)//2
    assert V + D == m and J == k-1
    return dict(k=k,h=h,m=m,V=V,D=D,J=J,net=D-J,
                dependent_jobs=holes_after_walk,
                L=L if m <= 45 else None)


def rooted_paths():
    valid = 0
    tight = set()
    for n in range(1, 11):
        for a in product((-1,0,1), repeat=n):  # 0=walk, +/-1=donor direction
            if a[0] == -1 or a[-1] == 1:
                continue
            roots, depths, ok = 0, [], True
            for x in range(n):
                if a[x] == 0:
                    roots += 1
                seen, y = set(), x
                while a[y] != 0:
                    if y in seen:
                        ok = False
                        break
                    seen.add(y)
                    y += a[y]
                if not ok:
                    break
                depths.append(len(seen))
            if not ok:
                continue
            valid += 1
            H = max(depths)
            assert n <= (2*H+1)*roots
            if 1 not in a:
                assert n <= (H+1)*roots
            if H == 1:
                assert n-roots <= 2*roots
            if H and n == (2*H+1)*roots:
                tight.add((n,H,roots))
    return valid, sorted(tight)


def main():
    cases = [nested(k,h) for k in range(2,11) for h in range(k+2,61)]
    valid, tight = rooted_paths()
    over_half = min((x for x in cases if 2*x['D'] > x['m']), key=lambda x:(x['m'],x['k']))
    net_half = min((x for x in cases if 2*x['net'] > x['m']), key=lambda x:(x['m'],x['k']))
    over_two_thirds = min((x for x in cases if 3*x['D'] > 2*x['m']), key=lambda x:(x['m'],x['k']))
    large = nested(20, 8000)
    print(json.dumps(dict(family_cases=len(cases)+1, valid_path_forests=valid,
        tight_path_cases=tight, smallest_half_in_grid=over_half,
        smallest_net_half_in_grid=net_half, smallest_two_thirds_in_grid=over_two_thirds,
        asymptotic_example=large), indent=2, sort_keys=True))

if __name__ == '__main__':
    main()
