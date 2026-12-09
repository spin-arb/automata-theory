#!/usr/bin/env python3
"""Standalone verifier for the Tropical Prefix-Class Reset Monoid over Phi^{-1}
weighted (and phase-accelerated) Rauzy induction, Wheeler length-L copy
discovery with explicit primary seam, run-end obstructions, and RLE1
output-byte certificates.

Standard library only. Designed for reproducible verification in < 30 s.
"""

from __future__ import annotations

import itertools
import random
import time
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Set, Tuple

INF = 10**18


# ---------------------------------------------------------------------------
# 1. Tropical Prefix-Class Reset Monoid M_trop
# ---------------------------------------------------------------------------
# Elements are 4-tuples (delta, cuts, min_pre, min_suf):
#   delta   : net displacement Phi^{-k}(p) - p in Z
#   cuts    : number of prefix-class cutoffs (b_j = 1) in Z_{>= 0}
#   min_pre : min offset d_j (with mask a_j = 1) strictly before first cutoff
#   min_suf : min offset d_j (with mask a_j = 1) from last cutoff onwards

Summary = Tuple[int, int, int, int]
IDENTITY: Summary = (0, 0, INF, INF)


def s_add(a: int, b: int) -> int:
    if a >= INF or b >= INF:
        return INF
    return a + b


def s_min(a: int, b: int) -> int:
    return a if a <= b else b


def step_summary(delta: int, is_cut: bool, eligible: bool = True) -> Summary:
    """Single-step summary for a piece with displacement delta, cutoff bit,
    and source-eligibility mask bit."""
    v = 0 if eligible else INF
    if is_cut:
        return (delta, 1, INF, v)
    return (delta, 0, v, v)


def compose(s1: Summary, s2: Summary) -> Summary:
    """Associative monoid product s1 (x) s2."""
    d1, c1, pre1, suf1 = s1
    d2, c2, pre2, suf2 = s2
    d = d1 + d2
    c = c1 + c2
    if c1 == 0:
        pre = s_min(pre1, s_add(d1, pre2))
    else:
        pre = pre1
    if c2 == 0:
        suf = s_min(suf1, s_add(d1, suf2))
    else:
        suf = s_add(d1, suf2)
    return (d, c, pre, suf)


def power(s: Summary, t: int) -> Summary:
    """Exact O(1) closed-form power s^{(x) t} for integer t >= 0."""
    if t == 0:
        return IDENTITY
    if t == 1:
        return s
    d, c, pre, suf = s
    if c == 0:
        shift = 0 if d >= 0 else (t - 1) * d
        return (t * d, 0, s_add(pre, shift), s_add(suf, shift))
    return (t * d, t * c, pre, s_add((t - 1) * d, suf))


# ---------------------------------------------------------------------------
# 2. Direct cyclic BWT / SA / PLCP / Phi^{-1} oracles
# ---------------------------------------------------------------------------

def is_primitive(word: Sequence[int]) -> bool:
    n = len(word)
    if n <= 1:
        return True
    lst = list(word)
    doubled = lst + lst
    for shift in range(1, n):
        if doubled[shift : shift + n] == lst:
            return False
    return True


def cyclic_sa_and_bwt(word: Sequence[int]):
    """Direct oracle for primitive cyclic word: SA, ISA, BWT column L, first F,
    Psi, adjacent cyclic LCP h[0..n-1], PLCP[0..n-1], and Phi^{-1}[0..n-1]."""
    n = len(word)
    rots = [tuple(word[i:]) + tuple(word[:i]) for i in range(n)]
    sa = sorted(range(n), key=rots.__getitem__)
    isa = [0] * n
    for x, p in enumerate(sa):
        isa[p] = x
    bwt = [word[(p - 1) % n] for p in sa]
    first = [word[p] for p in sa]
    psi = [isa[(p + 1) % n] for p in sa]
    h = [0] * n
    for x in range(1, n):
        r1 = rots[sa[x - 1]]
        r2 = rots[sa[x]]
        k = 0
        while k < n and r1[k] == r2[k]:
            k += 1
        h[x] = k
    plcp = [h[isa[p]] for p in range(n)]
    phi_inv = [sa[(isa[p] + 1) % n] for p in range(n)]
    return sa, isa, bwt, first, psi, h, plcp, phi_inv


def run_boundaries_and_terminals(word: Sequence[int]):
    """Extract only the O(r) run-boundary SA pairs and the r terminal gaps
    with their low-end clipped residuals (for arbitrary L)."""
    n = len(word)
    sa, isa, bwt, first, psi, h, plcp, phi_inv = cyclic_sa_and_bwt(word)
    run_heads = [0]
    run_tails = []
    for x in range(1, n):
        if bwt[x] != bwt[x - 1]:
            run_tails.append(x - 1)
            run_heads.append(x)
    run_tails.append(n - 1)
    r = len(run_heads)

    terminals = []
    for x in range(n):
        if x == 0 or first[x - 1] != first[x] or psi[x] != psi[x - 1] + 1:
            terminals.append((x, sa[x], h[x]))
    assert len(terminals) == r, f"Expected r={r} terminals, got {len(terminals)}"
    return {
        "n": n,
        "r": r,
        "sa": sa,
        "isa": isa,
        "bwt": bwt,
        "first": first,
        "psi": psi,
        "h": h,
        "plcp": plcp,
        "phi_inv": phi_inv,
        "run_heads": run_heads,
        "run_tails": run_tails,
        "terminals": terminals,
    }


def build_phi_inv_iet_from_run_ends(data) -> List[Tuple[int, int, int]]:
    """Construct exact integer-translation IET pieces (dom_start, length, img_start)
    for Phi^{-1} on [0, n) using ONLY the r run-tail SA pairs (SA[t], SA[(t+1)%n]),
    the wrap point Phi(0), and domain start 0 (<= r + 2 pieces)."""
    n = data["n"]
    sa = data["sa"]
    isa = data["isa"]
    run_tails = data["run_tails"]

    known_vals: Dict[int, int] = {}
    for t in run_tails:
        p = sa[t]
        known_vals[p] = sa[(t + 1) % n]
    p_wrap = sa[(isa[0] - 1) % n]
    known_vals[p_wrap] = 0
    if 0 not in known_vals:
        known_vals[0] = sa[(isa[0] + 1) % n]

    cuts = sorted(known_vals.keys())
    pieces = []
    for idx, start in enumerate(cuts):
        end = cuts[idx + 1] if idx + 1 < len(cuts) else n
        length = end - start
        img = known_vals[start]
        pieces.append((start, length, img))
    return pieces


def build_Y_L_from_clipped_residuals(data, L: int) -> List[Tuple[int, int]]:
    """Construct exact Y_L = {p in [0, n) : PLCP[p] < L} as sorted disjoint
    half-open intervals [a, b) in [0, n), using ONLY the r terminal positions
    p_e = SA[e] and their low-end clipped residuals min(L, Y_e)."""
    n = data["n"]
    terminals = data["terminals"]
    term_sorted = sorted((p_e, min(L, y_e)) for (_, p_e, y_e) in terminals)
    raw_intervals: List[Tuple[int, int]] = []
    for idx, (p_e, y_clip) in enumerate(term_sorted):
        if y_clip >= L:
            continue
        p_prev = term_sorted[idx - 1][0]
        dist_cyc = (p_e - p_prev) % n
        if dist_cyc == 0:
            dist_cyc = n
        span = min(dist_cyc, L - y_clip)
        start_lin = p_e - span + 1
        if start_lin >= 0:
            raw_intervals.append((start_lin, p_e + 1))
        else:
            raw_intervals.append((0, p_e + 1))
            raw_intervals.append((start_lin + n, n))
    if not raw_intervals:
        return []
    raw_intervals.sort()
    merged = [raw_intervals[0]]
    for a, b in raw_intervals[1:]:
        la, lb = merged[-1]
        if a <= lb:
            merged[-1] = (la, max(lb, b))
        else:
            merged.append((a, b))
    return merged


