#!/usr/bin/env python3
"""Executable verification suite for WFST affine-period collapse, Moore quotients,
and optimal multi-stretch affine coverings (with bzip2 RLE1 as worked example).

Standard library only; deterministic; exits 0 iff every check passes.
"""

from collections import deque
from itertools import groupby, product
from math import gcd, lcm
from random import Random
from bisect import bisect_right


# ============================================================================
# Core weighted FST, RLE1 models, suffix array and BWT forward chains
# ============================================================================

class WeightedFST:
    """Deterministic additive-weight finite-state transducer M = (Q, A, delta, w).

    States are 0..q-1; alphabet symbols are 0..a-1 (or arbitrary tuple `alphabet`).
    delta[s][ai] -> next_state, weight[s][ai] -> int.
    """

    def __init__(self, alphabet, delta, weight, state_names=None):
        self.alphabet = tuple(alphabet)
        self.sym_to_idx = {c: i for i, c in enumerate(self.alphabet)}
        self.num_states = len(delta)
        self.delta = tuple(tuple(row) for row in delta)
        self.weight = tuple(tuple(row) for row in weight)
        self.state_names = (
            tuple(state_names) if state_names is not None
            else tuple(range(self.num_states))
        )

    def run_word(self, state, word):
        """Return (end_state, total_weight) on word of alphabet symbols."""
        s = state
        tot = 0
        sym = self.sym_to_idx
        delta = self.delta
        weight = self.weight
        for ch in word:
            ai = sym[ch]
            tot += weight[s][ai]
            s = delta[s][ai]
        return s, tot

    def lap_action(self, word):
        """Return (f_u, w_u) tuples indexed by state."""
        fu = []
        wu = []
        for s in range(self.num_states):
            ns, tw = self.run_word(s, word)
            fu.append(ns)
            wu.append(tw)
        return tuple(fu), tuple(wu)

    def state_orbits(self, word):
        """Return (fu, wu, mu, h, cycle_weight, cycle_entry) per state."""
        fu, wu = self.lap_action(word)
        n = self.num_states
        mu = [0] * n
        h = [0] * n
        cw = [0] * n
        ce = [0] * n
        for s in range(n):
            seen = {}
            cur = s
            step = 0
            while cur not in seen:
                seen[cur] = step
                cur = fu[cur]
                step += 1
            mu[s] = seen[cur]
            h[s] = step - seen[cur]
            ce[s] = cur
            tot = 0
            c = cur
            for _ in range(h[s]):
                tot += wu[c]
                c = fu[c]
            cw[s] = tot
        return fu, wu, mu, h, cw, ce

    def relative_increments(self, s, t, word_seq):
        """Return list of relative step weights w(t_j, a_j) - w(s_j, a_j)."""
        out = []
        sym = self.sym_to_idx
        delta = self.delta
        weight = self.weight
        cs, ct = s, t
        for ch in word_seq:
            ai = sym[ch]
            out.append(weight[ct][ai] - weight[cs][ai])
            cs = delta[cs][ai]
            ct = delta[ct][ai]
        return out


def make_rle1_length_fst(alphabet):
    """Minimal length-state bzip2 RLE1 transducer (3q + 2 states)."""
    alphabet = tuple(alphabet)
    names = ["IDLE", "PENDING"] + [(c, k) for c in alphabet for k in (1, 2, 3)]
    idx = {name: i for i, name in enumerate(names)}
    delta = []
    weight = []
    for name in names:
        d_row = []
        w_row = []
        for a in alphabet:
            if name == "PENDING":
                d_row.append(idx["IDLE"])
                w_row.append(a)
            elif name == "IDLE":
                d_row.append(idx[(a, 1)])
                w_row.append(1)
            else:
                c, k = name
                if a == c:
                    d_row.append(idx["PENDING"] if k == 3 else idx[(c, k + 1)])
                else:
                    d_row.append(idx[(a, 1)])
                w_row.append(1)
        delta.append(d_row)
        weight.append(w_row)
    return WeightedFST(alphabet, delta, weight, state_names=names)


def make_rle1_byte_fst(alphabet):
    """Eager byte-state bzip2 RLE1 transducer (4q + 1 states)."""
    alphabet = tuple(alphabet)
    names = ["IDLE"] + [(c, k) for c in alphabet for k in (1, 2, 3, 4)]
    idx = {name: i for i, name in enumerate(names)}
    delta = []
    weight = []
    for name in names:
        d_row = []
        w_row = []
        for a in alphabet:
            if name == "IDLE":
                d_row.append(idx[(a, 1)])
                w_row.append(1)
            else:
                c, k = name
                if k == 4:
                    d_row.append(idx["IDLE"])
                    w_row.append(a)
                elif a == c:
                    d_row.append(idx[(c, k + 1)])
                    w_row.append(1)
                else:
                    d_row.append(idx[(a, 1)])
                    w_row.append(1)
        delta.append(d_row)
        weight.append(w_row)
    return WeightedFST(alphabet, delta, weight, state_names=names)


def suffix_array_and_bwt(text):
    """Build SA, rank, BWT, run count r on integer sequence `text` with unique least endmarker -1."""
    n = len(text)
    t = tuple(text) + (-1,)
    sa = sorted(range(n + 1), key=lambda p: t[p:])
    rank = [0] * (n + 1)
    for i, p in enumerate(sa):
        rank[p] = i
    bwt = [t[p - 1] if p > 0 else -1 for p in sa]
    r = sum(1 for _ in groupby(bwt))
    return sa, rank, bwt, r


def vertex_forward_chains(text, sa, rank, r):
    """Exact decomposition of all n adjacent SA pairs into r - 1 forward chains.

    Each chain is a list of vertices (p_i, q_i) = (SA[i], SA[i+1]).
    """
    n = len(text)
    succ = {}
    preds = set()
    for i in range(n):
        p, q = sa[i], sa[i + 1]
        if p < n and q < n and text[p] == text[q] and rank[q + 1] == rank[p + 1] + 1:
            nxt = rank[p + 1]
            succ[i] = nxt
            preds.add(nxt)
    assert len(succ) == len(preds) == (n + 1) - r
    chains = []
    seen = 0
    for i in range(n):
        if i in preds:
            continue
        ch = []
        cur = i
        while True:
            ch.append((sa[cur], sa[cur + 1]))
            seen += 1
            if cur not in succ:
                break
            cur = succ[cur]
        chains.append(ch)
    assert seen == n
    assert len(chains) == r - 1
    return chains


def direct_rle1_trace(text):
    """Return (states, offsets) under RLE1 starting from IDLE."""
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
    states.append((prev, streak))
    return states, offsets


def count_homopolymers_ge4(text):
    return sum(1 for _, g in groupby(text) if sum(1 for _ in g) >= 4)


