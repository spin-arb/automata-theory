"""Verification and executable witnesses for affine sampling of weighted FSTs.

Self-contained Python 3.10+ checker with no third-party dependencies.
Verifies:
  1. Exact vertex-chain decomposition (r - 1 chains covering all n adjacent SA pairs)
     and the One-Sided Transfer Theorem.
  2. Single-stretch pair-orbit affine law, tight transient/period bounds, and
     single-state factorisation (O(|Q|*ell + |Q|^2) vs Theta(|Q|^2*ell)) on
     1,000 random transducers, coprime-cycle tightness witnesses, and RLE1 stretches.
  3. RLE1 sharpened one-sided bound S <= (r - 1) + 2H (with <= 4-entry non-unary
     prefix transient) vs two-sided S <= (r - 1) + 6H (zero transient), with
     exact predecessor-based Phi-query verification on exhaustive and seeded texts.
  4. Access-model separations (Model C RLE1 zero-weight non-injectivity witness,
     positive-weight monotone inversion, and RLE1 keep/swap/merge bridge effects).
  5. Four obstructions to unconditional O(r) and O(r + rho) affine bounds:
       - Obstruction 1: Aperiodic Thue square-free drift (rho = 0, r = O(log m)).
       - Obstruction 2: RLE1 single long period u = phi_4(W_m) (flat table Omega(ell)).
       - Obstruction 3: Garden-of-Eden entry phases (2-state & RLE1 witnesses +
         O(|Q|*ell)-space, O(log ell)-time balanced monoid tree).
       - Obstruction 4: RLE1 repeated-crossing Thue-bridge family T_{m,k}
         (r = O(log m) constant in k, H = Theta(m*k), Omega(m) affine records/space)
         and Fibonacci words (rho = Theta(n), r = 4, H = 0).
"""

from bisect import bisect_right
from itertools import groupby, product
from math import gcd
from random import Random


def lcm(a, b):
    return a // gcd(a, b) * b


def suffix_array_and_bwt(text):
    """Suffix array of text + unique least endmarker at index len(text)."""
    n = len(text)
    # Represent suffixes cleanly; O(n^2 log n) is fine for verification sizes <= 4000.
    # For larger strings use prefix doubling O(n log^2 n).
    if n <= 300:
        sa = sorted(range(n + 1), key=lambda p: text[p:])
    else:
        sa = _sa_prefix_doubling(text)
    rank = [0] * (n + 1)
    for i, p in enumerate(sa):
        rank[p] = i
    bwt = [-1 if p == 0 else text[p - 1] for p in sa]
    runs = sum(1 for _ in groupby(bwt))
    return sa, rank, bwt, runs


def _sa_prefix_doubling(text):
    """O(n log n) suffix array for text + unique least endmarker (-1) at index n."""
    n = len(text)
    s = list(text) + [-1]
    m = n + 1
    sa = list(range(m))
    rk = s[:]
    k = 1
    while True:
        sa.sort(key=lambda i: (rk[i], rk[i + k] if i + k < m else -2))
        tmp = [0] * m
        for idx in range(1, m):
            a, b = sa[idx - 1], sa[idx]
            prev = (rk[a], rk[a + k] if a + k < m else -2)
            curr = (rk[b], rk[b + k] if b + k < m else -2)
            tmp[b] = tmp[a] + (1 if curr != prev else 0)
        rk = tmp
        if rk[sa[-1]] == m - 1:
            break
        k <<= 1
    return sa


def vertex_forward_chains(text, sa, rank, runs):
    """Partition the n adjacent SA pairs (sa[i], sa[i+1]) into exactly r - 1 chains."""
    n = len(text)
    succ = {}
    has_pred = [False] * n
    for i in range(n):
        p, q = sa[i], sa[i + 1]
        if p < n and q < n and text[p] == text[q] and rank[q + 1] == rank[p + 1] + 1:
            nxt = rank[p + 1]
            succ[i] = nxt
            has_pred[nxt] = True
    assert len(succ) == (n + 1) - runs

    chains = []
    visited = 0
    for i in range(n):
        if has_pred[i]:
            continue
        chain = []
        cur = i
        while True:
            chain.append((sa[cur], sa[cur + 1]))
            visited += 1
            if cur not in succ:
                break
            cur = succ[cur]
        chains.append(chain)
    assert visited == n
    assert len(chains) == runs - 1
    return chains


# ---------------------------------------------------------------------------
# RLE1 transducer (bzip2 run-length decoding: 4 equal bytes -> next byte count)
# ---------------------------------------------------------------------------

def rle1_step(state, x):
    prev, streak = state
    if streak == 4:
        return (-1, 0), x
    if x == prev:
        return (x, streak + 1), 1
    return (x, 1), 1


def rle1_decode(text, init_state=(-1, 0)):
    states = []
    offsets = [0]
    st = init_state
    for x in text:
        states.append(st)
        st, w = rle1_step(st, x)
        offsets.append(offsets[-1] + w)
    states.append(st)
    return states, offsets


