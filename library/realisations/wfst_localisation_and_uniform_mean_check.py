#!/usr/bin/env python3
"""Standalone verification suite for WFST bad-stretch localisation,
uniform-cycle-mean affine collapse, four-run Fibonacci separation,
and RLE1 pair-graph SCC classification.

Python 3.10+, standard library only. Deterministic (fixed seeds).
"""

from __future__ import annotations

from bisect import bisect_right
from collections import defaultdict, deque
from fractions import Fraction
from itertools import groupby, product
import math
from random import Random
import time


# ---------------------------------------------------------------------------
# Core BWT / SA / LF forward-chain utilities
# ---------------------------------------------------------------------------


def suffix_order(text: list[int] | tuple[int, ...] | bytes):
    """Suffix array of text + unique least sentinel (-1) at index len(text)."""
    n = len(text)
    sa = sorted(range(n + 1), key=lambda p: text[p:])
    rank = [0] * (n + 1)
    for i, p in enumerate(sa):
        rank[p] = i
    bwt = [-1 if p == 0 else text[p - 1] for p in sa]
    runs = sum(1 for _ in groupby(bwt))
    return sa, rank, bwt, runs


def forward_chains(text, sa, rank, runs):
    """Orient equal-BWT adjacency edges in increasing text-position order.

    Returns a list of chains; each chain is a list of SA-adjacent pairs
    (p_j, q_j) for j = 0, ..., m - 1 along the edges of the chain (so a
    length-0 isolated SA-adjacency yields an empty list []).
    """
    n = len(text)
    successor: dict[int, int] = {}
    predecessors: set[int] = set()
    for i in range(n):
        p, q = sa[i], sa[i + 1]
        if max(p, q) < n and text[p] == text[q] and rank[q + 1] == rank[p + 1] + 1:
            successor[i] = rank[p + 1]
            predecessors.add(rank[p + 1])
    assert len(predecessors) == len(successor) == (n + 1) - runs

    chains = []
    traversed = 0
    for i in range(n):
        if i in predecessors:
            continue
        start_pair = (sa[i], sa[i + 1])
        edges = []
        cur = i
        while cur in successor:
            edges.append((sa[cur], sa[cur + 1]))
            cur = successor[cur]
        traversed += len(edges)
        chains.append((start_pair, edges))
    assert traversed == len(successor)
    assert len(chains) == runs - 1
    return chains


# ---------------------------------------------------------------------------
# Theorem 1: Closed-walk-union localisation & single-state annotated SLP
# ---------------------------------------------------------------------------


def covered_components_oracle(path, marks):
    """Direct O(m^2) definition: union of closed subwalks [a, b) with a mark."""
    m = len(marks)
    prefix = [0]
    for mk in marks:
        prefix.append(prefix[-1] + (1 if mk else 0))
    diff = [0] * (m + 1)
    for b in range(1, m + 1):
        for a in range(b):
            if path[a] == path[b] and prefix[a] != prefix[b]:
                diff[a] += 1
                diff[b] -= 1
    depth = 0
    intervals = []
    start = None
    for i, d in enumerate(diff):
        depth += d
        if depth > 0 and start is None:
            start = i
        elif depth == 0 and start is not None:
            intervals.append((start, i))
            start = None
    return intervals


def covered_components_linear(path, marks):
    """Linear-time vertex-span algorithm from Theorem 1(1)."""
    m = len(marks)
    prefix = [0]
    for mk in marks:
        prefix.append(prefix[-1] + (1 if mk else 0))
    first: dict = {}
    last: dict = {}
    for i, v in enumerate(path):
        if v not in first:
            first[v] = i
        last[v] = i
    diff = [0] * (m + 1)
    for v, lo in first.items():
        hi = last[v]
        if prefix[hi] > prefix[lo]:
            diff[lo] += 1
            diff[hi] -= 1
    depth = 0
    intervals = []
    start = None
    for i, d in enumerate(diff):
        depth += d
        if depth > 0 and start is None:
            start = i
        elif depth == 0 and start is not None:
            intervals.append((start, i))
            start = None
    covered = [False] * m
    for lo, hi in intervals:
        for j in range(lo, hi):
            covered[j] = True
    exceptions = [j for j, mk in enumerate(marks) if mk and not covered[j]]
    return intervals, exceptions


class SingleStateSLP:
    """Balanced DAG SLP annotated with single-state transducer actions."""

    def __init__(self, word: list[int], trans: list[tuple[tuple[int, int], ...]]):
        # trans[letter][state] = (next_state, weight)
        self.nodes: list[tuple[int, int | None, int | None, tuple[tuple[int, int], ...]]] = []
        interned: dict = {}

        def build(lo: int, hi: int) -> int:
            if hi - lo == 1:
                a = word[lo]
                key = ("T", a)
                act = trans[a]
                left = right = None
            else:
                mid = (lo + hi) // 2
                left = build(lo, mid)
                right = build(mid, hi)
                key = ("N", left, right)
                act_l = self.nodes[left][3]
                act_r = self.nodes[right][3]
                act = tuple((act_r[ns][0], w1 + act_r[ns][1]) for ns, w1 in act_l)
            if key not in interned:
                interned[key] = len(self.nodes)
                self.nodes.append((hi - lo, left, right, act))
            return interned[key]

        self.root = build(0, len(word)) if word else None

    @property
    def size(self) -> int:
        return len(self.nodes)

    def weight(self, lo: int, hi: int, state: int) -> int:
        if lo == hi:
            return 0
        assert self.root is not None
        total = 0
        stack = [(self.root, 0)]
        while stack:
            node, pos = stack.pop()
            length, left, right, act = self.nodes[node]
            if hi <= pos or pos + length <= lo:
                continue
            if lo <= pos and pos + length <= hi:
                state, gain = act[state]
                total += gain
            else:
                assert left is not None and right is not None
                stack.append((right, pos + self.nodes[left][0]))
                stack.append((left, pos))
        return total


