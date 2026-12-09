#!/usr/bin/env python3
"""Standalone deterministic verifier for:
  library/laws/wfst-skip-monoid-and-rank-obstruction.md

Zero external dependencies (Python 3.10+ standard library only).

Suites:
  1. Stepwise-agreement partition monoid (f_u, Pi_u): homomorphism law,
     interior-cut exactness, |Q|-1 periodic stabilisation + tightness +
     separation from Theta(|Q|^2) pair-orbit period, rank-1 syntactic collapse,
     cancelling-disagreement separation Pi_u < Sigma_u, and RLE1
     non-composability witness for (f_u, Sigma_u).
  2. Grammar-guided disagreement discovery via (f_X, Pi_X)-annotated balanced
     SLPs: exactness and O(1 + k * H_G) node-visit bound.
  3. Exact RLE1 stepwise-agreement partition classification: exact BFS closure
     verifying local 5-case counts (4 for b != 1, 6 for b = 1, 9 in union) and
     global (3q+2)-state minimal-length counts (1 for {1}, 3q+2 if 1 not in A,
     3q+3 if 1 in A and q >= 2).
  4. Same-topology two-loop RLE1 obstruction T(B) = W(B) # x^4 W(B) $:
     identical SA/BWT/LF/pair-states across order-preserving byte maps
     (2,3,4,5,6,7) vs (2,3,4,6,7,8), universal affine-plus-potential law
     8*(D1(j)-D1(0)) = j + h(v_j) - h(v_0) on all interior cuts, exact
     D2(16j) - D2(0) = 2j + #_V(B[0..j)), and full 2^k bijectivity (k <= 6).
  5. Pre-inversion RLE1 cut acquisition: exact count-byte recurrence
     C_t = A_t and not (C_{t-1} or ... or C_{t-4}), BWT backward-search
     disjoint candidate-chain greedy resolution (including count bytes 0 and 1),
     and worst-case O(H) endpoint-marking phase sweep against direct RLE1.
"""

from collections import deque
from itertools import groupby, product
from random import Random


# ---------------------------------------------------------------------------
# Partition utilities
# ---------------------------------------------------------------------------

def canon_partition(n_states, labels):
    """Return canonical tuple of sorted blocks partitioning 0..n_states-1."""
    groups = {}
    for i, val in enumerate(labels):
        groups.setdefault(val, []).append(i)
    return tuple(sorted(tuple(g) for g in groups.values()))


def partition_block_ids(n_states, part):
    ids = [0] * n_states
    for bi, blk in enumerate(part):
        for s in blk:
            ids[s] = bi
    return ids


def meet_partition(n_states, p1, p2):
    id1 = partition_block_ids(n_states, p1)
    id2 = partition_block_ids(n_states, p2)
    return canon_partition(n_states, [(id1[i], id2[i]) for i in range(n_states)])


def pullback_partition(n_states, f_map, part):
    idp = partition_block_ids(n_states, part)
    return canon_partition(n_states, [idp[f_map[i]] for i in range(n_states)])


def compose_action(n_states, act1, act2):
    """Monoid product (f_u, Pi_u) * (f_v, Pi_v) = (f_v o f_u, Pi_u /\\ f_u^{-1}(Pi_v))."""
    f1, pi1 = act1
    f2, pi2 = act2
    f12 = tuple(f2[f1[i]] for i in range(n_states))
    pi12 = meet_partition(n_states, pi1, pullback_partition(n_states, f1, pi2))
    return f12, pi12


def word_action_direct(n_states, trans, weight, word):
    """Compute (f_u, Pi_u) and (Sigma_u, total_weights) directly by simulation."""
    f = list(range(n_states))
    traces = [[] for _ in range(n_states)]
    totals = [0] * n_states
    for a in word:
        ta = trans[a]
        wa = weight[a]
        for s in range(n_states):
            cur = f[s]
            w = wa[cur]
            traces[s].append(w)
            totals[s] += w
            f[s] = ta[cur]
    pi = canon_partition(n_states, [tuple(tr) for tr in traces])
    sigma = canon_partition(n_states, totals)
    return (tuple(f), pi), (sigma, tuple(totals))


def word_action_hom(n_states, letter_actions, word):
    """Compute (f_u, Pi_u) by left-to-right monoid composition."""
    acc = (tuple(range(n_states)), (tuple(range(n_states)),))
    for a in word:
        acc = compose_action(n_states, acc, letter_actions[a])
    return acc


# ---------------------------------------------------------------------------
# RLE1 models (minimal (3q+2)-state length transducer & direct byte decoder)
# ---------------------------------------------------------------------------

def build_rle1_len_transducer(alphabet):
    """Construct minimal (3q+2)-state length transducer for bzip2 RLE1.
    States:
      0 = 'idle'
      1 = 'pending' (all (c, 4) merged)
      2..3q+1 = (a, k) for a in alphabet, k in (1, 2, 3)
    """
    states = ['idle', 'pending'] + [(a, k) for a in alphabet for k in (1, 2, 3)]
    idx = {s: i for i, s in enumerate(states)}
    n = len(states)
    trans = {}
    weight = {}
    letter_actions = {}
    for a in alphabet:
        t = [0] * n
        w = [0] * n
        for s, i in idx.items():
            if s == 'pending':
                t[i] = idx['idle']
                w[i] = a
            elif s == 'idle':
                t[i] = idx[(a, 1)]
                w[i] = 1
            else:
                b, k = s
                w[i] = 1
                if b == a:
                    t[i] = idx['pending'] if k == 3 else idx[(a, k + 1)]
                else:
                    t[i] = idx[(a, 1)]
        trans[a] = tuple(t)
        weight[a] = tuple(w)
        letter_actions[a] = (trans[a], canon_partition(n, weight[a]))
    return states, idx, trans, weight, letter_actions


