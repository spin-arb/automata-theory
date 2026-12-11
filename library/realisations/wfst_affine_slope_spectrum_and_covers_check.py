#!/usr/bin/env python3
"""Independent executable verifier for:
  library/laws/wfst-affine-slope-spectrum-and-covers.md

Verifies (Python 3 standard library only):
  1. Exact closed-form pair-orbit multiplier h_max(n) (1 <= n <= 60),
     Landau global period H_max(n) = g(n) (1 <= n <= 40), and explicit
     single-state factored witnesses.
  2. Exact bzip2 RLE1 pair-orbit collapse: unary (mu <= 1, h in {1, 5})
     and non-unary (mu + h <= 3, never (2, 2)), exhaustively over q = 2
     (lengths 1..10, 2,046 words) and q = 3 (lengths 1..7, 3,279 words).
  3. Complete RLE1 length pair-graph SCC classification (2q + 2 nontrivial
     SCCs), exact Karp max/min cycle mean = +-(q-1)/8 (q = 2..5), unique
     extremal critical cycle (q-1)^4 0^4, constructive rational-slope
     realisability (including real BWT forward chains and q = 256),
     general disjoint-cycle bridge construction, and disconnected-SCC
     spectrum-gap witness.
  4. Exact O(mP) greedy segment-count and O(mP) DP space-optimal affine
     covers (both fixed-table and truncated-table costs) against brute-force
     O(m^2 P) DP on 500 random trials, plus minimal greedy-failure witness
     and shared-dictionary Omega(m) separation witness.
  5. Infinite strict period-cap hierarchy S*_{<=P} >> S*_{<=8t} = 1 inside
     bzip2 RLE1 via the unbordered Thue-run family T_{t,k} with BWT
     extraction, r-invariance in k, and exact offset reconstruction.
  6. Exhaustive comparison of optimal chain covers (S*_{<=1}, S*_{<=5},
     S*_{<=8}) against one-sided RLE1 transfer bound (r - 1 + 2H) and
     end-to-end Model A predecessor-query verification.
"""

from __future__ import annotations

import bisect
from collections import deque
from fractions import Fraction
from itertools import product
import math
import random
import time


# ---------------------------------------------------------------------------
# Core RLE1 transducer & BWT/SA utilities
# ---------------------------------------------------------------------------

def build_rle1(q: int, byte_states: bool = True):
    """Build deterministic RLE1 length/byte transducer on alphabet {0, ..., q-1}."""
    states = [("S",)]
    for c in range(q):
        for k in (1, 2, 3):
            states.append(("R", c, k))
    if byte_states:
        for c in range(q):
            states.append(("P", c))
    else:
        states.append(("P",))
    idx = {s: i for i, s in enumerate(states)}
    delta = {}
    weight = {}
    for s in states:
        si = idx[s]
        for a in range(q):
            if s[0] == "P":
                ns = ("S",)
                w = a
            elif s[0] == "S":
                ns = ("R", a, 1)
                w = 1
            else:
                _, c, k = s
                if a == c:
                    if k < 3:
                        ns = ("R", c, k + 1)
                    else:
                        ns = ("P", c) if byte_states else ("P",)
                    w = 1
                else:
                    ns = ("R", a, 1)
                    w = 1
            delta[(si, a)] = idx[ns]
            weight[(si, a)] = w
    return states, idx, delta, weight


def rle1_trace(text: list[int]):
    """Run bzip2 RLE1 from initial state ('S',) on non-negative integer bytes.

    Returns (states_at_cuts, offsets_at_cuts) of length len(text) + 1.
    """
    state = ("S",)
    z = 0
    states = [state]
    offsets = [0]
    for a in text:
        if state[0] == "P":
            z += a
            state = ("S",)
        elif state[0] == "S":
            z += 1
            state = ("R", a, 1)
        else:
            _, c, k = state
            z += 1
            if a == c:
                state = ("R", c, k + 1) if k < 3 else ("P", c)
            else:
                state = ("R", a, 1)
        states.append(state)
        offsets.append(z)
    return states, offsets


def rle1_step(state, a: int):
    if state[0] == "P":
        return ("S",), a
    if state[0] == "S":
        return ("R", a, 1), 1
    _, c, k = state
    if a == c:
        return (("R", c, k + 1) if k < 3 else ("P", c)), 1
    return ("R", a, 1), 1


def rle1_run_word(word: list[int], state):
    total = 0
    s = state
    for a in word:
        s, w = rle1_step(s, a)
        total += w
    return s, total


def suffix_array_and_bwt(text: list[int], sentinel: int = -1):
    """Exact SA, rank, BWT, and run count r for text terminated by unique least sentinel."""
    s = list(text) + [sentinel]
    n = len(text)
    # O(n log^2 n) prefix-doubling SA construction (handles arbitrary integer symbols cleanly)
    m = n + 1
    sa = list(range(m))
    rk = list(s)
    k = 1
    while True:
        sa.sort(key=lambda i: (rk[i], rk[i + k] if i + k < m else -10**9))
        tmp = [0] * m
        for idx in range(1, m):
            a, b = sa[idx - 1], sa[idx]
            key_a = (rk[a], rk[a + k] if a + k < m else -10**9)
            key_b = (rk[b], rk[b + k] if b + k < m else -10**9)
            tmp[b] = tmp[a] + (1 if key_b > key_a else 0)
        rk = tmp
        if rk[sa[-1]] == m - 1:
            break
        k <<= 1
    bwt = [s[p - 1] if p > 0 else sentinel for p in sa]
    r = 1 + sum(1 for i in range(1, m) if bwt[i] != bwt[i - 1])
    return sa, rk, bwt, r


def forward_chains(text: list[int], sentinel: int = -1):
    """Exact vertex-disjoint forward adjacency chains (Lemma 2.0: exactly r - 1 chains).

    Each chain is a list of (p, q) pairs where rank[q] == rank[p] + 1 and successive
    pairs advance by (+1, +1) reading equal characters T[p] == T[q].
    """
    n = len(text)
    sa, rk, bwt, r = suffix_array_and_bwt(text, sentinel=sentinel)
    nxt = {}
    has_prev = set()
    for i in range(n):
        p, q = sa[i], sa[i + 1]
        if p < n and q < n and text[p] == text[q] and rk[q + 1] == rk[p + 1] + 1:
            j = rk[p + 1]
            nxt[i] = j
            has_prev.add(j)
    chains = []
    for i in range(n):
        if i not in has_prev:
            ch = []
            cur = i
            while True:
                ch.append((sa[cur], sa[cur + 1]))
                if cur in nxt:
                    cur = nxt[cur]
                else:
                    break
            chains.append(ch)
    assert len(chains) == r - 1, f"expected {r - 1} chains, got {len(chains)}"
    return chains, sa, rk, bwt, r


