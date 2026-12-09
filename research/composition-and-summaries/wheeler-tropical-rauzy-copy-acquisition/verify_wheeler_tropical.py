#!/usr/bin/env python3
"""Exhaustive and benchmark verification suite for:
  Wheeler Path Coherence and Resettable-Tropical Weighted Rauzy Copy Acquisition.

Standard library only. All acquisition routines operate strictly on O(r + zeta)
interval descriptions and sparse mark sets M (never full SA/LCP arrays); direct
full SA/LCP is used exclusively as an independent verification oracle.
"""

from bisect import bisect_left, bisect_right
from itertools import product
import random
import time

INF = 10**18


# ---------------------------------------------------------------------------
# 1. Independent Ground-Truth Oracle (full cyclic SA, LCP, BWT, RLE1)
# ---------------------------------------------------------------------------

def oracle_cyclic_bwt_sa_lcp(T: bytes):
    """Return (sa, isa, bwt, lcp, plcp) for primitive cyclic T, or None if non-primitive."""
    n = len(T)
    rots = [T[i:] + T[:i] for i in range(n)]
    if len(set(rots)) < n:
        return None
    sa = sorted(range(n), key=rots.__getitem__)
    isa = [0] * n
    for x, p in enumerate(sa):
        isa[p] = x
    bwt = bytes(T[(p - 1) % n] for p in sa)
    lcp = [0] * n
    for x in range(1, n):
        r1, r2 = rots[sa[x - 1]], rots[sa[x]]
        l = 0
        while l < n and r1[l] == r2[l]:
            l += 1
        lcp[x] = l
    plcp = [0] * n
    for x, p in enumerate(sa):
        plcp[p] = lcp[x]
    return sa, isa, bwt, lcp, plcp


def oracle_bwt_run_ends(bwt: bytes, sa):
    """Ranks x that are BWT run heads, BWT run tails, or the primary row (SA[x] == 0)."""
    n = len(bwt)
    return {
        x
        for x in range(n)
        if x == 0 or x == n - 1 or bwt[x] != bwt[x - 1] or bwt[x] != bwt[x + 1] or sa[x] == 0
    }


def oracle_extract_sparse_inputs(T: bytes, sa, isa, bwt, lcp, L: int):
    """Extract strictly O(r) sparse inputs from a block:
      - phi_inv_pieces: list of (dom_start, img_start, width) (<= r + 2 pieces)
      - connections: list of (p_end, conn_len, clipped_residual) (<= r connections)
      - sa0: physical position of rank 0
      - r: number of BWT runs
    """
    n = len(T)
    r = 1 + sum(1 for x in range(1, n) if bwt[x] != bwt[x - 1])
    # Exact Phi^-1 pieces (<= r + 2)
    phi_inv = [0] * n
    for x in range(n):
        phi_inv[sa[x]] = sa[(x + 1) % n]
    p_starts = [0]
    for p in range(1, n):
        if phi_inv[p] != phi_inv[p - 1] + 1:
            p_starts.append(p)
    phi_inv_pieces = []
    for idx, a in enumerate(p_starts):
        b = p_starts[idx + 1] if idx + 1 < len(p_starts) else n
        phi_inv_pieces.append((a, phi_inv[a], b - a))

    # Connections ending at terminal gaps (<= r) with ONLY low-end L-clipped residual min(L, Y_e)
    psi = [isa[(sa[x] + 1) % n] for x in range(n)]
    lf = [0] * n
    for x in range(n):
        lf[psi[x]] = x
    is_terminal = [False] * n
    is_terminal[0] = True
    terminals = []
    for x in range(1, n):
        if T[sa[x - 1]] != T[sa[x]] or psi[x] != psi[x - 1] + 1:
            is_terminal[x] = True
            terminals.append(x)

    connections = []
    for e in terminals:
        # Trace backward along LF while staying inside a single non-terminal chain
        cur = e
        conn_len = 1
        while True:
            prev = lf[cur]
            if prev == 0 or is_terminal[prev]:
                break
            cur = prev
            conn_len += 1
        connections.append((sa[e], conn_len, min(L, lcp[e])))

    return phi_inv_pieces, connections, sa[0], r, terminals, psi


def oracle_rle1_decode(T: bytes):
    """Exact bzip2 RLE1 transducer evaluation. Returns None if invalid (ends at run==4)."""
    last = None
    run = 0
    outputs = []
    entry_states = []
    exit_states = []
    count_positions = []
    out_offsets = []
    cur_out = 0
    for i, b in enumerate(T):
        entry_states.append((last, run))
        out_offsets.append(cur_out)
        if run == 4:
            emitted = bytes([last]) * b
            outputs.append(emitted)
            cur_out += b
            count_positions.append(i)
            last = None
            run = 0
        else:
            run = run + 1 if b == last else 1
            last = b
            outputs.append(bytes([b]))
            cur_out += 1
        exit_states.append((last, run))
    if run == 4:
        return None
    out_offsets.append(cur_out)
    return outputs, entry_states, exit_states, count_positions, out_offsets


def rle1_word_eval(w: bytes, state=(None, 0)):
    """Evaluate RLE1 on encoded word w starting from entry state."""
    steps, exit_st = rle1_word_eval_steps(w, state)
    return b"".join(steps), exit_st


def rle1_word_eval_steps(w: bytes, state=(None, 0)):
    """Evaluate per-encoded-step RLE1 emissions and exit state on w from entry state."""
    last, run = state
    steps = []
    for b in w:
        if run == 4:
            steps.append(bytes([last]) * b)
            last = None
            run = 0
        else:
            run = run + 1 if b == last else 1
            last = b
            steps.append(bytes([b]))
    return steps, (last, run)


def rle1_encode_canonical(raw: bytes) -> bytes:
    """Canonical bzip2 RLE1 encoder (chunks of up to 259 = 4 + 255 identical bytes)."""
    out = bytearray()
    i = 0
    n = len(raw)
    while i < n:
        b = raw[i]
        j = i + 1
        while j < n and raw[j] == b and j - i < 259:
            j += 1
        run_len = j - i
        if run_len >= 4:
            out.extend([b, b, b, b, run_len - 4])
        else:
            out.extend([b] * run_len)
        i = j
    return bytes(out)


# ---------------------------------------------------------------------------
# 2. Constructive O(r + zeta)-Space Acquisition:
#    - O(r) Low-End Clipped Y_L Interval Builder
#    - Resettable-Tropical Monoid M_RT with O(1) Affine-Shift Power Law
#    - Accelerated-Phase Weighted Phi^-1 Rauzy Induction
# ---------------------------------------------------------------------------

def build_yl_intervals_from_clipped_connections(n: int, sa0: int, connections, L: int):
    """Construct exact sorted disjoint half-open intervals [a, b) in [0, n) for Y_L
    in O(r log r) time using ONLY the <= r connections (p_end, conn_len, min(L, Y_e)) and sa0.
    Never allocates an O(n) array and never accesses unclipped LCP."""
    raw = [(sa0, sa0 + 1)]
    for p_end, conn_len, y_clip in connections:
        k_e = L - y_clip
        if k_e <= 0:
            continue
        span = min(conn_len, k_e)
        # Cyclic suffix of length `span` ending at p_end inclusive:
        # positions (p_end - span + 1) mod n .. p_end
        start = p_end - span + 1
        if start >= 0:
            raw.append((start, p_end + 1))
        else:
            raw.append((0, p_end + 1))
            raw.append((n + start, n))
    return merge_intervals(raw)


def build_rle1_trigger_intervals(n: int, count_positions):
    """Build merged half-open intervals for B_RLE1 = U_{j in Z} [max(0, j-3), j+1)."""
    raw = [(max(0, j - 3), min(n, j + 1)) for j in count_positions]
    return merge_intervals(raw)