def direct_rle1_decode(text):
    """Direct byte-by-byte RLE1 length decoder.
    Returns (states_at_cuts, offsets_at_cuts, is_count_byte) where
    states_at_cuts and offsets_at_cuts have length len(text) + 1.
    """
    states = []
    offsets = [0]
    is_count = []
    prev, streak = -1, 0
    for x in text:
        states.append((prev, streak))
        if streak == 4:
            is_count.append(True)
            w = x
            prev, streak = -1, 0
        else:
            is_count.append(False)
            w = 1
            streak = streak + 1 if x == prev else 1
            prev = x
        offsets.append(offsets[-1] + w)
    states.append((prev, streak))
    return states, offsets, is_count


def rle1_canonical_encode(raw):
    """Canonical bzip2 RLE1 encoder (max chunk 4 + 255 = 259 identical bytes)."""
    out = []
    for val, grp in groupby(raw):
        rem = len(list(grp))
        while rem > 0:
            chunk = min(rem, 259)
            out.extend([val] * min(chunk, 4))
            if chunk >= 4:
                out.append(chunk - 4)
            rem -= chunk
    return tuple(out)


def rle1_decode_bytes(text):
    """Decode an RLE1 stream into (decoded_bytes, final_state)."""
    out = []
    prev, streak = -1, 0
    for x in text:
        if streak == 4:
            out.extend([prev] * x)
            prev, streak = -1, 0
        else:
            out.append(x)
            streak = streak + 1 if x == prev else 1
            prev = x
    return tuple(out), (prev, streak)


# ---------------------------------------------------------------------------
# Suite 1: Stepwise-agreement partition monoid, stabilisation & separations
# ---------------------------------------------------------------------------