def rle1_unary_weight(state, x, length):
    prev, streak = state
    phase = streak if (streak == 4 or prev == x) else 0
    return length + (x - 1) * ((phase + length) // 5)


# ---------------------------------------------------------------------------
# 1. Pair-orbit affine law & single-state factorisation
# ---------------------------------------------------------------------------

def single_state_orbit(transition, weight, word, start_state):
    """Compute (mu, h, cycle_weight, orbit_states, orbit_cum_weights, one_lap_profiles)."""
    ell = len(word)
    states_count = len(transition)

    # 1-lap action & prefix weights for every state q in Q
    lap_next = [0] * states_count
    lap_profile = []
    for q in range(states_count):
        cur = q
        prof = [0]
        for a in word:
            prof.append(prof[-1] + weight[cur][a])
            cur = transition[cur][a]
        lap_next[q] = cur
        lap_profile.append(prof)

    seen = {}
    orbit = []
    cum = [0]
    cur = start_state
    while cur not in seen:
        seen[cur] = len(orbit)
        orbit.append(cur)
        cum.append(cum[-1] + lap_profile[cur][ell])
        cur = lap_next[cur]
    mu = seen[cur]
    h = len(orbit) - mu
    cycle_weight = cum[-1] - cum[mu]
    assert mu + h <= states_count
    return mu, h, cycle_weight, orbit, cum, lap_profile


def eval_single_state_factored(mu, h, cycle_weight, orbit, cum, lap_profile, ell, j):
    """Evaluate w(start_state, u^floor(j/ell) u[:j%ell]) in O(1) time."""
    lap, rem = divmod(j, ell)
    if lap < mu:
        return cum[lap] + lap_profile[orbit[lap]][rem]
    k, r_lap = divmod(lap - mu, h)
    idx = mu + r_lap
    return cum[idx] + k * cycle_weight + lap_profile[orbit[idx]][rem]


def check_single_stretch_and_factorisation():
    """Test pair-orbit law, tight bounds, and single-state factorisation."""
    rng = Random(20261209)
    offsets_checked = 0
    max_ratio_seen = 0.0

    # A. 1,000 random weighted transducers
    for _ in range(1000):
        Q = rng.randrange(2, 9)
        A = rng.randrange(2, 5)
        trans = [[rng.randrange(Q) for _ in range(A)] for _ in range(Q)]
        wgt = [[rng.randrange(-5, 9) for _ in range(A)] for _ in range(Q)]
        ell = rng.randrange(1, 9)
        word = [rng.randrange(A) for _ in range(ell)]
        s, t = rng.sample(range(Q), 2)

        mu_s, h_s, W_s, orb_s, cum_s, prof = single_state_orbit(trans, wgt, word, s)
        mu_t, h_t, W_t, orb_t, cum_t, _ = single_state_orbit(trans, wgt, word, t)

        mu = max(mu_s, mu_t)
        h = lcm(h_s, h_t)
        assert mu <= Q - 1
        assert h <= max(Q, (Q // 2) * ((Q + 1) // 2))
        K = (h // h_t) * W_t - (h // h_s) * W_s

        # Direct pair-orbit simulation
        # Precompute transient table T[0..mu*ell] and within-cycle table C[0..h*ell-1]
        u_st, v_st = s, t
        D0 = 17  # arbitrary base offset
        actual = D0
        T_tab = [0]
        for step in range(mu * ell):
            a = word[step % ell]
            actual += wgt[v_st][a] - wgt[u_st][a]
            u_st, v_st = trans[u_st][a], trans[v_st][a]
            T_tab.append(actual - D0)
        C_tab = [0]
        c_u, c_v = u_st, v_st
        rel = 0
        for step in range(h * ell):
            a = word[step % ell]
            rel += wgt[c_v][a] - wgt[c_u][a]
            c_u, c_v = trans[c_u][a], trans[c_v][a]
            if step + 1 < h * ell:
                C_tab.append(rel)
        assert rel == K

        # Check every cut j up to (mu + 3*h) laps + partial lap
        total_steps = (mu + 3 * h) * ell + ell
        u_cur, v_cur = s, t
        D_cur = D0
        for j in range(total_steps + 1):
            # 1) Pair-orbit affine law
            if j < mu * ell:
                pred_pair = D0 + T_tab[j]
            else:
                k_cyc, v_rem = divmod(j - mu * ell, h * ell)
                pred_pair = D0 + T_tab[mu * ell] + k_cyc * K + C_tab[v_rem]
            assert pred_pair == D_cur

            # 2) Factored single-state law
            ws = eval_single_state_factored(mu_s, h_s, W_s, orb_s, cum_s, prof, ell, j)
            wt = eval_single_state_factored(mu_t, h_t, W_t, orb_t, cum_t, prof, ell, j)
            pred_factored = D0 + wt - ws
            assert pred_factored == D_cur
            offsets_checked += 1

            a = word[j % ell]
            D_cur += wgt[v_cur][a] - wgt[u_cur][a]
            u_cur, v_cur = trans[u_cur][a], trans[v_cur][a]

    # B. Coprime-cycle tightness witnesses: |Q| in {5, 7, 10} achieving h = floor(Q/2)*ceil(Q/2) > Q
    tight_witnesses = []
    for Q, a_len, b_len in [(5, 2, 3), (7, 3, 4), (10, 3, 7)]:
        assert a_len + b_len == Q and gcd(a_len, b_len) == 1
        # Single letter '0', cycle 0..a_len-1 and cycle a_len..Q-1
        trans = [[0] for _ in range(Q)]
        wgt = [[0] for _ in range(Q)]
        for x in range(a_len):
            trans[x][0] = (x + 1) % a_len
            wgt[x][0] = 1 if x == 0 else 0
        for x in range(b_len):
            trans[a_len + x][0] = a_len + ((x + 1) % b_len)
            wgt[a_len + x][0] = 2 if x == 0 else 0
        mu_s, h_s, W_s, *_ = single_state_orbit(trans, wgt, [0], 0)
        mu_t, h_t, W_t, *_ = single_state_orbit(trans, wgt, [0], a_len)
        h_pair = lcm(h_s, h_t)
        assert h_pair == a_len * b_len > Q
        K_pair = (h_pair // h_t) * W_t - (h_pair // h_s) * W_s
        assert K_pair == 2 * a_len - b_len
        tight_witnesses.append((Q, a_len, b_len, h_pair, K_pair))

    # C. Worked RLE1 stretches: x^m (h=5, K=0), a^4 b^4 (h=1, K=b-a), a^4 b^4 c^4 (h=2, K=0)
    # 1) Unary x^m with x = 7: enter from (-1, 0) vs (7, 4)
    a, b, c = 7, 13, 19
    st0, off0 = rle1_decode([a] * 30, (-1, 0))
    st1, off1 = rle1_decode([a] * 30, (a, 4))
    D_unary = [off1[j] - off0[j] for j in range(31)]
    for j in range(26):
        assert D_unary[j + 5] == D_unary[j]  # period 5, slope K = 0!
    assert max(D_unary) - min(D_unary) == a - 1

    # 2) Multi-letter drifting stretch u = a^4 b^4 (ell = 8): (-1, 0) vs (c, 4)
    u2 = [a] * 4 + [b] * 4
    st0, off0 = rle1_decode(u2 * 8, (-1, 0))
    st1, off1 = rle1_decode(u2 * 8, (c, 4))
    D_u2 = [off1[j] - off0[j] for j in range(65)]
    for j in range(57):
        assert D_u2[j + 8] - D_u2[j] == a - b  # h = 1, nonzero slope K = a - b!

    # 3) Multi-letter 2-lap swapping stretch u = a^4 b^4 c^4 (ell = 12): (-1, 0) vs (2, 4)
    u3 = [a] * 4 + [b] * 4 + [c] * 4
    st0, off0 = rle1_decode(u3 * 6, (-1, 0))
    st1, off1 = rle1_decode(u3 * 6, (2, 4))
    D_u3 = [off1[j] - off0[j] for j in range(73)]
    assert D_u3[12] != D_u3[0]  # 1 lap changes offset
    for j in range(49):
        assert D_u3[j + 24] == D_u3[j]  # h = 2 (period 24), slope K = 0!

    print(
        f"[1] Single stretch & factorisation: 1000 random machines ({offsets_checked} cuts exact), "
        f"tightness witnesses {tight_witnesses}, RLE1 stretches (x^m: h=5,K=0; a^4b^4: h=1,K={a-b}; a^4b^4c^4: h=2,K=0) OK"
    )


# ---------------------------------------------------------------------------
# 2. RLE1 sharpened one-sided transfer bound S <= (r - 1) + 2H vs two-sided + 6H
# ---------------------------------------------------------------------------

def rle1_one_sided_regions(text):
    """Partition [0, n) using ONLY start/end of maximal runs x^m (m >= 4).

    Returns (region_of_pos, is_unary_region, num_runs_H, num_interior_cuts).
    Note: vertex position n is assigned to the last region (or region 0 if n == 0).
    """
    n = len(text)
    if n == 0:
        return [0], [False], 0, 0
    cuts = {0, n}
    unary_intervals = []
    H = 0
    pos = 0
    for _, grp in groupby(text):
        length = sum(1 for _ in grp)
        if length >= 4:
            H += 1
            cuts.add(pos)
            cuts.add(pos + length)
            unary_intervals.append((pos, pos + length))
        pos += length
    bounds = sorted(cuts)
    unary_set = set(unary_intervals)
    region = [0] * (n + 1)
    is_unary = []
    for idx, (lo, hi) in enumerate(zip(bounds, bounds[1:])):
        for p in range(lo, hi):
            region[p] = idx
        is_unary.append((lo, hi) in unary_set)
    region[n] = len(bounds) - 2  # vertex n shares last region; step (n-1)->n reads T[n-1]
    interior_cuts = len(bounds) - 2
    assert interior_cuts <= 2 * H
    return region, is_unary, H, interior_cuts


def rle1_two_sided_regions(text):
    """Two-sided regions (maximal runs >= 4 + follower byte), <= 3H interior cuts."""
    n = len(text)
    if n == 0:
        return [0], [False], [False], 0, 0
    cuts = {0, n}
    unary_pos = [False] * n
    follower_pos = [False] * n
    H = 0
    pos = 0
    for _, grp in groupby(text):
        length = sum(1 for _ in grp)
        if length >= 4:
            H += 1
            cuts.add(pos)
            cuts.add(pos + length)
            for k in range(pos, pos + length):
                unary_pos[k] = True
            if pos + length < n:
                cuts.add(pos + length + 1)
                follower_pos[pos + length] = True
        pos += length
    bounds = sorted(cuts)
    region = [0] * (n + 1)
    for idx, (lo, hi) in enumerate(zip(bounds, bounds[1:])):
        for p in range(lo, hi):
            region[p] = idx
    region[n] = len(bounds) - 2
    return region, unary_pos, follower_pos, H, len(bounds) - 2


def verify_rle1_text(text):
    """Build and query-verify the one-sided (r-1)+2H and two-sided (r-1)+6H indexes."""
    n = len(text)
    sa, rank, _, runs = suffix_array_and_bwt(text)
    states, offsets = rle1_decode(text)
    chains = vertex_forward_chains(text, sa, rank, runs)

    # --- One-sided index: split chains ONLY on region[p] ---
    reg1, is_unary1, H, cuts1 = rle1_one_sided_regions(text)
    segments1 = []  # list of (p0, q0, L, kind, payload)
    for chain in chains:
        for reg_id, grp in groupby(chain, key=lambda pq: reg1[pq[0]]):
            seg = list(grp)
            p0, q0 = seg[0]
            L = len(seg)
            D0 = offsets[q0] - offsets[p0]
            if is_unary1[reg_id] and L > 1:
                x = text[p0]
                # Every character read by the segment (p0..p0+L-2) is x!
                segments1.append((p0, q0, L, "unary", (D0, x, states[p0], states[q0])))
            else:
                # Non-unary region: at most 4 prefix deltas T[0..min(4, L-1)], constant thereafter!
                t_len = min(4, L - 1)
                trans_tab = [offsets[q0 + j] - offsets[p0 + j] - D0 for j in range(t_len + 1)]
                segments1.append((p0, q0, L, "nonunary", (D0, trans_tab)))

    S1 = len(segments1)
    assert S1 <= (runs - 1) + cuts1 <= (runs - 1) + 2 * H

    # Build predecessor index over sorted segment starts P_start
    segments1.sort(key=lambda s: s[0])
    starts1 = [s[0] for s in segments1]
    assert len(starts1) == len(set(starts1))  # strictly disjoint starts

    # Query EVERY cut p in {0..n} \ {sa[n]} using ONLY predecessor search on starts1!
    for i in range(n):
        p = sa[i]
        q_true = sa[i + 1]
        D_true = offsets[q_true] - offsets[p]
        idx = bisect_right(starts1, p) - 1
        assert idx >= 0
        p0, q0, L, kind, payload = segments1[idx]
        j = p - p0
        assert 0 <= j < L
        assert q0 + j == q_true
        if kind == "unary":
            D0, x, sp, sq = payload
            D_pred = D0 + rle1_unary_weight(sq, x, j) - rle1_unary_weight(sp, x, j)
        else:
            D0, trans_tab = payload
            D_pred = D0 + (trans_tab[j] if j < len(trans_tab) else trans_tab[-1])
        assert D_pred == D_true

    # --- Two-sided index: split chains on (reg2[p], reg2[q]) ---
    reg2, _, _, H2, cuts2 = rle1_two_sided_regions(text)
    assert H2 == H
    S2 = 0
    for chain in chains:
        for _, _ in groupby(chain, key=lambda pq: (reg2[pq[0]], reg2[pq[1]])):
            S2 += 1
    assert S2 <= (runs - 1) + 2 * cuts2 <= (runs - 1) + 6 * H
    return S1, S2, runs, H


def check_rle1_transfer_bounds():
    exhaustive = 0
    total_s1 = total_s2 = 0
    max_s1_ratio = 0.0
    strict_savings = 0
    for alphabet, max_len in [((0, 5), 12), ((1, 2, 255), 8)]:
        for length in range(1, max_len + 1):
            for word in product(alphabet, repeat=length):
                s1, s2, r, H = verify_rle1_text(bytes(word))
                exhaustive += 1
                total_s1 += s1
                total_s2 += s2
                if s1 < s2:
                    strict_savings += 1
                bound1 = (r - 1) + 2 * H
                if bound1 > 0:
                    max_s1_ratio = max(max_s1_ratio, s1 / bound1)

    rng = Random(20261209)
    seeded = 0
    for _ in range(500):
        w = bytes(rng.choices((0, 1, 2, 3, 255), k=rng.randrange(1, 100)))
        s1, s2, r, H = verify_rle1_text(w)
        seeded += 1
        total_s1 += s1
        total_s2 += s2
        w2 = b"".join(
            bytes((rng.choice((0, 1, 2, 9, 255)),)) * rng.randrange(1, 18)
            for _ in range(rng.randrange(1, 14))
        )
        s1, s2, r, H = verify_rle1_text(w2)
        seeded += 1
        total_s1 += s1
        total_s2 += s2

    print(
        f"[2] RLE1 transfer bounds: {exhaustive} exhaustive + {seeded} seeded texts exact via "
        f"predecessor Phi-queries; total 1-sided segments={total_s1} vs 2-sided={total_s2} "
        f"(strict savings on {strict_savings} exhaustive texts, max S1/(r-1+2H)={max_s1_ratio:.3f})"
    )


# ---------------------------------------------------------------------------
# 3. Access-model separation & multi-stretch bridge witnesses
# ---------------------------------------------------------------------------

def check_access_models_and_bridges():
    # A. Model C (output-offset Z_p only): RLE1 zero-weight non-injectivity witness
    # Text T = 2,2,2,2, 0, 3, 4, 2,2,2,2, 0, 5 (count byte 0 emits 0 decoded bytes!)
    T = bytes([2, 2, 2, 2, 0, 3, 4, 2, 2, 2, 2, 0, 5])
    sa, rank, _, _ = suffix_array_and_bwt(T)
    states, offsets = rle1_decode(T)
    # Position p=4 is the count byte 0: offsets[4] == 4 == offsets[5]!
    p1, p2 = 4, 5
    assert offsets[p1] == offsets[p2] == 4
    q1 = sa[rank[p1] + 1]
    q2 = sa[rank[p2] + 1]
    D1 = offsets[q1] - offsets[p1]
    D2 = offsets[q2] - offsets[p2]
    assert q1 != q2 and D1 != D2

    # B. Model C positive-weight monotone inversion witness (strictly positive w > 0)
    # On u = a^4 b^4 with a = 2, b = 5: every byte emits >= 1 (since a, b >= 1).
    u = [2] * 4 + [5] * 4
    st_pos, off_pos = rle1_decode(u * 10, (-1, 0))
    # Cycle weight W_s = 5 + 7 = 12, cycle length h_s * ell = 8, prefix table c_s[0..7]
    c_s = off_pos[:8]
    W_s = off_pos[8]
    assert W_s == 12
    for j in range(len(off_pos)):
        z = off_pos[j]
        # Recover j from z alone using integer division + binary search in c_s!
        k, rem = divmod(z, W_s)
        r_idx = bisect_right(c_s, rem) - 1
        assert c_s[r_idx] == rem
        j_rec = k * 8 + r_idx
        assert j_rec == j

    # C. Multi-stretch bridge effects in RLE1 on u = a^4 b^4 (a=2, b=5 -> slope K = -3 or +3)
    a, b, c = 2, 5, 7
    u = [a] * 4 + [b] * 4
    # Compare entering u^4 in (-1, 0) vs (9, 4), then bridge B, then u^4 again:
    results = {}
    for name, bridge in [("keep_c5", [c] * 5), ("swap_c4", [c] * 4), ("merge_c1", [c])]:
        seq = u * 4 + bridge + u * 4
        _, o0 = rle1_decode(seq, (-1, 0))
        _, o1 = rle1_decode(seq, (9, 4))
        D = [o1[j] - o0[j] for j in range(len(seq) + 1)]
        slope_before = D[16] - D[8]
        start2 = 32 + len(bridge)
        slope_after = D[start2 + 16] - D[start2 + 8]
        results[name] = (slope_before, slope_after)
    assert results["keep_c5"] == (a - b, a - b)
    assert results["swap_c4"] == (a - b, b - a)
    assert results["merge_c1"] == (a - b, 0)

    print(
        f"[3] Access models & bridges: Model C zero-weight witness T={list(T)} has "
        f"Z[{p1}]=Z[{p2}]={offsets[p1]} with D({p1})={D1} != D({p2})={D2}; "
        f"positive-weight Z->j inversion exact on 81 cuts; RLE1 bridges {results} OK"
    )


# ---------------------------------------------------------------------------
# 4. Obstruction 1: Aperiodic Thue square-free drift (rho = 0, r = O(log m))
# ---------------------------------------------------------------------------

def thue_ternary(m):
    """Length-m prefix of the square-free ternary Thue word (0->012, 1->02, 2->1)."""
    images = ((0, 1, 2), (0, 2), (1,))
    w = [0]
    while len(w) < m:
        nxt = []
        for ch in w:
            nxt.extend(images[ch])
        w = nxt
    return w[:m]


def is_square_free(seq):
    n = len(seq)
    for d in range(1, n // 2 + 1):
        matches = 0
        for i in range(n - d):
            if seq[i] == seq[i + d]:
                matches += 1
                if matches == d:
                    return False
            else:
                matches = 0
    return True


def check_obstruction_1_thue():
    rows = []
    for m in (96, 192, 384, 768):
        W = [c + 2 for c in thue_ternary(m)]
        assert is_square_free(W)
        # T = W + [1] + W (separator 1, endmarker -1 implicit)
        T = W + [1] + W
        assert is_square_free(T)  # zero Kolpakov-Kucherov runs! (rho(T) == 0)
        sa, rank, _, runs = suffix_array_and_bwt(T)
        chains = vertex_forward_chains(T, sa, rank, runs)

        # 2-state weighted FST: state 0 -> weight 1; on letter 1 switch to state 1 -> weight 1 + x
        offsets = [0]
        seen = False
        for x in T:
            offsets.append(offsets[-1] + 1 + (x if seen else 0))
            if x == 1:
                seen = True

        shift = m + 1
        # Verify the chain [(j + shift, j) for j in 0..m] exists as a single chain
        expected_chain = [(j + shift, j) for j in range(m + 1)]
        assert expected_chain in chains
        diffs = [offsets[q] - offsets[p] for p, q in expected_chain]
        # Relative increments D(j+1) - D(j) = -(W[j]) (since q=j is state 0, p=j+shift is state 1)
        inc = [diffs[j] - diffs[j + 1] for j in range(m)]
        assert inc == W
        assert is_square_free(inc)
        rows.append((m, runs, 0, m))
    print(f"[4] Obstruction 1 (aperiodic Thue): (m, r, rho, chain_len) = {rows} OK")


# ---------------------------------------------------------------------------
# 5. Obstruction 2: RLE1 single long period u = phi_4(W_m) (flat table Omega(m))
# ---------------------------------------------------------------------------

def check_obstruction_2_rle1_long_period():
    rows = []
    # Bytes a=2, b=5, c=9 (distinct, != 1), separator #=1, trigger f=7
    alphabet_map = (2, 5, 9)
    for m in (20, 40, 80):
        assert m % 2 == 0
        W = thue_ternary(m)
        assert is_square_free(W)
        u = []
        for ch in W:
            u.extend([alphabet_map[ch]] * 4)
        ell = len(u)
        assert ell == 4 * m
        k = 3
        # T = 7^4 + u^k + 1 + u^k
        T = [7] * 4 + u * k + [1] + u * k
        sa, rank, _, runs = suffix_array_and_bwt(T)
        chains = vertex_forward_chains(T, sa, rank, runs)
        _, offsets = rle1_decode(T)
        # First copy of u^k starts at p1 = 4 (pending count), second at p2 = 4 + k*ell + 1 (not pending)
        p1 = 4
        p2 = 4 + k * ell + 1
        # Because $ < # < min(u) and # occurs once, [(p2+j, p1+j)] is an exact forward chain!
        expected_chain = [(p2 + j, p1 + j) for j in range(k * ell + 1)]
        assert expected_chain in chains
        # Check exact affine periodicity over all k laps with period ell = 4*m
        D = [offsets[p2 + j] - offsets[p1 + j] for j in range(k * ell + 1)]
        K_drift = D[ell] - D[0]
        for j in range((k - 1) * ell + 1):
            assert D[j + ell] - D[j] == K_drift
        # Extract the within-period block-boundary jumps every 4 bytes:
        # On block i (0-indexed), state p1 (pending) emits count on even i, state p2 on odd i!
        block_jumps = [D[4 * i + 1] - D[4 * i] for i in range(m)]
        recovered_W = []
        for i, jump in enumerate(block_jumps):
            if i % 2 == 0:
                # p1 emits alphabet_map[W[i]], p2 emits 1 => jump = 1 - alphabet_map[W[i]]
                val = 1 - jump
            else:
                # p2 emits alphabet_map[W[i]], p1 emits 1 => jump = alphabet_map[W[i]] - 1
                val = jump + 1
            recovered_W.append(alphabet_map.index(val))
        assert recovered_W == W  # within-period table C[0..ell-1] faithfully encodes square-free W!
        rows.append((m, ell, runs, K_drift))
    print(f"[5] Obstruction 2 (RLE1 single long period): (m, ell, r, K_drift) = {rows} OK")


# ---------------------------------------------------------------------------
# 6. Obstruction 3: Garden-of-Eden entry phases + balanced monoid tree
# ---------------------------------------------------------------------------

class MonoidSegmentTree:
    """O(|Q|*ell)-space, O(log ell)-time range action evaluator over a period word u."""

    def __init__(self, transition, weight, word):
        self.Q = len(transition)
        self.ell = len(word)
        size = 1
        while size < self.ell:
            size <<= 1
        self.size = size
        ident = (tuple(range(self.Q)), tuple([0] * self.Q))
        self.tree = [ident] * (2 * size)
        for i, a in enumerate(word):
            nxt = tuple(transition[q][a] for q in range(self.Q))
            w = tuple(weight[q][a] for q in range(self.Q))
            self.tree[size + i] = (nxt, w)
        for idx in range(size - 1, 0, -1):
            self.tree[idx] = self._compose(self.tree[2 * idx], self.tree[2 * idx + 1])

    @staticmethod
    def _compose(left, right):
        f1, g1 = left
        f2, g2 = right
        f = tuple(f2[f1[q]] for q in range(len(f1)))
        g = tuple(g1[q] + g2[f1[q]] for q in range(len(f1)))
        return (f, g)

    def query_state(self, state, lo, hi):
        """Return (delta(state, u[lo:hi]), w(state, u[lo:hi])) in O(log ell) time."""
        # Collect left and right segment indices in order
        l_idx, r_idx = lo + self.size, hi + self.size
        left_nodes = []
        right_nodes = []
        while l_idx < r_idx:
            if l_idx & 1:
                left_nodes.append(l_idx)
                l_idx += 1
            if r_idx & 1:
                r_idx -= 1
                right_nodes.append(r_idx)
            l_idx >>= 1
            r_idx >>= 1
        st = state
        total = 0
        for node in left_nodes + right_nodes[::-1]:
            f, g = self.tree[node]
            total += g[st]
            st = f[st]
        return st, total


def check_obstruction_3_garden_of_eden():
    # A. Minimal 2-state non-surjective witness: u = [0, 1] (a=0, b=1), phase phi = 1
    # delta(q, a) = 0 for all q in {0, 1}; w(0, b) = 1, w(1, b) = 5.
    trans = [[0, 0], [0, 1]]
    wgt = [[1, 1], [1, 5]]
    u = [0, 1]
    img_phi1 = {trans[q][u[0]] for q in range(2)}
    assert img_phi1 == {0}
    assert 1 not in img_phi1  # Garden-of-Eden state at phase 1!
    # Every phase-0 trajectory emits w(0, b) = 1 on u[1:2], whereas entering in state 1 emits 5!
    assert all(wgt[q][u[1]] == 1 for q in img_phi1)
    assert wgt[1][u[1]] == 5

    # Verify balanced monoid segment tree on a non-trivial 4-state period of length 16
    rng = Random(42)
    Q, ell = 4, 16
    tr4 = [[rng.randrange(Q) for _ in range(3)] for _ in range(Q)]
    wg4 = [[rng.randrange(-3, 7) for _ in range(3)] for _ in range(Q)]
    u4 = [rng.randrange(3) for _ in range(ell)]
    mst = MonoidSegmentTree(tr4, wg4, u4)
    for st in range(Q):
        for lo in range(ell):
            cur, acc = st, 0
            for hi in range(lo, ell + 1):
                q_st, q_w = mst.query_state(st, lo, hi)
                assert (q_st, q_w) == (cur, acc)
                if hi < ell:
                    acc += wg4[cur][u4[hi]]
                    cur = tr4[cur][u4[hi]]

    # B. Concrete RLE1 Garden-of-Eden witness on u = a^4 b^4 (a=2, b=5) at phase phi = 6
    # Because u[0:4] = a^4 forces prev in {-1, a} before b^2, from EVERY RLE1 state at phase 0,
    # after reading u[0:6] = a^4 b^2 the state MUST lie in {(b, 1), (b, 2)}!
    a, b = 2, 5
    u_rle = [a] * 4 + [b] * 4
    # Enumerate ALL RLE1 states over alphabet {a, b, 3}
    all_states = [(-1, 0)] + [(ch, k) for ch in (a, b, 3) for k in range(1, 5)]
    img_at_phi6 = set()
    for st in all_states:
        cur = st
        for x in u_rle[:6]:
            cur, _ = rle1_step(cur, x)
        img_at_phi6.add(cur)
    assert img_at_phi6 == {(b, 1), (b, 2)}
    # Entering u_rle[6:] = b^2 from state (b, 4) (realized when preceded by b^4!)
    goe_state = (b, 4)
    assert goe_state not in img_at_phi6
    # Compare prefix weight vector on u_rle[6:] + u_rle = [5, 5, 2, 2, 2, 2, 5, 5, 5, 5]
    rem_tail = u_rle[6:]
    _, goe_prof = rle1_decode(rem_tail, goe_state)
    img_profs = [rle1_decode(rem_tail, st)[1] for st in sorted(img_at_phi6)]
    assert goe_prof not in img_profs
    assert goe_prof[1] == b and all(p[1] == 1 for p in img_profs)
    # Also verify realization in an actual text where p enters at phase 6 in (b,2) and q in (b,4)!
    T_goe = [3] + u_rle * 3 + [1] + [b] * 4 + u_rle[6:] + u_rle * 2
    st_t, off_t = rle1_decode(T_goe)
    p_pos = 1 + 6  # phase 6 of first lap of u_rle^3
    q_pos = 1 + 24 + 1 + 4  # right after b^4, matching u_rle[6:] + u_rle^2!
    assert T_goe[p_pos:p_pos + 18] == T_goe[q_pos:q_pos + 18]
    assert st_t[p_pos] == (b, 1) and st_t[q_pos] == (b, 4)

    print(
        f"[6] Obstruction 3 (Garden-of-Eden phases): 2-state img={img_phi1} misses state 1; "
        f"RLE1 img at phi=6 over ALL states is {sorted(img_at_phi6)} missing (5,4) "
        f"(prof={goe_prof} vs {img_profs}); "
        f"MonoidSegmentTree exact on all {Q * ell * (ell + 1) // 2} (state, lo, hi) triples OK"
    )


# ---------------------------------------------------------------------------
# 7. Obstruction 4: RLE1 Thue-bridge family T_{m,k} & Fibonacci words
# ---------------------------------------------------------------------------

def count_kk_runs(seq):
    """Exact count of Kolpakov-Kucherov runs (maximal periodicities) for verification sizes."""
    n = len(seq)
    runs = set()
    for p in range(1, n // 2 + 1):
        i = 0
        while i + p < n:
            if seq[i] == seq[i + p]:
                j = i
                while j + p < n and seq[j] == seq[j + p]:
                    j += 1
                end = j + p  # run is seq[i:end]
                if end - i >= 2 * p:
                    # Check p is the smallest period of seq[i:end]
                    sub = seq[i:end]
                    smallest = True
                    for q in range(1, p):
                        if all(sub[t] == sub[t + q] for t in range(len(sub) - q)):
                            smallest = False
                            break
                    if smallest:
                        runs.add((i, end, p))
                i = j + 1
            else:
                i += 1
    return len(runs)


def check_obstruction_4_crossings_and_fibonacci():
    # A. RLE1 Thue-bridge family T_{m, k}
    # u = a^4 b^4 (a=2, b=5 -> slope +-3 per 8-byte lap)
    # Equal-length-20 bridges:
    #   B0 = c^20 (len 20, KEEP)
    #   B1 = c^4 d^4 c^4 d^4 e^4 (len 20, SWAP: 5 swaps)
    #   B2 = d^4 c^4 d^4 c^4 e^4 (len 20, SWAP: 5 swaps, distinct jump vector)
    a, b, c, d, e = 2, 5, 6, 7, 8
    u = [a] * 4 + [b] * 4
    B0 = [c] * 20
    B1 = [c] * 4 + [d] * 4 + [c] * 4 + [d] * 4 + [e] * 4
    B2 = [d] * 4 + [c] * 4 + [d] * 4 + [c] * 4 + [e] * 4
    bridges = (B0, B1, B2)
    assert all(len(B) == 20 for B in bridges)

    # Verify keep/swap semantics of B0, B1, B2 from (-1, 0) vs (9, 4)
    for idx, B in enumerate(bridges):
        st0, _ = rle1_decode(B, (-1, 0))
        st1, _ = rle1_decode(B, (9, 4))
        p0_end = st0[-1][1] == 4
        p1_end = st1[-1][1] == 4
        if idx == 0:
            assert (p0_end, p1_end) == (False, True)  # KEEP
        else:
            assert (p0_end, p1_end) == (True, False)  # SWAP

    summary_rows = []
    for m in (16, 32, 64):
        W = thue_ternary(m)
        assert is_square_free(W)
        r_by_k = {}
        for k in (2, 6):
            block_len = 8 * k + 20
            U = []
            for sym in W:
                U.extend(u * k)
                U.extend(bridges[sym])
            # T_{m,k} = f^4 + U + # + U (f=9, #=1)
            T = [9] * 4 + U + [1] + U
            sa, rank, _, runs = suffix_array_and_bwt(T)
            chains = vertex_forward_chains(T, sa, rank, runs)
            _, _, H, _ = rle1_one_sided_regions(T)
            states, offsets = rle1_decode(T)
            r_by_k[k] = runs

            # Check the single forward chain pairing p1 = 4 (pending) and p2 = 4 + len(U) + 1 (not pending)
            p1 = 4
            p2 = 4 + len(U) + 1
            expected_chain = [(p2 + j, p1 + j) for j in range(len(U) + 1)]
            assert expected_chain in chains
            D = [offsets[p2 + j] - offsets[p1 + j] for j in range(len(U) + 1)]
            # Extract per-block signature: (slope on u^k, relative-weight profile on the 20-byte bridge)
            block_sigs = []
            for bi in range(m):
                base_j = bi * block_len
                slope = D[base_j + 8] - D[base_j]
                assert abs(slope) == abs(a - b)
                for lap in range(k):
                    assert D[base_j + 8 * (lap + 1)] - D[base_j + 8 * lap] == slope
                br_start = base_j + 8 * k
                br_inc = tuple(D[br_start + t + 1] - D[br_start + t] for t in range(20))
                block_sigs.append((slope, br_inc))

            # Verify block_sigs is square-free (because each bridge signature uniquely identifies sym in {0,1,2}!)
            assert is_square_free(block_sigs)
            # Notice: H grows linearly with m*k (2*k unary runs per u^k + bridge runs)
            assert H >= 4 * m * k
            # On m=16, k=6 (8k = 48 > 20), directly verify the increment-level lower bound:
            # no period p not divisible by block_len repeats for block_len consecutive steps,
            # and no period p = q*block_len repeats for q*block_len consecutive steps (no square).
            if m == 16 and k == 6:
                inc_chain = [D[t + 1] - D[t] for t in range(len(U))]
                L_inc = len(inc_chain)
                for p in range(1, L_inc // 2 + 1):
                    run_match = 0
                    max_match = 0
                    for t in range(L_inc - p):
                        if inc_chain[t] == inc_chain[t + p]:
                            run_match += 1
                            if run_match > max_match:
                                max_match = run_match
                        else:
                            run_match = 0
                    if p % block_len != 0:
                        assert max_match < block_len, (p, max_match, block_len)
                    else:
                        assert max_match < p, (p, max_match)
            summary_rows.append((m, k, runs, H, len(T)))
        # Key observation: r is invariant in k for k >= 2!
        assert r_by_k[2] == r_by_k[6]

    # B. Fibonacci conjugates V # V $ (BWT = b^{2u} # $ a^{2(v-1)}): r == 4, H == 0, rho = Theta(|V|)
    fib_nums = [1, 2]
    while len(fib_nums) < 12:
        fib_nums.append(fib_nums[-1] + fib_nums[-2])
    fib_rows = []
    for idx in range(5, 11):
        u_cnt, v_cnt = fib_nums[idx - 1], fib_nums[idx]
        m_len = u_cnt + v_cnt
        # Cyclic BWT L = [3]*u_cnt + [2]*v_cnt; LF(x) = (x + v_cnt) mod m_len.
        # Replace first '2' (row u_cnt) with sentinel -> invert backwards to get linear word V.
        L_col = [3] * u_cnt + [2] * v_cnt
        V = [0] * (m_len - 1)
        x = u_cnt
        for step in range(m_len - 2, -1, -1):
            x = (x + v_cnt) % m_len
            V[step] = L_col[x]
        # T = V + # + V (with $ < #=1 < 2 < 3)
        T = V + [1] + V
        _, _, _, runs = suffix_array_and_bwt(T)
        _, _, H, _ = rle1_one_sided_regions(T)
        rho = count_kk_runs(T)
        assert runs == 4  # Exact 4-run BWT at every scale!
        assert H == 0  # Fibonacci conjugates are 4th-power-free -> RLE1 needs only r - 1 = 3 segments!
        fib_rows.append((idx, len(T), runs, H, rho))
    # Confirm rho grows linearly with len(T) while r == 4 and H == 0
    assert fib_rows[-1][4] > 0.5 * fib_rows[-1][1]

    print(
        f"[7] Obstruction 4: RLE1 Thue-bridge (m,k,r,H,n)={summary_rows} (r invariant in k!); "
        f"Fibonacci (idx,n,r,H,rho)={fib_rows} OK"
    )


def main():
    check_single_stretch_and_factorisation()
    check_rle1_transfer_bounds()
    check_access_models_and_bridges()
    check_obstruction_1_thue()
    check_obstruction_2_rle1_long_period()
    check_obstruction_3_garden_of_eden()
    check_obstruction_4_crossings_and_fibonacci()
    print("ALL CHECKS PASSED.")


if __name__ == "__main__":
    main()