def merge_intervals(raw):
    """Merge a list of half-open intervals [a, b) with a < b into sorted disjoint intervals."""
    valid = sorted((a, b) for a, b in raw if a < b)
    if not valid:
        return []
    merged = [valid[0]]
    for a, b in valid[1:]:
        pa, pb = merged[-1]
        if a <= pb:
            if b > pb:
                merged[-1] = (pa, b)
        else:
            merged.append((a, b))
    return merged


def interval_contains(intervals, x: int) -> bool:
    """O(log k) membership test for sorted disjoint half-open intervals."""
    if not intervals:
        return False
    idx = bisect_right(intervals, (x, INF)) - 1
    if idx < 0:
        return False
    a, b = intervals[idx]
    return a <= x < b


def combine_mrt(s1, s2):
    """Associative product in Resettable-Tropical monoid M_RT:
    s = (has_reset, m_pre, m_suf, reset_count, length)."""
    h1, p1, q1, c1, l1 = s1
    h2, p2, q2, c2, l2 = s2
    if not h1 and not h2:
        m = p1 if p1 <= p2 else p2
        return (False, m, m, 0, l1 + l2)
    if not h1 and h2:
        return (True, p1 if p1 <= p2 else p2, q2, c2, l1 + l2)
    if h1 and not h2:
        return (True, p1, q1 if q1 <= p2 else p2, c1, l1 + l2)
    return (True, p1, q2, c1 + c2, l1 + l2)


def shift_mrt(s, delta: int):
    """Monoid automorphism tau_delta on M_RT."""
    h, p, q, c, l = s
    return (h, INF if p >= INF else p + delta, INF if q >= INF else q + delta, c, l)


def power_mrt(s, q_rep: int, delta0: int, step: int):
    """Exact O(1) closed form for prod_{i=0}^{q_rep-1} tau_{delta0 + i*step}(s)."""
    if q_rep <= 0:
        return (False, INF, INF, 0, 0)
    h, p, q_suf, c, l = s
    if not h:
        if p >= INF:
            return (False, INF, INF, 0, q_rep * l)
        m = p + delta0 + min(0, (q_rep - 1) * step)
        return (False, m, m, 0, q_rep * l)
    p_out = INF if p >= INF else p + delta0
    q_out = INF if q_suf >= INF else q_suf + delta0 + (q_rep - 1) * step
    return (True, p_out, q_out, q_rep * c, q_rep * l)


def _apply_right_mark(mark, s_right, off: int):
    mp, _, lo, ro, cmin, cid, rk = mark
    h2, p2, _, _, _ = s_right
    if ro:
        if p2 < INF and p2 + off < cmin:
            cmin = p2 + off
        ro = not h2
    return [mp, off, lo, ro, cmin, cid, rk]


def _apply_left_mark(mark, s_left, off: int):
    mp, _, lo, ro, cmin, cid, rk = mark
    h1, _, q1, c1, l1 = s_left
    if lo:
        if q1 < INF and q1 + off < cmin:
            cmin = q1 + off
        lo = not h1
    cid += c1
    rk += l1
    return [mp, off, lo, ro, cmin, cid, rk]


def build_refined_iet_sparse(n: int, phi_inv_pieces, yl_intervals, ineligible_intervals):
    """Refine Phi^-1 pieces at the O(r + zeta) endpoints of yl_intervals and ineligible_intervals.
    Runs strictly in O((r + zeta) log(r + zeta)) time and O(r + zeta) space."""
    cuts = {0, n}
    for a, _, w in phi_inv_pieces:
        cuts.add(a)
        cuts.add(a + w)
    for a, b in yl_intervals:
        cuts.add(a)
        cuts.add(b)
    for a, b in ineligible_intervals:
        cuts.add(a)
        cuts.add(b)
    sorted_cuts = sorted(cuts)

    # Index phi_inv_pieces by domain start for O(log r) lookup
    phi_sorted = sorted(phi_inv_pieces, key=lambda t: t[0])
    phi_starts = [t[0] for t in phi_sorted]

    pieces = []
    for idx in range(len(sorted_cuts) - 1):
        a = sorted_cuts[idx]
        b = sorted_cuts[idx + 1]
        w = b - a
        p_idx = bisect_right(phi_starts, a) - 1
        p_dom, p_img, _ = phi_sorted[p_idx]
        img = p_img + (a - p_dom)
        y = interval_contains(yl_intervals, a)
        e = not interval_contains(ineligible_intervals, a)
        val = a if e else INF
        summ = (True, INF, val, 1, 1) if y else (False, val, val, 0, 1)
        pieces.append({"dom": a, "img": img, "w": w, "summ": summ, "marks": []})
    return pieces