def suite_1_stepwise_monoid_and_stabilisation():
    rng = Random(20261209)
    hom_checks = 0
    cut_checks = 0
    stab_checks = 0
    max_observed_mstar = 0

    for _ in range(500):
        q = rng.randrange(2, 9)
        alpha = rng.randrange(2, 5)
        trans = [tuple(rng.randrange(q) for _ in range(q)) for _ in range(alpha)]
        weight = [tuple(rng.randrange(5) for _ in range(q)) for _ in range(alpha)]
        letter_actions = [
            (trans[a], canon_partition(q, weight[a])) for a in range(alpha)
        ]

        # Test homomorphism & associativity on u, v, w
        u = [rng.randrange(alpha) for _ in range(rng.randrange(0, 8))]
        v = [rng.randrange(alpha) for _ in range(rng.randrange(0, 8))]
        w_word = [rng.randrange(alpha) for _ in range(rng.randrange(0, 6))]
        au = word_action_hom(q, letter_actions, u)
        av = word_action_hom(q, letter_actions, v)
        aw = word_action_hom(q, letter_actions, w_word)
        auv_hom = compose_action(q, au, av)
        auv_dir, (sig_uv, _) = word_action_direct(q, trans, weight, u + v)
        assert auv_hom == auv_dir
        assert compose_action(q, auv_hom, aw) == compose_action(
            q, au, compose_action(q, av, aw)
        )
        # Verify Pi_{uv} refines Sigma_{uv}
        assert meet_partition(q, auv_hom[1], sig_uv) == auv_hom[1]
        hom_checks += 1

        # Verify exact interior-cut certification on uv
        uv = u + v
        ids = partition_block_ids(q, auv_hom[1])
        for s in range(q):
            for t in range(s + 1, q):
                cs, ct = s, t
                diff = 0
                all_zero = True
                for a in uv:
                    diff += weight[a][ct] - weight[a][cs]
                    cs, ct = trans[a][cs], trans[a][ct]
                    if diff != 0:
                        all_zero = False
                    cut_checks += 1
                assert (ids[s] == ids[t]) == all_zero

        # Test |Q|-1 periodic stabilisation on nonempty word p
        p = [rng.randrange(alpha) for _ in range(rng.randrange(1, 5))]
        ap = word_action_hom(q, letter_actions, p)
        cur = (tuple(range(q)), (tuple(range(q)),))
        pis = [cur[1]]
        mstar = None
        for k in range(1, q + 4):
            cur = compose_action(q, cur, ap)
            pis.append(cur[1])
            if mstar is None and pis[k] == pis[k - 1]:
                mstar = k - 1
        assert mstar is not None and mstar <= q - 1
        max_observed_mstar = max(max_observed_mstar, mstar)
        for k in range(mstar, len(pis)):
            assert pis[k] == pis[mstar]
        stab_checks += 1

    # Tightness of m*(u) = |Q| - 1: delay chain 0->1->...->q-1 (self-loop),
    # only state q-1 emits weight 1, all others emit 0.
    for q in range(2, 13):
        t = tuple(min(i + 1, q - 1) for i in range(q))
        w = tuple(1 if i == q - 1 else 0 for i in range(q))
        act_a = (t, canon_partition(q, w))
        cur = (tuple(range(q)), (tuple(range(q)),))
        pis = [cur[1]]
        for _ in range(q + 2):
            cur = compose_action(q, cur, act_a)
            pis.append(cur[1])
        # Strictly refines for k = 1..q-1, then stabilises at k = q-1
        for k in range(1, q):
            assert len(pis[k]) == k + 1 and pis[k] != pis[k - 1]
        assert pis[q] == pis[q - 1] == pis[q + 1]

    # Separation from Theta(|Q|^2) pair-orbit period: disjoint coprime cycles
    for a_len, b_len in [(2, 3), (3, 4), (3, 7), (6, 7)]:
        q = a_len + b_len
        t = tuple(
            [(i + 1) % a_len for i in range(a_len)]
            + [a_len + (i + 1) % b_len for i in range(b_len)]
        )
        # Emit weight 1 only at state 0 and state a_len
        w = tuple(1 if i in (0, a_len) else 0 for i in range(q))
        act = (t, canon_partition(q, w))
        # Pair-orbit period of (0, a_len) is lcm(a_len, b_len) = a_len * b_len > q
        pair = (0, a_len)
        seen_pairs = {}
        step = 0
        while pair not in seen_pairs:
            seen_pairs[pair] = step
            pair = (t[pair[0]], t[pair[1]])
            step += 1
        pair_period = step - seen_pairs[pair]
        assert pair_period == a_len * b_len and pair_period > q
        # Yet Pi_{a^k} stabilises within <= q - 1 laps
        cur = (tuple(range(q)), (tuple(range(q)),))
        pis = [cur[1]]
        for _ in range(q + 2):
            cur = compose_action(q, cur, act)
            pis.append(cur[1])
        mstar = next(k - 1 for k in range(1, len(pis)) if pis[k] == pis[k - 1])
        assert mstar <= q - 1 < pair_period
        assert pis[mstar] == pis[q + 1]

    # Rank-1 syntactic collapse in weight-minimal RLE1:
    # u = (2, 3, 2, 2, 2, 2) exits pending; v = (2, 3, 2, 3) exits (3, 1);
    # Wait: both start with (2, 3) which has Pi = {pending} | rest, and both
    # are rank 1 on the whole (3q+2)-state transducer with distinct constant exits!
    states, idx, trans, weight, lact = build_rle1_len_transducer((2, 3))
    n = len(states)
    u_sync = (2, 3, 2, 2, 2, 2)
    v_sync = (2, 3, 3, 2)
    # Wait: check exact rank-1 exits and Pi equality!
    # On (2,3,2,2,2,2): from pending -> (idle)->(3,1)->(2,1..4=pending); from rest -> (2,1)->(3,1)->(2,1..4=pending)!
    # On (2,3,2,3): from pending -> idle->(3,1)->(2,1)->(3,1); from rest -> (2,1)->(3,1)->(2,1)->(3,1)!
    v_sync = (2, 3, 2, 3)
    fu, piu = word_action_hom(n, lact, u_sync)
    fv, piv = word_action_hom(n, lact, v_sync)
    assert len(set(fu)) == 1 and len(set(fv)) == 1
    assert fu[0] != fv[0]  # pending vs (3, 1): distinct exit states!
    assert piu == piv
    # Check Pi_{x u y} == Pi_{x v y} for all x, y of length <= 3
    for lx in range(4):
        for ly in range(4):
            for x in product((2, 3), repeat=lx):
                for y in product((2, 3), repeat=ly):
                    _, p1 = word_action_hom(n, lact, x + u_sync + y)
                    _, p2 = word_action_hom(n, lact, x + v_sync + y)
                    assert p1 == p2

    # RLE1 cancelling-disagreement witness: u = (2, 2, 2, 2, 2)
    (_, pi_25), (sig_25, wt_25) = word_action_direct(n, trans, weight, (2,) * 5)
    assert wt_25[idx['idle']] == 6 and wt_25[idx['pending']] == 6
    sig_ids = partition_block_ids(n, sig_25)
    pi_ids = partition_block_ids(n, pi_25)
    assert sig_ids[idx['idle']] == sig_ids[idx['pending']]
    assert pi_ids[idx['idle']] != pi_ids[idx['pending']]
    # Check all interior cuts j = 1,2,3,4 have D(j)-D(0) == +1 != 0, j=5 has 0
    s_idle, s_pend = idx['idle'], idx['pending']
    diffs = [0]
    for _ in range(5):
        diffs.append(diffs[-1] + weight[2][s_pend] - weight[2][s_idle])
        s_idle, s_pend = trans[2][s_idle], trans[2][s_pend]
    assert diffs == [0, 1, 1, 1, 1, 0]

    # RLE1 non-composability witness for (f_u, Sigma_u):
    # u1 = 3 2^4 3, u2 = 3 4^4 3, v = 3^3 2 over alphabet (2, 3, 4)
    st3, idx3, tr3, wt3, _ = build_rle1_len_transducer((2, 3, 4))
    n3 = len(st3)
    u1 = (3, 2, 2, 2, 2, 3)
    u2 = (3, 4, 4, 4, 4, 3)
    v_suf = (3, 3, 3, 2)
    (f1, _), (s1, w1) = word_action_direct(n3, tr3, wt3, u1)
    (f2, _), (s2, w2) = word_action_direct(n3, tr3, wt3, u2)
    assert f1 == f2 and s1 == s2
    assert w1[idx3[(3, 3)]] == 7 and w2[idx3[(3, 3)]] == 9
    assert w1[idx3['idle']] == w2[idx3['idle']] == 8
    assert w1[idx3['pending']] == w2[idx3['pending']] == 10
    _, (s1v, w1v) = word_action_direct(n3, tr3, wt3, u1 + v_suf)
    _, (s2v, w2v) = word_action_direct(n3, tr3, wt3, u2 + v_suf)
    assert s1v != s2v
    # In u1+v, (3,3) merges with idle (both 12); in u2+v, (3,3) merges with pending (both 14)
    assert w1v[idx3[(3, 3)]] == w1v[idx3['idle']] == 12
    assert w2v[idx3[(3, 3)]] == w2v[idx3['pending']] == 14

    # Canonical bzip2 RLE1 witness that equal net weight + equal exit state
    # STILL fails to determine interior-cut offsets:
    # raw = 0^4 1^4 0 1 -> enc = 000001111001, factor 001 at 3 and 9.
    raw_001 = (0,) * 4 + (1,) * 4 + (0, 1)
    enc_001 = rle1_canonical_encode(raw_001)
    assert enc_001 == (0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1)
    st_001, off_001, _ = direct_rle1_decode(enc_001)
    assert enc_001[3:6] == enc_001[9:12] == (0, 0, 1)
    assert st_001[3] == (0, 3) and st_001[9] == (1, 4)
    assert st_001[6] == st_001[12] == (1, 1)  # equal exit state
    assert off_001[6] - off_001[3] == off_001[12] - off_001[9] == 2  # equal net weight
    # Interior cut j = 1 differs: D(1) - D(0) = (off[10]-off[9]) - (off[4]-off[3]) = 0 - 1 = -1 != 0
    assert (off_001[10] - off_001[9]) == 0 and (off_001[4] - off_001[3]) == 1
    st01, idx01, tr01, wt01, _ = build_rle1_len_transducer((0, 1))
    (f01, pi01), (sig01, w01) = word_action_direct(len(st01), tr01, wt01, (0, 0, 1))
    s_a, s_b = idx01[(0, 3)], idx01['pending']
    assert f01[s_a] == f01[s_b] == idx01[(1, 1)] and w01[s_a] == w01[s_b] == 2
    assert partition_block_ids(len(st01), sig01)[s_a] == partition_block_ids(len(st01), sig01)[s_b]
    assert partition_block_ids(len(st01), pi01)[s_a] != partition_block_ids(len(st01), pi01)[s_b]

    print(
        f"[Suite 1 PASS] {hom_checks} random machines ({cut_checks} cuts, "
        f"{stab_checks} periodic stabilisations, max m*={max_observed_mstar}); "
        f"m*=|Q|-1 tight for |Q|=2..12; coprime-cycle separation verified; "
        f"rank-1 syntactic collapse, RLE1 2^5 cancellation, canonical 000001111001 "
        f"equal-net+exit interior-cut witness, and (f_u, Sigma_u) "
        f"non-composability witnesses verified."
    )