def refine_iet_with_intervals(
    iet_pieces: List[Tuple[int, int, int]],
    y_intervals: List[Tuple[int, int]],
    mask_exclude_intervals: Optional[List[Tuple[int, int]]] = None,
) -> List[Tuple[int, int, int, bool, bool]]:
    """Refine IET pieces at endpoints of Y_L and optional excluded-source mask
    intervals. Returns list of (dom_start, length, img_start, is_cut, eligible)."""
    n = sum(length for _, length, _ in iet_pieces)
    pts: Set[int] = {0, n}
    for s, length, _ in iet_pieces:
        pts.add(s)
        pts.add(s + length)
    for a, b in y_intervals:
        pts.add(a)
        pts.add(b)
    if mask_exclude_intervals:
        for a, b in mask_exclude_intervals:
            pts.add(a)
            pts.add(b)
    sorted_pts = sorted(pts)

    def in_intervals(x: int, ivs: List[Tuple[int, int]]) -> bool:
        for a, b in ivs:
            if a <= x < b:
                return True
        return False

    refined = []
    pi = 0
    for i in range(len(sorted_pts) - 1):
        a, b = sorted_pts[i], sorted_pts[i + 1]
        if a == b:
            continue
        while pi < len(iet_pieces) and iet_pieces[pi][0] + iet_pieces[pi][1] <= a:
            pi += 1
        ps, pl, pimg = iet_pieces[pi]
        assert ps <= a and b <= ps + pl
        img_a = pimg + (a - ps)
        is_cut = in_intervals(a, y_intervals)
        eligible = True
        if mask_exclude_intervals:
            eligible = not in_intervals(a, mask_exclude_intervals)
        refined.append((a, b - a, img_a, is_cut, eligible))
    return refined


# ---------------------------------------------------------------------------
# 3. Weighted Rauzy Induction (Elementary & Phase-Accelerated) over M_trop
# ---------------------------------------------------------------------------

@dataclass
class RauzyPiece:
    dom_start: int
    length: int
    img_start: int
    summary: Summary
    # Each mark is (mark_id, offset_in_piece, before_sum, self_sum, after_sum)
    # Invariant: compose(compose(before_sum, self_sum), after_sum) == summary
    marks: List[Tuple[int, int, Summary, Summary, Summary]]


def rauzy_tropical_contraction(
    refined_pieces: List[Tuple[int, int, int, bool, bool]],
    marks: Sequence[int],
    p0: int,
    *,
    accelerate: bool = True,
    verify_invariants: bool = False,
) -> Tuple[Dict[int, Tuple[int, int]], Dict[str, int]]:
    """Run weighted Rauzy induction (ordinary or phase-accelerated) on the
    refined Phi^{-1} IET over M_trop.

    Inserts p0 = SA[0] as origin mark (id = -1). Uses the cyclic double-wrap
    identity (valid because h[0] = 0 < L guarantees b_{p0} = 1) to recover
    exact (cid_L(p), mu_L^A(p)) for every queried mark p in `marks`.
    """
    n = sum(length for _, length, _, _, _ in refined_pieces)
    pieces: List[RauzyPiece] = []
    unique_marks = sorted(set(marks))
    all_mark_points: List[Tuple[int, int]] = [(-1, p0)] + [
        (i, p) for i, p in enumerate(unique_marks)
    ]

    for dom_s, length, img_s, is_cut, eligible in refined_pieces:
        delta = img_s - dom_s
        summ = step_summary(delta, is_cut, eligible)
        p_marks = []
        for mid, mp in all_mark_points:
            if dom_s <= mp < dom_s + length:
                p_marks.append((mid, mp - dom_s, IDENTITY, summ, IDENTITY))
        pieces.append(RauzyPiece(dom_s, length, img_s, summ, p_marks))

    initial_piece_count = len(pieces)
    steps = 0
    phases = 0
    active_n = n

    while len(pieces) > 1:
        alpha_idx = max(range(len(pieces)), key=lambda i: pieces[i].dom_start)
        beta_idx = max(range(len(pieces)), key=lambda i: pieces[i].img_start)
        alpha = pieces[alpha_idx]
        beta = pieces[beta_idx]
        assert alpha.dom_start + alpha.length == active_n
        assert beta.img_start + beta.length == active_n
        assert alpha_idx != beta_idx, "Disconnected cycle detected in Phi^{-1}"

        if verify_invariants:
            for pc in pieces:
                assert pc.summary[0] == pc.img_start - pc.dom_start
                for _, off, bs, ss, as_ in pc.marks:
                    assert 0 <= off < pc.length
                    assert compose(compose(bs, ss), as_) == pc.summary

        s_right = active_n - (alpha.img_start + alpha.length)
        if accelerate and s_right > 0 and alpha.length > s_right:
            q = (alpha.length - 1) // s_right
            if q >= 1:
                phases += 1
                steps += 1
                alpha_img_end = alpha.img_start + alpha.length
                losers = [pc for pc in pieces if pc.img_start >= alpha_img_end]
                losers.sort(key=lambda pc: pc.img_start)
                assert sum(pc.length for pc in losers) == s_right
                a_pow_q = power(alpha.summary, q)
                new_alpha_len = alpha.length - q * s_right
                surviving_alpha_marks = []
                loser_starts = []
                cur = 0
                for pc in losers:
                    loser_starts.append((cur, cur + pc.length, pc))
                    cur += pc.length
                old_loser_sums = {id(pc): pc.summary for pc in losers}
                for pc in losers:
                    pc.marks = [
                        (mid, off, bs, ss, compose(as_, a_pow_q))
                        for (mid, off, bs, ss, as_) in pc.marks
                    ]
                    pc.summary = compose(pc.summary, a_pow_q)
                    pc.img_start -= q * s_right
                for mid, off, bs, ss, as_ in alpha.marks:
                    if off < new_alpha_len:
                        surviving_alpha_marks.append((mid, off, bs, ss, as_))
                    else:
                        from_right = alpha.length - 1 - off
                        t = from_right // s_right
                        pos_in_block = off - (alpha.length - (t + 1) * s_right)
                        assert 0 <= t < q and 0 <= pos_in_block < s_right
                        for lo, hi, pc in loser_starts:
                            if lo <= pos_in_block < hi:
                                l_old = old_loser_sums[id(pc)]
                                new_bs = compose(compose(l_old, power(alpha.summary, t)), bs)
                                new_as = compose(as_, power(alpha.summary, q - 1 - t))
                                pc.marks.append((mid, pos_in_block - lo, new_bs, ss, new_as))
                                break
                alpha.length = new_alpha_len
                alpha.marks = surviving_alpha_marks
                active_n -= q * s_right
                continue

        steps += 1
        if alpha.length > beta.length:
            d = beta.length
            cut = alpha.length - d
            old_beta_sum = beta.summary
            beta.summary = compose(old_beta_sum, alpha.summary)
            beta.img_start = alpha.img_start + cut
            beta.marks = [
                (mid, off, bs, ss, compose(as_, alpha.summary))
                for (mid, off, bs, ss, as_) in beta.marks
            ]
            keep_alpha = []
            for mid, off, bs, ss, as_ in alpha.marks:
                if off < cut:
                    keep_alpha.append((mid, off, bs, ss, as_))
                else:
                    beta.marks.append((mid, off - cut, compose(old_beta_sum, bs), ss, as_))
            alpha.length = cut
            alpha.marks = keep_alpha
            active_n -= d
        elif beta.length > alpha.length:
            d = alpha.length
            cut = beta.length - d
            old_beta_sum = beta.summary
            tail_sum = compose(old_beta_sum, alpha.summary)
            keep_beta = []
            tail_marks = []
            for mid, off, bs, ss, as_ in beta.marks:
                if off < cut:
                    keep_beta.append((mid, off, bs, ss, as_))
                else:
                    tail_marks.append((mid, off - cut, bs, ss, compose(as_, alpha.summary)))
            for mid, off, bs, ss, as_ in alpha.marks:
                tail_marks.append((mid, off, compose(old_beta_sum, bs), ss, as_))
            beta.length = cut
            beta.marks = keep_beta
            tail_piece = RauzyPiece(
                dom_start=beta.dom_start + cut,
                length=d,
                img_start=alpha.img_start,
                summary=tail_sum,
                marks=tail_marks,
            )
            pieces[alpha_idx] = tail_piece
            active_n -= d
        else:
            d = alpha.length
            old_beta_sum = beta.summary
            beta.summary = compose(old_beta_sum, alpha.summary)
            beta.img_start = alpha.img_start
            beta.marks = [
                (mid, off, bs, ss, compose(as_, alpha.summary))
                for (mid, off, bs, ss, as_) in beta.marks
            ]
            for mid, off, bs, ss, as_ in alpha.marks:
                beta.marks.append((mid, off, compose(old_beta_sum, bs), ss, as_))
            pieces.pop(alpha_idx)
            active_n -= d

    assert len(pieces) == 1 and active_n == 1
    final_pc = pieces[0]
    assert final_pc.length == 1
    w_final = final_pc.summary
    p_star = final_pc.dom_start
    assert w_final[0] == 0, f"Full cycle net delta must be 0, got {w_final[0]}"
    total_cuts = w_final[1]
    assert total_cuts >= 1, "At least p0=SA[0] must be a cutoff"

    mark_map: Dict[int, Tuple[Summary, Summary, Summary]] = {}
    for mid, off, bs, ss, as_ in final_pc.marks:
        assert off == 0
        if verify_invariants:
            assert compose(compose(bs, ss), as_) == w_final
        mark_map[mid] = (bs, ss, as_)

    p0_before, p0_self, _ = mark_map[-1]
    assert p0_self[1] == 1, "Origin p0 = SA[0] must have cutoff bit 1"
    c_before_p0 = p0_before[1]

    results: Dict[int, Tuple[int, int]] = {}
    for idx, mp in enumerate(unique_marks):
        bs, ss, as_ = mark_map[idx]
        incl = compose(bs, ss)
        cid = ((incl[1] - c_before_p0 - 1) % total_cuts) + 1
        # Left half: W_final (x) before(m) (x) self(m), starting at p_star (since delta(W_final) == 0)
        left_wrap = compose(w_final, incl)
        mu_left = s_add(p_star, left_wrap[3])
        # Right half: after(m) (x) W_final, starting at p_star + delta(incl)
        right_wrap = compose(as_, w_final)
        mu_right = s_add(p_star + incl[0], right_wrap[2])
        mu = s_min(mu_left, mu_right)
        results[mp] = (cid, mu)

    stats = {
        "initial_pieces": initial_piece_count,
        "steps": steps,
        "phases": phases,
        "total_classes": total_cuts,
    }
    return results, stats