def run_tropical_rauzy_sparse(
    n: int,
    sa0: int,
    phi_inv_pieces,
    yl_intervals,
    ineligible_intervals,
    mark_positions,
    accelerated: bool = True,
):
    """Run right-end weighted Rauzy induction over M_RT strictly from O(r + zeta) sparse intervals.
    Returns (results_dict, step_or_phase_count, initial_piece_count) where
    results_dict[mp] = (class_min_eligible_sa, class_id_1based, exact_cyclic_rank)."""
    pieces = build_refined_iet_sparse(n, phi_inv_pieces, yl_intervals, ineligible_intervals)
    p0_count = len(pieces)

    # Attach marks in O(|M| log P0)
    dom_starts = [pc["dom"] for pc in pieces]
    all_marks = list(dict.fromkeys([sa0] + list(mark_positions)))
    for mp in all_marks:
        idx = bisect_right(dom_starts, mp) - 1
        pc = pieces[idx]
        off = mp - pc["dom"]
        y = interval_contains(yl_intervals, mp)
        e = not interval_contains(ineligible_intervals, mp)
        pc["marks"].append([mp, off, not y, True, mp if e else INF, 1 if y else 0, 0])

    D = n
    steps = 0
    while D > 1:
        steps += 1
        alpha = max(pieces, key=lambda pc: pc["dom"])
        beta = max(pieces, key=lambda pc: pc["img"])
        wa, wb = alpha["w"], beta["w"]
        assert alpha is not beta, "Disconnected cycle in Phi^-1"

        if wa > wb:
            if accelerated:
                W_loss = D - (alpha["img"] + wa)
                q_rep = (wa - 1) // W_loss
                if q_rep >= 1:
                    losers = [pc for pc in pieces if pc["img"] >= alpha["img"] + wa]
                    s_a = alpha["summ"]
                    keep_w = wa - q_rep * W_loss
                    losers_info = sorted(
                        ((pc["img"] - alpha["dom"], pc["img"] - alpha["dom"] + pc["w"], pc) for pc in losers),
                        key=lambda t: t[0],
                    )
                    loser_d0s = [t[0] for t in losers_info]
                    orig_summ = {id(pc): pc["summ"] for pc in losers}

                    for d0, _, pc in losers_info:
                        pwr = power_mrt(s_a, q_rep, d0, -W_loss)
                        pc["marks"] = [_apply_right_mark(m, pwr, m[1]) for m in pc["marks"]]
                        pc["summ"] = combine_mrt(pc["summ"], pwr)
                        pc["img"] -= q_rep * W_loss

                    keep_marks = []
                    for m in alpha["marks"]:
                        u = m[1]
                        if u < keep_w:
                            keep_marks.append(m)
                        else:
                            k = (wa - 1 - u) // W_loss
                            u_prime = u + k * W_loss
                            l_idx = bisect_right(loser_d0s, u_prime) - 1
                            d0, d1, pc = losers_info[l_idx]
                            assert d0 <= u_prime < d1
                            v = u_prime - d0
                            pre_a = power_mrt(s_a, k, d0, -W_loss)
                            left_tot = combine_mrt(orig_summ[id(pc)], pre_a)
                            right_tot = power_mrt(s_a, q_rep - 1 - k, d0 - (k + 1) * W_loss, -W_loss)
                            m2 = list(m)
                            m2[1] = v
                            m2 = _apply_left_mark(m2, left_tot, v)
                            m2 = _apply_right_mark(m2, right_tot, v)
                            pc["marks"].append(m2)
                    alpha["marks"] = keep_marks
                    alpha["w"] = keep_w
                    D -= q_rep * W_loss
                    continue

            pieces.remove(alpha)
            pieces.remove(beta)
            split_at = wa - wb
            aL_marks, aR_marks = [], []
            for m in alpha["marks"]:
                if m[1] < split_at:
                    aL_marks.append(m)
                else:
                    m2 = list(m)
                    m2[1] -= split_at
                    aR_marks.append(m2)
            aL = {"dom": alpha["dom"], "img": alpha["img"], "w": split_at, "summ": alpha["summ"], "marks": aL_marks}
            s_aR = shift_mrt(alpha["summ"], split_at)
            merged_marks = [_apply_right_mark(m, s_aR, m[1]) for m in beta["marks"]] + [
                _apply_left_mark(m, beta["summ"], m[1]) for m in aR_marks
            ]
            merged = {
                "dom": beta["dom"],
                "img": alpha["img"] + split_at,
                "w": wb,
                "summ": combine_mrt(beta["summ"], s_aR),
                "marks": merged_marks,
            }
            pieces.append(aL)
            pieces.append(merged)
            D -= wb

        elif wb > wa:
            if accelerated:
                W_loss = D - (beta["dom"] + wb)
                q_rep = (wb - 1) // W_loss
                if q_rep >= 1:
                    losers = [pc for pc in pieces if pc["dom"] >= beta["dom"] + wb]
                    s_b = beta["summ"]
                    keep_w = wb - q_rep * W_loss
                    losers_info = sorted(
                        ((pc["dom"] - beta["img"], pc["dom"] - beta["img"] + pc["w"], pc) for pc in losers),
                        key=lambda t: t[0],
                    )
                    loser_d0s = [t[0] for t in losers_info]
                    orig_summ = {id(pc): pc["summ"] for pc in losers}

                    for d0, _, pc in losers_info:
                        pwr = power_mrt(s_b, q_rep, d0 - (q_rep - 1) * W_loss, W_loss)
                        pc["marks"] = [_apply_left_mark(m, pwr, m[1]) for m in pc["marks"]]
                        pc["summ"] = combine_mrt(pwr, pc["summ"])
                        pc["dom"] -= q_rep * W_loss

                    keep_marks = []
                    for m in beta["marks"]:
                        u = m[1]
                        if u < keep_w:
                            keep_marks.append(m)
                        else:
                            k = (wb - 1 - u) // W_loss
                            u_prime = u + k * W_loss
                            l_idx = bisect_right(loser_d0s, u_prime) - 1
                            d0, d1, pc = losers_info[l_idx]
                            assert d0 <= u_prime < d1
                            v = u_prime - d0
                            left_tot = power_mrt(s_b, q_rep - 1 - k, d0 - (q_rep - 1) * W_loss, W_loss)
                            suf_b = power_mrt(s_b, k, d0 - (k - 1) * W_loss, W_loss)
                            right_tot = combine_mrt(suf_b, orig_summ[id(pc)])
                            m2 = list(m)
                            m2[1] = v
                            m2 = _apply_left_mark(m2, left_tot, v)
                            m2 = _apply_right_mark(m2, right_tot, v)
                            pc["marks"].append(m2)
                    beta["marks"] = keep_marks
                    beta["w"] = keep_w
                    D -= q_rep * W_loss
                    continue

            pieces.remove(alpha)
            pieces.remove(beta)
            split_at = wb - wa
            bL_marks, bR_marks = [], []
            for m in beta["marks"]:
                if m[1] < split_at:
                    bL_marks.append(m)
                else:
                    m2 = list(m)
                    m2[1] -= split_at
                    bR_marks.append(m2)
            bL = {"dom": beta["dom"], "img": beta["img"], "w": split_at, "summ": beta["summ"], "marks": bL_marks}
            s_bR = shift_mrt(beta["summ"], split_at)
            merged_marks = [_apply_right_mark(m, alpha["summ"], m[1]) for m in bR_marks] + [
                _apply_left_mark(m, s_bR, m[1]) for m in alpha["marks"]
            ]
            merged = {
                "dom": beta["dom"] + split_at,
                "img": alpha["img"],
                "w": wa,
                "summ": combine_mrt(s_bR, alpha["summ"]),
                "marks": merged_marks,
            }
            pieces.append(bL)
            pieces.append(merged)
            D -= wa

        else:
            pieces.remove(alpha)
            pieces.remove(beta)
            merged_marks = [_apply_right_mark(m, alpha["summ"], m[1]) for m in beta["marks"]] + [
                _apply_left_mark(m, beta["summ"], m[1]) for m in alpha["marks"]
            ]
            merged = {
                "dom": beta["dom"],
                "img": alpha["img"],
                "w": wa,
                "summ": combine_mrt(beta["summ"], alpha["summ"]),
                "marks": merged_marks,
            }
            pieces.append(merged)
            D -= wa

    assert len(pieces) == 1 and pieces[0]["w"] == 1
    hF, pF, qF, cF, lF = pieces[0]["summ"]
    assert lF == n and hF
    marks_by_pos = {}
    for mp, off, lo, ro, cmin, cid, rk in pieces[0]["marks"]:
        assert off == 0
        if lo and qF < INF and qF < cmin:
            cmin = qF
        if ro and pF < INF and pF < cmin:
            cmin = pF
        marks_by_pos[mp] = (cmin, cid, rk)

    _, cid0, rk0 = marks_by_pos[sa0]
    out = {}
    for mp in mark_positions:
        cmin, cid, rk = marks_by_pos[mp]
        out[mp] = (cmin, ((cid - cid0) % cF) + 1, (rk - rk0) % n)
    return out, steps, p0_count


# ---------------------------------------------------------------------------
# 3. Frozen Checks 1 through 7
# ---------------------------------------------------------------------------

def check_1_cyclic_plcp_and_clipped_yl():
    """Check 1: Exhaustive n=2..10 binary cyclic PLCP, terminal-gap injection <= r,
    and O(r) low-end clipped Y_L interval construction."""
    words_checked = 0
    pairs_checked = 0
    max_term_ratio = 0.0
    max_yl_cyc_minus_r = -999

    for n in range(2, 11):
        for bits in product(b"ab", repeat=n):
            T = bytes(bits)
            res = oracle_cyclic_bwt_sa_lcp(T)
            if res is None:
                continue
            sa, isa, bwt, lcp, plcp = res
            words_checked += 1

            # 1a) PLCP[(p+1)%n] >= PLCP[p] - 1
            for p in range(n):
                assert plcp[(p + 1) % n] >= plcp[p] - 1

            # 1b) Strict upward jumps (irreducible PLCP) occur ONLY at BWT run heads
            run_heads = {x for x in range(n) if x == 0 or bwt[x] != bwt[x - 1]}
            for p in range(n):
                if plcp[p] > plcp[(p - 1) % n] - 1:
                    assert isa[p] in run_heads

            # 1c) Terminal gap injection e |-> Psi(e) into BWT run heads excluding Psi(0) (hence <= r - 1)
            phi_inv_pieces, connections, sa0, r, terminals, psi = oracle_extract_sparse_inputs(T, sa, isa, bwt, lcp, 1)
            assert len(terminals) <= r - 1
            assert len(phi_inv_pieces) <= r + 2
            mapped_heads = [psi[e] for e in terminals]
            assert len(set(mapped_heads)) == len(mapped_heads)
            assert psi[0] in run_heads and psi[0] not in mapped_heads
            assert all(h in run_heads for h in mapped_heads)
            # (sa0 - 1) % n always starts its F-bucket, so it is a terminal gap with Y_{e0} == 0
            e0 = isa[(sa0 - 1) % n]
            assert e0 in terminals and lcp[e0] == 0
            max_term_ratio = max(max_term_ratio, len(terminals) / r)

            # 1d) O(r) low-end clipped Y_L intervals match exact Y_L for all L in 1..n-1
            for L in range(1, n):
                conns_L = [(p_end, clen, min(L, lcp[e])) for (p_end, clen, _), e in zip(connections, terminals)]
                yl_ints = build_yl_intervals_from_clipped_connections(n, sa0, conns_L, L)
                # Verify exact membership at every position p in 0..n-1
                for p in range(n):
                    expected = (isa[p] == 0) or (plcp[p] < L)
                    got = interval_contains(yl_ints, p)
                    assert got == expected, f"Y_L mismatch on {T} L={L} p={p}"
                # Count cyclic Y_L intervals (if both 0 and n-1 are in Y_L, linear count is cyclic + 1)
                cyc_cnt = len(yl_ints)
                if cyc_cnt >= 2 and yl_ints[0][0] == 0 and yl_ints[-1][1] == n:
                    cyc_cnt -= 1
                assert cyc_cnt <= r - 1, f"cyc_cnt={cyc_cnt} > r-1={r-1}"
                max_yl_cyc_minus_r = max(max_yl_cyc_minus_r, cyc_cnt - r)
                pairs_checked += 1

    # Explicit regression for Lemma 1(1) index alignment: PLCP[p] > PLCP[(p-1)%n] - 1 => ISA[p] is a run head
    sa_aab, isa_aab, bwt_aab, _, plcp_aab = oracle_cyclic_bwt_sa_lcp(b"aab")
    run_heads_aab = {x for x in range(3) if x == 0 or bwt_aab[x] != bwt_aab[x - 1]}
    assert plcp_aab[0] > plcp_aab[2] - 1 and isa_aab[0] in run_heads_aab and isa_aab[2] not in run_heads_aab

    print(
        f"[Check 1 PASS] Cyclic PLCP, terminal-gap injection (<= r-1), and O(r) clipped Y_L: "
        f"{words_checked} primitive binary words (n=2..10), {pairs_checked} (word, L) pairs; "
        f"max |terminals|/r = {max_term_ratio:.3f}, max (|Y_L|_cyc - r) = {max_yl_cyc_minus_r}."
    )