# ---------------------------------------------------------------------------
# Suite 2: Grammar-guided disagreement discovery via (f_X, Pi_X)
# ---------------------------------------------------------------------------

class SkipAnnotatedSLP:
    """Balanced SLP annotated with (f_X, Pi_X) on every node."""

    def __init__(self, word, n_states, letter_actions):
        self.n_states = n_states
        self.nodes = []  # (length, left, right, f_X, pi_X_block_ids)
        interned = {}

        def build(lo, hi):
            if hi - lo == 1:
                a = word[lo]
                key = ('leaf', a)
                if key not in interned:
                    f_a, pi_a = letter_actions[a]
                    interned[key] = len(self.nodes)
                    self.nodes.append(
                        (1, None, None, f_a, tuple(partition_block_ids(n_states, pi_a)))
                    )
                return interned[key]
            mid = (lo + hi) // 2
            left = build(lo, mid)
            right = build(mid, hi)
            key = (left, right)
            if key not in interned:
                _, _, _, fl, idl = self.nodes[left]
                _, _, _, fr, idr = self.nodes[right]
                # Recover partitions directly from block-id tuples
                pil = canon_partition(n_states, idl)
                pir = canon_partition(n_states, idr)
                f_lr, pi_lr = compose_action(n_states, (fl, pil), (fr, pir))
                interned[key] = len(self.nodes)
                self.nodes.append(
                    (hi - lo, left, right, f_lr, tuple(partition_block_ids(n_states, pi_lr)))
                )
            return interned[key]

        self.root = build(0, len(word)) if word else None
        self.height = self._height(self.root) if self.root is not None else 0

    def _height(self, u):
        _, l, r, _, _ = self.nodes[u]
        if l is None:
            return 0
        return 1 + max(self._height(l), self._height(r))

    def find_disagreements(self, s, t):
        """Return (sorted_marked_positions, visited_nodes)."""
        if self.root is None:
            return [], 0
        marked = []
        visited = 0

        def dfs(u, pos, cur_s, cur_t):
            nonlocal visited
            visited += 1
            length, left, right, _, pids = self.nodes[u]
            if pids[cur_s] == pids[cur_t]:
                return
            if left is None:
                marked.append(pos)
                return
            llen, _, _, fl, _ = self.nodes[left]
            dfs(left, pos, cur_s, cur_t)
            dfs(right, pos + llen, fl[cur_s], fl[cur_t])

        dfs(self.root, 0, s, t)
        return marked, visited


def suite_2_grammar_skip_discovery():
    rng = Random(20261210)
    total_traces = 0
    total_positions = 0
    zero_disagree_skips = 0

    # 300 seeded random WFST traces
    for _ in range(300):
        q = rng.randrange(2, 7)
        alpha = rng.randrange(2, 5)
        trans = [tuple(rng.randrange(q) for _ in range(q)) for _ in range(alpha)]
        # Make weights somewhat sparse so both zero-k and positive-k traces occur
        w_max = rng.choice([2, 3, 5])
        weight = [tuple(rng.randrange(w_max) for _ in range(q)) for _ in range(alpha)]
        lact = [(trans[a], canon_partition(q, weight[a])) for a in range(alpha)]
        word = [rng.randrange(alpha) for _ in range(rng.randrange(1, 90))]
        s, t = rng.sample(range(q), 2)

        slp = SkipAnnotatedSLP(word, q, lact)
        got, visited = slp.find_disagreements(s, t)
        # Brute-force oracle
        cs, ct = s, t
        expected = []
        for idx_pos, a in enumerate(word):
            if weight[a][cs] != weight[a][ct]:
                expected.append(idx_pos)
            cs, ct = trans[a][cs], trans[a][ct]
        assert got == expected
        k = len(expected)
        if k == 0:
            assert visited == 1
            zero_disagree_skips += 1
        else:
            assert visited <= 1 + 2 * k * slp.height
        total_traces += 1
        total_positions += len(word)

    # 200 seeded RLE1 traces (including byte 1, cancelling 2^5, and long runs)
    alpha_rle = (0, 1, 2, 5)
    states, idx, trans, weight, lact = build_rle1_len_transducer(alpha_rle)
    q_rle = len(states)
    for trial in range(200):
        if trial < 40:
            # All-1 runs or short non-4-run strings -> many k=0 skips!
            word = [1] * rng.randrange(5, 60)
        elif trial < 80:
            word = [2] * 5 + [1] * rng.randrange(1, 20) + [5] * 4 + [2] * 5
        else:
            word = []
            for _ in range(rng.randrange(2, 16)):
                c = rng.choice(alpha_rle)
                word.extend([c] * rng.randrange(1, 10))
        s, t = rng.sample(range(q_rle), 2)
        slp = SkipAnnotatedSLP(word, q_rle, lact)
        got, visited = slp.find_disagreements(s, t)
        cs, ct = s, t
        expected = []
        for idx_pos, a in enumerate(word):
            if weight[a][cs] != weight[a][ct]:
                expected.append(idx_pos)
            cs, ct = trans[a][cs], trans[a][ct]
        assert got == expected
        k = len(expected)
        if k == 0:
            assert visited == 1
            zero_disagree_skips += 1
        else:
            assert visited <= 1 + 2 * k * slp.height
        total_traces += 1
        total_positions += len(word)

    print(
        f"[Suite 2 PASS] {total_traces} SLP traces ({total_positions} positions, "
        f"{zero_disagree_skips} O(1) root skips) verified with 0 false skips "
        f"and exact visited <= 1 + 2*k*H_G bound."
    )


