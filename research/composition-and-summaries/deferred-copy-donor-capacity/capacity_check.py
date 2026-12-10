#!/usr/bin/env python3
"""Sharp ordinary-donor BWT families, independent of the paired source."""
import json
from check import psi_from_l


def ordinary(k, h):
    assert k in (2,3) and h >= 3
    F = [0]*(k*(h-1)) + list(range(1,k+1))
    f = [x+k if x < k*(h-1) else (x%k+1)%k for x in range(k*h)]
    L = [None]*(k*h)
    for x,y in enumerate(f):
        L[y] = F[x]
    assert psi_from_l(L) == (f,F)
    root = 0 if k == 2 else 1
    text = [F[r*k+c] for c in range(k) for r in range(h)]
    rotations = sorted(range(len(text)), key=lambda p: text[p:]+text[:p])
    assert len({tuple(text[p:]+text[:p]) for p in rotations}) == k*h
    assert [text[(p-1) % len(text)] for p in rotations] == L
    out = [None]*(k*h)
    for r in range(h):
        out[root*h+r] = text[root*h+r]
    jobs=[]
    for c in range(k):
        if c == root:
            continue
        u,v=c,root
        for _ in range(h-1):
            assert abs(u-v)==1 and F[u]==F[v] and f[u]-f[v]==u-v
            u,v=f[u],f[v]
        assert u == (h-1)*k+c and F[u] != F[v]
        out[c*h+h-1] = text[c*h+h-1]
        jobs.append((c*h,root*h,h-1))
    # Both orders work because all source bytes were ordinary writes.
    for order in (jobs, jobs[::-1]):
        result=out[:]
        for dst,src,size in order:
            assert None not in result[src:src+size]
            result[dst:dst+size] = result[src:src+size]
        assert result == text
    D=(k-1)*(h-1); V=h+k-1; J=k-1
    assert D+V == k*h and D <= (k-1)*V
    return dict(k=k,h=h,m=k*h,V=V,D=D,J=J,net=D-J)

cases=[ordinary(k,h) for k in (2,3) for h in range(3,61)]
print(json.dumps(dict(cases=len(cases),
    first_gross_half=min((x for x in cases if 2*x['D']>x['m']),key=lambda x:x['m']),
    first_net_half=min((x for x in cases if 2*x['net']>x['m']),key=lambda x:x['m']),
    asymptotic_sample=ordinary(3,120)),indent=2,sort_keys=True))