def check_2_seam_and_run_end_obstructions():
    """Check 2: Primary-seam invariance of m(C), exhaustive minimality (n=7) for Mode A and Mode B
    run-end obstructions, and parametric Mode C unbounded rank-separation family T_{k,L}."""
    # 2a) Primary-seam invariance & exactness of m(C) on n=2..9 binary words
    seam_queries = 0
    for n in range(2, 10):
        for bits in product(b"ab", repeat=n):
            T = bytes(bits)
            res = oracle_cyclic_bwt_sa_lcp(T)
            if res is None:
                continue
            sa, isa, bwt, lcp, plcp = res
            for L in range(1, n):
                # Partition ranks into cyclic length-L prefix classes
                classes = []
                cur = []
                for x in range(n):
                    if x == 0 or lcp[x] < L:
                        if cur:
                            classes.append(cur)
                        cur = [x]
                    else:
                        cur.append(x)
                if cur:
                    classes.append(cur)
                for cls in classes:
                    m_c = min(sa[x] for x in cls)
                    for x in cls:
                        p = sa[x]
                        if p + L > n:
                            continue
                        # Direct physical substring check (non-wrapping)
                        w = T[p:p + L]
                        earlier_ov = [q for q in range(p) if T[q:q + L] == w]
                        earlier_ord = [q for q in range(p - L + 1) if T[q:q + L] == w]
                        assert (m_c < p) == bool(earlier_ov)
                        assert (m_c <= p - L) == bool(earlier_ord)
                        if earlier_ov:
                            assert m_c == earlier_ov[0] and m_c + L <= n and T[m_c:m_c + L] == w
                        if earlier_ord:
                            assert m_c == earlier_ord[0] and m_c <= p - L and T[m_c:m_c + L] == w
                        seam_queries += 1

    # 2b) Exhaustive minimality search over binary words n=2..7 for Mode A and Mode B
    mode_a_below_7 = False
    mode_b_below_7 = False
    for n in range(2, 7):
        for bits in product(b"ab", repeat=n):
            T = bytes(bits)
            res = oracle_cyclic_bwt_sa_lcp(T)
            if res is None:
                continue
            sa, isa, bwt, lcp, plcp = res
            ends = oracle_bwt_run_ends(bwt, sa)
            for L in range(1, n):
                classes, cur = [], []
                for x in range(n):
                    if x == 0 or lcp[x] < L:
                        if cur:
                            classes.append(cur)
                        cur = [x]
                    else:
                        cur.append(x)
                if cur:
                    classes.append(cur)
                for cls in classes:
                    if len(cls) < 2:
                        continue
                    cls_ends = [x for x in cls if x in ends]
                    pos = sorted(sa[x] for x in cls)
                    q = pos[0]
                    if not cls_ends:
                        if any(q < p and p + L <= n for p in pos):
                            mode_a_below_7 = True
                    elif any(bwt[x] != bwt[x - 1] for x in cls[1:]):
                        min_end = min(sa[x] for x in cls_ends)
                        if any(q < p <= min_end and p + L <= n for p in pos):
                            mode_b_below_7 = True
    assert not mode_a_below_7, "Found Mode A at n < 7!"
    assert not mode_b_below_7, "Found Mode B at n < 7!"

    # Verify explicit n=7 witnesses: Mode A (aaabaab, L=2) and Mode B (ababbab, L=2)
    # Mode A:
    Ta = b"aaabaab"
    sa_a, isa_a, bwt_a, lcp_a, _ = oracle_cyclic_bwt_sa_lcp(Ta)
    ends_a = oracle_bwt_run_ends(bwt_a, sa_a)
    cls_a = [x for x in range(len(Ta)) if (Ta[sa_a[x]:] + Ta[:sa_a[x]])[:2] == b"ab"]
    assert cls_a == [3, 4]
    assert all(x not in ends_a for x in cls_a)
    assert sorted(sa_a[x] for x in cls_a) == [2, 5]
    assert Ta[2:4] == Ta[5:7] == b"ab" and 2 <= 5 - 2

    # Mode B:
    Tb = b"ababbab"
    sa_b, isa_b, bwt_b, lcp_b, _ = oracle_cyclic_bwt_sa_lcp(Tb)
    ends_b = oracle_bwt_run_ends(bwt_b, sa_b)
    cls_b = [x for x in range(len(Tb)) if (Tb[sa_b[x]:] + Tb[:sa_b[x]])[:2] == b"ba"]
    assert cls_b == [3, 4, 5]
    cls_b_ends = [x for x in cls_b if x in ends_b]
    assert cls_b_ends == [3, 4]
    assert bwt_b[3] != bwt_b[4]  # genuine internal BWT run boundary inside prefix class!
    assert min(sa_b[x] for x in cls_b_ends) == 4
    assert sa_b[5] == 1 and 5 not in ends_b and Tb[1:3] == Tb[4:6] == b"ba" and 1 <= 4 - 2

    # 2c) Parametric Mode C family T_{k,L}: target p has ordinary source q=0 <= p-L in same prefix class,
    #     yet ALL 2k rank neighbours within radius k have SA > p!
    # Construction: U = bytes of length L (distinct bytes >= 100), separators s_0 < s_1 < ... < s_{2k+1} < 100.
    # Place: q=0: U + s_0; p: U + s_{k+1}; and 2k later distractors U + s_1 .. U + s_k and U + s_{k+2} .. U + s_{2k+1}.
    # In cyclic rotation order, the (2k+2) rotations starting with U are ordered by their following separator:
    #   rank 0 in class: U s_0 (pos 0)
    #   ranks 1..k:      U s_1 .. U s_k (all pos > p)
    #   rank k+1:        U s_{k+1} (pos p!)
    #   ranks k+2..2k+1: U s_{k+2} .. U s_{2k+1} (all pos > p)
    # Wait: all k neighbours on the LEFT (ranks 1..k) and all k neighbours on the RIGHT (ranks k+2..2k+1) have SA > p!
    # So radius-k neighbour sweep finds ZERO earlier sources for p, while m(C) = 0 <= p - L!
    mode_c_cases = 0
    for k in range(1, 9):
        for L in (2, 4, 8, 16):
            U = bytes(range(100, 100 + L))
            # Build T_{k,L}: [U, s_0], [U, s_{k+1}], then [U, s_1..s_k], [U, s_{k+2}..s_{2k+1}]
            parts = [U + bytes([1]), U + bytes([k + 2])]
            for idx in range(2, k + 2):
                parts.append(U + bytes([idx]))
            for idx in range(k + 3, 2 * k + 3):
                parts.append(U + bytes([idx]))
            T = b"".join(parts)
            sa, isa, bwt, lcp, _ = oracle_cyclic_bwt_sa_lcp(T)
            p = L + 1  # start of second U
            xp = isa[p]
            cls = [x for x in range(len(T)) if (T[sa[x]:] + T[:sa[x]])[:L] == U]
            assert len(cls) == 2 * k + 2
            assert min(sa[x] for x in cls) == 0 <= p - L
            # Every rank within distance k of xp (excluding xp itself) has SA > p!
            for y in range(max(0, xp - k), min(len(T), xp + k + 1)):
                if y != xp:
                    assert sa[y] > p, f"Mode C failed for k={k}, L={L}"
            mode_c_cases += 1

    print(
        f"[Check 2 PASS] Primary-seam exactness ({seam_queries} non-wrapping queries); "
        f"binary minimality n=7 proved for Mode A (aaabaab, L=2, I(ab)=[3,4]) and Mode B "
        f"(ababbab, L=2, I(ba)=[3,4,5], run-ends [3,4] min SA=4 vs interior rank 5 SA=1); "
        f"Mode C verified across {mode_c_cases} (k, L) instances (k=1..8, L in {{2,4,8,16}})."
    )