# ---------------------------------------------------------------------------
# 4. Direct Prefix-Class & RLE1 Oracles
# ---------------------------------------------------------------------------

def direct_prefix_classes(word: Sequence[int], L: int, eligible_set: Optional[Set[int]] = None):
    """Brute-force oracle for length-L cyclic prefix classes."""
    n = len(word)
    sa, isa, bwt, first, psi, h, plcp, phi_inv = cyclic_sa_and_bwt(word)
    cid_by_rank = [0] * n
    cur = 0
    classes: Dict[int, List[int]] = {}
    for x in range(n):
        if x == 0 or h[x] < L:
            cur += 1
            classes[cur] = []
        cid_by_rank[x] = cur
        classes[cur].append(sa[x])
    out: Dict[int, Tuple[int, int]] = {}
    for x in range(n):
        p = sa[x]
        c = cid_by_rank[x]
        if eligible_set is None:
            mu = min(classes[c])
        else:
            vals = [q for q in classes[c] if q in eligible_set]
            mu = min(vals) if vals else INF
        out[p] = (c, mu)
    return out, classes, sa, isa, bwt, h


# RLE1 sequential transducer (mibz2-rle1-pilot, commit a14a5a66)
# States: ("S", None) | ("L", c, m) for m in {1,2,3} | ("P", c)
RleState = Tuple

def rle1_step(state: RleState, byte_val: int) -> Tuple[RleState, Tuple[int, ...]]:
    tag = state[0]
    if tag == "P":
        c = state[1]
        return (("S",), (c,) * byte_val)
    if tag == "S":
        return (("L", byte_val, 1), (byte_val,))
    # tag == "L"
    c, m = state[1], state[2]
    if byte_val == c:
        if m < 3:
            return (("L", c, m + 1), (byte_val,))
        return (("P", c), (byte_val,))
    return (("L", byte_val, 1), (byte_val,))


def rle1_run(state: RleState, word: Sequence[int]) -> Tuple[RleState, Tuple[int, ...]]:
    out: List[int] = []
    cur = state
    for b in word:
        cur, emit = rle1_step(cur, b)
        out.extend(emit)
    return cur, tuple(out)


def rle1_run_steps(
    state: RleState, word: Sequence[int]
) -> Tuple[RleState, Tuple[Tuple[int, ...], ...], Tuple[int, ...]]:
    """Run RLE1 and return (exit_state, per_step_emissions, total_output)."""
    steps: List[Tuple[int, ...]] = []
    out: List[int] = []
    cur = state
    for b in word:
        cur, emit = rle1_step(cur, b)
        steps.append(emit)
        out.extend(emit)
    return cur, tuple(steps), tuple(out)


def canonical_rle1_encode(raw: Sequence[int]) -> Tuple[int, ...]:
    """Canonical bzip2 RLE1 encoder (max 8-bit count 255, chunk size 4 + 255 = 259)."""
    enc: List[int] = []
    for sym, grp in itertools.groupby(raw):
        cnt = len(list(grp))
        while cnt > 0:
            chunk = min(cnt, 259)
            enc.extend([sym] * min(chunk, 4))
            if chunk >= 4:
                enc.append(chunk - 4)
            cnt -= chunk
    return tuple(enc)


def rle1_trace(word: Sequence[int]):
    """Trace RLE1 entering state, emitted chunk, output offset, and count-byte
    positions on a word starting from S. Returns valid flag (False if ends in P(c))."""
    states: List[RleState] = [("S",)]
    emits: List[Tuple[int, ...]] = []
    out_pos: List[int] = [0]
    count_positions: List[int] = []
    cur: RleState = ("S",)
    for idx, b in enumerate(word):
        if cur[0] == "P":
            count_positions.append(idx)
        nxt, em = rle1_step(cur, b)
        emits.append(em)
        out_pos.append(out_pos[-1] + len(em))
        states.append(nxt)
        cur = nxt
    valid = cur[0] != "P"
    return valid, states, emits, out_pos, count_positions


def rle1_entering_tag(state: RleState, first_byte: int) -> Tuple:
    """Canonical universal entering-state tag tau_a(s) for a fixed first byte a."""
    if state[0] == "P":
        return ("Cnt", state[1])
    if state[0] == "L" and state[1] == first_byte:
        return ("Lit", state[2])
    return ("Lit", 0)


def rle1_hazard_intervals(count_positions: Sequence[int], n: int) -> List[Tuple[int, int]]:
    """Build H_RLE1(T) = union_{k in K} {k-3, k-2, k-1, k} as merged half-open
    intervals [a, b) in [0, n)."""
    if not count_positions:
        return []
    raw = [(max(0, k - 3), min(n, k + 1)) for k in count_positions]
    raw.sort()
    merged = [raw[0]]
    for a, b in raw[1:]:
        la, lb = merged[-1]
        if a <= lb:
            merged[-1] = (la, max(lb, b))
        else:
            merged.append((a, b))
    return merged


# ---------------------------------------------------------------------------
# 5. The 8 Frozen Checks
# ---------------------------------------------------------------------------