# ---------------------------------------------------------------------------
# Suite 3: Exact RLE1 stepwise-agreement partition classification
# ---------------------------------------------------------------------------

def rle1_partition_closure(alphabet):
    states, idx, trans, weight, lact = build_rle1_len_transducer(alphabet)
    n = len(states)
    top = (tuple(range(n)),)
    all_glob = {top: ()}
    local_by_b = {}

    for b in alphabet:
        start = lact[b]
        seen = {start: (b,)}
        queue = deque([start])
        while queue:
            cur = queue.popleft()
            w = seen[cur]
            for a in alphabet:
                nxt = compose_action(n, cur, lact[a])
                if nxt not in seen:
                    seen[nxt] = w + (a,)
                    queue.append(nxt)

        five = [idx['idle'], idx[(b, 1)], idx[(b, 2)], idx[(b, 3)], idx['pending']]
        locs = {}
        for (_, pi), w in seen.items():
            if pi not in all_glob or len(w) < len(all_glob[pi]):
                all_glob[pi] = w
            ids = partition_block_ids(n, pi)
            idle_blk = ids[idx['idle']]
            # Verify non-matching-letter collapse: all (c, k) with c != b share idle's block
            for si, st in enumerate(states):
                if isinstance(st, tuple) and st[0] != b:
                    assert ids[si] == idle_blk
            loc = canon_partition(5, [ids[si] for si in five])
            if loc not in locs or len(w) < len(locs[loc]):
                locs[loc] = w
        local_by_b[b] = locs

    return states, all_glob, local_by_b


def suite_3_rle1_exact_partition_classification():
    expected_non1_locs = {
        ((0, 1, 2, 3), (4,)),
        ((0, 1, 2), (3,), (4,)),
        ((0, 1), (2,), (3,), (4,)),
        ((0,), (1,), (2,), (3,), (4,)),
    }
    expected_1_locs = {
        ((0, 1, 2, 3, 4),),
        ((0, 1, 2, 3), (4,)),
        ((0, 1, 2, 4), (3,)),
        ((0, 1, 3, 4), (2,)),
        ((0, 2, 3, 4), (1,)),
        ((0,), (1, 2, 3, 4)),
    }
    expected_union_9 = expected_non1_locs | expected_1_locs
    assert len(expected_non1_locs) == 4
    assert len(expected_1_locs) == 6
    assert len(expected_non1_locs & expected_1_locs) == 1
    assert len(expected_union_9) == 9

    cases = [
        ((1,), 1),
        ((0,), 5),
        ((2,), 5),
        ((0, 2), 8),
        ((2, 3), 8),
        ((2, 3, 4), 11),
        ((2, 3, 4, 5), 14),
        ((0, 2, 3, 4, 5), 17),
        ((0, 1), 9),
        ((1, 2), 9),
        ((1, 2, 3), 12),
        ((0, 1, 2), 12),
        ((0, 1, 255), 12),
        ((1, 2, 3, 4), 15),
        ((0, 1, 2, 3, 4), 18),
    ]
    for alpha, exp_glob in cases:
        q = len(alpha)
        states, all_glob, local_by_b = rle1_partition_closure(alpha)
        assert len(states) == 3 * q + 2
        assert len(all_glob) == exp_glob, f"Mismatch for {alpha}: {len(all_glob)} != {exp_glob}"
        if alpha == (1,):
            assert set(local_by_b[1].keys()) == {((0, 1, 2, 3, 4),)}
        else:
            union_loc = set()
            for b, locs in local_by_b.items():
                if b == 1:
                    assert set(locs.keys()) == expected_1_locs
                else:
                    assert set(locs.keys()) == expected_non1_locs
                union_loc |= set(locs.keys())
            if 1 in alpha:
                assert union_loc == expected_union_9 and len(union_loc) == 9
                assert exp_glob == 3 * q + 3
            else:
                assert union_loc == expected_non1_locs and len(union_loc) == 4
                assert exp_glob == 3 * q + 2

    print(
        f"[Suite 3 PASS] Exact RLE1 BFS closure verified across {len(cases)} alphabets: "
        "|P_glob| = 1 ({1}), 3q+2 (1 not in A: q=1..5 -> 5,8,11,14,17), "
        "3q+3 (1 in A, q>=2: q=2..5 -> 9,12,15,18); local 5-case union = 9 "
        "(4 from b!=1, 6 from b=1, overlap 1) and non-matching-letter collapse exact."
    )


# ---------------------------------------------------------------------------
# Suite 4: Same-topology two-loop RLE1 obstruction
# ---------------------------------------------------------------------------