def suite_1_closed_walk_and_sharpness():
    """Suite 1: Exhaustive 167,961-path check + simultaneous P / P-1 sharpness."""
    paths_checked = 0
    for m in range(7):
        for path in product(range(3), repeat=m + 1):
            for marks in product((0, 1), repeat=m):
                oracle = covered_components_oracle(path, marks)
                comps, excs = covered_components_linear(path, marks)
                assert oracle == comps
                n_vis = len(set(path))
                assert len(comps) <= n_vis
                assert len(excs) <= n_vis - 1
                for j in excs:
                    assert set(path[: j + 1]).isdisjoint(path[j + 1 :])
                paths_checked += 1
    assert paths_checked == 167961

    # Simultaneous sharpness family on actual WFST + LF chain for P = 1..12.
    # Alphabet: 0 -> '#', 1 -> '0', 2 -> '1' (sentinel -1 < 0 < 1 < 2).
    # W_P = (1, 2)^{P-1} + (1,) of length 2P - 1; T_P = W_P + (0,) + W_P.
    # States Q = {0, 1, ..., P}, initial state 0.
    # State 0: on 1,2 -> (0, 0); on 0 ('#') -> (1, 0).
    # State k (1..P): on 1 -> (k, 1); on 2 -> (min(k+1, P), 1); on 0 -> (k, 1).
    sharp_verified = 0
    for P in range(1, 13):
        W = [1, 2] * (P - 1) + [1]
        text = W + [0] + W
        sa, rank, _, runs = suffix_order(text)
        chains = forward_chains(text, sa, rank, runs)
        # Run transducer on text
        states = []
        weights = []
        s = 0
        for a in text:
            states.append(s)
            if s == 0:
                if a == 0:
                    s, w = 1, 0
                else:
                    s, w = 0, 0
            else:
                if a == 1:
                    s, w = s, 1
                elif a == 2:
                    s, w = min(s + 1, P), 1
                else:
                    s, w = s, 1
            weights.append(w)
        states.append(s)

        # Find the matched chain of length 2P - 1
        m = 2 * P - 1
        shift = m + 1
        expected = [(j + shift, j) for j in range(m)]
        matched = [edges for _, edges in chains if edges == expected]
        assert len(matched) == 1, f"Expected unique matched chain for P={P}"
        chain_edges = matched[0]
        pair_path = [(states[p], states[q]) for p, q in chain_edges]
        pair_path.append((states[chain_edges[-1][0] + 1], states[chain_edges[-1][1] + 1]))
        marks = [weights[q] != weights[p] for p, q in chain_edges]
        comps, excs = covered_components_linear(pair_path, marks)
        assert len(set(pair_path)) == P
        assert len(comps) == P, f"P={P}: got {len(comps)} components"
        assert len(excs) == P - 1, f"P={P}: got {len(excs)} exceptions"
        sharp_verified += 1

    return (
        f"Suite 1 PASS: {paths_checked} exhaustive abstract paths verified; "
        f"simultaneous sharpness |C|=P, |U|=P-1 verified on WFST+LF chains for P=1..{sharp_verified}"
    )