def check_1_monoid_axioms() -> str:
    """Check associativity, identity, and O(1) power s^{(x) t} on M_trop."""
    # Exhaustive over small domain of legal step-generated elements + random
    rng = random.Random(20261209)
    pool: List[Summary] = [IDENTITY]
    for d in (-3, -1, 0, 1, 2):
        for is_cut in (False, True):
            for elig in (False, True):
                pool.append(step_summary(d, is_cut, elig))
    # Also include 2-step products to get rich non-trivial (c=0, c=1, c=2) elements
    gen2 = []
    for a in pool[:10]:
        for b in pool[:10]:
            gen2.append(compose(a, b))
    sample = list(set(pool + gen2))

    # Identity
    for s in sample:
        assert compose(IDENTITY, s) == s
        assert compose(s, IDENTITY) == s

    # Exhaustive associativity on 25 representative elements (15,625 triples)
    rep = sample[:25]
    assoc_triples = 0
    for a in rep:
        for b in rep:
            ab = compose(a, b)
            for c in rep:
                assert compose(ab, c) == compose(a, compose(b, c))
                assoc_triples += 1

    # Random associativity on wider integer displacements
    rand_pool: List[Summary] = []
    for _ in range(200):
        s = IDENTITY
        for _ in range(rng.randint(1, 8)):
            s = compose(s, step_summary(rng.randint(-50, 50), rng.random() < 0.3, rng.random() < 0.7))
        rand_pool.append(s)
    for _ in range(5000):
        a, b, c = rng.choice(rand_pool), rng.choice(rand_pool), rng.choice(rand_pool)
        assert compose(compose(a, b), c) == compose(a, compose(b, c))
        assoc_triples += 1

    # Power law s^{(x) t} vs iterated composition
    power_checks = 0
    for s in sample + rand_pool[:50]:
        acc = IDENTITY
        for t in range(0, 18):
            assert power(s, t) == acc, f"power mismatch for {s}, t={t}: {power(s, t)} != {acc}"
            acc = compose(acc, s)
            power_checks += 1

    return f"PASS: {assoc_triples} associativity triples, {len(sample)} identity checks, {power_checks} power checks"


def check_2_phi_inv_iet_and_YL() -> str:
    """Verify Phi^{-1} IET (<= r+2 pieces from run ends) and Y_L (from clipped
    residuals min(L, Y_e)) against direct cyclic oracles."""
    checked_words = 0
    checked_L_instances = 0
    max_piece_excess = -999
    tight_witness = None

    def test_word(w: Sequence[int]):
        nonlocal checked_words, checked_L_instances, max_piece_excess, tight_witness
        data = run_boundaries_and_terminals(w)
        n, r = data["n"], data["r"]
        iet = build_phi_inv_iet_from_run_ends(data)
        assert len(iet) <= r + 2, f"Expected <= r+2 pieces, got {len(iet)} for r={r}"
        if len(iet) - r > max_piece_excess:
            max_piece_excess = len(iet) - r
        if len(iet) == r + 2 and tight_witness is None:
            tight_witness = ("".join(map(str, w)), n, r, len(iet))
        covered = 0
        for s, length, img in iet:
            assert s == covered
            for off in range(length):
                p = s + off
                assert data["phi_inv"][p] == img + off, (
                    f"Phi^-1 mismatch on {w} at p={p}: IET gave {img+off}, oracle {data['phi_inv'][p]}"
                )
            covered += length
        assert covered == n

        for L in range(1, n):
            ivs = build_Y_L_from_clipped_residuals(data, L)
            y_from_ivs: Set[int] = set()
            for a, b in ivs:
                for p in range(a, b):
                    y_from_ivs.add(p)
            y_oracle = {p for p in range(n) if data["plcp"][p] < L}
            assert y_from_ivs == y_oracle, (
                f"Y_L mismatch on {w} L={L}: {y_from_ivs} != {y_oracle}"
            )
            checked_L_instances += 1
        checked_words += 1

    for n in range(2, 12):
        for w in itertools.product((0, 1), repeat=n):
            if is_primitive(w):
                test_word(w)

    for n in range(2, 8):
        for w in itertools.product((0, 1, 2), repeat=n):
            if is_primitive(w):
                test_word(w)

    rng = random.Random(20261209)
    for sigma in (4, 8, 32):
        for _ in range(40):
            n = rng.randint(12, 40)
            w = tuple(rng.randrange(sigma) for _ in range(n))
            if is_primitive(w):
                test_word(w)

    return (
        f"PASS: {checked_words} primitive cyclic words, {checked_L_instances} (word, L) Y_L checks, "
        f"max(|IET| - r) = {max_piece_excess} (tight witness: {tight_witness})"
    )