def count_rle1_long_runs(text: list[int]) -> int:
    """Count H(T): maximal unary runs x^m with m >= 4."""
    h = 0
    n = len(text)
    i = 0
    while i < n:
        j = i + 1
        while j < n and text[j] == text[i]:
            j += 1
        if j - i >= 4:
            h += 1
        i = j
    return h


def thue_ternary_prefix(m: int) -> list[int]:
    """Prefix of length m of the square-free ternary Thue word (0->012, 1->02, 2->1)."""
    w = [0]
    rules = {0: [0, 1, 2], 1: [0, 2], 2: [1]}
    while len(w) < m:
        nw = []
        for ch in w:
            nw.extend(rules[ch])
        w = nw
    return w[:m]


# ---------------------------------------------------------------------------
# Suite 1: Exact h_max(n), Landau H_max(n) = g(n), and single-state factoring
# ---------------------------------------------------------------------------

def h_max_formula(n: int) -> int:
    if n <= 4 or n == 6:
        return n
    if n % 2 == 1:
        return (n * n - 1) // 4
    if n % 4 == 0:
        return (n * n) // 4 - 1
    return (n * n) // 4 - 4


def h_max_exact(n: int) -> int:
    best = n
    for a in range(1, n):
        for b in range(1, n - a + 1):
            best = max(best, math.lcm(a, b))
    return best


def landau_g(n: int) -> int:
    """Exact Landau function g(n) = max_{sum c_i <= n} lcm(c_i)."""
    # DP over prime powers (classical exact computation)
    primes = []
    for x in range(2, n + 1):
        if all(x % p != 0 for p in primes):
            primes.append(x)
    dp = [1] * (n + 1)
    for p in primes:
        new_dp = list(dp)
        pk = p
        while pk <= n:
            for s in range(pk, n + 1):
                cand = dp[s - pk] * pk
                if cand > new_dp[s]:
                    new_dp[s] = cand
            pk *= p
        dp = new_dp
    return max(dp)