def check_3_monoid_algebraic_laws():
    """Check 3: Associativity, identity, shift automorphism, and O(1) power_mrt exactness."""
    e = (False, INF, INF, 0, 0)
    # Build diverse finite test set of M_RT elements (including INF, h=False, h=True)
    elems = [e]
    for h in (False, True):
        for p in (0, 5, INF):
            for q in ((p,) if not h else (0, 3, INF)):
                c = 0 if not h else 1
                elems.append((h, p, q, c, 2))
    # Identity + shift automorphism + associativity
    assoc_cnt = 0
    for a in elems:
        assert combine_mrt(e, a) == a
        assert combine_mrt(a, e) == a
    for a in elems:
        for b in elems:
            ab = combine_mrt(a, b)
            for delta in (-7, 0, 11):
                assert shift_mrt(ab, delta) == combine_mrt(shift_mrt(a, delta), shift_mrt(b, delta))
            for c in elems:
                assert combine_mrt(ab, c) == combine_mrt(a, combine_mrt(b, c))
                assoc_cnt += 1

    # Exactness of O(1) power_mrt vs iterated product for q_rep=0..8, positive/negative/zero steps
    pwr_cnt = 0
    for s in elems:
        for delta0 in (-10, 0, 17):
            for step in (-13, -1, 0, 1, 9):
                acc = e
                for q_rep in range(0, 9):
                    assert power_mrt(s, q_rep, delta0, step) == acc, f"power_mrt fail {s} q={q_rep}"
                    acc = combine_mrt(acc, shift_mrt(s, delta0 + q_rep * step))
                    pwr_cnt += 1

    print(
        f"[Check 3 PASS] M_RT algebraic laws: {assoc_cnt} associativity triples, "
        f"identity & shift-automorphism checks, and {pwr_cnt} O(1) affine-shift power checks ALL EXACT."
    )


def check_4_tropical_rauzy_exactness():
    """Check 4: Exhaustive n=2..9 binary (elementary AND accelerated, all-eligible AND sparse-eligible)
    plus random byte words up to n=600, verifying exact (rank, class_id, m(C)) from O(r) inputs only."""
    exh_pairs = 0
    total_elem_steps = 0
    total_acc_phases = 0
    for n in range(2, 10):
        for bits in product(b"ab", repeat=n):
            T = bytes(bits)
            res = oracle_cyclic_bwt_sa_lcp(T)
            if res is None:
                continue
            sa, isa, bwt, lcp, plcp = res
            for L in range(1, n):
                phi_pieces, conns, sa0, r, _, _ = oracle_extract_sparse_inputs(T, sa, isa, bwt, lcp, L)
                yl_ints = build_yl_intervals_from_clipped_connections(n, sa0, conns, L)
                # Non-trivial sparse ineligible intervals to test general eligibility filtering too
                inelig_ints = merge_intervals([(p, p + 1) for p in range(n) if p % 4 == 1])
                marks = list(range(n))

                out_acc, ph, p0 = run_tropical_rauzy_sparse(
                    n, sa0, phi_pieces, yl_ints, inelig_ints, marks, accelerated=True
                )
                assert p0 <= 3 * r + 2 * len(inelig_ints) + 3
                total_acc_phases += ph

                if n <= 8:
                    out_el, st, _ = run_tropical_rauzy_sparse(
                        n, sa0, phi_pieces, yl_ints, inelig_ints, marks, accelerated=False
                    )
                    assert out_el == out_acc
                    total_elem_steps += st

                # Verify against direct oracle
                cur_cid = 0
                rank_cid = [0] * n
                class_elig = {}
                for x in range(n):
                    if x == 0 or lcp[x] < L:
                        cur_cid += 1
                    rank_cid[x] = cur_cid
                    if not interval_contains(inelig_ints, sa[x]):
                        class_elig.setdefault(cur_cid, []).append(sa[x])
                for p in marks:
                    cid_true = rank_cid[isa[p]]
                    cmin_true = min(class_elig[cid_true]) if cid_true in class_elig else INF
                    assert out_acc[p] == (cmin_true, cid_true, isa[p])
                exh_pairs += 1

    # Random byte/ternary words up to n=600
    rng = random.Random(777)
    rand_checked = 0
    for trial in range(40):
        # Mix repetitive and semi-random blocks
        motif_len = rng.randint(6, 15)
        motifs = [bytes(rng.choices(range(1, 8), k=motif_len)) for _ in range(4)]
        T = b"".join(rng.choice(motifs) + bytes([rng.randint(1, 8)]) for _ in range(rng.randint(15, 35)))
        res = oracle_cyclic_bwt_sa_lcp(T)
        if res is None:
            continue
        sa, isa, bwt, lcp, plcp = res
        n = len(T)
        L = rng.choice([4, 8, 12])
        if L >= n:
            continue
        phi_pieces, conns, sa0, r, _, _ = oracle_extract_sparse_inputs(T, sa, isa, bwt, lcp, L)
        yl_ints = build_yl_intervals_from_clipped_connections(n, sa0, conns, L)
        marks = sorted(rng.sample(range(n), min(n, 80)))
        out_acc, ph, p0 = run_tropical_rauzy_sparse(n, sa0, phi_pieces, yl_ints, [], marks, accelerated=True)
        assert p0 <= 3 * r + 3
        cur_cid = 0
        rank_cid = [0] * n
        class_sa = {}
        for x in range(n):
            if x == 0 or lcp[x] < L:
                cur_cid += 1
            rank_cid[x] = cur_cid
            class_sa.setdefault(cur_cid, []).append(sa[x])
        for p in marks:
            cid_true = rank_cid[isa[p]]
            assert out_acc[p] == (min(class_sa[cid_true]), cid_true, isa[p])
        rand_checked += 1

    print(
        f"[Check 4 PASS] Sparse O(r)-input tropical Rauzy exactness: "
        f"{exh_pairs} exhaustive binary (word, L) pairs (n=2..9) + {rand_checked} repetitive byte blocks ALL EXACT "
        f"(n<=8 elementary steps={total_elem_steps} vs n<=9 acc phases={total_acc_phases})."
    )