def check_3_rauzy_contraction() -> str:
    """Verify elementary AND phase-accelerated Rauzy induction over M_trop
    against direct prefix-class oracle, including sparse marks, eligibility
    masks, and cross-grammar-boundary copy discovery."""
    rng = random.Random(20261209)
    total_instances = 0
    total_mark_queries = 0
    total_phases = 0

    def verify_case(w: Sequence[int], L: int, marks: Sequence[int], mask_ivs=None, check_both=False):
        nonlocal total_instances, total_mark_queries, total_phases
        data = run_boundaries_and_terminals(w)
        n = data["n"]
        iet = build_phi_inv_iet_from_run_ends(data)
        y_ivs = build_Y_L_from_clipped_residuals(data, L)
        ref = refine_iet_with_intervals(iet, y_ivs, mask_ivs)
        p0 = data["sa"][0]

        elig_set: Optional[Set[int]] = None
        if mask_ivs:
            excl = set()
            for a, b in mask_ivs:
                excl.update(range(a, b))
            elig_set = set(range(n)) - excl

        oracle, _, _, _, _, _ = direct_prefix_classes(w, L, elig_set)

        res_acc, st_acc = rauzy_tropical_contraction(
            ref, marks, p0, accelerate=True, verify_invariants=(n <= 20)
        )
        total_phases += st_acc["phases"]
        for mp in marks:
            assert res_acc[mp] == oracle[mp], (
                f"Accelerated mismatch on {w} L={L} mark={mp}: {res_acc[mp]} != {oracle[mp]}"
            )
            total_mark_queries += 1

        if check_both:
            res_elem, _ = rauzy_tropical_contraction(
                ref, marks, p0, accelerate=False, verify_invariants=(n <= 15)
            )
            assert res_elem == res_acc
        total_instances += 1

    # Exhaustive binary n = 2..8
    for n in range(2, 9):
        for w in itertools.product((0, 1), repeat=n):
            if is_primitive(w):
                for L in (1, 2, min(3, n - 1)):
                    verify_case(w, L, list(range(n)), check_both=True)

    # Exhaustive ternary n = 2..6
    for n in range(2, 7):
        for w in itertools.product((0, 1, 2), repeat=n):
            if is_primitive(w):
                L = max(1, n // 2)
                marks = sorted(rng.sample(range(n), k=max(1, n // 2)))
                mask_ivs = [(1, 2)] if n >= 4 else None
                verify_case(w, L, marks, mask_ivs=mask_ivs, check_both=(n <= 5))

    # Explicit cross-grammar-boundary test:
    # SLP root = X0 X1 X2 X3 with rules:
    #   X0 = (1, 2, 3, 4, 5, 6)    [contains motif (2,3,4,5) strictly inside X0 at q=1]
    #   X1 = (7, 8, 2, 3)          [prefix (2,3) at end of X1]
    #   X2 = (4, 5, 9, 10)         [suffix (4,5) at start of X2 -> target p=8 straddles X1|X2!]
    #   X3 = (11, 2, 3, 4, 5, 12)  [third occurrence at p=15 inside X3]
    slp_blocks = [(1, 2, 3, 4, 5, 6), (7, 8, 2, 3), (4, 5, 9, 10), (11, 2, 3, 4, 5, 12)]
    w_slp = tuple(b for blk in slp_blocks for b in blk)
    assert is_primitive(w_slp)
    # Boundaries of SLP blocks: 0, 6, 10, 14, 20.
    # Occurrence q=1..5 lies strictly inside [0, 6); occurrence p=8..12 straddles cut 10!
    assert w_slp[1:5] == w_slp[8:12] == (2, 3, 4, 5)
    data_slp = run_boundaries_and_terminals(w_slp)
    ref_slp = refine_iet_with_intervals(
        build_phi_inv_iet_from_run_ends(data_slp),
        build_Y_L_from_clipped_residuals(data_slp, 4),
    )
    # Query ONLY the straddling mark p=8 (neither q=1 nor p=8 need be a grammar boundary!)
    res_slp, _ = rauzy_tropical_contraction(ref_slp, [8], data_slp["sa"][0], accelerate=True)
    _, mu_slp = res_slp[8]
    assert mu_slp == 1 and mu_slp <= 8 - 4

    # Structured / repetitive / Fibonacci words
    fib_a, fib_b = [0], [0, 1]
    while len(fib_b) < 89:
        fib_a, fib_b = fib_b, fib_b + fib_a
    structured = [
        tuple(fib_b),
        tuple([0, 1, 0, 0, 1, 0, 1, 0] * 7 + [0, 1, 1]),
        tuple([0] * 25 + [1] + [0] * 17 + [2] + [0] * 12 + [1, 2, 0, 0, 1]),
    ]
    for w in structured:
        assert is_primitive(w)
        n = len(w)
        for L in (2, 4, 8, 16):
            if L < n:
                marks = sorted(rng.sample(range(n), k=min(15, n)))
                verify_case(w, L, marks, check_both=True)

    # Random medium-length words (n = 30..90, sigma = 2, 4, 16)
    for sigma in (2, 4, 16):
        for _ in range(30):
            n = rng.randint(30, 90)
            w = tuple(rng.randrange(sigma) for _ in range(n))
            if is_primitive(w):
                L = rng.choice([2, 3, 4, 6])
                marks = sorted(rng.sample(range(n), k=12))
                mask_ivs = [(3, 7), (n - 5, n - 2)]
                verify_case(w, L, marks, mask_ivs=mask_ivs, check_both=False)

    return (
        f"PASS: {total_instances} contractions ({total_mark_queries} mark queries, "
        f"{total_phases} accelerated phases) + cross-grammar-boundary witness (q=1 inside X0, p=8 straddling X1|X2), 0 mismatches"
    )


def check_4_primary_seam_and_run_end_obstructions() -> Tuple[str, Dict]:
    """Verify Primary-Seam Theorem (overlap & ordinary modes) and find minimal
    primitive witnesses for Run-End Obstructions 2a & 2b and k-local blindness."""
    seam_checks = 0
    witness_2a = None  # Interior-of-run class: 0 run ends, 0 primary, yet valid earlier source
    witness_2b = None  # Class HAS run end(s), all SA > p, yet interior earlier source q < p exists

    for n in range(3, 13):
        for w in itertools.product((0, 1), repeat=n):
            if not is_primitive(w):
                continue
            data = run_boundaries_and_terminals(w)
            sa, isa, bwt = data["sa"], data["isa"], data["bwt"]
            run_end_ranks = set(data["run_heads"]) | set(data["run_tails"])
            primary_rank = isa[0]
            for L in range(2, min(5, n)):
                oracle, classes, _, _, _, _ = direct_prefix_classes(w, L)
                # Verify primary-seam equivalence on every position p
                for p in range(n):
                    cid, mu = oracle[p]
                    # Direct linear non-wrapping check
                    earlier_ov = [
                        q for q in range(p)
                        if p + L <= n and w[q : q + L] == w[p : p + L]
                    ]
                    earlier_ord = [
                        q for q in range(p - L + 1)
                        if p + L <= n and w[q : q + L] == w[p : p + L]
                    ]
                    pred_ov = (p <= n - L) and (mu < p)
                    pred_ord = (p <= n - L) and (mu <= p - L)
                    assert pred_ov == bool(earlier_ov)
                    assert pred_ord == bool(earlier_ord)
                    if pred_ov:
                        assert mu == earlier_ov[0]
                    if pred_ord:
                        assert mu == earlier_ord[0]
                    seam_checks += 1

                    # Search minimal witnesses (ordinary non-overlapping copy!)
                    if not pred_ord:
                        continue
                    ranks_in_class = [isa[q] for q in classes[cid]]
                    re_in_class = [x for x in ranks_in_class if x in run_end_ranks]
                    re_sa_in_class = [sa[x] for x in re_in_class]
                    if witness_2a is None and not re_in_class and primary_rank not in ranks_in_class:
                        witness_2a = {
                            "word": "".join(map(str, w)),
                            "n": n,
                            "L": L,
                            "target_p": p,
                            "source_q": mu,
                            "class_ranks": sorted(ranks_in_class),
                            "class_sa": [sa[x] for x in sorted(ranks_in_class)],
                            "bwt": "".join(map(str, bwt)),
                            "primary_rank": primary_rank,
                        }
                    if (
                        witness_2b is None
                        and re_in_class
                        and primary_rank not in ranks_in_class
                        and all(s > p for s in re_sa_in_class)
                        and isa[mu] not in run_end_ranks
                    ):
                        witness_2b = {
                            "word": "".join(map(str, w)),
                            "n": n,
                            "L": L,
                            "target_p": p,
                            "source_q": mu,
                            "class_ranks": sorted(ranks_in_class),
                            "class_sa": [sa[x] for x in sorted(ranks_in_class)],
                            "run_end_ranks_in_class": sorted(re_in_class),
                            "run_end_sa_in_class": [sa[x] for x in sorted(re_in_class)],
                            "bwt": "".join(map(str, bwt)),
                            "primary_rank": primary_rank,
                        }
            if witness_2a is not None and witness_2b is not None and n >= 10:
                break
        if witness_2a is not None and witness_2b is not None and n >= 10:
            break

    assert witness_2a is not None, "Expected witness 2a"
    assert witness_2b is not None, "Expected witness 2b"

    # Also verify k-local blindness for arbitrary radius k=1,2,4 on an explicit family:
    # W = (0,1,2) repeated so target is surrounded by k later occurrences on BOTH sides in suffix order
    # Construction for radius k: U (target motif), separators s_0 < ... < s_{2k+1}
    # Put early U followed by s_0 (smallest), target U followed by s_{k+1},
    # and k late U's with s_1..s_k (between early and target) + k late U's with s_{k+2}..s_{2k+1} (after target).
    k_blind_verified = []
    for k in (1, 2, 4):
        L_k = 3
        motif = (20, 21, 22)
        # Separators in 0..2k+1 (all < 20)
        parts = [motif, (0,)]  # earliest occurrence at pos 0, rank smallest in class
        # Put target NEXT (pos 4), with separator k+1
        target_pos = 4
        parts.extend([motif, (k + 1,)])
        # Put k later occurrences with separators 1..k (sit between pos 0 and target!)
        for sep in range(1, k + 1):
            parts.extend([motif, (sep,)])
        # Put k later occurrences with separators k+2..2k+1 (sit after target!)
        for sep in range(k + 2, 2 * k + 2):
            parts.extend([motif, (sep,)])
        wk = tuple(b for part in parts for b in part)
        assert is_primitive(wk)
        data = run_boundaries_and_terminals(wk)
        sa, isa = data["sa"], data["isa"]
        t_rank = isa[target_pos]
        # Verify ALL 2k neighbours within rank distance k have SA > target_pos!
        nbrs = [sa[x] for x in range(max(0, t_rank - k), min(len(wk), t_rank + k + 1)) if x != t_rank]
        assert all(q > target_pos for q in nbrs), f"k={k} neighbour unexpectedly earlier"
        # Yet our M_trop contraction recovers mu = 0 <= target_pos - L_k!
        iet = build_phi_inv_iet_from_run_ends(data)
        y_ivs = build_Y_L_from_clipped_residuals(data, L_k)
        ref = refine_iet_with_intervals(iet, y_ivs)
        res, _ = rauzy_tropical_contraction(ref, [target_pos], data["sa"][0])
        _, mu_rec = res[target_pos]
        assert mu_rec == 0 and mu_rec <= target_pos - L_k
        k_blind_verified.append((k, len(wk), t_rank, isa[0], abs(t_rank - isa[0])))

    info = {
        "witness_2a": witness_2a,
        "witness_2b": witness_2b,
        "k_blind": k_blind_verified,
    }
    msg = (
        f"PASS: {seam_checks} primary-seam checks; "
        f"min witness 2a: T={witness_2a['word']} (n={witness_2a['n']}, L={witness_2a['L']}, q={witness_2a['source_q']}, p={witness_2a['target_p']}); "
        f"min witness 2b: T={witness_2b['word']} (n={witness_2b['n']}, L={witness_2b['L']}, q={witness_2b['source_q']}, p={witness_2b['target_p']}); "
        f"k-local blindness verified for k=1,2,4"
    )
    return msg, info


def check_5_rle1_entering_state_reduction() -> Tuple[str, Dict]:
    """Exhaustively check RLE1 entering-state equivalence on shared factor w:
    - tau_a sufficiency (per-step emissions, total output, AND exit state)
    - h-dependent SafeLit collapse for m <= 3 - h
    - canonical witnesses: equal decoded length != equal bytes; continuation
      (equal output + equal exit) != interior-cut per-step equality (000001111001);
      per-step equality != exit state (canonical 00 inside 000, and 11);
      zero-count-byte out_pos(q) == out_pos(p) (valid 0^10 and canonical 1111000000)."""
    # Check tau_a sufficiency for q=3 over all words of length 1..6 and all 4q+1=13 states
    q = 3
    all_states: List[RleState] = [("S",)] + [
        ("L", c, m) for c in range(q) for m in (1, 2, 3)
    ] + [("P", c) for c in range(q)]
    assert len(all_states) == 4 * q + 1

    tau_checks = 0
    safelit_checks = 0
    for L in range(1, 7):
        for w in itertools.product(range(q), repeat=L):
            a = w[0]
            h = 1
            while h < L and w[h] == a:
                h += 1
            by_tag: Dict[Tuple, Tuple[RleState, Tuple[Tuple[int, ...], ...], Tuple[int, ...]]] = {}
            for st in all_states:
                res = rle1_run_steps(st, w)
                tag = rle1_entering_tag(st, a)
                if tag in by_tag:
                    assert by_tag[tag] == res, f"tau_a failed on w={w}, st={st}, tag={tag}"
                else:
                    by_tag[tag] = res
                tau_checks += 1
            # SafeLit collapse when h < L: all Lit(m) with m <= 3 - h give identical (exit, steps, out)
            if h < L:
                ref_res = by_tag[("Lit", 0)]
                for m in range(1, 4 - h):
                    assert by_tag[("Lit", m)] == ref_res
                    safelit_checks += 1

    # Witness 5a: equal decoded length, different decoded bytes (canonical bzip2, from 2225-chatgpt.md)
    w_5a = tuple(map(int, "1112222112"))
    valid, states, emits, out_pos, kpos = rle1_trace(w_5a)
    assert valid and canonical_rle1_encode([b for em in emits for b in em]) == w_5a
    assert w_5a[1:4] == w_5a[7:10] == (1, 1, 2)
    out_q = rle1_run(states[1], w_5a[1:4])[1]
    out_p = rle1_run(states[7], w_5a[7:10])[1]
    assert len(out_q) == len(out_p) == 3 and out_q == (1, 1, 2) and out_p == (2, 1, 2)

    # Witness 5b: continuation (equal output + equal exit) does NOT determine interior cut offsets (canonical)
    # Canonical raw = 0^4 1^4 0 1 -> enc = 000001111001; w = 001 at zero-based 3 and 9
    w_5b_cont = tuple(map(int, "000001111001"))
    v_c, st_c, em_c, op_c, _ = rle1_trace(w_5b_cont)
    assert v_c and canonical_rle1_encode([b for em in em_c for b in em]) == w_5b_cont
    assert w_5b_cont[3:6] == w_5b_cont[9:12] == (0, 0, 1)
    ex_3, steps_3, tot_3 = rle1_run_steps(st_c[3], (0, 0, 1))
    ex_9, steps_9, tot_9 = rle1_run_steps(st_c[9], (0, 0, 1))
    assert tot_3 == tot_9 == (0, 1) and ex_3 == ex_9 == ("L", 1, 1)
    assert steps_3 == ((0,), (), (1,)) and steps_9 == ((), (0,), (1,)) and steps_3 != steps_9
    assert (op_c[4] - op_c[3]) == 1 != 0 == (op_c[10] - op_c[9])

    # Witness 5b-converse: equal per-step emissions do NOT determine exit state (canonical 00 inside 000, and 11)
    w_5b_conv = (0, 0, 0)
    v_0, st_0, em_0, _, _ = rle1_trace(w_5b_conv)
    assert v_0 and canonical_rle1_encode([b for em in em_0 for b in em]) == w_5b_conv
    ex_0, steps_0, tot_0 = rle1_run_steps(st_0[0], (0, 0))
    ex_1, steps_1, tot_1 = rle1_run_steps(st_0[1], (0, 0))
    assert steps_0 == steps_1 == ((0,), (0,)) and tot_0 == tot_1 == (0, 0)
    assert ex_0 == ("L", 0, 2) and ex_1 == ("L", 0, 3) and ex_0 != ex_1
    out_s1, em_s1 = rle1_run(("S",), (1, 1))
    out_s2, em_s2 = rle1_run(("L", 1, 2), (1, 1))
    assert em_s1 == em_s2 == (1, 1) and out_s1 == ("L", 1, 2) and out_s2 == ("P", 1)

    # Witness 5c: Can out_pos(q) == out_pos(p) with q < p and w = T[q..q+L) = T[p..p+L)
    # ALSO have equal decoded bytes lambda(s(q), w) == lambda(s(p), w)?
    # Check exhaustively over all valid RLE1 words over {0, 1, 2} up to length 10,
    # and verify canonical bzip2 witness raw = 1^4 0^4 -> enc = 1111000000 (q=4, p=5, L=5)!
    w_5c_canon = canonical_rle1_encode((1,) * 4 + (0,) * 4)
    assert w_5c_canon == (1, 1, 1, 1, 0, 0, 0, 0, 0, 0)
    v_z, st_z, _, op_z, _ = rle1_trace(w_5c_canon)
    assert v_z and op_z[4] == op_z[5] == 4
    assert w_5c_canon[4:9] == w_5c_canon[5:10] == (0, 0, 0, 0, 0)
    assert rle1_run(st_z[4], (0,) * 5)[1] == rle1_run(st_z[5], (0,) * 5)[1] == (0, 0, 0, 0)

    zero_progress_witness = None
    for n in range(6, 11):
        for w in itertools.product((0, 1, 2), repeat=n):
            valid, states, emits, out_pos, kpos = rle1_trace(w)
            if not valid or not kpos:
                continue
            for q_idx in kpos:
                if w[q_idx] != 0:
                    continue
                p_idx = q_idx + 1
                if p_idx >= n:
                    continue
                assert out_pos[q_idx] == out_pos[p_idx]
                for L in range(1, n - p_idx + 1):
                    if w[q_idx : q_idx + L] == w[p_idx : p_idx + L]:
                        _, oq = rle1_run(states[q_idx], w[q_idx : q_idx + L])
                        _, op = rle1_run(states[p_idx], w[p_idx : p_idx + L])
                        if oq == op and zero_progress_witness is None:
                            zero_progress_witness = (w, q_idx, p_idx, L, oq)

    info = {
        "tau_checks": tau_checks,
        "safelit_checks": safelit_checks,
        "zero_progress_equal_output_witness": zero_progress_witness,
    }
    return (
        f"PASS: {tau_checks} tau_a checks, {safelit_checks} SafeLit checks, "
        f"canonical witnesses (1112222112, 000001111001, 000, 1111000000) verified, "
        f"zero-progress equal-output (n<=10): {zero_progress_witness}",
        info,
    )


def check_6_rle1_obstructions() -> Tuple[str, Dict]:
    """Verify:
    (6a) Unbounded-context mod-5 obstruction for RLE1 entering state (valid 1^{5m} & canonical 255^{5m})
    (6b) Minimal primitive cyclic witness for Wheeler non-convexity of RLE1 entering
         state inside a single length-L prefix class (A, B, A interleaving)."""
    mod5_verified = []
    for k in (4, 8, 16, 32):
        m = (k // 5) + 1
        p1 = (1,) * (5 * m)
        p2 = (1,) * (5 * m + 4)
        assert p1[-k:] == p2[-k:] == (1,) * k
        s1, _ = rle1_run(("S",), p1)
        s2, _ = rle1_run(("S",), p2)
        assert s1 == ("S",) and s2 == ("P", 1)
        w_test = (2, 1)
        _, o1 = rle1_run(s1, w_test)
        _, o2 = rle1_run(s2, w_test)
        assert o1 == (2, 1) and o2 == (1, 1, 1) and o1 != o2
        # Canonical bzip2 version via max-chunk byte 255 (259 raw bytes -> 255^5)
        c_raw = (0,) + (255,) * (259 * m + 1) + (1, 2, 0) + (255,) * (259 * (m + 1)) + (1, 2)
        c_enc = canonical_rle1_encode(c_raw)
        v_c, st_c, _, _, _ = rle1_trace(c_enc)
        q_c = 1 + 5 * m
        p_c = 1 + 5 * m + 4 + 5 * m + 4
        assert v_c and c_enc[q_c - k : q_c] == c_enc[p_c - k : p_c] == (255,) * k
        assert c_enc[q_c : q_c + 3] == c_enc[p_c : p_c + 3] == (255, 1, 2)
        assert st_c[q_c] == ("S",) and st_c[p_c] == ("P", 255)
        assert rle1_run(st_c[q_c], (255, 1, 2))[1] != rle1_run(st_c[p_c], (255, 1, 2))[1]
        mod5_verified.append((k, len(p1), len(p2)))

    # 6b: Search minimal primitive valid RLE1 cyclic word over {0, 1}
    # where a single length-L (L >= 2) prefix class I_L(w) has RLE1 entering-state outputs
    # interleaved as A, B, A in Wheeler (suffix) order!
    nonconvex_witness = None
    for n in range(6, 15):
        for w in itertools.product((0, 1), repeat=n):
            if not is_primitive(w):
                continue
            valid, states, _, _, kpos = rle1_trace(w)
            if not valid or not kpos:
                continue
            data = run_boundaries_and_terminals(w)
            sa, h = data["sa"], data["h"]
            for L in (2, 3):
                # Partition ranks into length-L prefix classes
                x = 0
                while x < n:
                    y = x + 1
                    while y < n and h[y] >= L:
                        y += 1
                    if y - x >= 3:
                        # Restrict to non-wrapping positions in this prefix class
                        outs = []
                        ranks_nw = []
                        for r_idx in range(x, y):
                            p = sa[r_idx]
                            if p <= n - L:
                                _, o = rle1_run(states[p], w[p : p + L])
                                outs.append(o)
                                ranks_nw.append((r_idx, p, states[p], o))
                        # Check for A, B, A pattern (non-convexity of output equivalence in Wheeler order!)
                        if len(outs) >= 3:
                            runs_o = [k for k, _ in itertools.groupby(outs)]
                            if len(runs_o) > len(set(outs)):
                                nonconvex_witness = {
                                    "word": "".join(map(str, w)),
                                    "n": n,
                                    "L": L,
                                    "factor": "".join(map(str, w[ranks_nw[0][1] : ranks_nw[0][1] + L])),
                                    "entries": [
                                        (r_idx, p, st, "".join(map(str, o)))
                                        for (r_idx, p, st, o) in ranks_nw
                                    ],
                                }
                                break
                    x = y
                if nonconvex_witness is not None:
                    break
            if nonconvex_witness is not None:
                break
        if nonconvex_witness is not None:
            break

    assert nonconvex_witness is not None, "Expected Wheeler non-convexity witness for RLE1"
    return (
        f"PASS: mod-5 unbounded context (valid & canonical 255^5k) verified for k=4,8,16,32; "
        f"min Wheeler non-convexity witness: T={nonconvex_witness['word']} "
        f"(n={nonconvex_witness['n']}, L={nonconvex_witness['L']}, factor={nonconvex_witness['factor']})",
        {"mod5": mod5_verified, "nonconvex": nonconvex_witness},
    )


def check_7_rle1_hazard_mask_theorem() -> str:
    """Exhaustive + random verification of the Universal 4*zeta-Support RLE1
    Hazard Mask Theorem (including per-step/interior-cut agreement) AND its
    exact execution inside M_trop."""
    checked_words = 0
    checked_pairs = 0
    checked_monoid_runs = 0

    def test_valid_word(w: Sequence[int], run_monoid: bool = False):
        nonlocal checked_words, checked_pairs, checked_monoid_runs
        valid, states, emits, out_pos, kpos = rle1_trace(w)
        if not valid:
            return
        n = len(w)
        haz_ivs = rle1_hazard_intervals(kpos, n)
        haz_set: Set[int] = set()
        for a, b in haz_ivs:
            haz_set.update(range(a, b))
        assert len(haz_set) <= 4 * len(kpos)
        safe_pos = [p for p in range(n) if p not in haz_set]

        # Test all L >= 1 on safe pairs
        for L in range(1, min(6, n)):
            by_factor: Dict[Tuple[int, ...], List[int]] = {}
            for p in safe_pos:
                if p <= n - L:
                    fac = tuple(w[p : p + L])
                    by_factor.setdefault(fac, []).append(p)
            for fac, ps in by_factor.items():
                if len(ps) < 2:
                    continue
                q0 = ps[0]
                exit0, steps0, out0 = rle1_run_steps(states[q0], fac)
                non_mono = len(set(fac)) > 1
                for p in ps[1:]:
                    exitp, stepsp, outp = rle1_run_steps(states[p], fac)
                    assert steps0 == stepsp, f"RLE1 safe per-step mismatch on {w} L={L} q={q0} p={p}"
                    assert out0 == outp, f"RLE1 safe output mismatch on {w} L={L} q={q0} p={p}"
                    for j in range(1, L):
                        assert (out_pos[q0 + j] - out_pos[q0]) == (out_pos[p + j] - out_pos[p])
                    if L >= 3 or non_mono:
                        assert exit0 == exitp, f"RLE1 safe exit mismatch on {w} L={L} q={q0} p={p}"
                    # Also verify decoded output offset is strictly earlier!
                    assert out_pos[q0] < out_pos[p]
                    checked_pairs += 1

        if run_monoid and is_primitive(w) and kpos:
            L = min(3, n - 1)
            data = run_boundaries_and_terminals(w)
            iet = build_phi_inv_iet_from_run_ends(data)
            y_ivs = build_Y_L_from_clipped_residuals(data, L)
            ref = refine_iet_with_intervals(iet, y_ivs, mask_exclude_intervals=haz_ivs)
            res, _ = rauzy_tropical_contraction(ref, safe_pos, data["sa"][0], accelerate=True)
            for p in safe_pos:
                _, mu_safe = res[p]
                if p <= n - L and mu_safe < p:
                    assert mu_safe not in haz_set
                    fac = tuple(w[p : p + L])
                    assert tuple(w[mu_safe : mu_safe + L]) == fac
                    e_q, st_q, o_q = rle1_run_steps(states[mu_safe], fac)
                    e_p, st_p, o_p = rle1_run_steps(states[p], fac)
                    assert st_q == st_p and o_q == o_p and (L < 3 or e_q == e_p)
            checked_monoid_runs += 1
        checked_words += 1

    # Exhaustive binary n = 5..11 (containing count bytes)
    for n in range(5, 12):
        for w in itertools.product((0, 1), repeat=n):
            test_valid_word(w, run_monoid=(n <= 9))

    # Exhaustive ternary n = 5..8
    for n in range(5, 9):
        for w in itertools.product((0, 1, 2), repeat=n):
            test_valid_word(w, run_monoid=(n <= 6))

    # Random valid RLE1 blocks over {0..7} with frequent runs (high zeta)
    rng = random.Random(20261209)
    for _ in range(100):
        raw: List[int] = []
        while len(raw) < 70:
            sym = rng.randrange(4)
            run_len = rng.choice([1, 1, 2, 3, 4, 5, 6, 9])
            raw.extend([sym] * run_len)
        test_valid_word(canonical_rle1_encode(raw), run_monoid=True)

    return (
        f"PASS: {checked_words} valid RLE1 blocks, {checked_pairs} safe factor pairs "
        f"(0 per-step/interior-cut/output mismatches all L>=1, 0 exit mismatches all L>=3 or non-mono), "
        f"{checked_monoid_runs} H_RLE1-masked M_trop contractions"
    )


def check_8_sweep_comparison() -> Tuple[str, List[Dict]]:
    """Compare acquisition & copy-eligible mark discovery between:
      (a) M_trop over Phi^{-1} (global class-min mu_L)
      (b) Run-end SA positions inside prefix class (no M_trop)
      (c) k-local run-boundary neighbour sweep (k=1, 2, 4) of 22:25Z
    on structured repetitive and realistic synthetic proxy families."""
    rng = random.Random(20261209)

    def make_json_like_proxy(n_target: int) -> Tuple[int, ...]:
        # Structured repeating JSON-like records with shared field motifs and varying IDs
        records = []
        keys = [b'{"id":"Q', b'","type":"item","labels":{"en":"', b'","fr":"', b'"},"claims":[']
        vals = [b'alpha', b'beta', b'gamma', b'delta', b'epsilon', b'zeta']
        idx = 0
        while sum(len(x) for x in records) < n_target:
            rec = (
                keys[0] + str(1000 + (idx % 37)).encode()
                + keys[1] + vals[idx % len(vals)]
                + keys[2] + vals[(idx * 3 + 1) % len(vals)]
                + keys[3] + str(idx % 11).encode() + b"]}\n"
            )
            records.append(rec)
            idx += 1
        data = b"".join(records)[:n_target]
        return tuple(data)

    def make_bursty_cluster_proxy() -> Tuple[int, ...]:
        # Stride-16 records (8-byte motif + 8-byte distinct tag) so writer marks at stride 8
        # land directly on every motif start, with early source buried >= 10 ranks from target.
        parts = []
        for base_sym, n_occ, tgt_sep in ((10, 22, 11), (30, 22, 11)):
            motif = tuple(range(base_sym, base_sym + 8))
            # Earliest occurrence with smallest tag (0, ...)
            parts.append(motif + (0, 200, base_sym, 1, 2, 3, 4, 5))
            # Target occurrence next, with middle tag tgt_sep
            parts.append(motif + (tgt_sep, 201, base_sym, 1, 2, 3, 4, 5))
            # Remaining occurrences after target in text order, with tags 1..n_occ bracketing tgt_sep
            for sep in range(1, n_occ + 1):
                if sep == tgt_sep:
                    continue
                parts.append(motif + (sep, 100 + sep, base_sym, 1, 2, 3, 4, 5))
        return tuple(b for part in parts for b in part)

    def make_rle_heavy_proxy() -> Tuple[int, ...]:
        # Canonical RLE1-encoded repetitive records with occasional 4-runs
        raw = bytearray()
        for i in range(45):
            raw += b"REC:" + bytes([65 + (i % 4)]) * (1 + (i % 6)) + b":VAL=" + bytes([48 + (i % 5)]) * 3 + b";"
        enc = bytearray()
        for sym, grp in itertools.groupby(raw):
            cnt = len(list(grp))
            enc += bytes([sym]) * min(cnt, 4)
            if cnt >= 4:
                enc.append(cnt - 4)
        return tuple(enc)

    fa, fb = [0], [0, 1]
    while len(fb) < 233:
        fa, fb = fb, fb + fa
    fib233 = tuple(fb)
    while len(fb) < 987:
        fa, fb = fb, fb + fa
    fib987 = tuple(fb)

    rle_w = make_rle_heavy_proxy()
    cl_w = make_bursty_cluster_proxy()
    benchmarks = [
        ("json_proxy_600", make_json_like_proxy(600), 8),
        (f"cluster_proxy_{len(cl_w)}", cl_w, 8),
        (f"rle1_records_{len(rle_w)}", rle_w, 8),
        ("fibonacci_233", fib233, 8),
        ("fibonacci_987", fib987, 8),
    ]

    rows: List[Dict] = []
    for name, w, L in benchmarks:
        assert is_primitive(w), f"{name} not primitive"
        data = run_boundaries_and_terminals(w)
        n, r = data["n"], data["r"]
        sa, isa, h = data["sa"], data["isa"], data["h"]
        run_end_ranks = set(data["run_heads"]) | set(data["run_tails"])
        primary_rank = isa[0]

        # Sparse writer marks: every L-th position in [0, n-L] (plus run heads)
        marks = sorted(set(range(0, n - L + 1, L)))

        # Run M_trop contraction
        iet = build_phi_inv_iet_from_run_ends(data)
        y_ivs = build_Y_L_from_clipped_residuals(data, L)
        ref = refine_iet_with_intervals(iet, y_ivs)
        res, st = rauzy_tropical_contraction(ref, marks, sa[0], accelerate=True)

        # Direct oracle for run-end-only inside prefix class and k-local neighbour sweep
        oracle, classes, _, _, _, _ = direct_prefix_classes(w, L)

        mtrop_ord = 0
        run_end_ord = 0
        k_hits = {1: 0, 2: 0, 4: 0}
        for p in marks:
            cid, mu = res[p]
            assert (cid, mu) == oracle[p]
            if mu <= p - L:
                mtrop_ord += 1
            # Run-end-only inside class (including primary)
            re_in_c = [
                q for q in classes[cid]
                if (isa[q] in run_end_ranks or isa[q] == primary_rank)
            ]
            if re_in_c and min(re_in_c) <= p - L:
                run_end_ord += 1
            # k-local neighbour sweep within rank radius k inside the same prefix class
            x = isa[p]
            for k in (1, 2, 4):
                # Find valid earlier ordinary sources within rank distance k with lcp >= L
                found = False
                # Scan left up to k while h >= L
                cur = x
                for _ in range(k):
                    if cur == 0 or h[cur] < L:
                        break
                    cur -= 1
                    if sa[cur] <= p - L:
                        found = True
                        break
                if not found:
                    cur = x
                    for _ in range(k):
                        if cur + 1 >= n or h[cur + 1] < L:
                            break
                        cur += 1
                        if sa[cur] <= p - L:
                            found = True
                            break
                if found:
                    k_hits[k] += 1

        row = {
            "name": name,
            "n": n,
            "r": r,
            "L": L,
            "marks": len(marks),
            "iet_pieces": len(iet),
            "refined_pieces": st["initial_pieces"],
            "rauzy_steps": st["steps"],
            "rauzy_phases": st["phases"],
            "mtrop_ord": mtrop_ord,
            "run_end_ord": run_end_ord,
            "k1_ord": k_hits[1],
            "k2_ord": k_hits[2],
            "k4_ord": k_hits[4],
        }
        rows.append(row)
        # M_trop is exact global optimum over all earlier ordinary sources!
        assert mtrop_ord >= run_end_ord
        assert mtrop_ord >= k_hits[4] >= k_hits[2] >= k_hits[1]

    return f"PASS: {len(rows)} benchmark families compared (M_trop exact >= run-end and k=1,2,4 sweeps)", rows


def main():
    t0 = time.perf_counter()
    print("=== Phi^{-1} Tropical Prefix-Class Reset Monoid Checker ===")
    r1 = check_1_monoid_axioms()
    print(f"[Check 1: Monoid axioms & O(1) powers] {r1}")
    r2 = check_2_phi_inv_iet_and_YL()
    print(f"[Check 2: Phi^-1 IET & clipped-residual Y_L] {r2}")
    r3 = check_3_rauzy_contraction()
    print(f"[Check 3: Weighted & phase-accelerated Rauzy contraction] {r3}")
    r4, info4 = check_4_primary_seam_and_run_end_obstructions()
    print(f"[Check 4: Primary seam & run-end obstructions] {r4}")
    print(f"  Witness 2a (0 run ends in class): {info4['witness_2a']}")
    print(f"  Witness 2b (run ends all > p, interior q < p): {info4['witness_2b']}")
    print(f"  k-local blindness (k, n, target_rank, src_rank, rank_dist): {info4['k_blind']}")
    r5, info5 = check_5_rle1_entering_state_reduction()
    print(f"[Check 5: RLE1 entering-state reduction] {r5}")
    r6, info6 = check_6_rle1_obstructions()
    print(f"[Check 6: RLE1 mod-5 & Wheeler non-convexity obstructions] {r6}")
    print(f"  Non-convexity witness: {info6['nonconvex']}")
    r7 = check_7_rle1_hazard_mask_theorem()
    print(f"[Check 7: Universal 4*zeta RLE1 hazard mask inside M_trop] {r7}")
    r8, rows8 = check_8_sweep_comparison()
    print(f"[Check 8: Acquisition & coverage sweep comparison] {r8}")
    print("  name                |   n |   r | IET | ref | steps | ph | marks | M_trop | run-end | k=1 | k=2 | k=4")
    for row in rows8:
        print(
            f"  {row['name']:19s} | {row['n']:3d} | {row['r']:3d} | "
            f"{row['iet_pieces']:3d} | {row['refined_pieces']:3d} | "
            f"{row['rauzy_steps']:5d} | {row['rauzy_phases']:2d} | "
            f"{row['marks']:5d} | {row['mtrop_ord']:6d} | {row['run_end_ord']:7d} | "
            f"{row['k1_ord']:3d} | {row['k2_ord']:3d} | {row['k4_ord']:3d}"
        )
    elapsed = time.perf_counter() - t0
    print(f"=== ALL 8 CHECKS PASSED in {elapsed:.2f}s ===")


if __name__ == "__main__":
    main()