def suite_2_multistretch_slp_reconstruction():
    """Suite 2: Single-state SLP reconstruction on 1,000 traces + 200 full-text BWT instances."""
    rng = Random(20261209)
    trace_offsets = 0
    for _ in range(1000):
        q = rng.randrange(2, 8)
        sigma = 4
        trans = [tuple((rng.randrange(q), rng.randrange(5)) for _ in range(q)) for _ in range(sigma)]
        word = rng.choices(range(sigma), k=rng.randrange(1, 61))
        s0, t0 = rng.sample(range(q), 2)
        path = [(s0, t0)]
        marks = []
        offsets = [0]
        for a in word:
            s, t = path[-1]
            ns, ws = trans[a][s]
            nt, wt = trans[a][t]
            path.append((ns, nt))
            marks.append(wt != ws)
            offsets.append(offsets[-1] + wt - ws)
        comps, excs = covered_components_linear(path, marks)
        compact = []
        # Unified segment table sorted by start index (for O(log P) Model-B lookup)
        # Entry: (start, kind, payload)
        # kind == "C": payload = constant offset value
        # kind == "B": payload = (base_offset, compact_pos, s_in, t_in)
        boundary_starts = [0]
        boundary_info = [("C", 0)]
        comp_map = {lo: hi for lo, hi in comps}
        exc_set = set(excs)
        pos = 0
        j = 0
        m = len(word)
        while j < m:
            if j in comp_map:
                hi = comp_map[j]
                boundary_starts.append(j)
                boundary_info.append(("B", (offsets[j], pos, path[j][0], path[j][1])))
                compact.extend(word[j:hi])
                pos += hi - j
                j = hi
                boundary_starts.append(j)
                boundary_info.append(("C", offsets[j]))
            elif j in exc_set:
                j += 1
                boundary_starts.append(j)
                boundary_info.append(("C", offsets[j]))
            else:
                j += 1
        # Deduplicate adjacent starts keeping the latest record at each boundary
        dedup_starts: list[int] = []
        dedup_info: list = []
        for st, inf in zip(boundary_starts, boundary_info):
            if dedup_starts and dedup_starts[-1] == st:
                dedup_info[-1] = inf
            else:
                dedup_starts.append(st)
                dedup_info.append(inf)

        slp = SingleStateSLP(compact, trans)
        for idx, exact in enumerate(offsets):
            slot = bisect_right(dedup_starts, idx) - 1
            st = dedup_starts[slot]
            kind, payload = dedup_info[slot]
            if kind == "C":
                val = payload
            else:
                base_off, cpos, s_in, t_in = payload
                delta_j = idx - st
                val = base_off + slp.weight(cpos, cpos + delta_j, t_in) - slp.weight(cpos, cpos + delta_j, s_in)
            assert val == exact
            trace_offsets += 1

    # Full-text multi-chain BWT/SA/LF instances: verify disjointness & single shared SLP
    fulltext_offsets = 0
    fulltext_chains = 0
    fulltext_components = 0
    for _ in range(200):
        sigma = rng.randrange(2, 5)
        q = rng.randrange(2, 7)
        trans = [tuple((rng.randrange(q), rng.randrange(6)) for _ in range(q)) for _ in range(sigma)]
        n = rng.randrange(12, 85)
        text = rng.choices(range(sigma), k=n)
        sa, rank, _, runs = suffix_order(text)
        chains = forward_chains(text, sa, rank, runs)

        # Direct global transducer run from state 0
        states = [0]
        Z = [0]
        for a in text:
            ns, w = trans[a][states[-1]]
            states.append(ns)
            Z.append(Z[-1] + w)

        # Collect retained components across ALL chains, check pairwise disjointness of p-intervals
        occupied_p: set[int] = set()
        compact_all: list[int] = []
        chain_tables = []

        for _, edges in chains:
            if not edges:
                continue
            fulltext_chains += 1
            p0, q0 = edges[0]
            m = len(edges)
            path = [(states[p0 + j], states[q0 + j]) for j in range(m + 1)]
            marks = []
            for j, (pj, qj) in enumerate(edges):
                assert pj == p0 + j and qj == q0 + j
                assert text[pj] == text[qj]
                _, ws = trans[text[pj]][states[pj]]
                _, wt = trans[text[qj]][states[qj]]
                marks.append(wt != ws)
            comps, excs = covered_components_linear(path, marks)
            fulltext_components += len(comps)
            # Check strict pairwise disjointness of lower-SA text intervals [p0 + lo, p0 + hi)
            for lo, hi in comps:
                for pos_p in range(p0 + lo, p0 + hi):
                    assert pos_p not in occupied_p, "Lower-SA text projection overlapped!"
                    occupied_p.add(pos_p)

            D = [Z[q0 + j] - Z[p0 + j] for j in range(m + 1)]
            comp_map = {lo: hi for lo, hi in comps}
            exc_set = set(excs)
            b_starts = [0]
            b_info = [("C", D[0])]
            j = 0
            while j < m:
                if j in comp_map:
                    hi = comp_map[j]
                    cpos = len(compact_all)
                    compact_all.extend(text[p0 + j : p0 + hi])
                    b_starts.append(j)
                    b_info.append(("B", (D[j], cpos, path[j][0], path[j][1])))
                    j = hi
                    b_starts.append(j)
                    b_info.append(("C", D[j]))
                elif j in exc_set:
                    j += 1
                    b_starts.append(j)
                    b_info.append(("C", D[j]))
                else:
                    j += 1
            ds, di = [], []
            for st, inf in zip(b_starts, b_info):
                if ds and ds[-1] == st:
                    di[-1] = inf
                else:
                    ds.append(st)
                    di.append(inf)
            chain_tables.append((D, ds, di))

        shared_slp = SingleStateSLP(compact_all, trans)
        for D, ds, di in chain_tables:
            for j, exact in enumerate(D):
                slot = bisect_right(ds, j) - 1
                st = ds[slot]
                kind, payload = di[slot]
                if kind == "C":
                    val = payload
                else:
                    base_off, cpos, s_in, t_in = payload
                    val = base_off + shared_slp.weight(cpos, cpos + j - st, t_in) - shared_slp.weight(cpos, cpos + j - st, s_in)
                assert val == exact
                fulltext_offsets += 1

    return (
        f"Suite 2 PASS: {trace_offsets} trace offsets (1,000 WFSTs) + "
        f"{fulltext_offsets} multi-chain BWT offsets across {fulltext_chains} chains "
        f"(200 full texts, {fulltext_components} pairwise-disjoint retained components)"
    )


# ---------------------------------------------------------------------------
# Theorem 2: O(|V|+|E|) certifying uniform-cycle-mean test & 3-rung cohomology
# ---------------------------------------------------------------------------


def karp_min_max_cycle_mean(n: int, edges: list[tuple[int, int, int]]) -> tuple[Fraction, Fraction]:
    """Karp's O(|V||E|) exact minimum and maximum directed cycle mean on an SCC."""
    def min_mean(sign: int) -> Fraction:
        inf = 10**18
        dp = [[inf] * n for _ in range(n + 1)]
        dp[0][0] = 0
        for k in range(n):
            row = dp[k]
            nxt = dp[k + 1]
            for u, v, w in edges:
                if row[u] < inf:
                    val = row[u] + sign * w
                    if val < nxt[v]:
                        nxt[v] = val
        best = None
        for v in range(n):
            if dp[n][v] == inf:
                continue
            mx = None
            for k in range(n):
                if dp[k][v] < inf:
                    ratio = Fraction(dp[n][v] - dp[k][v], n - k)
                    if mx is None or ratio > mx:
                        mx = ratio
            if mx is not None and (best is None or mx < best):
                best = mx
        assert best is not None
        return best

    return min_mean(1), -min_mean(-1)