def build_repair_slp_boundaries(T: bytes):
    """Build a deterministic RePair-style straight-line grammar (SLP) over T and return the set
    of top-level/nonterminal rule-boundary positions (plus boundary signature per window [p, p+L))."""
    seq = list(T)
    next_sym = 256
    rules = {}  # sym -> (left, right)
    lengths = {b: 1 for b in range(256)}
    while len(seq) >= 4:
        counts = {}
        for i in range(len(seq) - 1):
            pair = (seq[i], seq[i + 1])
            counts[pair] = counts.get(pair, 0) + 1
        best_pair, best_cnt = max(counts.items(), key=lambda kv: (kv[1], kv[0]))
        if best_cnt < 2:
            break
        sym = next_sym
        next_sym += 1
        rules[sym] = best_pair
        lengths[sym] = lengths[best_pair[0]] + lengths[best_pair[1]]
        new_seq = []
        i = 0
        while i < len(seq):
            if i + 1 < len(seq) and (seq[i], seq[i + 1]) == best_pair:
                new_seq.append(sym)
                i += 2
            else:
                new_seq.append(seq[i])
                i += 1
        seq = new_seq

    # Compute top-level root-sequence cut positions and full internal parse-tree depth profile
    root_cuts = set()
    pos = 0
    for s in seq:
        root_cuts.add(pos)
        pos += lengths[s]
    root_cuts.add(pos)

    # Record depth of lowest common split at every internal boundary i in 0..len(T)
    boundary_depth = [0] * (len(T) + 1)

    def mark_depths(sym, start, depth):
        if sym < 256:
            return
        a, b = rules[sym]
        mid = start + lengths[a]
        boundary_depth[mid] = depth + 1
        mark_depths(a, start, depth + 1)
        mark_depths(b, mid, depth + 1)

    pos = 0
    for s in seq:
        boundary_depth[pos] = 0
        mark_depths(s, pos, 0)
        pos += lengths[s]
    boundary_depth[len(T)] = 0
    return seq, rules, root_cuts, boundary_depth


def check_5_grammar_boundary_invariance():
    """Check 5: Verify concrete small witness + structured SLP where Wheeler prefix class + m(C)
    pairs (q, p) across completely different grammar boundaries."""
    # Small non-symmetric witness where RePair pairs frequent surrounding bigrams differently
    # around two occurrences of "abcd" (e.g. heavy "xa", "bc", "dy" vs heavy "ab", "cd"):
    T = b"xaxaxaxabcdydydydy_ababab_cdcdcd_abcd!"
    sa, isa, bwt, lcp, plcp = oracle_cyclic_bwt_sa_lcp(T)
    n = len(T)
    L = 4
    seq, rules, root_cuts, bdepth = build_repair_slp_boundaries(T)

    phi_pieces, conns, sa0, r, _, _ = oracle_extract_sparse_inputs(T, sa, isa, bwt, lcp, L)
    yl_ints = build_yl_intervals_from_clipped_connections(n, sa0, conns, L)
    marks = list(range(n - L + 1))
    out, _, _ = run_tropical_rauzy_sparse(n, sa0, phi_pieces, yl_ints, [], marks, accelerated=True)

    cross_sig_pairs = []
    for p in marks:
        q, cid, rk = out[p]
        if q <= p - L:
            sig_q = tuple(bdepth[q + i] for i in range(L + 1))
            sig_p = tuple(bdepth[p + i] for i in range(L + 1))
            assert T[q:q + L] == T[p:p + L]
            if sig_q != sig_p:
                cross_sig_pairs.append((q, p, T[p:p + L].decode(), sig_q, sig_p))
    assert len(cross_sig_pairs) > 0, "Expected cross-grammar-boundary ordinary copies!"
    sample = cross_sig_pairs[0]
    print(
        f"[Check 5 PASS] Grammar-boundary invariance on RePair SLP of |T|={n} (L={L}): "
        f"{len(cross_sig_pairs)} ordinary copies paired across distinct parse-tree boundary signatures "
        f"(e.g. w={sample[2]!r} at q={sample[0]} sig={sample[3]} -> p={sample[1]} sig={sample[4]})."
    )