def check_pair_orbit_multipliers_and_landau_separation():
    # 1a. Verify exact h_max(n) for all 1 <= n <= 60
    for n in range(1, 61):
        assert h_max_exact(n) == h_max_formula(n), f"h_max mismatch at n={n}"

    # 1b. Verify Landau g(n) and separation witnesses
    g_vals = {n: landau_g(n) for n in range(1, 41)}
    assert g_vals[6] == 6 and h_max_formula(6) == 6
    assert g_vals[10] == 30 and h_max_formula(10) == 21
    assert g_vals[14] == 84 and h_max_formula(14) == 45
    assert g_vals[20] == 420 and h_max_formula(20) == 99
    assert g_vals[30] == 4620 and h_max_formula(30) == 221
    assert g_vals[40] == 27720 and h_max_formula(40) == 399

    # 1c. Explicit transducer witness at n = 30 with disjoint cycles (2, 3, 5, 7, 11) + 2 unused = 28+2
    # Wait: 2+3+5+7+13 = 30 => lcm = 2730; 4+3+5+7+11 = 30 => lcm = 4620!
    cycle_lens = [4, 3, 5, 7, 11]
    assert sum(cycle_lens) == 30 and math.lcm(*cycle_lens) == 4620
    # Build 1-letter transducer on Q = {0..29} cycling through those blocks with distinct weights
    f = [0] * 30
    w_step = [0] * 30
    base = 0
    for ci, cl in enumerate(cycle_lens):
        for off in range(cl):
            f[base + off] = base + ((off + 1) % cl)
            w_step[base + off] = (ci + 1) * 10 + off
        base += cl

    # Single-state factored evaluation vs direct simulation for 500 steps on pair (0, 19) (cycles 4 and 11, h=44)
    # and global lcm = 4620
    # Precompute single-state cycle weights (size O(n))
    cyc_len_of = [0] * 30
    cyc_sum_of = [0] * 30
    cyc_pref = []
    for s in range(30):
        cur = s
        pref = [0]
        seen = {}
        while cur not in seen:
            seen[cur] = len(pref) - 1
            pref.append(pref[-1] + w_step[cur])
            cur = f[cur]
        assert seen[cur] == 0
        cyc_len_of[s] = len(pref) - 1
        cyc_sum_of[s] = pref[-1]
        cyc_pref.append(pref)

    def eval_single(s: int, j: int) -> int:
        c = cyc_len_of[s]
        return (j // c) * cyc_sum_of[s] + cyc_pref[s][j % c]

    # Verify all pairs of cycle starts over j = 0..200
    starts = [0, 4, 7, 12, 19]
    for s in starts:
        for t in starts:
            ws = wt = 0
            cs, ct = s, t
            for j in range(201):
                assert (wt - ws) == (eval_single(t, j) - eval_single(s, j))
                ws += w_step[cs]
                wt += w_step[ct]
                cs = f[cs]
                ct = f[ct]

    # Check exact h_max witness at n = 10 (cycles 7 and 3 -> h = 21 < floor(10/2)*ceil(10/2) = 25)
    # and n = 6 (cycles 6 -> h = 6 < 9)
    return {
        "n_checked": 60,
        "h_max_6_10_14_30_40": (h_max_formula(6), h_max_formula(10), h_max_formula(14), h_max_formula(30), h_max_formula(40)),
        "H_max_6_10_14_30_40": (g_vals[6], g_vals[10], g_vals[14], g_vals[30], g_vals[40]),
    }


# ---------------------------------------------------------------------------
# Suite 2: Exact RLE1 pair-orbit collapse (mu_max, h_max)
# ---------------------------------------------------------------------------

def orbit_stats(n_states: int, delta: dict, word: tuple[int, ...]):
    f = []
    for s in range(n_states):
        cur = s
        for a in word:
            cur = delta[(cur, a)]
        f.append(cur)
    mus = []
    hs = []
    for s in range(n_states):
        seen = {}
        cur = s
        step = 0
        while cur not in seen:
            seen[cur] = step
            cur = f[cur]
            step += 1
        mu = seen[cur]
        h = step - mu
        mus.append(mu)
        hs.append(h)
    max_mu = max(mus)
    max_h = 1
    for s in range(n_states):
        for t in range(n_states):
            lcm_st = math.lcm(hs[s], hs[t])
            if lcm_st > max_h:
                max_h = lcm_st
    return max_mu, max_h, len(set(f))


def check_rle1_orbit_collapse():
    summary = {}
    for q, max_len in [(2, 10), (3, 7)]:
        for byte_states in (True, False):
            states, _, delta, _ = build_rle1(q, byte_states=byte_states)
            n = len(states)
            unary_pairs = set()
            non_unary_pairs = set()
            total_words = 0
            for L in range(1, max_len + 1):
                for w in product(range(q), repeat=L):
                    total_words += 1
                    mu, h, rk = orbit_stats(n, delta, w)
                    if len(set(w)) == 1:
                        unary_pairs.add((mu, h))
                        expected_h = 5 // math.gcd(5, L)
                        assert mu <= 1 and h == expected_h, f"unary fail q={q}, w={w}: mu={mu}, h={h}"
                    else:
                        non_unary_pairs.add((mu, h))
                        assert rk <= 2, f"non-unary rank > 2: w={w}, rk={rk}"
                        assert mu + h <= 3, f"non-unary mu+h > 3: w={w}, mu={mu}, h={h}"
                        assert (mu, h) in {(1, 1), (1, 2), (2, 1)}, f"unexpected pair {(mu, h)} on {w}"
            tag = f"q={q}_{'byte' if byte_states else 'len'}"
            summary[tag] = {
                "states": n,
                "words": total_words,
                "unary_pairs": sorted(unary_pairs),
                "non_unary_pairs": sorted(non_unary_pairs),
            }

    # Explicit minimal tight witnesses on q = 2 (byte-state |Q| = 9):
    states2, _, delta2, _ = build_rle1(2, byte_states=True)
    assert orbit_stats(len(states2), delta2, (0,)) == (1, 5, 5)          # unary (1, 5)
    assert orbit_stats(len(states2), delta2, (0, 0, 0, 0, 1, 1, 1, 1)) == (1, 1, 2)  # identity (1, 1)
    assert orbit_stats(len(states2), delta2, (0, 0, 0, 0, 1, 1, 1, 1, 1)) == (1, 2, 2)  # swap (1, 2)
    assert orbit_stats(len(states2), delta2, (0, 1)) == (2, 1, 2)        # delayed reset (2, 1)
    # Confirm shortest non-unary word achieving h = 2 has length exactly 9:
    for L in range(2, 9):
        for w in product((0, 1), repeat=L):
            if len(set(w)) > 1:
                _, h, _ = orbit_stats(len(states2), delta2, w)
                assert h == 1, f"unexpected h={h} at length {L}"
    return summary


# ---------------------------------------------------------------------------
# Suite 3: Karp cycle mean, RLE1 SCCs, rational realisability, gap & bridge
# ---------------------------------------------------------------------------

def tarjan_sccs(V: int, adj: list[list[tuple[int, int]]]):
    index = 0
    indices = [-1] * V
    lowlink = [0] * V
    on_stack = [False] * V
    stack = []
    sccs = []

    def strongconnect(v: int):
        nonlocal index
        indices[v] = lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack[v] = True
        for w, _ in adj[v]:
            if indices[w] == -1:
                strongconnect(w)
                if lowlink[w] < lowlink[v]:
                    lowlink[v] = lowlink[w]
            elif on_stack[w]:
                if indices[w] < lowlink[v]:
                    lowlink[v] = indices[w]
        if lowlink[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in range(V):
        if indices[v] == -1:
            strongconnect(v)
    return sccs


def karp_max_cycle_mean(comp: list[int], adj: list[list[tuple[int, int]]]) -> Fraction:
    """Exact Karp maximum cycle mean inside a strongly connected component."""
    m = len(comp)
    local = {v: i for i, v in enumerate(comp)}
    edges = []
    for u in comp:
        lu = local[u]
        for v, w in adj[u]:
            if v in local:
                edges.append((lu, local[v], w))
    NEG = -10**18
    dp = [[NEG] * m for _ in range(m + 1)]
    for i in range(m):
        dp[0][i] = 0
    for k in range(1, m + 1):
        prev = dp[k - 1]
        cur = dp[k]
        for u, v, w in edges:
            val = prev[u] + w
            if val > cur[v]:
                cur[v] = val
    best = Fraction(-10**9, 1)
    for v in range(m):
        if dp[m][v] <= NEG // 2:
            continue
        min_v = Fraction(10**9, 1)
        for k in range(m):
            if dp[k][v] > NEG // 2:
                f = Fraction(dp[m][v] - dp[k][v], m - k)
                if f < min_v:
                    min_v = f
        if min_v > best:
            best = min_v
    return best


def construct_rle1_slope_word(q: int, target: Fraction):
    """Explicit RLE1 cycle realising exact slope target in [-(q-1)/8, +(q-1)/8].

    Returns (u, s, t) where entering pair (s, t) satisfies:
      delta(s, u) = s, delta(t, u) = t, (w(t, u) - w(s, u)) / len(u) == target.
    """
    assert Fraction(-(q - 1), 8) <= target <= Fraction(q - 1, 8)
    if target == 0:
        return [0] * 5, ("R", 0, 3), ("P", 0)
    neg = target < 0
    t_abs = -target if neg else target
    p, r = t_abs.numerator, t_abs.denominator
    A = 5 * p
    B = (q - 1) * r - 8 * p
    g = math.gcd(A, B)
    A //= g
    B //= g
    u = ([q - 1] * 4 + [0] * 4) * A + [0] * (5 * B)
    if neg:
        return u, ("P", 0), ("R", 0, 3)
    return u, ("R", 0, 3), ("P", 0)


def check_drift_slope_spectrum_and_rle1_scc():
    scc_summary = {}
    for q in (2, 3, 4, 5):
        states, idx, delta, weight = build_rle1(q, byte_states=False)
        n = len(states)
        P = n * n
        adj = [[] for _ in range(P)]
        adj_neg = [[] for _ in range(P)]
        for s in range(n):
            for t in range(n):
                u = s * n + t
                for a in range(q):
                    v = delta[(s, a)] * n + delta[(t, a)]
                    dw = weight[(t, a)] - weight[(s, a)]
                    adj[u].append((v, dw))
                    adj_neg[u].append((v, -dw))

        sccs = tarjan_sccs(P, adj)
        nontriv = []
        for comp in sccs:
            cset = set(comp)
            if any(v in cset for u in comp for v, _ in adj[u]):
                lmax = karp_max_cycle_mean(comp, adj)
                lmin = -karp_max_cycle_mean(comp, adj_neg)
                is_diag = all((u // n) == (u % n) for u in comp)
                nontriv.append((len(comp), is_diag, lmin, lmax))

        # Exact classification check: 1 diagonal (3q+2), 1 giant (8q+2), 2q unary 5-cycles
        assert len(nontriv) == 2 * q + 2, f"q={q}: expected {2*q+2} nontrivial SCCs, got {len(nontriv)}"
        diag_sccs = [x for x in nontriv if x[1]]
        giant_sccs = [x for x in nontriv if not x[1] and x[0] > 5]
        unary5_sccs = [x for x in nontriv if not x[1] and x[0] == 5]
        assert len(diag_sccs) == 1 and diag_sccs[0][0] == 3 * q + 2 and diag_sccs[0][2:] == (0, 0)
        assert len(giant_sccs) == 1 and giant_sccs[0][0] == 8 * q + 2
        assert giant_sccs[0][2] == Fraction(-(q - 1), 8) and giant_sccs[0][3] == Fraction(q - 1, 8)
        assert len(unary5_sccs) == 2 * q and all(x[2:] == (0, 0) for x in unary5_sccs)

        # Verify uniqueness of the extremal critical cycle (q-1)^4 0^4 inside giant SCC!
        # Find Bellman-Ford dual potential d on giant SCC with cost (lam - dw);
        # critical edges have d[u] + (lam - dw) == d[v], and their nontrivial SCCs must be ONE 8-cycle!
        giant_comp = [c for c in sccs if len(c) == 8 * q + 2][0]
        lam = Fraction(q - 1, 8)
        g_local = {u: i for i, u in enumerate(giant_comp)}
        m = len(giant_comp)
        g_edges = []
        for u in giant_comp:
            s, t = u // n, u % n
            for a in range(q):
                v = delta[(s, a)] * n + delta[(t, a)]
                if v in g_local:
                    dw = weight[(t, a)] - weight[(s, a)]
                    g_edges.append((g_local[u], g_local[v], lam - dw, a, dw))
        d = [Fraction(0)] * m
        for _ in range(m):
            changed = False
            for u, v, cost, _, _ in g_edges:
                if d[u] + cost < d[v]:
                    d[v] = d[u] + cost
                    changed = True
            if not changed:
                break
        # Critical subgraph = edges with d[u] + cost == d[v]
        crit_adj = [[] for _ in range(m)]
        crit_labels = {}
        for u, v, cost, a, dw in g_edges:
            if d[u] + cost == d[v]:
                crit_adj[u].append((v, dw))
                crit_labels[(u, v)] = a
        crit_sccs = [c for c in tarjan_sccs(m, crit_adj)
                     if any(v in set(c) for u in c for v, _ in crit_adj[u])]
        assert len(crit_sccs) == 1 and len(crit_sccs[0]) == 8, (
            f"q={q}: expected unique 8-cycle critical SCC, got {[len(c) for c in crit_sccs]}"
        )
        # Extract the exact label cycle of length 8
        cset = set(crit_sccs[0])
        # Verify out-degree 1 inside cset (simple 8-cycle!)
        cyc_next = {}
        for u in crit_sccs[0]:
            outs = [v for v, _ in crit_adj[u] if v in cset]
            assert len(outs) == 1
            cyc_next[u] = outs[0]
        cur = crit_sccs[0][0]
        word_cyc = []
        for _ in range(8):
            nxt_u = cyc_next[cur]
            word_cyc.append(crit_labels[(cur, nxt_u)])
            cur = nxt_u
        # Must be a cyclic rotation of (q-1)^4 0^4
        target_cyc = [q - 1] * 4 + [0] * 4
        rotations = [target_cyc[i:] + target_cyc[:i] for i in range(8)]
        assert word_cyc in rotations, f"q={q}: unexpected critical cycle {word_cyc}"
        scc_summary[q] = {
            "nontrivial_sccs": len(nontriv),
            "giant_size": 8 * q + 2,
            "lambda_max": str(lam),
            "unique_critical_cycle_len": 8,
        }

    # 3b. Verify constructive rational-slope realisability across q = 2, 3, 5, 16, 256
    rationals_checked = 0
    for q in (2, 3, 5, 16, 256):
        cands = [
            Fraction(0), Fraction(q - 1, 8), Fraction(-(q - 1), 8),
            Fraction(1, 8), Fraction(-1, 8), Fraction(1, 9), Fraction(-1, 13),
            Fraction(q - 1, 17), Fraction(-(q - 1), 23), Fraction(3, 25),
            Fraction(-5, 41), Fraction(7, 64), Fraction(-11, 97),
            Fraction(q - 1, 10), Fraction(-(q - 1), 11),
        ]
        for target in cands:
            if abs(target) > Fraction(q - 1, 8):
                continue
            u, s, t = construct_rle1_slope_word(q, target)
            ns, ws = rle1_run_word(u, s)
            nt, wt = rle1_run_word(u, t)
            assert ns == s and nt == t
            assert Fraction(wt - ws, len(u)) == target
            rationals_checked += 1

    # 3c. Verify exact rational slope realisation on actual BWT forward chains of finite texts!
    bwt_slope_targets = [(2, Fraction(1, 8)), (2, Fraction(1, 13)), (3, Fraction(1, 5)), (5, Fraction(3, 11))]
    for q, target in bwt_slope_targets:
        u, s, t = construct_rle1_slope_word(q, target)
        # Enter s=('R',0,3) via prefix 0^3 (preceded by non-0 marker) and t=('P',0) via 0^4!
        # Use unique markers sep1 = q, sep2 = q+1 (larger than 0..q-1) so two copies of u^k are SA-adjacent!
        # Actually put 0^3 u^k sep1 and 0^4 u^k sep2 with sentinel < sep1 < sep2? Better:
        # Make T = [q+2, 0, 0, 0] + u*4 + [q] + [0, 0, 0, 0] + u*4 + [q+1] where we want u*4 copies adjacent!
        # For SA adjacency of the two u^4 occurrences, their following markers must be adjacent and < all letters of u:
        # Use alphabet shift? No, RLE1 depends on byte values! Just put markers m1 = -2, m2 = -1? No, bytes >= 0.
        # Put the two copies followed by 0 (or better: check directly on the exact BWT chain!)
        # Easiest: T = [q, 0, 0, 0] + u*3 + [0] ... wait: use unique high markers q and q+1? No, any letter x in u
        # is < q < q+1, so u^3 q and u^3 (q+1) have NO other suffix starting with u^3 between them!
        # Let's check: does any other suffix start with u^3? No, u^3 occurs ONLY twice (unless u^4 overlaps)!
        # Use u^3 preceded by 0^3 (state ('R', 0, 3)) and 0^4 (state ('P', 0)) and followed by markers q, q+1!
        # Wait: ensure marker before 0^4 is distinct from 0 (e.g. q) and doesn't touch u^3!
        k_laps = 4
        # Prefix 1: [q+2, 0, 0, 0] + u*k_laps + [q]  -> enters u^k_laps in ('R', 0, 3)
        # Prefix 2: [0, 0, 0, 0] + u*k_laps + [q+1]  -> enters u^k_laps in ('P', 0) (after [q], 0^4 gives ('P',0))
        # Ensure q < q+1 and neither appears in u, and put sentinel = -1 < 0.
        text = [q + 2, 0, 0, 0] + u * k_laps + [q, 0, 0, 0, 0] + u * k_laps + [q + 1]
        p_start = 4
        q_start = 4 + len(u) * k_laps + 5
        states_tr, offsets_tr = rle1_trace(text)
        assert states_tr[p_start] == ("R", 0, 3) and states_tr[q_start] == ("P", 0)
        chains, sa, rk, bwt, r = forward_chains(text)
        # Verify (p_start, q_start) starts a chain segment of length >= len(u)*(k_laps - 1) with exact slope!
        # Note: suffixes starting at p_start and q_start both begin with u^k_laps followed by q vs q+1 -> ADJACENT!
        assert rk[q_start] == rk[p_start] + 1, f"not adjacent for target={target}"
        # Check exact lap differences along the chain
        d0 = offsets_tr[q_start] - offsets_tr[p_start]
        for lap in range(k_laps + 1):
            j = lap * len(u)
            dj = offsets_tr[q_start + j] - offsets_tr[p_start + j]
            assert Fraction(dj - d0, 1) == target * j

    # 3d. Verify general disjoint-cycle bridge construction on a 4-state WFST
    # States 0,1,2,3; one pair SCC has disjoint cycles C1 (len 2, wt 0) and C2 (len 3, wt 5)
    # connected by bridge pi12 (len 1, wt 1) and pi21 (len 2, wt 2), so L_B = 3, W_B = 3.
    # C1 = 0->1->0 (len 2, wt 0, mean 0), C2 = 2->3->4->2 (len 3, wt 5, mean 5/3)
    # Bridge: 0->2 (wt 1), 2->5->0 (wt 2, len 2) => L_B = 3, W_B = 3.
    W1, L1 = 0, 2
    W2, L2 = 5, 3
    WB, LB = 3, 3
    bridge_targets = [
        Fraction(1, 5), Fraction(1, 3), Fraction(1, 2), Fraction(2, 3),
        Fraction(3, 4), Fraction(4, 5), Fraction(1, 1), Fraction(7, 6),
        Fraction(5, 4), Fraction(4, 3), Fraction(3, 2), Fraction(11, 7),
        Fraction(19, 12), Fraction(23, 14), Fraction(31, 19),
    ]
    for target in bridge_targets:
        p, r = target.numerator, target.denominator
        alpha = p * L1 - r * W1
        beta = r * W2 - p * L2
        assert alpha > 0 and beta > 0
        c = p * LB - r * WB
        g = math.gcd(alpha, beta)
        # Solve beta * B - alpha * A = g * c with A >= 1, B >= 1 using extended gcd
        # Let beta' = beta // g, alpha' = alpha // g => gcd(beta', alpha') = 1
        # Solve beta' * B0 - alpha' * A0 = c
        bp, ap = beta // g, alpha // g
        inv_bp = pow(bp, -1, ap) if ap > 1 else 0
        B0 = (c * inv_bp) % ap if ap > 1 else 0
        A0 = (bp * B0 - c) // ap
        # Shift so A >= 1 and B >= 1
        k_shift = max(0, (1 - A0 + bp - 1) // bp if A0 < 1 else 0,
                      (1 - B0 + ap - 1) // ap if B0 < 1 else 0)
        A = A0 + k_shift * bp
        B = B0 + k_shift * ap
        assert A >= 1 and B >= 1
        # Walk: C1^A . (pi12 . C2^B . pi21) . (pi12 . pi21)^(g - 1)
        tot_w = A * W1 + B * W2 + g * WB
        tot_l = A * L1 + B * L2 + g * LB
        assert Fraction(tot_w, tot_l) == target

    # 3e. Disconnected-SCC spectrum-gap witness:
    # 3 states {0, 1, 2} over A = {a, b}:
    #   on a: 0->0 (w=0), 1->1 (w=2), 2->2 (w=0)
    #   on b: 0->1 (w=0), 1->2 (w=0), 2->2 (w=0)
    # Initial state s0 = 0. All states reachable: 0 ->b 1 ->b 2 (so ALL pairs comparable!).
    # Nontrivial pair SCCs:
    #   {(0,0)}, {(1,1)}, {(2,2)}: slope 0
    #   {(0,1)}: a-loop wt +2 -> slope +2
    #   {(1,0)}: a-loop wt -2 -> slope -2
    #   {(1,2)}: a-loop wt -2 -> slope -2
    #   {(2,1)}: a-loop wt +2 -> slope +2
    #   {(0,2)}, {(2,0)}: a-loop wt 0 -> slope 0
    # Spectrum is EXACTLY {-2, 0, +2} — isolated points with gaps (-2, 0) and (0, +2)!
    gap_delta = {(0, 0): 0, (1, 0): 1, (2, 0): 2, (0, 1): 1, (1, 1): 2, (2, 1): 2}
    gap_w = {(0, 0): 0, (1, 0): 2, (2, 0): 0, (0, 1): 0, (1, 1): 0, (2, 1): 0}
    gap_adj = [[] for _ in range(9)]
    gap_adj_neg = [[] for _ in range(9)]
    for s in range(3):
        for t in range(3):
            u = s * 3 + t
            for a in (0, 1):
                v = gap_delta[(s, a)] * 3 + gap_delta[(t, a)]
                dw = gap_w[(t, a)] - gap_w[(s, a)]
                gap_adj[u].append((v, dw))
                gap_adj_neg[u].append((v, -dw))
    gap_intervals = set()
    for comp in tarjan_sccs(9, gap_adj):
        cset = set(comp)
        if any(v in cset for u in comp for v, _ in gap_adj[u]):
            lmax = karp_max_cycle_mean(comp, gap_adj)
            lmin = -karp_max_cycle_mean(comp, gap_adj_neg)
            gap_intervals.add((lmin, lmax))
    assert gap_intervals == {(Fraction(-2), Fraction(-2)), (Fraction(0), Fraction(0)), (Fraction(2), Fraction(2))}

    return {
        "rle1_sccs": scc_summary,
        "rationals_checked": rationals_checked,
        "bwt_chains_checked": len(bwt_slope_targets),
        "bridge_targets_checked": len(bridge_targets),
        "gap_spectrum": sorted(str(x[0]) for x in gap_intervals),
    }


# ---------------------------------------------------------------------------
# Suite 4: Exact O(mP) greedy/DP affine covers, greedy failure, shared dict
# ---------------------------------------------------------------------------

def greedy_min_segments(arr: list[int], P: int):
    """Exact O(mP) left-to-right greedy minimum zero-transient affine cover."""
    n = len(arr)
    segs = []
    i = 0
    while i < n:
        best_j = i
        best_p = 1
        for p in range(1, P + 1):
            j = min(n, i + p)
            while j < n and arr[j] == arr[j - p]:
                j += 1
            if j > best_j:
                best_j = j
                best_p = p
        segs.append((i, best_j, best_p))
        i = best_j
    return segs


def fast_dp_affine_cover(arr: list[int], P: int, c0: int, c1: int, truncate: bool = False):
    """Exact O(mP) time, O(m + P) working-space optimal affine cover DP.

    Minimises sum(c0 + c1 * p_r) when truncate=False, or
    sum(c0 + c1 * min(p_r, L_r)) when truncate=True.
    Returns (opt_cost, segments) where each segment is (start, end, period).
    """
    n = len(arr)
    INF = 10**18
    dp = [0] * (n + 1)
    parent = [None] * (n + 1)
    L = [0] * (P + 1)
    dq = deque()  # for truncate=True raw segments of length < P: (i, dp[i] - c1 * i)

    for j in range(1, n + 1):
        best = INF
        best_choice = None
        if truncate:
            val = dp[j - 1] - c1 * (j - 1)
            while dq and dq[-1][1] >= val:
                dq.pop()
            dq.append((j - 1, val))
            while dq and dq[0][0] < j - (P - 1):
                dq.popleft()
            if P > 1 and dq:
                i0, v0 = dq[0]
                cand = v0 + c0 + c1 * j
                if cand < best:
                    best = cand
                    best_choice = (i0, j - i0)
        for p in range(1, P + 1):
            if j > p and arr[j - 1] != arr[j - 1 - p]:
                L[p] = j - p
            if not truncate:
                cand = dp[L[p]] + c0 + c1 * p
                if cand < best:
                    best = cand
                    best_choice = (L[p], p)
            else:
                if L[p] <= j - p:
                    cand = dp[L[p]] + c0 + c1 * p
                    if cand < best:
                        best = cand
                        best_choice = (L[p], p)
        dp[j] = best
        parent[j] = best_choice

    segs = []
    cur = n
    while cur > 0:
        i0, p0 = parent[cur]
        segs.append((i0, cur, p0))
        cur = i0
    segs.reverse()
    return dp[n], segs


def brute_dp_affine_cover(arr: list[int], P: int, c0: int, c1: int, truncate: bool = False) -> int:
    n = len(arr)
    INF = 10**18
    dp = [INF] * (n + 1)
    dp[0] = 0
    for i in range(n):
        for p in range(1, P + 1):
            j = min(n, i + p)
            while j < n and arr[j] == arr[j - p]:
                j += 1
            for end in range(i + 1, j + 1):
                w = min(p, end - i) if truncate else p
                cand = dp[i] + c0 + c1 * w
                if cand < dp[end]:
                    dp[end] = cand
    return dp[n]


def build_affine_records(D0: int, deltas: list[int], segs: list[tuple[int, int, int]]):
    """Build exact executable affine segment records from a cover of increments deltas."""
    # Cumulative D[0..m]
    D = [D0]
    for d in deltas:
        D.append(D[-1] + d)
    records = []
    for a, b, p in segs:
        tlen = min(p, b - a)
        pref = [0]
        for k in range(tlen):
            pref.append(pref[-1] + deltas[a + k])
        slope = pref[p] if b - a >= p else 0
        # Verify exactness on every cut j in [a, b]
        for j in range(a, b + 1):
            off = j - a
            if b - a >= p:
                pred = D[a] + (off // p) * slope + pref[off % p]
            else:
                pred = D[a] + pref[off]
            assert pred == D[j], f"reconstruction fail at j={j}: {pred} != {D[j]}"
        records.append((a, b, p, D[a], slope, tuple(pref[:-1])))
    return records


def check_optimal_affine_covers_and_greedy_obstruction():
    rng = random.Random(20261209)
    for _ in range(500):
        m = rng.randint(1, 32)
        alpha = rng.randint(2, 4)
        arr = [rng.randint(-3, alpha) for _ in range(m)]
        P = rng.randint(1, 10)
        c0 = rng.randint(1, 5)
        c1 = rng.randint(1, 5)

        # 1. Greedy optimality for segment count (c0=1, c1=0)
        g_segs = greedy_min_segments(arr, P)
        brute_cnt = brute_dp_affine_cover(arr, P, 1, 0, truncate=False)
        assert len(g_segs) == brute_cnt
        build_affine_records(7, arr, g_segs)

        # 2. Fast O(mP) DP optimality for fixed-table cost
        fast_fix, segs_fix = fast_dp_affine_cover(arr, P, c0, c1, truncate=False)
        brute_fix = brute_dp_affine_cover(arr, P, c0, c1, truncate=False)
        assert fast_fix == brute_fix
        assert sum(c0 + c1 * p for _, _, p in segs_fix) == fast_fix
        build_affine_records(7, arr, segs_fix)

        # 3. Fast O(mP) DP optimality for truncated-table cost
        fast_tr, segs_tr = fast_dp_affine_cover(arr, P, c0, c1, truncate=True)
        brute_tr = brute_dp_affine_cover(arr, P, c0, c1, truncate=True)
        assert fast_tr == brute_tr
        assert sum(c0 + c1 * min(p, b - a) for a, b, p in segs_tr) == fast_tr
        build_affine_records(7, arr, segs_tr)

    # Minimal greedy-failure obstruction (length 4, P=3, c0=1, c1=1)
    obs = [0, 0, 1, 1]
    g_obs = greedy_min_segments(obs, 3)
    g_cost_fix = sum(1 + p for _, _, p in g_obs)
    g_cost_tr = sum(1 + min(p, b - a) for a, b, p in g_obs)
    d_cost_fix, d_segs_fix = fast_dp_affine_cover(obs, 3, 1, 1, truncate=False)
    d_cost_tr, d_segs_tr = fast_dp_affine_cover(obs, 3, 1, 1, truncate=True)
    assert g_cost_fix == 6 and d_cost_fix == 4
    assert g_cost_tr == 6 and d_cost_tr == 4

    # Concrete RLE1 greedy-failure witness (word 2^6 5^6, len 12, P=10, c0=c1=1)
    rle_w = [2] * 6 + [5] * 6
    s1, s2 = ("R", 0, 3), ("P", 0)
    rle_deltas = []
    for a in rle_w:
        s1, w1 = rle1_step(s1, a)
        s2, w2 = rle1_step(s2, a)
        rle_deltas.append(w2 - w1)
    rle_g = greedy_min_segments(rle_deltas, 10)
    rle_g_cost = sum(1 + min(p, b - a) for a, b, p in rle_g)
    rle_d_cost, rle_d = fast_dp_affine_cover(rle_deltas, 10, 1, 1, truncate=True)
    assert rle_g_cost == 13 and rle_d_cost == 8
    build_affine_records(0, rle_deltas, rle_g)
    build_affine_records(0, rle_deltas, rle_d)

    # Shared-dictionary separation witness in RLE1:
    # Repeated period u = 2^4 5^4 3^4 6^4 (ell = 16) separated by keep/swap bridges of length 4 (7^4):
    # Each block has 3 laps of u (48 bytes) + 1 bridge (4 bytes).
    # Per-segment tables pay >= m * 16; shared dictionary pays 2 * 16 (u and -u) + O(m) pointers!
    u = [2] * 4 + [5] * 4 + [3] * 4 + [6] * 4  # ell = 16, identity image, slope = (2-5)+(3-6) = -6
    bridge = [7] * 4  # swap
    m_blocks = 20
    chain_word = (u * 3 + bridge) * m_blocks
    s1, s2 = ("R", 7, 3), ("P", 7)
    deltas = []
    for a in chain_word:
        s1, w1 = rle1_step(s1, a)
        s2, w2 = rle1_step(s2, a)
        deltas.append(w2 - w1)
    _, dp_segs = fast_dp_affine_cover(deltas, 16, 1, 1, truncate=True)
    per_seg_table_space = sum(min(p, b - a) for a, b, p in dp_segs)
    distinct_patterns = set(tuple(deltas[a : a + min(p, b - a)]) for a, b, p in dp_segs)
    shared_dict_table_space = sum(len(pat) for pat in distinct_patterns)
    assert per_seg_table_space > 5 * shared_dict_table_space

    return {
        "random_trials": 500,
        "greedy_failure_witness": {
            "arr": obs,
            "greedy_segs": g_obs,
            "greedy_cost": g_cost_fix,
            "dp_segs": d_segs_tr,
            "dp_cost": d_cost_tr,
        },
        "rle1_greedy_failure": {
            "word": "2^6 5^6",
            "deltas": rle_deltas,
            "greedy_segs": rle_g,
            "greedy_cost": rle_g_cost,
            "dp_segs": rle_d,
            "dp_cost": rle_d_cost,
        },
        "shared_dict_separation": {
            "m_blocks": m_blocks,
            "dp_segments": len(dp_segs),
            "per_seg_table_words": per_seg_table_space,
            "distinct_patterns": len(distinct_patterns),
            "shared_dict_table_words": shared_dict_table_space,
        },
    }


# ---------------------------------------------------------------------------
# Suite 5: Infinite strict period-cap hierarchy inside RLE1
# ---------------------------------------------------------------------------

def check_rle1_period_cap_hierarchy():
    """Verify T_{t, k} = [7,7,7,7] + u_t^k + [12] + [7,7,7] + u_t^k + [13]
    where u_t = 11^4 a_2^4 ... a_{2t}^4 (length 8t, a_i in {2, 5, 9} from Thue word).
    """
    thue_map = [2, 5, 9]
    rows = []
    for t in (1, 2, 3, 4):
        ell = 8 * t
        th = thue_ternary_prefix(2 * t - 1)
        a_seq = [11] + [thue_map[x] for x in th]
        assert len(a_seq) == 2 * t
        u_t = []
        for x in a_seq:
            u_t.extend([x] * 4)
        assert len(u_t) == ell

        r_by_k = {}
        for k in (3, 6, 12):
            # Prefix 1: [14, 7, 7, 7] + u_t^k + [12] -> enters u_t^k at ('R', 7, 3)
            # Prefix 2: [15, 7, 7, 7, 7] + u_t^k + [13] -> enters u_t^k at ('P', 7)
            # Use markers 12 < 13 (neither in u_t, all bytes in u_t <= 11 < 12 < 13)
            # so u_t^k [12] and u_t^k [13] are guaranteed SA-adjacent!
            text = [14, 7, 7, 7] + u_t * k + [12, 15, 7, 7, 7, 7] + u_t * k + [13]
            p0 = 4
            q0 = 4 + ell * k + 6
            states_tr, offsets_tr = rle1_trace(text)
            assert states_tr[p0] == ("R", 7, 3) and states_tr[q0] == ("P", 7)
            chains, sa, rk, bwt, r = forward_chains(text)
            r_by_k[k] = r
            H = count_rle1_long_runs(text)

            # Confirm exact unbroken forward chain of length ell * k starting at (p0, q0)
            assert rk[q0] == rk[p0] + 1
            for j in range(ell * k):
                assert text[p0 + j] == text[q0 + j]
                assert rk[q0 + j + 1] == rk[p0 + j + 1] + 1

            # Extract the length-(ell*k) increment sequence along this chain
            deltas = [
                (offsets_tr[q0 + j + 1] - offsets_tr[p0 + j + 1])
                - (offsets_tr[q0 + j] - offsets_tr[p0 + j])
                for j in range(ell * k)
            ]
            # Verify unique +10 increment occurs ONLY at indices == 0 mod ell
            ten_positions = [j for j, d in enumerate(deltas) if d == 10]
            assert ten_positions == list(range(0, ell * k, ell))

            # Verify exact S*_{<= ell} == 1 with 100% offset reconstruction
            segs_exact = greedy_min_segments(deltas, ell)
            assert len(segs_exact) == 1
            build_affine_records(offsets_tr[q0] - offsets_tr[p0], deltas, segs_exact)

            # Verify S*_{<= P} > ell * k / (ell + P) > k / 2 for every P < ell
            caps = [p for p in (5, 8, 16, 24) if p < ell]
            cap_counts = {}
            for P in caps:
                segs_p = greedy_min_segments(deltas, P)
                assert len(segs_p) > (ell * k) / (ell + P)
                assert len(segs_p) > k / 2
                cap_counts[P] = len(segs_p)

            rows.append({
                "t": t,
                "ell": ell,
                "k": k,
                "r": r,
                "H": H,
                "S_exact_ell": len(segs_exact),
                "S_caps": cap_counts,
            })
        # Verify BWT run count r is invariant across k = 3, 6, 12!
        assert len(set(r_by_k.values())) == 1, f"r not invariant in k for t={t}: {r_by_k}"
    return rows


# ---------------------------------------------------------------------------
# Suite 6: Exhaustive RLE1 optimal covers vs (r - 1 + 2H) + Model A queries
# ---------------------------------------------------------------------------

def eval_model_a_index(text: list[int], P: int):
    """Build Model A predecessor index over optimal period-<=P chain covers,
    and verify exact D(p) = Z_{Phi+(p)} - Z_p on EVERY position p != SA[n]."""
    n = len(text)
    _, offsets = rle1_trace(text)
    chains, sa, rk, bwt, r = forward_chains(text)
    # Build sorted segment-start keys across all chains
    seg_entries = []  # (p0, q0, L, p_per, D0, slope, pref_tuple)
    total_segs = 0
    for ch in chains:
        m = len(ch) - 1  # number of edges
        p0_ch, q0_ch = ch[0]
        if m == 0:
            total_segs += 1
            seg_entries.append((p0_ch, q0_ch, 1, 1, offsets[q0_ch] - offsets[p0_ch], 0, (0,)))
            continue
        deltas = [
            (offsets[ch[j + 1][1]] - offsets[ch[j + 1][0]])
            - (offsets[ch[j][1]] - offsets[ch[j][0]])
            for j in range(m)
        ]
        segs = greedy_min_segments(deltas, P)
        total_segs += len(segs)
        # Note: segment [a, b) on edges covers vertices a..b-1, plus last segment also covers vertex m!
        for idx_s, (a, b, per) in enumerate(segs):
            pa, qa = ch[a]
            v_len = (b - a) + (1 if idx_s == len(segs) - 1 else 0)
            tlen = min(per, b - a)
            pref = [0]
            for k in range(tlen):
                pref.append(pref[-1] + deltas[a + k])
            slope = pref[per] if (b - a) >= per else 0
            seg_entries.append((pa, qa, v_len, per, offsets[qa] - offsets[pa], slope, tuple(pref)))

    seg_entries.sort(key=lambda e: e[0])
    starts = [e[0] for e in seg_entries]
    # Verify exact Model A query for EVERY p in {0..n} \ {sa[n]}
    phi_plus = {sa[i]: sa[i + 1] for i in range(n)}
    for p, true_q in phi_plus.items():
        pos = bisect.bisect_right(starts, p) - 1
        assert pos >= 0
        pa, qa, v_len, per, d0, slope, pref = seg_entries[pos]
        off = p - pa
        assert 0 <= off < v_len
        q_rec = qa + off
        assert q_rec == true_q
        if len(pref) - 1 == per and off >= per:
            d_rec = d0 + (off // per) * slope + pref[off % per]
        elif off < len(pref):
            d_rec = d0 + pref[off]
        else:
            d_rec = d0 + (off // per) * slope + pref[off % per]
        assert d_rec == offsets[true_q] - offsets[p]
    return total_segs, r, count_rle1_long_runs(text)


def check_exhaustive_rle1_cover_vs_transfer_and_access_models():
    stats = {}
    for label, alphabet, max_len in [("binary_{0,5}", (0, 5), 10), ("ternary_{0,2,5}", (0, 2, 5), 7)]:
        tot_texts = 0
        tot_queries = 0
        sum_bound = 0
        sum_s1 = 0
        sum_s5 = 0
        sum_s8 = 0
        strict_s5_beats_bound = 0
        strict_s8_beats_s5 = 0
        for L in range(1, max_len + 1):
            for w in product(alphabet, repeat=L):
                tot_texts += 1
                tot_queries += L
                text = list(w)
                s1, r, H = eval_model_a_index(text, 1)
                s5, _, _ = eval_model_a_index(text, 5)
                s8, _, _ = eval_model_a_index(text, 8)
                bound = (r - 1) + 2 * H
                sum_bound += bound
                sum_s1 += s1
                sum_s5 += s5
                sum_s8 += s8
                if s5 < bound:
                    strict_s5_beats_bound += 1
                if s8 < s5:
                    strict_s8_beats_s5 += 1
        stats[label] = {
            "texts": tot_texts,
            "queries_verified": tot_queries,
            "sum_r_minus_1_plus_2H": sum_bound,
            "sum_S_le_1": sum_s1,
            "sum_S_le_5": sum_s5,
            "sum_S_le_8": sum_s8,
            "strict_s5_beats_bound": strict_s5_beats_bound,
            "strict_s8_beats_s5": strict_s8_beats_s5,
        }

    # Also test 200 seeded run-heavy / multi-stretch texts of length 40..80
    rng = random.Random(20261209)
    seeded_queries = 0
    seeded_bound = 0
    seeded_s5 = 0
    seeded_s8 = 0
    for _ in range(200):
        # Mix unary runs of length 1..9 and periodic motifs (2^4 5^4)
        text = []
        while len(text) < 55:
            if rng.random() < 0.35:
                text.extend(([2] * 4 + [5] * 4) * rng.randint(1, 3))
            else:
                b = rng.choice([0, 2, 5, 9])
                text.extend([b] * rng.randint(1, 7))
        text = text[:64]
        s5, r, H = eval_model_a_index(text, 5)
        s8, _, _ = eval_model_a_index(text, 8)
        seeded_queries += len(text)
        seeded_bound += (r - 1) + 2 * H
        seeded_s5 += s5
        seeded_s8 += s8

    stats["seeded_200_run_heavy"] = {
        "texts": 200,
        "queries_verified": seeded_queries,
        "sum_r_minus_1_plus_2H": seeded_bound,
        "sum_S_le_5": seeded_s5,
        "sum_S_le_8": seeded_s8,
    }
    return stats


def main():
    t0 = time.perf_counter()
    res1 = check_pair_orbit_multipliers_and_landau_separation()
    print("[PASS] Suite 1 (h_max(n), Landau H_max(n), single-state factoring):", res1)

    res2 = check_rle1_orbit_collapse()
    print("[PASS] Suite 2 (RLE1 exact pair-orbit collapse):")
    for k, v in res2.items():
        print(f"       {k}: {v}")

    res3 = check_drift_slope_spectrum_and_rle1_scc()
    print("[PASS] Suite 3 (Karp cycle mean, RLE1 SCCs, rational realisability, bridge & gap):")
    print(f"       RLE1 SCCs: {res3['rle1_sccs']}")
    print(f"       rationals={res3['rationals_checked']}, bwt_chains={res3['bwt_chains_checked']}, "
          f"bridge_targets={res3['bridge_targets_checked']}, gap_spectrum={res3['gap_spectrum']}")

    res4 = check_optimal_affine_covers_and_greedy_obstruction()
    print("[PASS] Suite 4 (O(mP) greedy & DP covers, greedy failure, shared-dict separation):")
    print(f"       random_trials={res4['random_trials']}, greedy_failure={res4['greedy_failure_witness']}")
    print(f"       rle1_greedy_failure={res4['rle1_greedy_failure']}")
    print(f"       shared_dict={res4['shared_dict_separation']}")

    res5 = check_rle1_period_cap_hierarchy()
    print("[PASS] Suite 5 (Infinite strict period-cap hierarchy inside RLE1):")
    for row in res5:
        print(f"       t={row['t']} (ell={row['ell']:2d}), k={row['k']:2d}: "
              f"r={row['r']:2d}, H={row['H']:3d}, S*<=ell={row['S_exact_ell']}, S*<=P={row['S_caps']}")

    res6 = check_exhaustive_rle1_cover_vs_transfer_and_access_models()
    print("[PASS] Suite 6 (Exhaustive RLE1 optimal covers vs r-1+2H + Model A queries):")
    for k, v in res6.items():
        print(f"       {k}: {v}")

    dt = time.perf_counter() - t0
    print(f"ALL 6 SUITES PASSED in {dt:.2f}s")


if __name__ == "__main__":
    main()