def build_two_loop_text(bits, mapping):
    a, b, c, d, e, f = mapping
    u_blk = (a,) * 4 + (b,) * 4 + (e,) * 4 + (f,) * 4
    v_blk = (c,) * 4 + (d,) * 4 + (e,) * 4 + (f,) * 4
    w_word = tuple(x for bit in bits for x in (v_blk if bit else u_blk))
    # Order: $ (empty suffix) < # (1) < a < b < c < d < e < f < x (9)
    text = w_word + (1,) + (9,) * 4 + w_word
    return text, len(w_word)


def sym_len_state(st, sym_map):
    prev, streak = st
    if streak == 0:
        return ('idle',)
    if streak == 4:
        return ('pending',)
    return (sym_map[prev], streak)


def suite_4_same_topology_two_loop_obstruction():
    map1 = (2, 3, 4, 5, 6, 7)
    map2 = (2, 3, 4, 6, 7, 8)
    sym1 = {2: 'a', 3: 'b', 4: 'c', 5: 'd', 6: 'e', 7: 'f', 1: '#', 9: 'x'}
    sym2 = {2: 'a', 3: 'b', 4: 'c', 6: 'd', 7: 'e', 8: 'f', 1: '#', 9: 'x'}

    universal_potential = {}
    instances_checked = 0
    cuts_checked = 0

    def verify_one(bits):
        nonlocal instances_checked, cuts_checked
        t1, m = build_two_loop_text(bits, map1)
        t2, m2 = build_two_loop_text(bits, map2)
        assert m == m2 == 16 * len(bits)
        sa1 = sorted(range(len(t1) + 1), key=lambda p: t1[p:])
        sa2 = sorted(range(len(t2) + 1), key=lambda p: t2[p:])
        assert sa1 == sa2

        # Identical symbolic BWT & LF permutation
        bwt1 = ['$' if p == 0 else sym1[t1[p - 1]] for p in sa1]
        bwt2 = ['$' if p == 0 else sym2[t2[p - 1]] for p in sa2]
        assert bwt1 == bwt2

        rank = [0] * len(sa1)
        for i, p in enumerate(sa1):
            rank[p] = i
        shift = m + 5
        for j in range(m + 1):
            assert rank[j] == rank[shift + j] + 1

        st1, off1, _ = direct_rle1_decode(t1)
        st2, off2, _ = direct_rle1_decode(t2)
        # Verify identical symbolic pair-state trajectory
        pairs1 = [
            (sym_len_state(st1[shift + j], sym1), sym_len_state(st1[j], sym1))
            for j in range(m + 1)
        ]
        pairs2 = [
            (sym_len_state(st2[shift + j], sym2), sym_len_state(st2[j], sym2))
            for j in range(m + 1)
        ]
        assert pairs1 == pairs2

        d1 = [off1[j] - off1[shift + j] for j in range(m + 1)]
        d2 = [off2[j] - off2[shift + j] for j in range(m + 1)]

        # Check universal affine-plus-potential law on T1 across ALL interior cuts:
        # 8 * (D1(j) - D1(0)) = j + h(v_j) - h(v_0), with h(v_0) normalized to 0.
        # Note: v_0 = (('pending',), ('idle',)) at j=0, whereas at j=16*i (i>=1)
        # the pair is (('pending',), ('f', 3)) which is identical on future runs
        # because the next letter is a or c != f; both share potential 0!
        for j in range(m + 1):
            val = 8 * (d1[j] - d1[0]) - j
            v = pairs1[j]
            if v in universal_potential:
                assert universal_potential[v] == val
            else:
                universal_potential[v] = val
            cuts_checked += 1

        # Block-boundary checks
        b1 = tuple(d1[16 * j] - d1[0] for j in range(len(bits) + 1))
        b2 = tuple(d2[16 * j] - d2[0] for j in range(len(bits) + 1))
        assert b1 == tuple(2 * j for j in range(len(bits) + 1))
        expected_b2 = tuple(2 * j + sum(bits[:j]) for j in range(len(bits) + 1))
        assert b2 == expected_b2
        instances_checked += 1
        return b2

    # Exhaustive check of ALL 2^k binary strings for k = 1..6 (126 strings)
    for k in range(1, 7):
        seen_funcs = set()
        for bits in product((0, 1), repeat=k):
            seen_funcs.add(verify_one(bits))
        assert len(seen_funcs) == (1 << k)

    # Longer seeded instances up to k = 32 (m = 512)
    rng = Random(20261211)
    for k in (8, 12, 16, 24, 32):
        for _ in range(4):
            bits = tuple(rng.randrange(2) for _ in range(k))
            verify_one(bits)

    # Canonical bzip2 RLE1 completion: appending trailing count byte 0 ($ < 0 < # = 1)
    # makes both realisations strictly canonical bzip2 RLE1 blocks with identical SA/BWT/LF
    # and the same unbroken 16k-edge adjacency chain rank[j] == rank[shift + j] + 1.
    sym1_c = {**sym1, 0: '0'}
    sym2_c = {**sym2, 0: '0'}
    canon_checked = 0
    for k in range(1, 5):
        for bits in product((0, 1), repeat=k):
            t1, m = build_two_loop_text(bits, map1)
            t2, _ = build_two_loop_text(bits, map2)
            tc1, tc2 = t1 + (0,), t2 + (0,)
            raw1, end1 = rle1_decode_bytes(tc1)
            raw2, end2 = rle1_decode_bytes(tc2)
            assert end1 == (-1, 0) and end2 == (-1, 0)
            assert rle1_canonical_encode(raw1) == tc1
            assert rle1_canonical_encode(raw2) == tc2
            sa1_c = sorted(range(len(tc1) + 1), key=lambda p: tc1[p:])
            sa2_c = sorted(range(len(tc2) + 1), key=lambda p: tc2[p:])
            assert sa1_c == sa2_c
            bwt1_c = ['$' if p == 0 else sym1_c[tc1[p - 1]] for p in sa1_c]
            bwt2_c = ['$' if p == 0 else sym2_c[tc2[p - 1]] for p in sa2_c]
            assert bwt1_c == bwt2_c
            rank_c = [0] * len(sa1_c)
            for i, p in enumerate(sa1_c):
                rank_c[p] = i
            shift = m + 5
            for j in range(m + 1):
                assert rank_c[j] == rank_c[shift + j] + 1
            canon_checked += 1

    print(
        f"[Suite 4 PASS] {instances_checked} two-loop T(B) instances "
        f"({cuts_checked} interior cuts; exhaustive 2^k bijection for k=1..6 "
        f"plus seeded k<=32) + {canon_checked} canonical T(B)0$ completions: "
        f"identical SA/BWT/LF/pair-states verified; "
        f"universal affine potential ({len(universal_potential)} pair states, "
        f"range {min(universal_potential.values())}..{max(universal_potential.values())}) "
        f"exact on (2,3,4,5,6,7); exact 2j+#_V prefix-rank on (2,3,4,6,7,8)."
    )