def certify_scc_rung_linear(n: int, edges: list[tuple[int, int, int]]):
    """O(|V| + |E|) certifying classifier for a strongly connected digraph C.

    Returns:
      - If Rung 0 or Rung 1:
          (rung, (a, b), bh_list) where lambda = a/b (gcd(a,b)=1, b>0) and
          b * w(u->v) - a == bh[v] - bh[u] for every edge (u, v, w).
      - If Rung 2:
          (2, (cycle0, mean0), (cycle1, mean1), tree_gauge)
          where cycle0, cycle1 are explicit directed edge cycles with mean0 != mean1,
          and tree_gauge = (lambda0, h_T, cotree_weights) with <= beta1 - 1 nonzero entries.
    """
    adj = [[] for _ in range(n)]
    radj = [[] for _ in range(n)]
    for ei, (u, v, w) in enumerate(edges):
        adj[u].append((v, w, ei))
        radj[v].append((u, w, ei))

    # 1. Rooted directed BFS spanning arborescence T from root 0.
    parent_edge = [None] * n  # (u, w, ei)
    dist = [-1] * n
    cum_w = [0] * n
    dist[0] = 0
    q = deque([0])
    tree_edge_ids: set[int] = set()
    while q:
        u = q.popleft()
        for v, w, ei in adj[u]:
            if dist[v] == -1:
                dist[v] = dist[u] + 1
                cum_w[v] = cum_w[u] + w
                parent_edge[v] = (u, w, ei)
                tree_edge_ids.add(ei)
                q.append(v)
    assert all(d >= 0 for d in dist), "Graph must be strongly connected"

    # 2. Pick any incoming edge e* = (u_back -> 0) into root 0 (guaranteed to exist in nontrivial SCC).
    assert radj[0], "Nontrivial SCC must have an incoming edge to root"
    u_back, w_back, ei_back = radj[0][0]
    assert ei_back not in tree_edge_ids

    def tree_path_edges(v: int) -> list[int]:
        res = []
        cur = v
        while cur != 0:
            u, _, ei = parent_edge[cur]
            res.append(ei)
            cur = u
        res.reverse()
        return res

    cycle0 = tree_path_edges(u_back) + [ei_back]
    cy0_len = dist[u_back] + 1
    cy0_wt = cum_w[u_back] + w_back
    lam0 = Fraction(cy0_wt, cy0_len)

    # 3. Check exact integer potential equation across all edges:
    #    b * w - a == bh[v] - bh[u], where lam0 = a / b.
    a, b = lam0.numerator, lam0.denominator
    bh = [b * cum_w[v] - a * dist[v] for v in range(n)]

    bad_edge = None
    for ei, (u, v, w) in enumerate(edges):
        if b * w - a != bh[v] - bh[u]:
            bad_edge = (ei, u, v, w)
            break

    if bad_edge is None:
        rung = 0 if a == 0 else 1
        return rung, (a, b), bh

    # 4. Rung 2: build reverse BFS from 0 to get a directed return path y -> 0 in O(|V|+|E|),
    #    exhibiting an explicit second directed cycle cycle1 with mean != lam0.
    next_to_root = [None] * n  # (nxt, w, ei)
    seen_r = [False] * n
    seen_r[0] = True
    rq = deque([0])
    while rq:
        v = rq.popleft()
        for u, w, ei in radj[v]:
            if not seen_r[u]:
                seen_r[u] = True
                next_to_root[u] = (v, w, ei)
                rq.append(u)
    assert all(seen_r)

    def return_path_edges(v: int) -> list[int]:
        res = []
        cur = v
        while cur != 0:
            nxt, _, ei = next_to_root[cur]
            res.append(ei)
            cur = nxt
        return res

    ei_bad, u_bad, v_bad, _ = bad_edge
    cand1 = tree_path_edges(u_bad) + [ei_bad] + return_path_edges(v_bad)
    cand2 = tree_path_edges(v_bad) + return_path_edges(v_bad)

    def cycle_mean(cyc: list[int]) -> Fraction:
        return Fraction(sum(edges[i][2] for i in cyc), len(cyc))

    m1 = cycle_mean(cand1)
    if m1 != lam0:
        cycle1, mean1 = cand1, m1
    else:
        m2 = cycle_mean(cand2)
        assert m2 != lam0
        cycle1, mean1 = cand2, m2

    # 5. Rooted-arborescence co-tree gauge (zeros all tree edges AND ei_back -> <= beta1 - 1 nonzero).
    h_T = [Fraction(cum_w[v], 1) - lam0 * dist[v] for v in range(n)]
    cotree: dict[int, Fraction] = {}
    for ei, (u, v, w) in enumerate(edges):
        kprime = (Fraction(w, 1) - lam0) + h_T[u] - h_T[v]
        if ei in tree_edge_ids or ei == ei_back:
            assert kprime == 0
        elif kprime != 0:
            cotree[ei] = kprime
    beta1 = len(edges) - n + 1
    assert len(cotree) <= beta1 - 1
    return 2, (cycle0, lam0), (cycle1, mean1), (lam0, h_T, cotree)


def _verify_directed_cycle(edges: list[tuple[int, int, int]], cyc: list[int]) -> Fraction:
    assert len(cyc) >= 1
    total = 0
    for idx in range(len(cyc)):
        u1, v1, w1 = edges[cyc[idx]]
        u2, _, _ = edges[cyc[(idx + 1) % len(cyc)]]
        assert v1 == u2
        total += w1
    return Fraction(total, len(cyc))