def count_kk_runs(text):
    """Exact count of Kolpakov-Kucherov maximal periodicities (i, e, p) with e - i >= 2p."""
    n = len(text)
    runs = set()
    for p in range(1, n // 2 + 1):
        i = 0
        while i + 2 * p <= n:
            if text[i] == text[i + p]:
                j = i
                while j + p < n and text[j] == text[j + p]:
                    j += 1
                e = j + p
                if e - i >= 2 * p:
                    # Check p is the minimal period of text[i:e]
                    sub = text[i:e]
                    is_min = True
                    for d in range(1, p):
                        if all(sub[k] == sub[k + d] for k in range(len(sub) - d)):
                            is_min = False
                            break
                    if is_min:
                        # Left-maximality is guaranteed by scanning left to right
                        if i == 0 or text[i - 1] != text[i - 1 + p]:
                            runs.add((i, e, p))
                i = j + 1
            else:
                i += 1
    return len(runs)


# ============================================================================
# Canonical relative-increment Moore quotient D_bar(M) & KMP minimal period
# ============================================================================

def build_relative_increment_moore_quotient(fst):
    """Compute canonical Moore quotient D_bar(M) = (Q x Q) / ~_Delta.

    Returns (cls_of_pair, num_classes, q_delta, q_out) where:
      cls_of_pair[(s, t)] -> class id in 0..num_classes-1
      q_delta[cid][ai] -> next class id
      q_out[cid][ai] -> relative weight int
    """
    n = fst.num_states
    A = len(fst.alphabet)
    delta = fst.delta
    weight = fst.weight
    pairs = [(s, t) for s in range(n) for t in range(n)]

    # Step 0: partition by immediate 1-step relative weight vector
    init_sig = {
        (s, t): tuple(weight[t][ai] - weight[s][ai] for ai in range(A))
        for s, t in pairs
    }
    uniq = {sig: i for i, sig in enumerate(sorted(set(init_sig.values())))}
    part = {p: uniq[sig] for p, sig in init_sig.items()}

    while True:
        sigs = {
            (s, t): (part[(s, t)], tuple(part[(delta[s][ai], delta[t][ai])] for ai in range(A)))
            for s, t in pairs
        }
        uniq = {sig: i for i, sig in enumerate(sorted(set(sigs.values())))}
        new_part = {p: uniq[sig] for p, sig in sigs.items()}
        if len(uniq) == len(set(part.values())):
            part = new_part
            break
        part = new_part

    num_classes = len(set(part.values()))
    rep = {}
    for p, cid in part.items():
        if cid not in rep:
            rep[cid] = p
    q_delta = []
    q_out = []
    for cid in range(num_classes):
        s, t = rep[cid]
        q_delta.append(tuple(part[(delta[s][ai], delta[t][ai])] for ai in range(A)))
        q_out.append(tuple(weight[t][ai] - weight[s][ai] for ai in range(A)))
    return part, num_classes, tuple(q_delta), tuple(q_out)


def kmp_primitive_cyclic_period(seq):
    """Minimal period p dividing len(seq) of a cyclic sequence `seq`."""
    m = len(seq)
    pi = [0] * m
    k = 0
    for i in range(1, m):
        while k > 0 and seq[k] != seq[i]:
            k = pi[k - 1]
        if seq[k] == seq[i]:
            k += 1
        pi[i] = k
    p = m - pi[-1]
    return p if m % p == 0 else m


def minimal_affine_params_via_quotient(fst, quotient_data, word, s, t):
    """Exact (tau_min, p_min, K_min, T_prefix, C_cycle) from D_bar(M) + KMP + backward trim."""
    part, _, q_delta, q_out = quotient_data
    sym = fst.sym_to_idx
    ell = len(word)
    word_idx = [sym[ch] for ch in word]

    # Follow quotient state across full laps of u
    seen = {}
    cur = part[(s, t)]
    lap = 0
    lap_increments = []
    while cur not in seen:
        seen[cur] = lap
        inc = []
        c = cur
        for ai in word_idx:
            inc.append(q_out[c][ai])
            c = q_delta[c][ai]
        lap_increments.append(inc)
        cur = c
        lap += 1

    mu_q = seen[cur]
    h_q = lap - mu_q

    # Build full prefix up to mu_q + h_q laps
    prefix_inc = [x for row in lap_increments[:mu_q] for x in row]
    cycle_inc = [x for row in lap_increments[mu_q:mu_q + h_q] for x in row]

    p_min = kmp_primitive_cyclic_period(cycle_inc)
    # Trim transient backwards while Delta[tau - 1] == Delta[tau - 1 + p_min]
    full_inc = prefix_inc + cycle_inc[:p_min]
    tau = len(prefix_inc)
    while tau > 0 and full_inc[tau - 1] == full_inc[tau - 1 + p_min]:
        tau -= 1

    tau_min = tau
    # Periodic block starts at tau_min
    per_block = full_inc[tau_min:tau_min + p_min]
    K_min = sum(per_block)

    # Prefix sums T[0..tau_min] and C[0..p_min-1]
    T_pref = [0]
    for x in full_inc[:tau_min]:
        T_pref.append(T_pref[-1] + x)
    C_cyc = [0]
    for x in per_block[:-1]:
        C_cyc.append(C_cyc[-1] + x)
    return tau_min, p_min, K_min, T_pref, C_cyc, mu_q, h_q


def eval_minimal_affine(tau_min, p_min, K_min, T_pref, C_cyc, j):
    if j <= tau_min:
        return T_pref[j]
    rem = j - tau_min
    return T_pref[tau_min] + (rem // p_min) * K_min + C_cyc[rem % p_min]


# ============================================================================
# Check 1: Rank-Bounded Periodic Collapse & Rank-2 Trichotomy
# ============================================================================

def check_rank_bounded_collapse_and_trichotomy():
    rng = Random(20261209)
    total_triples = 0
    rank2_triples = 0
    same_cycle_triples = 0

    for _ in range(400):
        q = rng.randrange(3, 12)
        a_sz = rng.randrange(2, 5)
        alphabet = tuple(range(a_sz))
        delta = [[rng.randrange(q) for _ in range(a_sz)] for _ in range(q)]
        weight = [[rng.randrange(-4, 7) for _ in range(a_sz)] for _ in range(q)]
        fst = WeightedFST(alphabet, delta, weight)

        for _ in range(4):
            ell = rng.randrange(1, 8)
            u = tuple(rng.randrange(a_sz) for _ in range(ell))
            fu, wu, mu, h, cw, ce = fst.state_orbits(u)
            k_u = len(set(fu))
            h_bound = max(k_u, (k_u // 2) * ((k_u + 1) // 2))
            mu_bound = min(q - 1, k_u)

            # Identify cycle membership of each cycle-entry state
            cyc_id = {}
            for s in range(q):
                c = ce[s]
                if c not in cyc_id:
                    orb = set()
                    cur = c
                    while cur not in orb:
                        orb.add(cur)
                        cur = fu[cur]
                    tag = min(orb)
                    for x in orb:
                        cyc_id[x] = tag

            for s in range(q):
                for t in range(q):
                    m_st = max(mu[s], mu[t])
                    h_st = lcm(h[s], h[t])
                    K_st = (h_st // h[t]) * cw[t] - (h_st // h[s]) * cw[s]
                    assert m_st <= mu_bound, (q, k_u, m_st, mu_bound)
                    assert h_st <= h_bound, (q, k_u, h_st, h_bound)
                    if cyc_id[ce[s]] == cyc_id[ce[t]]:
                        assert K_st == 0
                        same_cycle_triples += 1
                    if k_u <= 2:
                        assert m_st <= 2
                        assert h_st in (1, 2)
                        if K_st != 0:
                            assert m_st <= 1 and h_st == 1
                        rank2_triples += 1
                    total_triples += 1

    # Explicit tightness witnesses for mu = k_u (inside larger |Q| = k_u + 3)
    mu_tight = []
    for k_u in (2, 3, 4, 5):
        # States 0..k_u-1 form a path 0->1->...->k_u-1->k_u-1 (image size k_u-1 on them)
        # Wait: to get image size k_u and mu = k_u:
        # States 0 -> 1 -> 2 -> ... -> k_u -> k_u (chain of length k_u+1), plus extra states mapping to 1.
        # Image of f is {1, 2, ..., k_u} of size k_u; state 0 takes k_u steps to hit fixed point k_u!
        q = k_u + 3
        delta = [[min(s + 1, k_u) if s <= k_u else 1] for s in range(q)]
        weight = [[s] for s in range(q)]
        fst = WeightedFST((0,), delta, weight)
        fu, _, mu, _, _, _ = fst.state_orbits((0,))
        assert len(set(fu)) == k_u
        assert max(mu) == k_u
        mu_tight.append((q, k_u, max(mu)))

    # Explicit tightness witnesses for h = floor(k_u/2) * ceil(k_u/2) inside larger |Q| = k_u + 2
    h_tight = []
    for k_u, a, b in [(5, 2, 3), (7, 3, 4), (10, 3, 7)]:
        q = k_u + 2
        delta = [[0] for _ in range(q)]
        for i in range(a):
            delta[i][0] = (i + 1) % a
        for i in range(b):
            delta[a + i][0] = a + ((i + 1) % b)
        delta[k_u][0] = 0
        delta[k_u + 1][0] = a
        weight = [[1 if i < a else 2] for i in range(q)]
        fst = WeightedFST((0,), delta, weight)
        fu, _, _, h, _, _ = fst.state_orbits((0,))
        assert len(set(fu)) == k_u
        assert lcm(h[0], h[a]) == a * b
        h_tight.append((q, k_u, a * b))

    return {
        "total_triples": total_triples,
        "same_cycle_triples": same_cycle_triples,
        "rank2_triples": rank2_triples,
        "mu_tight": mu_tight,
        "h_tight": h_tight,
    }


# ============================================================================
# Check 2: Exact RLE1 Collapse Across All Alphabet Sizes q >= 2
# ============================================================================

def check_rle1_exact_period_collapse():
    # First verify 3q+2 minimal length FST == 4q+1 byte FST on all words up to length 8 (q=2)
    alph2 = (2, 5)
    rle_len2 = make_rle1_length_fst(alph2)
    rle_byte2 = make_rle1_byte_fst(alph2)
    for L in range(1, 9):
        for w in product(alph2, repeat=L):
            _, wl = rle_len2.run_word(0, w)
            _, wb = rle_byte2.run_word(0, w)
            assert wl == wb

    stats = {}
    # Exhaustive sweeps: q=2 up to L=11 (4094 words), q=3 up to L=7 (3279 words)
    for name, alph, maxL in [("q=2 {2,5}", (2, 5), 11), ("q=3 {2,5,9}", (2, 5, 9), 7)]:
        fst = make_rle1_length_fst(alph)
        words_checked = 0
        max_mu_nonunary = 0
        max_mu_unary = 0
        max_mu_drifting = 0
        hs_nonunary = set()
        hs_unary = set()
        drifting_hs = set()
        ranks_nonunary = set()
        ranks_unary = set()
        for L in range(1, maxL + 1):
            for u in product(alph, repeat=L):
                words_checked += 1
                fu, wu, mu, h, cw, _ = fst.state_orbits(u)
                k_u = len(set(fu))
                is_unary = len(set(u)) == 1
                if is_unary:
                    ranks_unary.add(k_u)
                    assert k_u == 5
                else:
                    ranks_nonunary.add(k_u)
                    assert k_u <= 2
                for s in range(fst.num_states):
                    for t in range(fst.num_states):
                        m_st = max(mu[s], mu[t])
                        h_st = lcm(h[s], h[t])
                        K_st = (h_st // h[t]) * cw[t] - (h_st // h[s]) * cw[s]
                        if is_unary:
                            max_mu_unary = max(max_mu_unary, m_st)
                            hs_unary.add(h_st)
                            assert m_st <= 1 and h_st in (1, 5) and K_st == 0
                        else:
                            max_mu_nonunary = max(max_mu_nonunary, m_st)
                            hs_nonunary.add(h_st)
                            assert m_st <= 2 and h_st in (1, 2)
                            if K_st != 0:
                                max_mu_drifting = max(max_mu_drifting, m_st)
                                drifting_hs.add(h_st)
                                assert m_st <= 1 and h_st == 1
        stats[name] = {
            "words": words_checked,
            "ranks_nonunary": sorted(ranks_nonunary),
            "ranks_unary": sorted(ranks_unary),
            "max_mu_nonunary": max_mu_nonunary,
            "max_mu_unary": max_mu_unary,
            "max_mu_drifting": max_mu_drifting,
            "hs_nonunary": sorted(hs_nonunary),
            "hs_unary": sorted(hs_unary),
            "drifting_hs": sorted(drifting_hs),
        }

    # Explicit 4-regime witnesses in RLE1 over q=2 {2, 5}
    # 1. Drifting: u = 2^4 5^4 (K = +-3, h = 1, mu <= 1)
    # 2. Binary swapping: u = 2^4 5^5 (len 9: 2^4 swaps, 5^5 keeps -> h = 2, K = 0, mu <= 1)
    # 3. Synchronising mu=2: u = (2, 5) from (2, 3) -> IDLE -> (5, 1) -> (5, 1)
    # 4. Unary h=5: u = (5,) (h = 5, K = 0, mu = 1)
    idx2 = {nm: i for i, nm in enumerate(rle_len2.state_names)}
    regimes = {}
    for label, u, s_nm, t_nm, exp_mu, exp_h, exp_K in [
        ("drifting_mu1", (2,) * 4 + (5,) * 4, "IDLE", "PENDING", 1, 1, -3),
        ("drifting_mu0", (2,) * 4 + (5,) * 4, (5, 3), "PENDING", 0, 1, -3),
        ("binary_swap", (2,) * 4 + (5,) * 5, "IDLE", "PENDING", 0, 2, 0),
        ("sync_mu2", (2, 5), "IDLE", (2, 3), 2, 1, 0),
        ("unary_h5", (5,), "IDLE", (2, 1), 1, 5, 0),
    ]:
        fu, wu, mu, h, cw, _ = rle_len2.state_orbits(u)
        s, t = idx2[s_nm], idx2[t_nm]
        m_st = max(mu[s], mu[t])
        h_st = lcm(h[s], h[t])
        K_st = (h_st // h[t]) * cw[t] - (h_st // h[s]) * cw[s]
        assert (m_st, h_st, K_st) == (exp_mu, exp_h, exp_K), (label, m_st, h_st, K_st)
        regimes[label] = (u, m_st, h_st, K_st, len(set(fu)))

    # Random larger alphabets q=4, 8, 16 (and q=256 spot check)
    rng = Random(202612091)
    large_words = 0
    for alph in [
        (0, 1, 2, 5),
        (0, 1, 2, 3, 5, 9, 17, 255),
        tuple(range(16)),
    ]:
        fst = make_rle1_length_fst(alph)
        for _ in range(500):
            # Include both random and run-heavy words
            if rng.random() < 0.5:
                u = tuple(rng.choice(alph) for _ in range(rng.randrange(2, 30)))
            else:
                u = []
                for _ in range(rng.randrange(2, 6)):
                    c = rng.choice(alph)
                    u.extend([c] * rng.choice([1, 2, 3, 4, 5, 8, 9]))
                u = tuple(u)
            if len(set(u)) == 1:
                continue
            large_words += 1
            fu, wu, mu, h, cw, _ = fst.state_orbits(u)
            assert len(set(fu)) <= 2
            assert max(mu) <= 2
            assert set(h).issubset({1, 2})
            for s in range(fst.num_states):
                for t in range(fst.num_states):
                    h_st = lcm(h[s], h[t])
                    K_st = (h_st // h[t]) * cw[t] - (h_st // h[s]) * cw[s]
                    if K_st != 0:
                        assert max(mu[s], mu[t]) <= 1 and h_st == 1

    # Also test full byte alphabet q=256 (|Q_len| = 770) on 20 run-heavy words
    fst256 = make_rle1_length_fst(tuple(range(256)))
    assert fst256.num_states == 3 * 256 + 2 == 770
    q256_words = 0
    for _ in range(20):
        u = []
        for _ in range(rng.randrange(2, 6)):
            c = rng.randrange(256)
            u.extend([c] * rng.choice([1, 3, 4, 5, 9]))
        u = tuple(u)
        if len(set(u)) == 1:
            continue
        q256_words += 1
        fu, wu, mu, h, cw, _ = fst256.state_orbits(u)
        assert len(set(fu)) <= 2
        assert max(mu) <= 2
        assert set(h).issubset({1, 2})

    return {
        "exhaustive": stats,
        "regimes": regimes,
        "large_words": large_words,
        "q256_words": q256_words,
    }


# ============================================================================
# Check 3: Canonical Moore Quotient D_bar(M), Minimal Period, and RLE1 Rigidity
# ============================================================================

def brute_force_minimal_affine(fst, word, s, t):
    """Independent brute-force oracle for exact (tau_min, p_min, K_min)."""
    _, _, mu, h, _, _ = fst.state_orbits(word)
    ell = len(word)
    M_pre = max(mu[s], mu[t]) * ell
    P_max = lcm(h[s], h[t]) * ell
    # Generate enough increments to see full eventual periodicity
    total_len = M_pre + 3 * P_max
    u_stream = [word[i % ell] for i in range(total_len)]
    inc = fst.relative_increments(s, t, u_stream)

    # Minimal eventual period p_min divides P_max
    p_min = None
    for p in range(1, P_max + 1):
        if P_max % p != 0:
            continue
        if all(inc[j] == inc[j + p] for j in range(M_pre, M_pre + 2 * P_max - p)):
            p_min = p
            break
    assert p_min is not None
    # Minimal transient tau_min
    tau_min = M_pre
    while tau_min > 0 and inc[tau_min - 1] == inc[tau_min - 1 + p_min]:
        tau_min -= 1
    K_min = sum(inc[tau_min:tau_min + p_min])
    return tau_min, p_min, K_min, inc


def rle1_distinguishing_word(alphabet, s1, t1, s2, t2):
    """Constructive length-<=5 distinguishing word for any distinct off-diagonal
    pairs (s1, t1) != (s2, t2) in minimal-length RLE1 over `alphabet` (|A| >= 2).
    """
    assert s1 != t1 and s2 != t2 and (s1, t1) != (s2, t2)
    # Pick a fixed witness byte x_star != 1 (exists since |A| >= 2)
    x_star = next(c for c in alphabet if c != 1)
    # Helper: simulate length-state RLE1 relative increment stream on word
    def stream(s, t, w):
        out = []
        cs, ct = s, t
        for a in w:
            ws = a if cs == "PENDING" else 1
            wt = a if ct == "PENDING" else 1
            out.append(wt - ws)
            # advance
            def step(st, ch):
                if st == "PENDING":
                    return "IDLE"
                if st == "IDLE":
                    return (ch, 1)
                c, k = st
                if ch == c:
                    return "PENDING" if k == 3 else (c, k + 1)
                return (ch, 1)
            cs = step(cs, a)
            ct = step(ct, a)
        return tuple(out)

    # Exact orthogonal indicator probes of length <= 4:
    # pi(PENDING) = (x_star,), pi((c, 4-m)) = c^m x_star for m in {1, 2, 3}.
    probes = [(x_star,)]
    for c in alphabet:
        for m in (1, 2, 3):
            probes.append((c,) * m + (x_star,))
    for w in probes:
        if stream(s1, t1, w) != stream(s2, t2, w):
            return w
    raise AssertionError(f"No <=4 probe separated {(s1, t1)} vs {(s2, t2)}")


def check_moore_quotient_and_minimal_period():
    rng = Random(202612092)
    triples_verified = 0
    strict_period_drops = 0
    strict_transient_drops = 0

    for _ in range(150):
        q = rng.randrange(3, 8)
        a_sz = rng.randrange(2, 4)
        alphabet = tuple(range(a_sz))
        delta = [[rng.randrange(q) for _ in range(a_sz)] for _ in range(q)]
        weight = [[rng.randrange(-2, 4) for _ in range(a_sz)] for _ in range(q)]
        fst = WeightedFST(alphabet, delta, weight)
        qdata = build_relative_increment_moore_quotient(fst)

        for _ in range(5):
            ell = rng.randrange(1, 6)
            u = tuple(rng.randrange(a_sz) for _ in range(ell))
            _, _, mu, h, _, _ = fst.state_orbits(u)
            for _ in range(5):
                s = rng.randrange(q)
                t = rng.randrange(q)
                tau_q, p_q, K_q, T_pref, C_cyc, mu_q, h_q = minimal_affine_params_via_quotient(
                    fst, qdata, u, s, t
                )
                tau_b, p_b, K_b, inc = brute_force_minimal_affine(fst, u, s, t)
                assert (tau_q, p_q, K_q) == (tau_b, p_b, K_b)
                # Verify exact offset reconstruction on every cut up to tau_q + 3*p_q
                D = 0
                for j in range(tau_q + 3 * p_q + 1):
                    assert eval_minimal_affine(tau_q, p_q, K_q, T_pref, C_cyc, j) == D
                    if j < len(inc):
                        D += inc[j]
                if p_q < lcm(h[s], h[t]) * ell:
                    strict_period_drops += 1
                if tau_q < max(mu[s], mu[t]) * ell:
                    strict_transient_drops += 1
                triples_verified += 1

    # Witness 1: Coprime-cycle collapse: h*ell = a*b*ell = Theta(|Q|^2 * ell), yet p_min = 1, tau_min = 0!
    coprime_witnesses = []
    for a, b in [(2, 3), (3, 4), (3, 7), (4, 9)]:
        q = a + b + 2
        delta = [[0] for _ in range(q)]
        for i in range(a):
            delta[i][0] = (i + 1) % a
        for i in range(b):
            delta[a + i][0] = a + ((i + 1) % b)
        delta[a + b][0] = 0
        delta[a + b + 1][0] = a
        # Constant cycle-dependent weights (1 on cycle A and its tail, 3 on cycle B and its tail)
        # -> every pair (s in A-component, t in B-component) emits relative weight +2 identically!
        weight = [[1 if (i < a or i == a + b) else 3] for i in range(q)]
        fst = WeightedFST((0,), delta, weight)
        _, _, mu, h, _, _ = fst.state_orbits((0,))
        qdata = build_relative_increment_moore_quotient(fst)
        tau_q, p_q, K_q, _, _, mu_q, h_q = minimal_affine_params_via_quotient(
            fst, qdata, (0,), a + b, a + b + 1
        )
        assert max(mu[a + b], mu[a + b + 1]) == 1
        assert lcm(h[a + b], h[a + b + 1]) == a * b
        assert (tau_q, p_q, K_q) == (0, 1, 2)
        coprime_witnesses.append((q, a * b, p_q, qdata[1]))

    # Witness 2: Sub-lap primitive-word collapse: primitive u = (0, 1, 0, 2) (ell=4) with p_min = 2 < ell!
    # 2-state FST where a=0 has diff +1, a=1 has diff +3, a=2 has diff +3 (stays fixed):
    # u = (0, 1, 0, 2) is primitive of length 4, yet Delta(u) = (1, 3, 1, 3) has p_min = 2!
    fst_sub = WeightedFST((0, 1, 2), [[0, 0, 0], [1, 1, 1]], [[0, 0, 0], [1, 3, 3]])
    qdata_sub = build_relative_increment_moore_quotient(fst_sub)
    tau_sub, p_sub, K_sub, _, _, _, _ = minimal_affine_params_via_quotient(
        fst_sub, qdata_sub, (0, 1, 0, 2), 0, 1
    )
    assert (tau_sub, p_sub, K_sub) == (0, 2, 4)

    # Witness 2b: RLE1 strict transient drop: on u = 2^4 5^4 from (IDLE, PENDING),
    # state-orbit preperiod is mu_state = 1 (mu_state * ell = 8), yet tau_min = 0!
    rle_tmp = make_rle1_length_fst((2, 5))
    qdata_rle = build_relative_increment_moore_quotient(rle_tmp)
    u_rle = (2,) * 4 + (5,) * 4
    _, _, mu_rle, _, _, _ = rle_tmp.state_orbits(u_rle)
    idx_rle = {nm: i for i, nm in enumerate(rle_tmp.state_names)}
    tau_rle, p_rle, K_rle, _, _, mu_q_rle, h_q_rle = minimal_affine_params_via_quotient(
        rle_tmp, qdata_rle, u_rle, idx_rle["IDLE"], idx_rle["PENDING"]
    )
    assert max(mu_rle[idx_rle["IDLE"]], mu_rle[idx_rle["PENDING"]]) == 1
    assert (mu_q_rle, h_q_rle) == (1, 1)
    assert (tau_rle, p_rle, K_rle) == (0, 8, -3)

    # Witness 3: Linear quotient collapse |D_bar(M)| = 2|Q| - 1 for minimal weighted FST
    linear_collapse = []
    for q in (3, 5, 8, 12):
        # Single-letter FST where state i stays at i and emits weight i:
        # Minimal (all states distinct weights), yet (i, j) ~_Delta (i', j') iff j - i == j' - i'
        fst_lin = WeightedFST((0,), [[i] for i in range(q)], [[i] for i in range(q)])
        _, ncls, _, _ = build_relative_increment_moore_quotient(fst_lin)
        assert ncls == 2 * q - 1
        linear_collapse.append((q, ncls))

    # Witness 4: Exact RLE1 quotient rigidity |D_bar(RLE1_q)| = 9q^2 + 9q + 3 (both 3q+2 and 4q+1 models)
    rle1_quotients = []
    for alph in [(2, 5), (0, 1), (1, 2), (2, 5, 9), (0, 1, 2), (2, 5, 9, 17), (0, 1, 2, 3, 4), (2, 3, 5, 7, 11, 13)]:
        q = len(alph)
        expected = 9 * q * q + 9 * q + 3
        fst_len = make_rle1_length_fst(alph)
        part_l, ncls_l, _, _ = build_relative_increment_moore_quotient(fst_len)
        assert ncls_l == expected, (alph, ncls_l, expected)
        # Verify all diagonal pairs collapse to one sink class and no off-diagonal pair merges
        diag_classes = {part_l[(i, i)] for i in range(fst_len.num_states)}
        assert len(diag_classes) == 1
        off_diag_classes = [part_l[(i, j)] for i in range(fst_len.num_states) for j in range(fst_len.num_states) if i != j]
        assert len(set(off_diag_classes)) == len(off_diag_classes)
        assert next(iter(diag_classes)) not in set(off_diag_classes)

        byte_ncls = None
        if q <= 4:
            fst_byte = make_rle1_byte_fst(alph)
            _, byte_ncls, _, _ = build_relative_increment_moore_quotient(fst_byte)
            assert byte_ncls == expected
        rle1_quotients.append((q, alph, ncls_l, byte_ncls))

    # Exhaustive constructive distinguishing-word check for ALL pairs of off-diagonal pairs in RLE1 (q=2, 3, 4)
    pairs_separated = 0
    max_probe_len = 0
    for alph in [(0, 1), (2, 5), (0, 1, 2), (2, 5, 9), (0, 1, 2, 3)]:
        states = ["IDLE", "PENDING"] + [(c, k) for c in alph for k in (1, 2, 3)]
        off = [(s, t) for s in states for t in states if s != t]
        for i in range(len(off)):
            s1, t1 = off[i]
            for j in range(i + 1, len(off)):
                s2, t2 = off[j]
                w = rle1_distinguishing_word(alph, s1, t1, s2, t2)
                assert len(w) <= 5
                max_probe_len = max(max_probe_len, len(w))
                pairs_separated += 1

    return {
        "triples_verified": triples_verified,
        "strict_period_drops": strict_period_drops,
        "strict_transient_drops": strict_transient_drops,
        "coprime_witnesses": coprime_witnesses,
        "sublap_witness": (tau_sub, p_sub, K_sub),
        "linear_collapse": linear_collapse,
        "rle1_quotients": rle1_quotients,
        "pairs_separated": pairs_separated,
        "max_probe_len": max_probe_len,
    }


# ============================================================================
# Check 4: Greedy Optimal Bounded-Period Covering, Min-Word DP & Tradeoffs
# ============================================================================

def max_period_reach(delta, start, P):
    """Return (best_end, best_period) reachable from `start` with zero-transient period <= P.

    If multiple periods attain best_end, tie-break by smallest period p.
    """
    L = len(delta)
    best_end = start
    best_p = 1
    max_p = min(P, L - start)
    for p in range(1, max_p + 1):
        end = start + p
        while end < L and delta[end] == delta[end - p]:
            end += 1
        if end > best_end:
            best_end = end
            best_p = p
    return best_end, best_p


def greedy_min_segments(delta, P):
    """Exact optimal zero-transient period-<=P cover minimizing segment count."""
    L = len(delta)
    if L == 0:
        return []
    segs = []
    pos = 0
    while pos < L:
        end, p = max_period_reach(delta, pos, P)
        segs.append((pos, end, p))
        pos = end
    return segs


def exact_dp_min_segments(delta, P):
    """Independent O(L * P + L^2) DP oracle minimizing segment count."""
    L = len(delta)
    INF = 10 ** 9
    dp = [INF] * (L + 1)
    dp[L] = 0
    for i in range(L - 1, -1, -1):
        max_p = min(P, L - i)
        best = INF
        for p in range(1, max_p + 1):
            end = i + p
            while end < L and delta[end] == delta[end - p]:
                end += 1
            # Any cut e in (i, end] is valid for period p
            for e in range(i + 1, end + 1):
                if dp[e] + 1 < best:
                    best = dp[e] + 1
        dp[i] = best
    return dp[0]


def exact_dp_min_words(delta, P, hdr_cost=4):
    """Exact DP minimizing total words sum(hdr_cost + p_i) over zero-transient period-<=P covers."""
    L = len(delta)
    INF = 10 ** 9
    dp = [INF] * (L + 1)
    choice = [None] * L
    dp[L] = 0
    for i in range(L - 1, -1, -1):
        max_p = min(P, L - i)
        best = INF
        best_c = None
        for p in range(1, max_p + 1):
            end = i + p
            while end < L and delta[end] == delta[end - p]:
                end += 1
            cost_seg = hdr_cost + p
            for e in range(i + 1, end + 1):
                cand = cost_seg + dp[e]
                if cand < best:
                    best = cand
                    best_c = (e, p)
        dp[i] = best
        choice[i] = best_c
    segs = []
    pos = 0
    while pos < L:
        e, p = choice[pos]
        segs.append((pos, e, p))
        pos = e
    return dp[0], segs


def verify_affine_cover_reconstruction(delta, segs, D0=0):
    """Build explicit affine records (start, end, base, p, K, C) and verify every cut via predecessor."""
    # Ground truth offsets
    D = [D0]
    for x in delta:
        D.append(D[-1] + x)
    L = len(delta)

    records = []
    starts = []
    for lo, hi, p in segs:
        eff_p = min(p, hi - lo)
        block = delta[lo:lo + eff_p]
        K = sum(block)
        C = [0]
        for x in block[:-1]:
            C.append(C[-1] + x)
        # Verify periodicity holds throughout [lo, hi)
        for t in range(lo, hi - eff_p):
            assert delta[t + eff_p] == delta[t]
        records.append((lo, hi, D[lo], eff_p, K, C))
        starts.append(lo)

    # Query every cut j in 0..L
    for j in range(L + 1):
        if j == L and L > 0:
            # Final endpoint evaluated from last segment
            idx = len(records) - 1
        else:
            idx = bisect_right(starts, j) - 1
        lo, hi, base, p, K, C = records[idx]
        rel = j - lo
        val = base + (rel // p) * K + C[rel % p]
        assert val == D[j], (j, val, D[j])
    return records


def build_chain_covering_stats(text, P_list=(1, 5, 8, 12), hdr_cost=4):
    """Build RLE1 forward chains on `text` and compare optimal covers vs r-1+2H and r+rho."""
    sa, rank, _, r = suffix_array_and_bwt(text)
    chains = vertex_forward_chains(text, sa, rank, r)
    _, offsets = direct_rle1_trace(text)
    H = count_homopolymers_ge4(text)

    res = {"n": len(text), "r": r, "H": H, "r_minus_1_plus_2H": (r - 1) + 2 * H}
    for P in P_list:
        total_greedy_segs = 0
        total_greedy_words = 0
        total_dp_segs = 0
        total_dp_words = 0
        # Build global Model A predecessor table across all chains to verify every p in [0..n]\SA[n]
        global_starts = []
        global_records = {}
        for ch in chains:
            if len(ch) == 1:
                p0, q0 = ch[0]
                total_greedy_segs += 1
                total_greedy_words += hdr_cost
                total_dp_segs += 1
                total_dp_words += hdr_cost
                global_starts.append(p0)
                global_records[p0] = (p0, q0, 1, offsets[q0] - offsets[p0], 1, 0, [0])
                continue
            delta = [
                (offsets[q2] - offsets[p2]) - (offsets[q1] - offsets[p1])
                for (p1, q1), (p2, q2) in zip(ch, ch[1:])
            ]
            g_segs = greedy_min_segments(delta, P)
            recs = verify_affine_cover_reconstruction(delta, g_segs, D0=offsets[ch[0][1]] - offsets[ch[0][0]])
            total_greedy_segs += len(g_segs)
            total_greedy_words += sum(hdr_cost + p for _, _, p in g_segs)

            dp_w, dp_segs = exact_dp_min_words(delta, P, hdr_cost=hdr_cost)
            verify_affine_cover_reconstruction(delta, dp_segs, D0=offsets[ch[0][1]] - offsets[ch[0][0]])
            total_dp_segs += len(dp_segs)
            total_dp_words += dp_w

            # Register greedy segments into global Model A index (note: last vertex of chain is covered by last seg)
            for idx_r, (lo, hi, base, p_eff, K, C) in enumerate(recs):
                p0, q0 = ch[lo]
                seg_len = (hi - lo) + (1 if idx_r == len(recs) - 1 else 0)
                global_starts.append(p0)
                global_records[p0] = (p0, q0, seg_len, base, p_eff, K, C)

        # Verify Model A predecessor query on EVERY adjacent SA pair
        global_starts.sort()
        assert len(global_starts) == total_greedy_segs
        for i in range(len(text)):
            p, q = sa[i], sa[i + 1]
            idx = bisect_right(global_starts, p) - 1
            p0, q0, seg_len, base, p_eff, K, C = global_records[global_starts[idx]]
            j = p - p0
            assert 0 <= j < seg_len
            assert q0 + j == q
            val = base + (j // p_eff) * K + C[j % p_eff]
            assert val == offsets[q] - offsets[p]

        res[f"P={P}"] = (total_greedy_segs, total_greedy_words, total_dp_segs, total_dp_words)
    return res


def check_optimal_affine_cover_and_tradeoffs():
    rng = Random(202612093)
    # 1. Exhaustive/random greedy == exact DP segment count across 1,500 sequences
    seqs_checked = 0
    for _ in range(1500):
        L = rng.randrange(1, 55)
        alph = rng.choice([2, 3, 4])
        if rng.random() < 0.5:
            delta = [rng.randrange(alph) for _ in range(L)]
        else:
            # Periodic chunks with perturbations
            delta = []
            while len(delta) < L:
                p = rng.randrange(1, 7)
                blk = [rng.randrange(alph) for _ in range(p)]
                reps = rng.randrange(1, 5)
                delta.extend(blk * reps)
            delta = delta[:L]
        P = rng.choice([1, 2, 4, 5, 8, 12])
        g_segs = greedy_min_segments(delta, P)
        dp_cnt = exact_dp_min_segments(delta, P)
        assert len(g_segs) == dp_cnt
        verify_affine_cover_reconstruction(delta, g_segs)
        dp_w, dp_segs = exact_dp_min_words(delta, P, hdr_cost=4)
        verify_affine_cover_reconstruction(delta, dp_segs)
        assert dp_w <= sum(4 + p for _, _, p in g_segs)
        seqs_checked += 1

    # 2. Explicit Greedy vs Min-Word DP Separation: Delta = 0^k 1 0^k
    # Greedy picks 1 segment of period k+1 (cost hdr_cost + k + 1);
    # 3-segment split costs 3*(hdr_cost + 1). Tie at k = 2*hdr_cost + 2; strict savings for k > 2*hdr_cost + 2.
    sep_witnesses = []
    hdr_cost = 4
    delta_tie = [0] * 10 + [1] + [0] * 10
    dp_tie, _ = exact_dp_min_words(delta_tie, 12, hdr_cost=hdr_cost)
    assert dp_tie == 3 * (hdr_cost + 1) == hdr_cost + 10 + 1
    for k in (12, 20, 40):
        delta = [0] * k + [1] + [0] * k
        P = k + 2
        g_segs = greedy_min_segments(delta, P)
        g_words = sum(hdr_cost + p for _, _, p in g_segs)
        dp_words, dp_segs = exact_dp_min_words(delta, P, hdr_cost=hdr_cost)
        assert len(g_segs) == 1 and g_segs[0] == (0, 2 * k + 1, k + 1)
        assert g_words == hdr_cost + k + 1
        assert len(dp_segs) == 3 and dp_words == 3 * (hdr_cost + 1)
        assert dp_words < g_words
        verify_affine_cover_reconstruction(delta, g_segs)
        verify_affine_cover_reconstruction(delta, dp_segs)
        sep_witnesses.append((k, len(g_segs), g_words, len(dp_segs), dp_words))

    # 3. RLE1 BWT chain benchmarks:
    # (a) Drifting periodic family 7^4 (2^4 5^4)^k 1 (2^4 5^4)^k ($ < 1 < 2 < 5 < 7)
    # Separator 1 < 2 keeps the two copies adjacent across the entire 8k-byte drifting chain!
    drift_rows = []
    u = [2] * 4 + [5] * 4
    for k in (4, 8, 16):
        text = [7] * 4 + u * k + [1] + u * k
        st = build_chain_covering_stats(text, P_list=(1, 5, 8))
        drift_rows.append((k, st["r"], st["H"], st["r_minus_1_plus_2H"], st["P=5"][0], st["P=8"][0], st["P=8"][1]))

    # Assert sharp phase transition at P = 8: P=5 grows linearly in k while P=8 collapses to r - 1 (invariant in k)
    assert drift_rows[0][4] < drift_rows[1][4] < drift_rows[2][4]
    assert drift_rows[0][5] == drift_rows[1][5] == drift_rows[2][5] == drift_rows[0][1] - 1
    assert drift_rows[0][6] == drift_rows[1][6] == drift_rows[2][6]
    assert drift_rows[2][3] > 3 * drift_rows[0][3]

    # (b) Multi-stretch keep/swap/merge RLE1 chain (unbroken across all 4 stretches via separator 1)
    k = 6
    bridge_text = (
        [7] * 4
        + u * k + [6] * 5   # keep
        + u * k + [6] * 4   # swap
        + u * k + [6]       # merge (synchronises!)
        + u * k
    )
    multi_text = bridge_text + [1] + bridge_text[4:]
    multi_stats = build_chain_covering_stats(multi_text, P_list=(1, 5, 8, 12))
    multi_rho = count_kk_runs(multi_text)

    # (c) 200 seeded random/run-heavy RLE1 texts verified end-to-end via Model A predecessor queries
    seeded_texts = 0
    for _ in range(200):
        alph = [0, 1, 2, 5]
        text = []
        while len(text) < 40:
            c = rng.choice(alph)
            text.extend([c] * rng.choice([1, 1, 2, 3, 4, 5, 6]))
        text = text[:rng.randrange(15, 45)]
        build_chain_covering_stats(text, P_list=(5, 8))
        seeded_texts += 1

    return {
        "seqs_checked": seqs_checked,
        "sep_witnesses": sep_witnesses,
        "drift_rows": drift_rows,
        "multi_stats": multi_stats,
        "multi_rho": multi_rho,
        "seeded_texts": seeded_texts,
    }


# ============================================================================
# Check 5: Entry-Phase Multiplicity & RLE1 Eventual-Tail 3-Profile Collapse
# ============================================================================

def check_entry_phase_multiplicity_and_tail_collapse():
    # For RLE1 on non-unary u, check across ALL entering pairs (s, t) and ALL phases phi in 0..ell-1
    # that eventual periodic tails (aligned to phase 0 of u) collapse to at most 3 distinct profiles
    # {zero, +profile, -profile} (up to 1-lap phase shift for h=2 swap words).
    checked_words = []
    for alph, u in [
        ((2, 5), (2,) * 4 + (5,) * 4),              # drifting (K = +-3, h = 1)
        ((2, 5), (2,) * 4 + (5,) * 5),              # binary swap (K = 0, h = 2)
        ((2, 5, 9), (2,) * 4 + (5,) * 4 + (9,) * 4),# 3-run swap (K = 0, h = 2)
        ((2, 5, 9), (2,) * 4 + (5,) * 4 + (9,) * 5),# 3-run drifting (K = +-3, h = 1)
        ((2, 5), (2, 5, 2, 2, 5)),                  # synchronising (rank 1 on im)
    ]:
        fst = make_rle1_length_fst(alph)
        ell = len(u)
        qdata = build_relative_increment_moore_quotient(fst)
        # Collect distinct eventual phase-0-aligned 2*ell-step increment profiles
        eventual_profiles = set()
        first_lap_profiles = set()
        for phi in range(ell):
            u_rot = u[phi:] + u[:phi]
            for s in range(fst.num_states):
                for t in range(fst.num_states):
                    # First partial lap u[phi..ell-1]
                    rem = u[phi:]
                    first_lap_profiles.add((phi, tuple(fst.relative_increments(s, t, rem))))
                    # Advance to phase 0 of u, then 2 full laps (past mu <= 2)
                    s1, _ = fst.run_word(s, rem + u + u)
                    t1, _ = fst.run_word(t, rem + u + u)
                    # Record next 2 laps (covers both h=1 and h=2)
                    tail = tuple(fst.relative_increments(s1, t1, u + u))
                    eventual_profiles.add(tail)
        assert len(eventual_profiles) <= 3, (u, len(eventual_profiles))
        # Verify zero profile is always present and any nonzero profiles come in +- pairs
        zero = (0,) * (2 * ell)
        assert zero in eventual_profiles
        nonzeros = eventual_profiles - {zero}
        for prof in nonzeros:
            neg = tuple(-x for x in prof)
            assert neg in nonzeros
        checked_words.append((u, ell, len(eventual_profiles), len(first_lap_profiles)))

    # Concrete multi-crossing RLE1 text where multiple forward chains enter u = 2^4 5^4
    # at different phases and entering pairs, producing distinct partial-lap transients yet
    # collapsing to <= 3 eventual periodic tail profiles.
    u = [2] * 4 + [5] * 4
    # Build text with multiple occurrences of u^4 preceded by distinct contexts (3, 7^4, 5^4 5^2, 2^4)
    text = (
        [3] + u * 4
        + [7] * 4 + u * 4
        + [8] + [5] * 6 + u * 3
        + [9] + [2] * 4 + [5] * 4 + u * 3
    )
    sa, rank, _, r = suffix_array_and_bwt(text)
    chains = vertex_forward_chains(text, sa, rank, r)
    states, offsets = direct_rle1_trace(text)
    # Verify exact RLE1 reconstruction of all chains at P=8
    st = build_chain_covering_stats(text, P_list=(5, 8))
    return {
        "checked_words": checked_words,
        "multi_crossing_text_stats": (len(text), r, st["H"], st["r_minus_1_plus_2H"], st["P=8"]),
    }


def main():
    r1 = check_rank_bounded_collapse_and_trichotomy()
    print(f"[Check 1 PASS] Rank-bounded collapse & rank-2 trichotomy: "
          f"{r1['total_triples']} triples ({r1['same_cycle_triples']} same-cycle K=0, "
          f"{r1['rank2_triples']} rank-<=2); mu-tight={r1['mu_tight']}; h-tight={r1['h_tight']}")

    r2 = check_rle1_exact_period_collapse()
    print(f"[Check 2 PASS] RLE1 exact collapse: "
          f"q=2 ({r2['exhaustive']['q=2 {2,5}']['words']} words L<=11), "
          f"q=3 ({r2['exhaustive']['q=3 {2,5,9}']['words']} words L<=7), "
          f"{r2['large_words']} random q=4,8,16 + {r2['q256_words']} q=256 words; "
          f"mu<=2 (sharp at u=(2,5)), h in {{1,2,5}}, K!=0 => (mu<=1, h=1)")

    r3 = check_moore_quotient_and_minimal_period()
    print(f"[Check 3 PASS] Moore quotient & minimal affine params: "
          f"{r3['triples_verified']} triples (strict period drops={r3['strict_period_drops']}, "
          f"transient drops={r3['strict_transient_drops']}); "
          f"coprime collapse={r3['coprime_witnesses']}; sub-lap={r3['sublap_witness']}; "
          f"linear collapse={r3['linear_collapse']}; "
          f"RLE1 rigidity (q,|D_bar|)={[(q, n) for q, _, n, _ in r3['rle1_quotients']]}; "
          f"{r3['pairs_separated']} off-diagonal pair-pairs separated (max probe len={r3['max_probe_len']})")

    r4 = check_optimal_affine_cover_and_tradeoffs()
    print(f"[Check 4 PASS] Optimal affine coverings & tradeoffs: "
          f"{r4['seqs_checked']} sequences (greedy == DP segment count, 0 errors); "
          f"min-word separation={r4['sep_witnesses']}; "
          f"RLE1 drift family (k,r,H,r-1+2H,S_5,S_8,W_8)={r4['drift_rows']}; "
          f"multi-bridge (r={r4['multi_stats']['r']}, H={r4['multi_stats']['H']}, "
          f"rho={r4['multi_rho']}, P=8->{r4['multi_stats']['P=8']}); "
          f"{r4['seeded_texts']} seeded RLE1 texts verified end-to-end")

    r5 = check_entry_phase_multiplicity_and_tail_collapse()
    print(f"[Check 5 PASS] Entry-phase multiplicity & RLE1 3-profile tail collapse: "
          f"words(ell,tails,first_laps)={[(ell, nt, nf) for _, ell, nt, nf in r5['checked_words']]}; "
          f"multi-crossing text={r5['multi_crossing_text_stats']}")

    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