# ---------------------------------------------------------------------------
# Suite 5: Pre-inversion RLE1 count-byte recurrence & endpoint-marking sweep
# ---------------------------------------------------------------------------

def rle1_unary_weight(entry_is_count, x, length):
    """Exact decoded weight of prefix of length j of a maximal unary run x^m."""
    if length == 0:
        return 0
    phase = 4 if entry_is_count else 0
    return length + (x - 1) * ((phase + length) // 5)


def check_rle1_acquisition_one(text):
    n = len(text)
    _, true_offsets, true_counts = direct_rle1_decode(text)

    # 1. Verify exact recurrence: C_t = A_t and not(C_{t-1} or ... or C_{t-4})
    rec_counts = [False] * n
    candidates = []
    for t in range(n):
        a_t = t >= 4 and (text[t - 4] == text[t - 3] == text[t - 2] == text[t - 1])
        if a_t:
            candidates.append(t)
        prev_any = any(rec_counts[t - d] for d in range(1, 5) if t - d >= 0)
        rec_counts[t] = a_t and not prev_any
    assert rec_counts == true_counts

    # 2. Verify BWT backward-search candidate discovery + disjoint-chain greedy resolution
    # Build SA, rank, BWT, Psi on text + $ (empty suffix)
    sa = sorted(range(n + 1), key=lambda p: text[p:])
    rank = [0] * (n + 1)
    for i, p in enumerate(sa):
        rank[p] = i
    bwt = [-1 if p == 0 else text[p - 1] for p in sa]
    first_col = [-1 if p == n else text[p] for p in sa]
    # Psi(i) = rank[SA[i] + 1] for SA[i] < n
    psi = [rank[p + 1] if p < n else -1 for p in sa]

    # Backward search I(x^4) via SA intervals
    alphabet = sorted(set(text))
    bwt_candidates = []
    endpoint_starts = []  # rows in I(x^4) with BWT[i] != x -> maximal run starts
    endpoint_tail4 = []   # rows in I(x^4) \ I(x^5) -> (hi, x, F[Psi^4(i)] or None)
    for x in alphabet:
        pat4 = (x, x, x, x)
        pat5 = (x, x, x, x, x)
        i_x4 = [i for i, p in enumerate(sa) if text[p:p + 4] == pat4]
        i_x5 = {i for i, p in enumerate(sa) if text[p:p + 5] == pat5}
        for i in i_x4:
            # 4 Psi steps locate candidate count position (if inside text)
            r = i
            valid = True
            for _ in range(4):
                r = psi[r]
                if r == -1:
                    valid = False
                    break
            if valid and sa[r] < n:
                bwt_candidates.append(sa[r])
            if bwt[i] != x:
                endpoint_starts.append((sa[i], x))
            if i not in i_x5:
                assert valid
                # r == 0 iff SA[r] == n (unique least endmarker $)
                f_byte = None if r == 0 else first_col[r]
                endpoint_tail4.append((sa[i] + 4, x, f_byte))

    bwt_candidates.sort()
    assert bwt_candidates == candidates

    # Link each candidate t to next candidate t' with t < t' <= t + 4
    cand_set = set(bwt_candidates)
    nxt = {}
    has_pred = set()
    linked_edges = 0
    for t in bwt_candidates:
        for d in range(1, 5):
            if (t + d) in cand_set:
                nxt[t] = t + d
                has_pred.add(t + d)
                linked_edges += 1
                break
    # Resolve each disjoint path greedily
    resolved = set()
    for t in bwt_candidates:
        if t in has_pred:
            continue
        last_acc = None
        cur = t
        while cur is not None:
            if last_acc is None or cur - last_acc >= 5:
                resolved.add(cur)
                last_acc = cur
            cur = nxt.get(cur)
    assert resolved == {t for t, c in enumerate(true_counts) if c}

    # 3. Verify O(H) endpoint-marking sweep recovers exact decoded offset Z_p at ALL cuts
    #    using ONLY marked coordinates + BWT-derived follower bytes F[Psi^4(i)] (no text[hi] reads!).
    endpoint_starts.sort()
    endpoint_tail4.sort()
    assert len(endpoint_starts) == len(endpoint_tail4)
    runs_h = []
    for (lo, x1), (hi, x2, f_byte) in zip(endpoint_starts, endpoint_tail4):
        assert x1 == x2 and hi - lo >= 4
        runs_h.append((lo, hi, x1, f_byte))

    # Left-to-right O(H) sweep determining 1-bit entry phase of each long run & follower counts
    # Each long run r_i = (lo, hi, x, f_byte) may consume byte lo as a count if the preceding run
    # ended with streak == 4 at lo (which requires preceding run's hi == lo and
    # (phase_prev + (hi_prev - lo_prev)) % 5 == 4).
    run_entry_count = []
    follower_counts = {}  # pos -> weight if pos is a follower count outside long runs
    prev_hi = -1
    prev_ends_pending = False
    for lo, hi, x, f_byte in runs_h:
        entry_is_count = (prev_hi == lo) and prev_ends_pending
        run_entry_count.append(entry_is_count)
        phase = 4 if entry_is_count else 0
        ends_pending = ((phase + (hi - lo)) % 5 == 4)
        # If hi < n (f_byte is not None) and hi is NOT the start of the next long run,
        # and ends_pending, then f_byte = F[Psi^4(i)] is a standalone follower count byte!
        if ends_pending and f_byte is not None:
            follower_counts[hi] = f_byte
        prev_hi = hi
        prev_ends_pending = ends_pending
    # Remove any follower_counts entry that actually starts the next long run (handled by entry_is_count)
    long_starts = {lo for lo, _, _, _ in runs_h}
    for lo in long_starts:
        follower_counts.pop(lo, None)

    # Reconstruct Z_p for EVERY cut p = 0..n using ONLY the O(H) run descriptors + follower counts
    # Build piecewise prefix sums in O(H)
    pieces = []  # (lo, hi, kind, extra, base_z)
    cur_pos = 0
    cur_z = 0
    f_sorted = sorted(follower_counts.items())
    fi = 0
    for (lo, hi, x, _), entry_cnt in zip(runs_h, run_entry_count):
        while fi < len(f_sorted) and f_sorted[fi][0] < lo:
            fp, fw = f_sorted[fi]
            if cur_pos < fp:
                pieces.append((cur_pos, fp, 'lit', 0, cur_z))
                cur_z += fp - cur_pos
                cur_pos = fp
            pieces.append((fp, fp + 1, 'fol', fw, cur_z))
            cur_z += fw
            cur_pos = fp + 1
            fi += 1
        if cur_pos < lo:
            pieces.append((cur_pos, lo, 'lit', 0, cur_z))
            cur_z += lo - cur_pos
            cur_pos = lo
        pieces.append((lo, hi, 'run', (entry_cnt, x), cur_z))
        cur_z += rle1_unary_weight(entry_cnt, x, hi - lo)
        cur_pos = hi
    while fi < len(f_sorted):
        fp, fw = f_sorted[fi]
        if cur_pos < fp:
            pieces.append((cur_pos, fp, 'lit', 0, cur_z))
            cur_z += fp - cur_pos
            cur_pos = fp
        pieces.append((fp, fp + 1, 'fol', fw, cur_z))
        cur_z += fw
        cur_pos = fp + 1
        fi += 1
    if cur_pos < n:
        pieces.append((cur_pos, n, 'lit', 0, cur_z))
        cur_z += n - cur_pos
        cur_pos = n
    assert cur_pos == n and cur_z == true_offsets[n]

    # Check every cut p in 0..n
    for lo, hi, kind, extra, base_z in pieces:
        for p in range(lo, hi + 1):
            j = p - lo
            if kind == 'lit':
                z_hat = base_z + j
            elif kind == 'fol':
                z_hat = base_z + (extra if j == 1 else 0)
            else:
                entry_cnt, x = extra
                z_hat = base_z + rle1_unary_weight(entry_cnt, x, j)
            assert z_hat == true_offsets[p]

    count_of_0 = sum(1 for t, c in enumerate(true_counts) if c and text[t] == 0)
    count_of_1 = sum(1 for t, c in enumerate(true_counts) if c and text[t] == 1)
    return linked_edges > 0, count_of_0 > 0, count_of_1 > 0


def suite_5_rle1_preinversion_acquisition():
    exhaustive = 0
    linked_texts = 0
    zero_count_texts = 0
    one_count_texts = 0

    for alpha, max_len in [((0, 1), 11), ((1, 2), 11), ((0, 1, 2), 7)]:
        for L in range(max_len + 1):
            for w in product(alpha, repeat=L):
                lk, z0, z1 = check_rle1_acquisition_one(w)
                exhaustive += 1
                linked_texts += lk
                zero_count_texts += z0
                one_count_texts += z1

    edge_cases = [
        (),
        (0,),
        (2, 2, 2, 2),
        (2, 2, 2, 2, 0),
        (2, 2, 2, 2, 1),
        (2, 2, 2, 2, 3, 3, 3, 3),
        (2, 2, 2, 2, 3, 3, 3, 3, 4, 4, 4, 4),
        (2, 2, 2, 2, 3, 3, 3, 3, 3, 4, 4, 4, 4),
        (2, 2, 2, 2, 0, 3, 3, 3, 3, 1, 4, 4, 4, 4, 0),
        (2,) * 9 + (3,) * 5 + (0,) * 6 + (1,) * 10,
    ]
    for ec in edge_cases:
        check_rle1_acquisition_one(ec)

    rng = Random(20261212)
    seeded = 0
    for _ in range(1000):
        blocks = []
        for _ in range(rng.randrange(1, 14)):
            c = rng.choice((0, 1, 2, 5, 255))
            blocks.extend([c] * rng.randrange(1, 16))
        lk, z0, z1 = check_rle1_acquisition_one(tuple(blocks))
        seeded += 1
        linked_texts += lk
        zero_count_texts += z0
        one_count_texts += z1

    assert linked_texts > 0 and zero_count_texts > 0 and one_count_texts > 0
    print(
        f"[Suite 5 PASS] {exhaustive} exhaustive + {seeded} seeded + {len(edge_cases)} abutting/boundary "
        f"RLE1 texts verified (linked candidate chains={linked_texts}, count-0 texts={zero_count_texts}, "
        f"count-1 texts={one_count_texts}): recurrence, BWT candidate-chain resolution, "
        f"and strict BWT-only O(H) endpoint-marking sweep (F[Psi^4(i)] follower reads) 100% exact at every cut."
    )


def main():
    suite_1_stepwise_monoid_and_stabilisation()
    suite_2_grammar_skip_discovery()
    suite_3_rle1_exact_partition_classification()
    suite_4_same_topology_two_loop_obstruction()
    suite_5_rle1_preinversion_acquisition()
    print("ALL 5 SUITES PASSED.")


if __name__ == '__main__':
    main()