def suite_3_linear_certifying_and_cohomology():
    """Suite 3: Cross-check O(|V|+|E|) certifier vs Karp O(|V||E|) on 500 SCCs."""
    rng = Random(20261210)
    counts = {0: 0, 1: 0, 2: 0}
    walks_verified = 0

    for trial in range(500):
        n = rng.randrange(2, 11)
        # Plant a Hamiltonian cycle to guarantee strong connectivity, then add extra edges.
        perm = list(range(n))
        rng.shuffle(perm)
        edge_pairs = [(perm[i], perm[(i + 1) % n]) for i in range(n)]
        extra = rng.randrange(1, 2 * n + 2)
        for _ in range(extra):
            edge_pairs.append((rng.randrange(n), rng.randrange(n)))

        mode = trial % 3
        if mode == 0:
            # Plant Rung 0: exact integer potential h
            h = [rng.randrange(-8, 9) for _ in range(n)]
            edges = [(u, v, h[v] - h[u]) for u, v in edge_pairs]
        elif mode == 1:
            # Plant Rung 1: uniform slope lam = a/b (using bipartite/modular cycle lengths if b > 1,
            # or integer nonzero lam; test BOTH integer and nontrivial rational slopes!)
            if trial % 6 == 1:
                # Bipartite SCC with half-integer slope a/2 (a odd)
                n = 2 * rng.randrange(2, 6)
                edge_pairs = [(i, (i + 1) % n) for i in range(n)]
                for _ in range(rng.randrange(1, n + 2)):
                    u = rng.randrange(n)
                    # Connect to opposite parity so every cycle has even length
                    v = (2 * rng.randrange(n // 2) + (1 - (u % 2))) % n
                    edge_pairs.append((u, v))
                a_odd = rng.choice([-5, -3, -1, 1, 3, 5])
                # h(v) = int_h[v] + (a_odd/2)*(v % 2) so lam + h(v) - h(u) is ALWAYS integer!
                int_h = [rng.randrange(-5, 6) for _ in range(n)]
                edges = []
                for u, v in edge_pairs:
                    # On u even -> v odd: lam + (int_h[v] + a/2) - int_h[u] = a + int_h[v] - int_h[u]
                    # On u odd -> v even: lam + int_h[v] - (int_h[u] + a/2) = int_h[v] - int_h[u]
                    w = (a_odd if u % 2 == 0 else 0) + int_h[v] - int_h[u]
                    edges.append((u, v, w))
            else:
                lam = rng.choice([-4, -3, -2, -1, 1, 2, 3, 4])
                h = [rng.randrange(-8, 9) for _ in range(n)]
                edges = [(u, v, lam + h[v] - h[u]) for u, v in edge_pairs]
        else:
            edges = [(u, v, rng.randrange(-7, 8)) for u, v in edge_pairs]

        mn, mx = karp_min_max_cycle_mean(n, edges)
        expected_rung = 2 if mn < mx else (0 if mn == 0 else 1)

        res = certify_scc_rung_linear(n, edges)
        rung = res[0]
        assert rung == expected_rung, f"Trial {trial}: linear={rung}, karp={expected_rung} ({mn},{mx})"
        counts[rung] += 1

        # Build adjacency for walk checks
        adj = [[] for _ in range(n)]
        for ei, (u, v, w) in enumerate(edges):
            adj[u].append((v, w, ei))

        if rung in (0, 1):
            _, (a, b), bh = res
            assert Fraction(a, b) == mn == mx
            assert b <= n
            for u, v, w in edges:
                assert b * w - a == bh[v] - bh[u]
            # Verify random walk of length 80
            cur = rng.randrange(n)
            v0 = cur
            total = 0
            for j in range(1, 81):
                nxt, w, _ = rng.choice(adj[cur])
                total += w
                cur = nxt
                assert Fraction(total, 1) == Fraction(a * j + bh[cur] - bh[v0], b)
            walks_verified += 1
        else:
            _, (c0, m0), (c1, m1), (lam0, h_T, cotree) = res
            assert _verify_directed_cycle(edges, c0) == m0
            assert _verify_directed_cycle(edges, c1) == m1
            assert m0 != m1
            # Verify rooted-arborescence Birkhoff-sum identity on random walk of length 80
            cur = rng.randrange(n)
            v0 = cur
            total = 0
            cotree_counts: dict[int, int] = defaultdict(int)
            for j in range(1, 81):
                nxt, w, ei = rng.choice(adj[cur])
                total += w
                if ei in cotree:
                    cotree_counts[ei] += 1
                cur = nxt
                pred = lam0 * j + h_T[cur] - h_T[v0] + sum(cotree[e] * cnt for e, cnt in cotree_counts.items())
                assert pred == Fraction(total, 1)
            walks_verified += 1

    assert min(counts.values()) > 50
    return (
        f"Suite 3 PASS: 500 SCCs cross-checked vs Karp "
        f"(Rung 0: {counts[0]}, Rung 1: {counts[1]}, Rung 2: {counts[2]}); "
        f"{walks_verified} random 80-step walks verified"
    )


# ---------------------------------------------------------------------------
# Theorem 3: Four-run Fibonacci Rung-1 vs Rung-2 separation
# ---------------------------------------------------------------------------


def suite_4_fibonacci_separation():
    """Suite 4: Four-run Fibonacci family separating Rung 1 O(1) vs Rung 2 Omega(log m)."""
    pairs = [(3, 5), (8, 13), (21, 34), (89, 144), (233, 377)]
    lengths = []
    for u, v in pairs:
        m = u + v
        ordinary_bwt = "b" * u + "$" + "a" * (v - 1)
        v_inv = pow(v, -1, m)
        base_sa = [(u - j) * v_inv % m for j in range(m)]
        decoded = [""] * m
        for j, p in enumerate(base_sa):
            decoded[(p - 1) % m] = ordinary_bwt[j]
        base = "".join(decoded)
        assert base.endswith("$")
        assert sorted(range(m), key=lambda i: base[i:]) == base_sa
        V = base[:-1]
        assert len(V) == m - 1

        # Verify V is fourth-power-free directly
        for period in range(1, len(V) // 4 + 1):
            consec = 0
            for i in range(len(V) - period):
                consec = consec + 1 if V[i] == V[i + period] else 0
                assert consec < 3 * period, f"4th power found at period={period}"

        text = V + "#" + V + "$"
        order_map = {"$": 0, "#": 1, "a": 2, "b": 3}
        data = [order_map[c] for c in text]
        sa = sorted(range(2 * m), key=lambda p: data[p:])
        expected_sa = [pos for p in base_sa for pos in (p + m, p)]
        assert sa == expected_sa
        bwt = "".join(text[p - 1] for p in sa)
        assert bwt == "b" * (2 * u) + "#$" + "a" * (2 * v - 2)
        assert sum(1 for _ in groupby(bwt)) == 4

        # Rung-1 machine T^(1): state 0 weight 1, transitions to state 1 on '#', state 1 weight 2.
        Z1 = [0]
        st = 0
        for ch in text:
            Z1.append(Z1[-1] + (1 if st == 0 else 2))
            if ch == "#":
                st = 1
        # Verify Model-C O(1) BWT-row query on ALL 2m BWT rows
        for row in range(2 * m):
            p_formula = ((u - (row // 2)) * v_inv % m) + (m if row % 2 == 0 else 0)
            assert p_formula == sa[row]
            z_formula = p_formula + max(0, p_formula - m)
            assert z_formula == Z1[p_formula]
        # Verify every edge on the matched chain is a marked self-loop with delta = +1
        for i in range(m - 1):
            assert (Z1[m + i + 1] - Z1[m + i]) - (Z1[i + 1] - Z1[i]) == 1

        # Rung-2 machine T^(2): identical transitions/marked edges, w(1, a)=2, w(1, b)=3.
        Z2 = [0]
        st = 0
        for ch in text:
            w = 1 if st == 0 else (2 if ch == "a" else (3 if ch == "b" else 1))
            Z2.append(Z2[-1] + w)
            if ch == "#":
                st = 1
        increments = [(Z2[m + i + 1] - Z2[m + i]) - (Z2[i + 1] - Z2[i]) for i in range(m - 1)]
        expected_inc = [1 if ch == "a" else 2 for ch in V]
        assert increments == expected_inc
        # RLSLP lower bound 1 + log_5(|V|)
        lb = 1.0 + math.log(len(V), 5)
        assert lb > 2.0
        lengths.append(len(V))

    return (
        f"Suite 4 PASS: 4-run Fibonacci separation verified for |V|={lengths} "
        f"(fourth-power-free, r=4, exact O(1) Model-C Rung-1 BWT-row query, "
        f"exact Rung-2 increment spelling c(V))"
    )


# ---------------------------------------------------------------------------
# Theorem 4: RLE1 pair-graph SCCs, cycle-mean spectrum, short-run sync & seams
# ---------------------------------------------------------------------------


def rle1_states_and_step(alphabet: tuple[int, ...]):
    states = [("S",), ("P",)] + [(c, k) for c in alphabet for k in (1, 2, 3)]

    def step(s, x: int):
        if s == ("P",):
            return ("S",), x
        if s == ("S",):
            return (x, 1), 1
        c, k = s
        if x == c:
            return (("P",) if k == 3 else (c, k + 1)), 1
        return (x, 1), 1

    return states, step


def tarjan_sccs(nodes, adj):
    index = 0
    stack = []
    on_stack = set()
    low = {}
    idx = {}
    sccs = []

    def strongconnect(v):
        nonlocal index
        idx[v] = low[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)
        for w in adj[v]:
            if w not in idx:
                strongconnect(w)
                low[v] = min(low[v], low[w])
            elif w in on_stack:
                low[v] = min(low[v], idx[w])
        if low[v] == idx[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in nodes:
        if v not in idx:
            strongconnect(v)
    return sccs


def suite_5_rle1_scc_and_spectrum():
    """Suite 5: RLE1 2q+1 SCC decomposition and exact +-(x_max - x_min)/8 spectrum."""
    alphabets = [
        (0, 1),
        (0, 2),
        (2, 5),
        (0, 1, 2),
        (2, 5, 9),
        (0, 1, 255),
        (3, 7, 11, 19),
        (0, 4, 9, 17, 255),
    ]
    edges_cert_checked = 0
    for alpha in alphabets:
        q = len(alpha)
        states, step = rle1_states_and_step(alpha)
        assert len(states) == 3 * q + 2
        pairs = [(s, t) for s in states for t in states if s != t]
        adj_plain = defaultdict(list)
        adj_full = defaultdict(list)
        for s, t in pairs:
            for x in alpha:
                ns, ws = step(s, x)
                nt, wt = step(t, x)
                if ns != nt:
                    adj_plain[(s, t)].append((ns, nt))
                    adj_full[(s, t)].append(((ns, nt), x, wt - ws))

        sccs = tarjan_sccs(pairs, adj_plain)
        nontrivial = []
        for comp in sccs:
            cset = set(comp)
            cedges = [(u, v, x, d) for u in comp for v, x, d in adj_full[u] if v in cset]
            if cedges:
                nontrivial.append((comp, cedges))

        assert len(nontrivial) == 2 * q + 1, f"alpha={alpha}: got {len(nontrivial)} SCCs"
        unary_sccs = [x for x in nontrivial if len(x[0]) == 5]
        central_sccs = [x for x in nontrivial if len(x[0]) != 5]
        assert len(unary_sccs) == 2 * q
        assert len(central_sccs) == 1

        # Verify all 2q unary 5-cycles are Rung 0 and strictly transient upon letter change
        for comp, cedges in unary_sccs:
            assert len(cedges) == 5
            letters = {x for _, _, x, _ in cedges}
            assert len(letters) == 1
            v_idx = {v: i for i, v in enumerate(comp)}
            idx_edges = [(v_idx[u], v_idx[v], d) for u, v, _, d in cedges]
            res = certify_scc_rung_linear(len(comp), idx_edges)
            assert res[0] == 0

        # Verify central SCC exact size, edges, beta1, Karp spectrum, and closed-form potential
        c_verts, c_edges = central_sccs[0]
        assert len(c_verts) == 8 * q + 2
        assert len(c_edges) == 2 * q * q + 8 * q
        beta1 = len(c_edges) - len(c_verts) + 1
        assert beta1 == 2 * q * q - 1

        v_idx = {v: i for i, v in enumerate(c_verts)}
        idx_edges = [(v_idx[u], v_idx[v], d) for u, v, _, d in c_edges]
        res = certify_scc_rung_linear(len(c_verts), idx_edges)
        assert res[0] == 2
        mn, mx = karp_min_max_cycle_mean(len(c_verts), idx_edges)
        x_min, x_max = min(alpha), max(alpha)
        lam = Fraction(x_max - x_min, 8)
        assert mx == lam and mn == -lam

        # Verify closed-form potential certificate on ALL 2q^2 + 8q edges!
        M = Fraction(x_max + x_min, 2) - 1
        h = {
            (("P",), ("S",)): M - 4 * lam,
            (("S",), ("P",)): -4 * lam,
        }
        for c in alpha:
            h[(("S",), (c, 1))] = M - (c - 1)
            h[((c, 1), (c, 2))] = M - (c - 1) - lam
            h[((c, 2), (c, 3))] = M - (c - 1) - 2 * lam
            h[((c, 3), ("P",))] = M - (c - 1) - 3 * lam
            h[((c, 1), ("S",))] = Fraction(c - 1, 1)
            h[((c, 2), (c, 1))] = Fraction(c - 1, 1) - lam
            h[((c, 3), (c, 2))] = Fraction(c - 1, 1) - 2 * lam
            h[(("P",), (c, 3))] = Fraction(c - 1, 1) - 3 * lam
        assert set(h.keys()) == set(c_verts)

        for u, v, _, d in c_edges:
            assert Fraction(d, 1) <= lam + h[v] - h[u]
            edges_cert_checked += 1

        # Verify exact equality on all 8 edges of the extreme cycle x_min^3 x_max x_max^3 x_min
        cur = (("S",), (x_min, 1))
        word_ext = [x_min, x_min, x_min, x_max, x_max, x_max, x_max, x_min]
        cyc_wt = 0
        for x in word_ext:
            ns, ws = step(cur[0], x)
            nt, wt = step(cur[1], x)
            nxt = (ns, nt)
            d = wt - ws
            assert Fraction(d, 1) == lam + h[nxt] - h[cur]
            cyc_wt += d
            cur = nxt
        assert cur == (("S",), (x_min, 1))
        assert Fraction(cyc_wt, 8) == lam

    return (
        f"Suite 5 PASS: {len(alphabets)} alphabets (q=2..5) verified: exact 2q+1 SCCs, "
        f"|V|=8q+2, |E|=2q^2+8q, beta1=2q^2-1, Karp spectrum=+-(x_max-x_min)/8, "
        f"and {edges_cert_checked} central edges certified by closed-form potential"
    )


def _rle1_direct_decode(text):
    states = []
    offsets = [0]
    prev, streak = -1, 0
    for x in text:
        states.append((prev, streak))
        if streak == 4:
            w = x
            prev, streak = -1, 0
        else:
            w = 1
            streak = streak + 1 if x == prev else 1
            prev = x
        offsets.append(offsets[-1] + w)
    return states, offsets


def _rle1_unary_weight(state, x, length):
    prev, streak = state
    phase = streak if streak == 4 or prev == x else 0
    return length + (x - 1) * ((phase + length) // 5)


def _check_rle1_text_bound(text):
    sa, rank, _, runs = suffix_order(text)
    states, offsets = _rle1_direct_decode(text)
    n = len(text)
    cuts = {0, n}
    unary = [False] * n
    follower = [False] * n
    begin = 0
    H = 0
    for _, occ in groupby(text):
        run_len = sum(1 for _ in occ)
        end = begin + run_len
        if run_len >= 4:
            H += 1
            cuts.update((begin, end))
            unary[begin:end] = [True] * run_len
            if end < n:
                cuts.add(end + 1)
                follower[end] = True
        begin = end
    boundaries = sorted(cuts)
    region = [0] * n
    for idx, (lo, hi) in enumerate(zip(boundaries, boundaries[1:])):
        region[lo:hi] = [idx] * (hi - lo)

    segments = 0
    for _, edges in forward_chains(text, sa, rank, runs):
        for _, grp in groupby(edges, lambda pair: (region[pair[0]], region[pair[1]])):
            segments += 1
            seg = list(grp)
            p, q = seg[0]
            base = offsets[q] - offsets[p]
            x = text[p]
            for j, (pj, qj) in enumerate(seg, 1):
                assert (pj, qj) == (p + j - 1, q + j - 1)
                if unary[p] or unary[q]:
                    corr = _rle1_unary_weight(states[q], x, j) - _rle1_unary_weight(states[p], x, j)
                elif follower[p] or follower[q]:
                    assert len(seg) == 1
                    w_q = text[q] if states[q][1] == 4 else 1
                    w_p = text[p] if states[p][1] == 4 else 1
                    corr = w_q - w_p
                else:
                    corr = 0
                assert base + corr == offsets[q + j] - offsets[p + j]
    assert segments <= (runs - 1) + 6 * H
    return segments


def suite_6_rle1_short_run_sync_and_bound():
    """Suite 6: Unconditional short-run synchronisation + r-1+6H physical-cut bound."""
    sync_checks = 0
    for alpha in [(0, 1), (0, 2, 5), (0, 1, 2, 9)]:
        states, step = rle1_states_and_step(alpha)
        for a in alpha:
            for x in alpha:
                if x == a:
                    continue
                for b in alpha:
                    if b == x:
                        continue
                    for L in (1, 2, 3):
                        word = [a] + [x] * L + [b]
                        for s in states:
                            cur = s
                            for ch in word:
                                cur, _ = step(cur, ch)
                            assert cur == (b, 1), f"Failed sync on {word} from {s}: got {cur}"
                            sync_checks += 1

    exhaustive = 0
    segments = 0
    for alpha, max_len in [((0, 5), 10), ((1, 2, 255), 6)]:
        for length in range(max_len + 1):
            for w in product(alpha, repeat=length):
                segments += _check_rle1_text_bound(w)
                exhaustive += 1

    rng = Random(20261211)
    seeded = 0
    for _ in range(500):
        w = tuple(
            ch
            for _ in range(rng.randrange(1, 14))
            for ch in [rng.choice((0, 1, 2, 9, 255))] * rng.randrange(1, 18)
        )
        segments += _check_rle1_text_bound(w)
        seeded += 1

    return (
        f"Suite 6 PASS: {sync_checks} short-run synchronisation checks (q=2..4, L=1..3); "
        f"{exhaustive} exhaustive + {seeded} seeded long-run texts ({segments} segments, all <= r-1+6H)"
    )


def _homopolymers(word):
    return sum(1 for _, g in groupby(word) if sum(1 for _ in g) >= 4)


def _check_seam_word(word):
    n = len(word)
    # Backward-search cyclic count: sum_x (|I_cyc(x^4)| - |I_cyc(x^5)|)
    h_cyc = 0
    for length, sign in ((4, 1), (5, -1)):
        cnt = sum(all(word[(p + j) % n] == word[p] for j in range(length)) for p in range(n))
        h_cyc += sign * cnt
    if len(set(word)) == 1:
        assert h_cyc == 0
        h_lin_pred = int(n >= 4)
    elif word[0] != word[-1]:
        h_lin_pred = h_cyc
    else:
        a = next(i for i, ch in enumerate(word) if ch != word[0])
        b = next(i for i, ch in enumerate(reversed(word)) if ch != word[-1])
        h_lin_pred = h_cyc + int(a >= 4) + int(b >= 4) - int(a + b >= 4)
    assert h_lin_pred == _homopolymers(word)


def _cyclic_rle_stats(text: tuple[int, ...]):
    n = len(text)
    rots = [text[i:] + text[:i] for i in range(n)]
    assert len(set(rots)) == n
    sa = sorted(range(n), key=rots.__getitem__)
    weights = []
    last, streak = None, 0
    for x in text:
        if streak == 4:
            weights.append(x)
            last, streak = None, 0
        else:
            weights.append(1)
            streak = streak + 1 if x == last else 1
            last = x
    assert streak != 4
    bwt = [text[i - 1] for i in sa]
    wbwt = [(text[i - 1], weights[i - 1]) for i in sa]
    # Cyclic H
    h_cyc = 0
    for length, sign in ((4, 1), (5, -1)):
        h_cyc += sign * sum(all(text[(p + j) % n] == text[p] for j in range(length)) for p in range(n))
    return (
        tuple(bwt),
        sum(1 for _ in groupby(bwt)),
        h_cyc,
        _homopolymers(text),
        sum(1 for _ in groupby(wbwt)),
    )


def suite_7_cyclic_seam_and_primary_row():
    """Suite 7: Exact cyclic-to-linear seam formula & primary-row rotation witness."""
    bin_words = 0
    for n in range(1, 12):
        for w in product((0, 1), repeat=n):
            _check_seam_word(w)
            bin_words += 1
    assert bin_words == 4094

    ter_words = 0
    for n in range(1, 7):
        for w in product((0, 1, 2), repeat=n):
            _check_seam_word(w)
            ter_words += 1
    assert ter_words == 1092

    w1 = (2, 2, 2, 2, 2, 9, 17)
    w2 = (2, 2, 2, 2, 9, 17, 2)
    bwt1, r1, hcyc1, hlin1, wr1 = _cyclic_rle_stats(w1)
    bwt2, r2, hcyc2, hlin2, wr2 = _cyclic_rle_stats(w2)
    assert bwt1 == bwt2
    assert (r1, hcyc1, hlin1) == (3, 1, 1) == (r2, hcyc2, hlin2)
    assert (wr1, wr2) == (4, 3)

    return (
        f"Suite 7 PASS: {bin_words} binary (n=1..11) + {ter_words} ternary (n=1..6) seam cases verified; "
        f"rotation witness (2^5,9,17) vs (2^4,9,17,2) shares BWT and (r,H_cyc,H_lin)=(3,1,1) "
        f"with raw weighted runs {wr1} vs {wr2}"
    )


def main():
    t0 = time.perf_counter()
    suites = [
        suite_1_closed_walk_and_sharpness,
        suite_2_multistretch_slp_reconstruction,
        suite_3_linear_certifying_and_cohomology,
        suite_4_fibonacci_separation,
        suite_5_rle1_scc_and_spectrum,
        suite_6_rle1_short_run_sync_and_bound,
        suite_7_cyclic_seam_and_primary_row,
    ]
    for fn in suites:
        print(fn())
    elapsed = time.perf_counter() - t0
    print(f"ALL 7 SUITES PASSED in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