def check_6_rle1_4zeta_and_obstructions():
    """Check 6: 4*zeta RLE1 seam-trigger theorem, sharp L>=3 exit-state synchronization,
    decoded non-overlap iff, tropical m_clean(C), and all 4 RLE1 obstruction/sharpness witnesses."""
    rng = random.Random(20261209)
    streams_checked = 0
    clean_windows_checked = 0
    clean_pairs_iff_checked = 0

    for _ in range(1000):
        n_target = rng.randint(14, 38)
        buf = []
        last, run = None, 0
        while len(buf) < n_target:
            if run == 4:
                buf.append(rng.choice([0, 1, 2, 3]))
                last, run = None, 0
            else:
                b = rng.choice([1, 2]) if rng.random() < 0.72 else 3
                run = run + 1 if b == last else 1
                last = b
                buf.append(b)
        if run == 4:
            buf.append(rng.choice([0, 1, 2, 3]))
        T = bytes(buf)
        n = len(T)
        res = oracle_cyclic_bwt_sa_lcp(T)
        if res is None:
            continue
        sa, isa, bwt, lcp, plcp = res
        outputs, entry_st, exit_st, count_pos, out_offs = oracle_rle1_decode(T)
        zeta = len(count_pos)
        b_rle1_ints = build_rle1_trigger_intervals(n, count_pos)
        b_rle1_set = {j - d for j in count_pos for d in range(4) if j - d >= 0}
        assert len(b_rle1_set) <= 4 * zeta
        assert len(b_rle1_ints) <= zeta

        # Verify zeta-entry prefix-sum formula for out_offs[p]
        for p in range(n + 1):
            expected_off = p + sum(T[j] - 1 for j in count_pos if j < p)
            assert out_offs[p] == expected_off

        for L in (1, 2, 3, 4, 6, 8):
            if L >= n:
                continue
            # 6a) Per-step & output-byte universality (all L >= 1) and exit-state synchronization (all L >= 3)
            for p in range(n - L + 1):
                if p not in b_rle1_set:
                    w = T[p:p + L]
                    actual_steps = outputs[p:p + L]
                    actual_out = b"".join(actual_steps)
                    actual_exit = exit_st[p + L - 1]
                    bot_steps, bot_exit = rle1_word_eval_steps(w, (None, 0))
                    assert actual_steps == bot_steps
                    assert actual_out == b"".join(bot_steps)
                    if L >= 3:
                        assert actual_exit == bot_exit
                    clean_windows_checked += 1

            # 6b) Exact decoded non-overlap iff + sparse tropical m_clean(C) check
            if L in (2, 3, 4, 8):
                phi_pieces, conns, sa0, r, _, _ = oracle_extract_sparse_inputs(T, sa, isa, bwt, lcp, L)
                yl_ints = build_yl_intervals_from_clipped_connections(n, sa0, conns, L)
                marks = list(range(n - L + 1))
                out_clean, _, p0 = run_tropical_rauzy_sparse(
                    n, sa0, phi_pieces, yl_ints, b_rle1_ints, marks, accelerated=True
                )
                assert p0 <= 3 * r + 2 * zeta + 3

                # Compare against direct oracle
                cur_cid = 0
                rank_cid = [0] * n
                clean_by_cid = {}
                for x in range(n):
                    if x == 0 or lcp[x] < L:
                        cur_cid += 1
                    rank_cid[x] = cur_cid
                    if sa[x] not in b_rle1_set:
                        clean_by_cid.setdefault(cur_cid, []).append(sa[x])
                for p in marks:
                    cid_true = rank_cid[isa[p]]
                    cmin_true = min(clean_by_cid[cid_true]) if cid_true in clean_by_cid else INF
                    assert out_clean[p] == (cmin_true, cid_true, isa[p])
                    if p not in b_rle1_set and cmin_true < p:
                        q = cmin_true
                        assert outputs[q:q + L] == outputs[p:p + L]
                        assert b"".join(outputs[q:q + L]) == b"".join(outputs[p:p + L])
                        if L >= 3:
                            assert exit_st[q + L - 1] == exit_st[p + L - 1]
                        out_len_q = out_offs[q + L] - out_offs[q]
                        out_len_p = out_offs[p + L] - out_offs[p]
                        assert out_len_q == out_len_p
                        assert out_offs[q] < out_offs[p]
                        assert (out_offs[q] + out_len_q <= out_offs[p]) == (q + L <= p)
                        clean_pairs_iff_checked += 1
        streams_checked += 1

    # 6c) Witness 1: Minimum-position poisoning (valid n=10 L=2 & L=4, plus canonical n=10 L=2)
    T_p2 = bytes([2, 2, 2, 2, 1, 2, 1, 2, 1, 1])
    outs, _, _, cpos, _ = oracle_rle1_decode(T_p2)
    assert cpos == [4]
    assert T_p2[3:5] == T_p2[5:7] == T_p2[7:9] == bytes([2, 1])
    assert b"".join(outs[3:5]) == bytes([2, 2]) != bytes([2, 1]) == b"".join(outs[5:7]) == b"".join(outs[7:9])
    sa_p2 = oracle_cyclic_bwt_sa_lcp(T_p2)[0]
    b_p2 = {j - d for j in cpos for d in range(4) if j - d >= 0}
    cls_p2 = [sa_p2[x] for x in range(len(T_p2)) if (T_p2[sa_p2[x]:] + T_p2[:sa_p2[x]])[:2] == bytes([2, 1])]
    assert min(cls_p2) == 3 and min(p for p in cls_p2 if p not in b_p2) == 5

    T_p4 = bytes([2, 2, 2, 2, 1, 2, 1, 3, 2, 1, 2, 1, 3, 2, 1, 2, 1, 3])
    outs4, _, _, cpos4, _ = oracle_rle1_decode(T_p4)
    assert cpos4 == [4]
    assert T_p4[3:7] == T_p4[8:12] == T_p4[13:17] == bytes([2, 1, 2, 1])
    assert b"".join(outs4[3:7]) == bytes([2, 2, 2, 1]) != bytes([2, 1, 2, 1]) == b"".join(outs4[8:12]) == b"".join(outs4[13:17])

    T_p2_canon = bytes([2, 2, 2, 2, 1, 3, 2, 1, 2, 1])
    outs_c, _, _, cpos_c, _ = oracle_rle1_decode(T_p2_canon)
    assert rle1_encode_canonical(b"".join(outs_c)) == T_p2_canon
    assert cpos_c == [4]
    assert T_p2_canon[3:5] == T_p2_canon[6:8] == T_p2_canon[8:10] == bytes([2, 1])
    assert b"".join(outs_c[3:5]) == bytes([2, 2]) != bytes([2, 1]) == b"".join(outs_c[6:8]) == b"".join(outs_c[8:10])
    sa_pc = oracle_cyclic_bwt_sa_lcp(T_p2_canon)[0]
    b_pc = {j - d for j in cpos_c for d in range(4) if j - d >= 0}
    cls_pc = [sa_pc[x] for x in range(len(T_p2_canon)) if (T_p2_canon[sa_pc[x]:] + T_p2_canon[:sa_pc[x]])[:2] == bytes([2, 1])]
    assert min(cls_pc) == 3 and min(p for p in cls_pc if p not in b_pc) == 6

    # 6d) Witness 2: Sharp exit-state non-synchronization at L=2 outside B_RLE1 (canonical)
    T_l2 = bytes([2, 1, 1, 2, 1, 1, 1, 2])
    outs_l2, ent_l2, ext_l2, cpos_l2, _ = oracle_rle1_decode(T_l2)
    assert rle1_encode_canonical(b"".join(outs_l2)) == T_l2
    assert cpos_l2 == []  # B_RLE1 is EMPTY!
    assert T_l2[1:3] == T_l2[5:7] == bytes([1, 1])
    assert outs_l2[1:3] == outs_l2[5:7] == [b"\x01", b"\x01"]
    assert ext_l2[2] == (1, 2) != (1, 3) == ext_l2[6]

    T_00 = bytes([0, 0])
    outs_00, _, ext_00, cpos_00, _ = oracle_rle1_decode(T_00)
    assert rle1_encode_canonical(b"".join(outs_00)) == T_00 and cpos_00 == []
    assert outs_00[0:1] == outs_00[1:2] == [b"\x00"] and ext_00[0] == (0, 1) != (0, 2) == ext_00[1]

    # 6e) Witness 3: Unbounded left-context parity obstruction (valid 1^{5k}2 and canonical 255^{5k}2)
    for d in (5, 15, 50):
        k_blk = (d // 5) + 4
        T_par = bytes([1] * (5 * k_blk) + [2])
        _, ent_par, _, _, _ = oracle_rle1_decode(T_par)
        p1 = 5 * ((d // 5) + 2) + 4  # count byte: state (1, 4)
        p2 = p1 - 1                  # 4th literal: state (1, 3)
        assert T_par[p1 - d:p1] == T_par[p2 - d:p2] == bytes([1] * d)
        assert ent_par[p1] == (1, 4) and ent_par[p2] == (1, 3)

        T_par_c = bytes([255] * (5 * k_blk) + [2])
        outs_pc, ent_pc, _, _, _ = oracle_rle1_decode(T_par_c)
        assert rle1_encode_canonical(b"".join(outs_pc)) == T_par_c
        assert T_par_c[p1 - d:p1] == T_par_c[p2 - d:p2] == bytes([255] * d)
        assert ent_pc[p1] == (255, 4) and ent_pc[p2] == (255, 3)

    # 6f) Witness 4: Accidental trigger-equals-clean and canonical trigger-regime interior-cut split
    T_acc = bytes([1, 1, 1, 1, 1, 2, 1, 2])
    outs_acc, _, ext_acc, cpos_acc, _ = oracle_rle1_decode(T_acc)
    assert rle1_encode_canonical(b"".join(outs_acc)) == T_acc
    assert cpos_acc == [4]  # q=4 is IN B_RLE1 (count byte with count=1 for byte 1)
    assert T_acc[4:6] == T_acc[6:8] == bytes([1, 2])
    assert outs_acc[4:6] == outs_acc[6:8] == [b"\x01", b"\x02"]
    assert ext_acc[5] == ext_acc[7] == (2, 1)

    T_cut = bytes([0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1])
    outs_cut, ent_cut, ext_cut, cpos_cut, offs_cut = oracle_rle1_decode(T_cut)
    assert rle1_encode_canonical(b"".join(outs_cut)) == T_cut
    assert cpos_cut == [4, 9]
    b_cut = {j - d for j in cpos_cut for d in range(4) if j - d >= 0}
    assert 3 in b_cut and 9 in b_cut  # both positions are excluded by B_RLE1
    assert T_cut[3:6] == T_cut[9:12] == bytes([0, 0, 1])
    assert ent_cut[3] == (0, 3) and ent_cut[9] == (1, 4)
    assert b"".join(outs_cut[3:6]) == b"".join(outs_cut[9:12]) == bytes([0, 1])
    assert ext_cut[5] == ext_cut[11] == (1, 1)
    assert outs_cut[3:6] == [b"\x00", b"", b"\x01"] != [b"", b"\x00", b"\x01"] == outs_cut[9:12]
    assert (offs_cut[4] - offs_cut[3]) == 1 != 0 == (offs_cut[10] - offs_cut[9])

    print(
        f"[Check 6 PASS] RLE1 4*zeta theorem & obstructions: {streams_checked} valid RLE1 streams, "
        f"{clean_windows_checked} clean windows (per-step L in {{1,2,3,4,6,8}}, exit-sync L>=3), "
        f"{clean_pairs_iff_checked} clean decoded-non-overlap iff + m_clean Rauzy checks; "
        f"all 4 witnesses + canonical/interior-cut boundary checks verified."
    )


def make_benchmarks():
    """Three deterministic synthetic benchmarks modelling mibz2 Wikidata JSON, JSONL, and RLE1-rich text."""
    # 1. JSON-like (Wikidata density r/n ~ 0.08)
    keys = [b'{"id":', b',"type":"item","labels":{"en":"', b'"},"claims":{"P31":"Q', b'"}}\n']
    vals = [b"alpha", b"beta", b"gamma", b"delta", b"epsilon"]
    json_recs = [
        keys[0] + str(1000 + (i % 17)).encode()
        + keys[1] + vals[i % 5] + b"_" + str(i % 7).encode()
        + keys[2] + str(5 + (i % 9)).encode() + keys[3]
        for i in range(60)
    ]
    T_json = b"".join(json_recs)

    # 2. JSONL-like with higher diversity (r/n ~ 0.14)
    rng = random.Random(1337)
    tags = [b"entity", b"lexeme", b"property", b"claim", b"rank", b"snak", b"value", b"qual"]
    jsonl_recs = []
    for i in range(65):
        t1, t2 = tags[i % len(tags)], tags[(i * 3 + 1) % len(tags)]
        num = str(100 + (i * 11) % 37).encode()
        mid = bytes(rng.choices(b"abcdefgh01234567", k=8))
        jsonl_recs.append(b'{"k":"' + t1 + b'","v":"' + t2 + b'_' + num + b'","h":"' + mid + b'"}\n')
    T_jsonl = b"".join(jsonl_recs)

    # 3. Valid RLE1-rich repetitive encoded block (with genuine count bytes + repeating schema)
    rle_chunks = []
    for i in range(110):
        # Mix literal repetitive fields with genuine valid RLE1 run-4 + count byte packets
        if i % 5 == 0:
            run_b = bytes([65 + (i % 3)]) * 4 + bytes([1 + (i % 4)])
        else:
            run_b = b"AB"
        rle_chunks.append(
            b"REC:" + str(10 + (i % 6)).encode() + b":BODY_" + run_b + b":TAIL_" + str(i % 4).encode() + b";"
        )
    T_rle = b"".join(rle_chunks)
    return [("json_like", T_json), ("jsonl_like", T_jsonl), ("rle1_rich", T_rle)]


def check_7_sweep_comparison():
    """Check 7: Frozen apples-to-apples comparison vs run-end-only and k-local neighbour sweep."""
    print("[Check 7] Apples-to-apples comparison on sparse writer marks (stride 8, ordinary copies q <= p - L):")
    header = (
        f"  {'corpus':10s} {'n':>5s} {'r':>4s} {'r/n':>5s} {'zeta':>4s} {'L':>2s} {'|M|':>4s} "
        f"{'P0/r':>5s} {'ph/r':>5s} | {'runEnd':>7s} {'k=1':>7s} {'k=2':>7s} {'k=4':>7s} {'m(C)':>7s} {'mClean':>7s} | {'xGram':>6s}"
    )
    print(header)
    print("  " + "-" * (len(header) - 2))

    for name, T in make_benchmarks():
        res = oracle_cyclic_bwt_sa_lcp(T)
        assert res is not None
        sa, isa, bwt, lcp, plcp = res
        n = len(T)
        rle = oracle_rle1_decode(T)
        assert rle is not None
        outputs, _, exit_st, count_pos, _ = rle
        zeta = len(count_pos)
        b_rle1_ints = build_rle1_trigger_intervals(n, count_pos)
        b_rle1_set = {j - d for j in count_pos for d in range(4) if j - d >= 0}
        ends = oracle_bwt_run_ends(bwt, sa)
        _, _, _, bdepth = build_repair_slp_boundaries(T)

        for L in (8, 16):
            phi_pieces, conns, sa0, r, _, _ = oracle_extract_sparse_inputs(T, sa, isa, bwt, lcp, L)
            yl_ints = build_yl_intervals_from_clipped_connections(n, sa0, conns, L)
            marks = list(range(0, n - L + 1, 8))

            out_enc, phases, p0 = run_tropical_rauzy_sparse(n, sa0, phi_pieces, yl_ints, [], marks, accelerated=True)
            assert p0 <= 3 * r + 3

            # Also run RLE1 clean-source pass (and verify every hit!)
            out_cln, phases_cln, p0_cln = run_tropical_rauzy_sparse(
                n, sa0, phi_pieces, yl_ints, b_rle1_ints, marks, accelerated=True
            )
            assert p0_cln <= 3 * r + 2 * zeta + 3

            # Build direct oracle tables for run-end-only and k-local sweep
            cur_cid = 0
            rank_cid = [0] * n
            class_sa = {}
            class_end_sa = {}
            for x in range(n):
                if x == 0 or lcp[x] < L:
                    cur_cid += 1
                rank_cid[x] = cur_cid
                class_sa.setdefault(cur_cid, []).append(sa[x])
                if x in ends:
                    class_end_sa.setdefault(cur_cid, []).append(sa[x])

            hits_wh = hits_re = hits_xgram = hits_cln = 0
            hits_k = {1: 0, 2: 0, 4: 0}
            for p in marks:
                x = isa[p]
                cid = rank_cid[x]
                m_true = min(class_sa[cid])
                m_got, cid_got, rk_got = out_enc[p]
                assert (m_got, cid_got, rk_got) == (m_true, cid, x)
                if m_got <= p - L:
                    hits_wh += 1
                    assert T[m_got:m_got + L] == T[p:p + L]
                    sig_q = tuple(bdepth[m_got + i] for i in range(L + 1))
                    sig_p = tuple(bdepth[p + i] for i in range(L + 1))
                    if sig_q != sig_p:
                        hits_xgram += 1
                if cid in class_end_sa and min(class_end_sa[cid]) <= p - L:
                    hits_re += 1
                for k in (1, 2, 4):
                    lo, hi = max(0, x - k), min(n - 1, x + k)
                    if any(rank_cid[y] == cid and sa[y] <= p - L for y in range(lo, hi + 1)):
                        hits_k[k] += 1
                # Verify RLE1 clean hit validity
                mc, _, _ = out_cln[p]
                if p not in b_rle1_set and mc <= p - L:
                    hits_cln += 1
                    assert b"".join(outputs[mc:mc + L]) == b"".join(outputs[p:p + L])
                    assert exit_st[mc + L - 1] == exit_st[p + L - 1]

            # Decision rule checks: Wheeler m(C) achieves 100% of true fixed-L hits and strictly beats run-end & k<=4
            assert hits_wh > hits_re
            assert hits_wh > hits_k[4]
            M_len = len(marks)
            xgram_pct = 100.0 * hits_xgram / hits_wh if hits_wh else 0.0
            print(
                f"  {name:10s} {n:5d} {r:4d} {r/n:5.3f} {zeta:4d} {L:2d} {M_len:4d} "
                f"{p0/r:5.2f} {phases/r:5.2f} | "
                f"{100*hits_re/M_len:6.1f}% {100*hits_k[1]/M_len:6.1f}% "
                f"{100*hits_k[2]/M_len:6.1f}% {100*hits_k[4]/M_len:6.1f}% "
                f"{100*hits_wh/M_len:6.1f}% {100*hits_cln/M_len:6.1f}% | {xgram_pct:5.1f}%"
            )
    print("[Check 7 PASS] All frozen comparison assertions passed (100% exactness, P0<=3r+2*zeta+3, strict dominance at fixed L).")


def main():
    t0 = time.perf_counter()
    check_1_cyclic_plcp_and_clipped_yl()
    check_2_seam_and_run_end_obstructions()
    check_3_monoid_algebraic_laws()
    check_4_tropical_rauzy_exactness()
    check_5_grammar_boundary_invariance()
    check_6_rle1_4zeta_and_obstructions()
    check_7_sweep_comparison()
    print(f"\nALL 7 FROZEN CHECKS PASSED in {time.perf_counter() - t0:.2f}s.")


if __name__ == "__main__":
    main()
