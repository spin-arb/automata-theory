#!/usr/bin/env python3
"""Executable verification suite for:
  - library/constructions/wheeler-copy-certificate-transducer.md
  - library/derivations/rle1-output-certificate-hierarchy.md

Standard library Python 3 only. Verifies six suites:
  S1. Wheeler length-L prefix classes, primary-seam splitting, automatic seam
      safety of q_min(I_L), minimal seam-wrapping false-class witness, and
      cross-grammar-boundary copy discovery.
  S2. Sparse writer-mark completeness theorem (overlap and ordinary), exact
      shortest binary witnesses for Obstruction A (empty run-end intersection)
      and Obstruction B (branching class with all run-end + primary marks >= p).
  S3. Exact low-end clipped-residual acquisition of Y_L = {p : PLCP[p] < L},
      high-end clipping obstruction, exact resettable tropical monoid over
      Phi^{-1} Rauzy induction (verified exhaustively), and ternary parametric
      separation family F_{k,L,m} against the k-local run-boundary sweep.
  S4. Exact 8-level RLE1 output-byte copy-certificate lattice (E0..E7), with
      exhaustive state-pair containment verification and canonical bzip2 RLE1
      block witnesses for every strict separation and incomparability.
  S5. Exact Mod-5 Literal-Phase Collapse Theorem on I_L(w): universal decoded-output
      ceiling 3 governed by k_0 mod 5 (both E4 and E6 on non-unary w; composable unary=4;
      E5 contrast reaching 4), and exact count-to-literal collision census.
  S6. Canonical bzip2 RLE1 unbounded-past Wheeler-coherence obstruction
      (255^{5k} family, arbitrary left-context depth d), and exact sufficiency
      and 3-byte sharpness of count-byte marks Z_cnt + capped 3-byte left run.
"""
from __future__ import annotations

from itertools import groupby, product
import random
import time

INF = 10**18


# ---------------------------------------------------------------------------
# Core cyclic BWT / SA / LCP / Phi^{-1} primitives (small-instance oracle)
# ---------------------------------------------------------------------------

def is_primitive(seq) -> bool:
    n = len(seq)
    if n == 0:
        return False
    return all(seq[i:] + seq[:i] != seq for i in range(1, n))


def cyclic_sa_lcp(seq):
    """Exact cyclic rotation array SA, ISA, BWT, cyclic LCP (h[0]=-1), PLCP, Phi^{-1}."""
    n = len(seq)
    rots = [seq[i:] + seq[:i] for i in range(n)]
    assert len(set(rots)) == n, "Input must be a primitive cyclic word"
    sa = sorted(range(n), key=rots.__getitem__)
    isa = [0] * n
    for x, p in enumerate(sa):
        isa[p] = x
    bwt = [seq[(p - 1) % n] for p in sa]
    lcp = [-1] * n
    for x in range(1, n):
        r1 = rots[sa[x - 1]]
        r2 = rots[sa[x]]
        k = 0
        while k < n and r1[k] == r2[k]:
            k += 1
        lcp[x] = k
    plcp = [0] * n
    for x, p in enumerate(sa):
        plcp[p] = lcp[x]
    phi_inv = [sa[(isa[p] + 1) % n] for p in range(n)]
    return sa, isa, bwt, lcp, plcp, phi_inv


def prefix_classes_from_lcp(lcp: list[int], L: int) -> tuple[list[list[int]], list[int]]:
    """Return (list of rank intervals, class_id_by_rank) for length-L prefix classes."""
    classes: list[list[int]] = []
    cid_by_rank = [0] * len(lcp)
    cur: list[int] = []
    cid = -1
    for x, h in enumerate(lcp):
        if x == 0 or h < L:
            if cur:
                classes.append(cur)
            cur = [x]
            cid += 1
        else:
            cur.append(x)
        cid_by_rank[x] = cid
    if cur:
        classes.append(cur)
    return classes, cid_by_rank


def run_end_and_primary_marks(sa: list[int], bwt: list[object]) -> set[int]:
    """Physical positions of all cyclic/linear BWT run heads, run tails, endpoints 0/n-1, and primary 0."""
    n = len(sa)
    marks = {0}
    for x in range(n):
        if (
            x == 0
            or x == n - 1
            or bwt[x] != bwt[(x - 1) % n]
            or bwt[x] != bwt[(x + 1) % n]
        ):
            marks.add(sa[x])
    return marks


# ---------------------------------------------------------------------------
# Resettable tropical prefix-class monoid over Phi^{-1} Rauzy induction
# ---------------------------------------------------------------------------

def monoid_id():
    return (0, 0, INF, INF)


def monoid_step(pos: int, is_cut: bool):
    if is_cut:
        return (1, 1, INF, pos)
    return (1, 0, pos, pos)


def monoid_shift(s, delta: int):
    ln, y, pre, suf = s
    return (ln, y, INF if pre == INF else pre + delta, INF if suf == INF else suf + delta)


def monoid_mul(s1, s2):
    l1, y1, pre1, suf1 = s1
    l2, y2, pre2, suf2 = s2
    if l1 == 0:
        return s2
    if l2 == 0:
        return s1
    if y1 == 0 and y2 == 0:
        m = min(pre1, pre2)
        return (l1 + l2, 0, m, m)
    if y1 == 0 and y2 > 0:
        return (l1 + l2, y2, min(pre1, pre2), suf2)
    if y1 > 0 and y2 == 0:
        return (l1 + l2, y1, pre1, min(suf1, pre2))
    return (l1 + l2, y1 + y2, pre1, suf2)


def y_l_from_low_end_clipped_residuals(sa, isa, bwt, lcp, L: int) -> list[bool]:
    """Reconstruct Y_L = {p : PLCP[p] < L} purely from:
      - the <= r+2 PLCP-ramp head positions in text order (0, SA[0], and BWT run heads), and
      - the low-end clipped residuals min(L, PLCP[b - 1]) at the right end of each ramp [a, b).
    Never reads interior PLCP values or unclipped LCP > L.
    """
    n = len(sa)
    # Ramp starts in text order: 0, SA[0], and every p whose rank x = ISA[p] is a linear BWT run head.
    ramp_starts = {0, sa[0]}
    for x in range(1, n):
        if bwt[x] != bwt[x - 1]:
            ramp_starts.add(sa[x])
    cuts = sorted(ramp_starts) + [n]
    y_l = [False] * n
    for i in range(len(cuts) - 1):
        a, b = cuts[i], cuts[i + 1]
        # Low-end clipped residual at right end b - 1 of ramp [a, b)
        x_end = isa[b - 1]
        clipped_end = -1 if x_end == 0 else min(L, lcp[x_end])
        if clipped_end < 0:
            # Singleton ramp at SA[0] (or right end is SA[0])
            assert b - 1 == sa[0]
            # Wait: SA[0] is in ramp_starts, so a == sa[0], and if b > a+1 then b-1 != sa[0].
            # Thus clipped_end == -1 implies b - 1 == a == sa[0].
            y_l[a] = True
        else:
            # On [a, b), PLCP[b - 1 - s] = PLCP[b - 1] + s for 0 <= s < b - a.
            # So PLCP < L iff s < L - min(L, PLCP[b - 1]).
            tail_len = min(b - a, max(0, L - clipped_end))
            for p in range(b - tail_len, b):
                y_l[p] = True
    return y_l


def rauzy_tropical_query_from_yl(sa, phi_inv, y_l: list[bool], marks: list[int]):
    """Run right-end Rauzy induction on the non-wrapping Phi^{-1} IET refined by Y_L.
    Returns {m: (rank_m, class_id_m, q_min_m)} for every mark m in `marks`.
    """
    n = len(sa)
    cuts = [0]
    for p in range(1, n):
        if phi_inv[p] != phi_inv[p - 1] + 1 or y_l[p] != y_l[p - 1]:
            cuts.append(p)
    cuts.append(n)

    pieces = []
    for idx in range(len(cuts) - 1):
        a, b = cuts[idx], cuts[idx + 1]
        pieces.append({
            "start": a,
            "len": b - a,
            "img": phi_inv[a],
            "summary": monoid_step(a, y_l[a]),
            "marks": [],
        })

    origin = sa[0]
    all_marks = list(dict.fromkeys([origin] + list(marks)))
    for m in all_marks:
        for pc in pieces:
            if pc["start"] <= m < pc["start"] + pc["len"]:
                t = m - pc["start"]
                pc["marks"].append((t, m, monoid_id(), monoid_id()))
                break

    cur_n = n
    while len(pieces) > 1 or cur_n > 1:
        alpha = max(pieces, key=lambda p: p["start"] + p["len"])
        beta = max(pieces, key=lambda p: p["img"] + p["len"])
        if alpha is beta:
            assert cur_n == 1
            break
        la, lb = alpha["len"], beta["len"]
        k = min(la, lb)
        new_n = cur_n - k

        if la > lb:
            delta_a = la - lb
            new_beta_sum = monoid_mul(beta["summary"], monoid_shift(alpha["summary"], delta_a))
            new_beta_marks = []
            for t, mid, lsum, asum in beta["marks"]:
                new_asum = monoid_mul(asum, monoid_shift(alpha["summary"], delta_a + t))
                new_beta_marks.append((t, mid, lsum, new_asum))
            stay_alpha = []
            for t, mid, lsum, asum in alpha["marks"]:
                if t < delta_a:
                    stay_alpha.append((t, mid, lsum, asum))
                else:
                    t_b = t - delta_a
                    new_lsum = monoid_mul(monoid_shift(beta["summary"], t_b), lsum)
                    new_beta_marks.append((t_b, mid, new_lsum, asum))
            alpha["len"] = delta_a
            alpha["marks"] = stay_alpha
            beta["img"] = alpha["img"] + delta_a
            beta["summary"] = new_beta_sum
            beta["marks"] = new_beta_marks
        elif lb > la:
            delta_b = lb - la
            br_sum = monoid_mul(monoid_shift(beta["summary"], delta_b), alpha["summary"])
            bl_marks, br_marks = [], []
            for t, mid, lsum, asum in beta["marks"]:
                if t < delta_b:
                    bl_marks.append((t, mid, lsum, asum))
                else:
                    t_r = t - delta_b
                    new_asum = monoid_mul(asum, monoid_shift(alpha["summary"], t_r))
                    br_marks.append((t_r, mid, lsum, new_asum))
            for t, mid, lsum, asum in alpha["marks"]:
                new_lsum = monoid_mul(monoid_shift(beta["summary"], delta_b + t), lsum)
                br_marks.append((t, mid, new_lsum, asum))
            beta_right = {
                "start": beta["start"] + delta_b,
                "len": la,
                "img": alpha["img"],
                "summary": br_sum,
                "marks": br_marks,
            }
            beta["len"] = delta_b
            beta["marks"] = bl_marks
            pieces.remove(alpha)
            pieces.append(beta_right)
        else:
            new_beta_sum = monoid_mul(beta["summary"], alpha["summary"])
            new_beta_marks = []
            for t, mid, lsum, asum in beta["marks"]:
                new_asum = monoid_mul(asum, monoid_shift(alpha["summary"], t))
                new_beta_marks.append((t, mid, lsum, new_asum))
            for t, mid, lsum, asum in alpha["marks"]:
                new_lsum = monoid_mul(monoid_shift(beta["summary"], t), lsum)
                new_beta_marks.append((t, mid, new_lsum, asum))
            beta["img"] = alpha["img"]
            beta["summary"] = new_beta_sum
            beta["marks"] = new_beta_marks
            pieces.remove(alpha)
        cur_n = new_n

    root = pieces[0]
    assert len(pieces) == 1 and root["len"] == 1 and root["summary"][0] == n
    mark_map = {mid: (lsum, asum) for _, mid, lsum, asum in root["marks"]}
    l0, a0 = mark_map[origin]
    r0_cuts = 1 + a0[1]

    out = {}
    for m in marks:
        lm, am = mark_map[m]
        rank_m = (lm[0] - l0[0]) % n
        cuts_ex = (lm[1] - l0[1]) if lm[0] >= l0[0] else (r0_cuts + lm[1])
        class_id = cuts_ex + (1 if y_l[m] else 0) - 1
        cm = monoid_mul(am, lm)
        q_min = min(m, cm[2]) if y_l[m] else min(m, cm[2], cm[3])
        out[m] = (rank_m, class_id, q_min)
    return out


# ---------------------------------------------------------------------------
# RLE1 sequential transducer primitives (canonical bzip2 semantics)
# ---------------------------------------------------------------------------

def rle1_canonical_encode(raw: bytes) -> bytes:
    out = bytearray()
    for val, grp in groupby(raw):
        w = len(list(grp))
        while w > 0:
            chunk = min(w, 259)
            if chunk < 4:
                out.extend([val] * chunk)
            else:
                out.extend([val] * 4)
                out.append(chunk - 4)
            w -= chunk
    return bytes(out)


def rle1_trace(enc: bytes):
    """Return (states_before[0..n], per_step_outputs[0..n-1])."""
    st = None  # None = q_bot; otherwise (b, m) with m in {1, 2, 3, 4}
    states = [st]
    outs = []
    for c in enc:
        if st is not None and st[1] == 4:
            outs.append(bytes([st[0]]) * c)
            st = None
        else:
            outs.append(bytes([c]))
            st = (c, st[1] + 1) if (st is not None and st[0] == c) else (c, 1)
        states.append(st)
    assert not (st is not None and st[1] == 4), "Trailing incomplete count packet"
    return states, outs


def is_canonical_rle1(enc: bytes) -> bool:
    try:
        _, outs = rle1_trace(enc)
    except AssertionError:
        return False
    return rle1_canonical_encode(b"".join(outs)) == enc


def rle1_eval(state, w: bytes):
    """Evaluate RLE1 on w from arbitrary entering state; return (step_outs, total_out, exit_state)."""
    st = state
    step_outs = []
    for c in w:
        if st is not None and st[1] == 4:
            step_outs.append(bytes([st[0]]) * c)
            st = None
        else:
            step_outs.append(bytes([c]))
            st = (c, st[1] + 1) if (st is not None and st[0] == c) else (c, 1)
    return tuple(step_outs), b"".join(step_outs), st


def rle1_all_states(sigma: int):
    return [None] + [(b, m) for b in range(sigma) for m in (1, 2, 3, 4)]


# ---------------------------------------------------------------------------
# Suite S1: Primary-seam splitting, q_min safety, and cross-grammar discovery
# ---------------------------------------------------------------------------

def suite_s1():
    checked_pairs = 0
    checked_targets = 0
    for alpha, max_n in (("ab", 11), ("abc", 7)):
        for n in range(2, max_n + 1):
            for tup in product(alpha, repeat=n):
                s = "".join(tup)
                if not is_primitive(s):
                    continue
                sa, isa, bwt, lcp, plcp, _ = cyclic_sa_lcp(s)
                for L in range(1, n):
                    classes, cid_by_rank = prefix_classes_from_lcp(lcp, L)
                    qmin_by_cid = [min(sa[x] for x in cls) for cls in classes]
                    for p in range(n - L + 1):
                        cid = cid_by_rank[isa[p]]
                        qmin = qmin_by_cid[cid]
                        # Proposition 1.1: automatic seam safety
                        assert qmin <= p <= n - L
                        # Exact overlap & ordinary earlier linear sources
                        earlier_ov = [q for q in range(p) if s[q:q + L] == s[p:p + L]]
                        earlier_ord = [q for q in range(p - L + 1) if s[q:q + L] == s[p:p + L]]
                        assert (qmin < p) == bool(earlier_ov)
                        if earlier_ov:
                            assert qmin == earlier_ov[0]
                            assert s[qmin:qmin + L] == s[p:p + L]
                        assert (qmin <= p - L) == bool(earlier_ord)
                        if earlier_ord:
                            assert qmin == earlier_ord[0]
                        checked_targets += 1
                    checked_pairs += 1

    # Proposition 1.2: minimal seam-wrapping false-class witness: "aaba" (n=4, L=2)
    s_wrap = "aaba"
    sa, isa, _, lcp, _, _ = cyclic_sa_lcp(s_wrap)
    classes, cid_by_rank = prefix_classes_from_lcp(lcp, 2)
    # p = 3 > n - L = 2 wraps cyclically to "aa" = s_wrap[0:2]!
    assert cid_by_rank[isa[3]] == cid_by_rank[isa[0]]
    assert min(sa[x] for x in classes[cid_by_rank[isa[3]]]) == 0 < 3
    assert 3 > len(s_wrap) - 2  # explicit primary seam guard rejects p = 3!

    # Proposition 1.3: explicit cross-grammar-boundary witness
    # T = "abacabaabac" (n=11, L=4, w="abac"):
    # Suppose an SLP / Rauzy grammar parses T as S -> X Y Z with
    #   X = "ab", Y = "acaba", Z = "abac" (cuts at {0, 2, 7, 11}).
    # Target p = 7 aligns with nonterminal Z = "abac", while source q = 0 straddles X|Y ("ab"|"ac...")!
    # Also at L=3, w="aba": q = 0 straddles X|Y ("ab"|"a"), p = 4 lies strictly inside Y ("aba"), p = 7 lies inside Z ("aba")!
    s_gram = "abacabaabac"
    assert is_primitive(s_gram)
    cuts_gram = [0, 2, 7, 11]
    assert s_gram[0:2] + s_gram[2:7] + s_gram[7:11] == s_gram
    sa_g, isa_g, _, lcp_g, _, _ = cyclic_sa_lcp(s_gram)
    classes_g, cid_g = prefix_classes_from_lcp(lcp_g, 4)
    c_target = cid_g[isa_g[7]]
    assert c_target == cid_g[isa_g[0]]
    assert min(sa_g[x] for x in classes_g[c_target]) == 0 <= 7 - 4
    # Confirm incompatible grammar boundary sets for [0,4) vs [7,11):
    cuts_in_q = [c - 0 for c in cuts_gram if 0 < c < 4]
    cuts_in_p = [c - 7 for c in cuts_gram if 7 < c < 11]
    assert cuts_in_q == [2] and cuts_in_p == []  # strictly different internal grammar cuts!

    print(
        f"[S1 PASS] Primary-seam & q_min safety verified on {checked_pairs} (word,L) pairs "
        f"({checked_targets} linear targets); seam-wrap witness 'aaba' (n=4,L=2) & cross-grammar witness verified."
    )


# ---------------------------------------------------------------------------
# Suite S2: Sparse writer-mark completeness & minimal run-end obstructions
# ---------------------------------------------------------------------------

def suite_s2():
    # Theorem 2.1: verify sparse-mark completeness equivalence on all primitive binary words n=3..9
    tested_instances = 0
    for n in range(3, 10):
        for tup in product("01", repeat=n):
            s = "".join(tup)
            if not is_primitive(s):
                continue
            sa, isa, bwt, lcp, _, _ = cyclic_sa_lcp(s)
            for L in range(2, n):
                classes, cid_by_rank = prefix_classes_from_lcp(lcp, L)
                m_min = set()
                for cls in classes:
                    lin = sorted(sa[x] for x in cls if sa[x] <= n - L)
                    if len(lin) >= 2:
                        m_min.add(lin[0])
                # M_min suffices for BOTH overlap and ordinary at every linear target p!
                for p in range(n - L + 1):
                    cls = classes[cid_by_rank[isa[p]]]
                    lin = sorted(sa[x] for x in cls if sa[x] <= n - L)
                    q_mark = min((sa[x] for x in cls if sa[x] in m_min), default=INF)
                    has_ov = (lin[0] < p)
                    has_ord = (lin[0] <= p - L)
                    assert (q_mark < p) == has_ov
                    assert (q_mark <= p - L) == has_ord
                # Minimality in overlap mode: removing ANY single element q* from M_min fails at p_2(w)!
                for q_drop in m_min:
                    m_sub = m_min - {q_drop}
                    cls = classes[cid_by_rank[isa[q_drop]]]
                    lin = sorted(sa[x] for x in cls if sa[x] <= n - L)
                    p2 = lin[1]
                    q_mark_sub = min((sa[x] for x in cls if sa[x] in m_sub), default=INF)
                    assert q_mark_sub >= p2  # fails at the second linear occurrence p2!
                tested_instances += 1

    # Theorem 2.2: verify exact minimality (no shorter binary witness for n <= 6) of Obstruction A & B!
    for n in range(2, 7):
        for tup in product("01", repeat=n):
            s = "".join(tup)
            if not is_primitive(s):
                continue
            sa, isa, bwt, lcp, _, _ = cyclic_sa_lcp(s)
            rmarks = run_end_and_primary_marks(sa, bwt)
            for L in range(2, n):
                classes, _ = prefix_classes_from_lcp(lcp, L)
                for cls in classes:
                    lin = sorted(sa[x] for x in cls if sa[x] <= n - L)
                    if len(lin) < 2:
                        continue
                    marks_in = [sa[x] for x in cls if sa[x] in rmarks]
                    assert marks_in, f"Unexpected shorter Obs A at n={n}, s={s}, L={L}"
                    if len({bwt[x] for x in cls}) >= 2:
                        for p in lin[1:]:
                            assert any(m < p for m in marks_in), f"Unexpected shorter Obs B at n={n}, s={s}, L={L}"

    # Verify Obstruction A witness: s = "0001001" (n=7, L=2)
    sa_a, isa_a, bwt_a, lcp_a, _, _ = cyclic_sa_lcp("0001001")
    rmarks_a = run_end_and_primary_marks(sa_a, bwt_a)
    classes_a, cid_a = prefix_classes_from_lcp(lcp_a, 2)
    cls_a = classes_a[cid_a[isa_a[5]]]
    assert cls_a == [3, 4]
    assert "".join(bwt_a) == "1100000"
    assert sorted(sa_a[x] for x in cls_a) == [2, 5]
    assert [sa_a[x] for x in cls_a if sa_a[x] in rmarks_a] == []  # ZERO run-end or primary marks!

    # Verify Obstruction B witness (overlap & ordinary simultaneously): s = "0101101" (n=7, L=2)
    sa_b, isa_b, bwt_b, lcp_b, _, _ = cyclic_sa_lcp("0101101")
    rmarks_b = run_end_and_primary_marks(sa_b, bwt_b)
    classes_b, cid_b = prefix_classes_from_lcp(lcp_b, 2)
    cls_b = classes_b[cid_b[isa_b[4]]]
    assert cls_b == [3, 4, 5]
    assert "".join(bwt_b) == "1111000"
    assert len({bwt_b[x] for x in cls_b}) == 2  # branching class spanning the BWT run boundary (3, 4)!
    marks_in_b = sorted(sa_b[x] for x in cls_b if sa_b[x] in rmarks_b)
    assert marks_in_b == [4, 6]  # all run-end/primary marks in class are >= target p=4 (and 6 wraps seam)!
    assert min(sa_b[x] for x in cls_b) == 1 <= 4 - 2  # true interior earlier ordinary & overlap source q=1!

    print(
        f"[S2 PASS] Sparse-mark completeness & minimality verified on {tested_instances} instances; "
        f"n=7 exact-shortest witnesses '0001001' (Obs A) & '0101101' (Obs B) verified."
    )


# ---------------------------------------------------------------------------
# Suite S3: Low-end clipped Y_L, tropical Phi^{-1} Rauzy oracle, & k-local separation
# ---------------------------------------------------------------------------

def k_local_has_source(seq, sa, isa, k: int, L: int, p: int, ordinary: bool = True) -> bool:
    """Direct oracle for whether k-local suffix-rank window [x-k, x+k] contains an earlier length-L match."""
    n = len(seq)
    if p > n - L:
        return False
    x = isa[p]
    lo = max(0, x - k)
    hi = min(n, x + k + 1)
    target = seq[p:p + L]
    for y in range(lo, hi):
        q = sa[y]
        if q >= p:
            continue
        if ordinary and q > p - L:
            continue
        if seq[q:q + L] == target:
            return True
    return False


def build_ternary_k_local_separation_word(k: int, L: int, m: int) -> tuple[tuple[int, ...], int, int]:
    """Construct ternary (alphabet {0,1,2}) canonical-RLE1-safe (no run >= 4!) primitive word F_{k,L,m}:
      W * sep_0 * W * sep_1 * W * sep_2 * ... * W * sep_{2k+3}
    where W is a length-m prefix of the Thue-Morse word over {1, 2} (cube-free -> no run >= 3!),
    and separators are 0 + b-bit code over {1,2} + 0 so that lex order of suffixes after W is:
      sep_0 < sep_2 < ... < sep_{k+2} < sep_1 < sep_{k+3} < ... < sep_{2k+3}.
    Thus at every position j in [0, m - L] of occurrence 1, BOTH its k immediate left neighbours
    and its k immediate right neighbours in cyclic suffix order are LATER occurrences sharing W[j..m),
    forcing 0 k-local hits while Wheeler prefix-class + q_min finds a valid ordinary source <= st0 + j!
    Returns (word_tuple, start_of_occ0, start_of_occ1).
    """
    assert m >= L >= 2 and k >= 1
    W = tuple(1 + (bin(i).count("1") % 2) for i in range(m))
    num_seps = 2 * k + 4
    b = max(1, (num_seps - 1).bit_length())

    def code(rank_idx: int) -> tuple[int, ...]:
        out = [0]
        for bit_pos in range(b - 1, -1, -1):
            bit = (rank_idx >> bit_pos) & 1
            out.extend((1, 2) if bit == 0 else (2, 1))
        out.append(0)
        return tuple(out)

    # occ 0 -> rank 0; occ 1 -> rank k + 2;
    # occ 2..k+2 -> ranks 1..k+1 (left shield); occ k+3..2k+3 -> ranks k+3..2k+3 (right shield).
    ranks = [0, k + 2] + list(range(1, k + 2)) + list(range(k + 3, num_seps))
    parts = []
    starts = []
    pos = 0
    for rk in ranks:
        starts.append(pos)
        parts.extend(W)
        pos += len(W)
        sp = code(rk)
        parts.extend(sp)
        pos += len(sp)
    word = tuple(parts)
    assert is_primitive(word)
    assert all(len(list(g)) < 4 for _, g in groupby(word))
    return word, starts[0], starts[1]


def suite_s3():
    # 1) Exhaustively verify low-end clipped-residual Y_L reconstruction AND tropical Phi^{-1} Rauzy oracle
    checked = 0
    for alpha, max_n in (("ab", 10), ("abc", 6)):
        for n in range(2, max_n + 1):
            for tup in product(alpha, repeat=n):
                s = "".join(tup)
                if not is_primitive(s):
                    continue
                sa, isa, bwt, lcp, plcp, phi_inv = cyclic_sa_lcp(s)
                for L in range(1, n + 1):
                    # Check exact low-end clipped Y_L reconstruction
                    yl_rec = y_l_from_low_end_clipped_residuals(sa, isa, bwt, lcp, L)
                    yl_exp = [plcp[p] < L for p in range(n)]
                    assert yl_rec == yl_exp, f"Y_L mismatch on {s!r} L={L}"

                    # Check tropical Phi^{-1} Rauzy monoid on sparse + full marks
                    classes, cid_by_rank = prefix_classes_from_lcp(lcp, L)
                    qmin_by_cid = [min(sa[x] for x in cls) for cls in classes]
                    # Query all positions (or sparse subset) - querying all checks every mark simultaneously
                    got = rauzy_tropical_query_from_yl(sa, phi_inv, yl_rec, list(range(n)))
                    for p in range(n):
                        r_g, c_g, q_g = got[p]
                        r_e = isa[p]
                        c_e = cid_by_rank[r_e]
                        q_e = qmin_by_cid[c_e]
                        assert (r_g, c_g, q_g) == (r_e, c_e, q_e)
                    checked += 1

    # 2) High-end clipping obstruction witness:
    #    Inside the single 7-bit binary primitive word "0010001" at L = 2:
    #      - Ramp [0, 3) has head p=0 with PLCP[0]=2, interior p=1 with PLCP[1]=1 < 2 (in Y_2),
    #      - Ramp [4, 7) has head p=4 with PLCP[4]=5, interior p=5 with PLCP[5]=4 >= 2 (not in Y_2).
    #    Both ramps have identical length 3 and identical clipped high-end min(2, PLCP[head]) = 2,
    #    yet opposite Y_2 membership at head + 1 (and head + 2). Low-end clipping min(2, PLCP[end])
    #    distinguishes them immediately: 0 vs 2!
    hi_s = "0010001"
    sa_h, isa_h, bwt_h, lcp_h, plcp_h, _ = cyclic_sa_lcp(hi_s)
    assert plcp_h == [2, 1, 0, -1, 5, 4, 3]
    assert bwt_h[isa_h[1]] == bwt_h[isa_h[1] - 1] and bwt_h[isa_h[2]] == bwt_h[isa_h[2] - 1]
    assert bwt_h[isa_h[5]] == bwt_h[isa_h[5] - 1] and bwt_h[isa_h[6]] == bwt_h[isa_h[6] - 1]
    assert min(2, plcp_h[0]) == min(2, plcp_h[4]) == 2  # clipped high-end indistinguishable!
    assert (plcp_h[1] < 2) is True and (plcp_h[5] < 2) is False
    assert min(2, plcp_h[2]) == 0 and min(2, plcp_h[6]) == 2  # low-end clipped residuals separate them!

    # 3) Parametric ternary k-local sweep separation family F_{k, L, m}
    sep_results = []
    for k, L, m in [(1, 4, 16), (2, 4, 20), (4, 8, 32), (8, 8, 32)]:
        word, st0, st1 = build_ternary_k_local_separation_word(k, L, m)
        sa, isa, bwt, lcp, plcp, phi_inv = cyclic_sa_lcp(word)
        yl = y_l_from_low_end_clipped_residuals(sa, isa, bwt, lcp, L)
        occ1_targets = list(range(st1, st1 + m - L + 1))
        got = rauzy_tropical_query_from_yl(sa, phi_inv, yl, occ1_targets)
        k_local_hits = 0
        wheeler_hits = 0
        for idx_j, p in enumerate(occ1_targets):
            if k_local_has_source(word, sa, isa, k, L, p, ordinary=False):
                k_local_hits += 1
            _, _, q_min = got[p]
            assert q_min <= st0 + idx_j <= p - L
            assert word[q_min:q_min + L] == word[p:p + L]
            wheeler_hits += 1
        assert k_local_hits == 0 and wheeler_hits == m - L + 1
        r_cyc = sum(1 for x in range(len(word)) if bwt[x] != bwt[(x - 1) % len(word)])
        sep_results.append((k, L, m, len(word), r_cyc, wheeler_hits))

    # 4) Verify closed-form q-fold accelerated monoid power formula across cut patterns and shifts
    for length in range(1, 5):
        for cut_pat in product((False, True), repeat=length):
            base = monoid_id()
            for idx_p, is_c in enumerate(cut_pat):
                base = monoid_mul(base, monoid_step(100 + 7 * idx_p, is_c))
            ln_b, y_b, pre_b, suf_b = base
            for delta in (-5, -1, 0, 1, 5):
                for q in range(1, 8):
                    direct = monoid_id()
                    for j in range(q):
                        direct = monoid_mul(direct, monoid_shift(base, j * delta))
                    if y_b == 0:
                        sh = min(0, (q - 1) * delta)
                        closed = (q * ln_b, 0, pre_b + sh, suf_b + sh)
                    else:
                        closed = (q * ln_b, q * y_b, pre_b, suf_b + (q - 1) * delta)
                    assert direct == closed, f"Accelerated monoid power mismatch: {direct} != {closed}"

    print(
        f"[S3 PASS] Low-end clipped Y_L & tropical Phi^-1 Rauzy exact on {checked} (word,L) pairs; "
        f"high-end obstruction verified; accelerated q-fold monoid power exact; "
        f"ternary k-local separation family F_{{k,L,m}} verified: {sep_results}."
    )


# ---------------------------------------------------------------------------
# Suite S4: Exact 8-level RLE1 output-byte copy-certificate lattice (E0..E7)
# ---------------------------------------------------------------------------

def suite_s4():
    # 1) Exhaustive state-pair containment check for E7 <= (E5 & E6) <= E5, E6 <= E4 <= E3 <= E0
    #    over sigma=4, all words w in {0,1,2,3}^L for L=1..4 (340 words * 17*17 state pairs = 98,260 pairs!)
    sigma = 4
    states = rle1_all_states(sigma)
    pair_checks = 0
    for L in range(1, 5):
        for tup in product(range(sigma), repeat=L):
            w = bytes(tup)
            evals = {s: rle1_eval(s, w) for s in states}
            for s1 in states:
                o1, t1, ex1 = evals[s1]
                for s2 in states:
                    o2, t2, ex2 = evals[s2]
                    e7 = (s1 == s2)
                    e6 = (t1 == t2 and ex1 == ex2)
                    e5 = (o1 == o2)
                    e4 = (t1 == t2)
                    e3 = (len(t1) == len(t2))
                    if e7:
                        assert e5 and e6
                    if e5:
                        assert e4
                    if e6:
                        assert e4
                    if e4:
                        assert e3
                    pair_checks += 1

    # 2) Explicit CANONICAL bzip2 RLE1 block witnesses for EVERY strict separation and incomparability!
    def evaluate_predicates(enc: bytes, q: int, p: int, L: int):
        assert is_canonical_rle1(enc), f"Not canonical RLE1: {list(enc)}"
        assert 0 <= q < p <= len(enc) - L
        assert enc[q:q + L] == enc[p:p + L], "Must lie in the same length-L prefix class"
        states, outs = rle1_trace(enc)
        sq, sp = states[q], states[p]
        oq, op = tuple(outs[q:q + L]), tuple(outs[p:p + L])
        tq, tp = b"".join(oq), b"".join(op)
        # Cyclic preceding byte (BWT letter)
        prev_q = enc[(q - 1) % len(enc)]
        prev_p = enc[(p - 1) % len(enc)]
        e1 = (prev_q == prev_p)
        is_cnt_q = (sq is not None and sq[1] == 4)
        is_cnt_p = (sp is not None and sp[1] == 4)
        e2 = e1 and (is_cnt_q == is_cnt_p)
        e3 = (len(tq) == len(tp))
        e4 = (tq == tp)
        e5 = (oq == op)
        e6 = e4 and (states[q + L] == states[p + L])
        e7 = (sq == sp)
        return dict(E0=True, E1=e1, E2=e2, E3=e3, E4=e4, E5=e5, E6=e6, E7=e7)

    # Witness W1: E7 < (E5 & E6)  (different entering states, same per-step outputs AND same exit state!)
    #   enc = [1, 1, 2, 1, 1], q=0 (q_bot), p=3 ((2,1)), L=2, w=[1,1]
    d1 = evaluate_predicates(bytes([1, 1, 2, 1, 1]), 0, 3, 2)
    assert d1["E5"] and d1["E6"] and not d1["E7"]
    #   Also cross-phase witness (count state (1,4) vs literal state q_bot!):
    #   raw = 1^5 + 2 + 1 + 2 => enc = [1, 1, 1, 1, 1, 2, 1, 2], q=4 ((1,4)), p=6 ((2,1)), L=2, w=[1,2]!
    d1b = evaluate_predicates(bytes([1, 1, 1, 1, 1, 2, 1, 2]), 4, 6, 2)
    assert d1b["E5"] and d1b["E6"] and not d1b["E7"]

    # Witness W2: E5 \ E6 (same per-step output, DIFFERENT exit state!)
    #   enc = [1, 1, 1, 2], q=0 (q_bot), p=1 ((1,1)), L=2, w=[1,1]: per-step (1,1)==(1,1), exit (1,2)!=(1,3)!
    d2 = evaluate_predicates(bytes([1, 1, 1, 2]), 0, 1, 2)
    assert d2["E5"] and not d2["E6"]

    # Witness W3: E6 \ E5 (same total output AND same exit state, DIFFERENT per-step outputs!)
    #   Binary canonical RLE1 block: raw = 1^4 + 0 + 1 + 0^4 + 1 => enc = [1,1,1,1,0,0,1,0,0,0,0,0,1]
    #   q=4 ((1,4)), p=10 ((0,3)), L=3, w=[0,0,1]: per-step ("","0","1") != ("0","","1"), total "01", exit (1,1)!
    enc_bin = bytes([1, 1, 1, 1, 0, 0, 1, 0, 0, 0, 0, 0, 1])
    d3 = evaluate_predicates(enc_bin, 4, 10, 3)
    assert d3["E6"] and not d3["E5"]

    # Witness W4: E4 \ (E5 U E6) (same total output, DIFFERENT per-step outputs AND DIFFERENT exit states!)
    #   Same binary canonical block enc_bin, L=2, w=[0,0], q=4 ((1,4)), p=10 ((0,3)):
    #   per-step ("","0") != ("0",""), exit (0,1) != q_bot, total "0" == "0"!
    d4 = evaluate_predicates(enc_bin, 4, 10, 2)
    assert d4["E4"] and not d4["E5"] and not d4["E6"]
    #   Also non-zero count witness: raw = 255^260 => enc = [255]*6, q=3 ((255,3)), p=4 ((255,4)), L=2, w=[255,255]!
    d4b = evaluate_predicates(bytes([255] * 6), 3, 4, 2)
    assert d4b["E4"] and not d4b["E5"] and not d4b["E6"]

    # Witness W5: E3 \ E4 (same output LENGTH, DIFFERENT output BYTES — mibz2 22:25 canonical block!)
    #   enc = [1,1,1,2,2,2,2,1,1,2], q=1 ((1,1)), p=7 ((2,4)), L=3, w=[1,1,2]: outputs "112" vs "212" (both len 3)!
    d5 = evaluate_predicates(bytes([1, 1, 1, 2, 2, 2, 2, 1, 1, 2]), 1, 7, 3)
    assert d5["E3"] and not d5["E4"]

    # Witness W6: (E2 & E3) \ E4 (same BWT letter AND same is_count=False AND same output length, DIFFERENT output bytes!)
    #   raw = 2^5 + 1^3 + 2^3 + 1^2 => enc = [2,2,2,2,1,1,1,2,2,2,1,1]
    #   q=3 ((2,3)), p=9 ((2,2)), L=2, w=[2,1]: both prev=2, both non-count, outputs "22" vs "21" (both len 2)!
    d6 = evaluate_predicates(bytes([2, 2, 2, 2, 1, 1, 1, 2, 2, 2, 1, 1]), 3, 9, 2)
    assert d6["E2"] and d6["E3"] and not d6["E4"]

    # Witness W7: E2 \ E3 (same BWT letter AND same is_count=False, DIFFERENT output length!)
    #   raw = 2^6 + 3 + 2^3 => enc = [2,2,2,2,2,3,2,2,2]
    #   q=0 (q_bot, cyclic prev=2), p=3 ((2,3), prev=2), L=2, w=[2,2]: outputs "22" (len 2) vs "222" (len 3)!
    d7 = evaluate_predicates(bytes([2, 2, 2, 2, 2, 3, 2, 2, 2]), 0, 3, 2)
    assert d7["E2"] and not d7["E3"]

    # Witness W8: E1 \ E2 (same BWT letter, different is_count!)
    #   enc = [1,1,1,2,2,2,2,1,1,2], q=0 (cyclic prev=2, non-count), p=7 (prev=2, count), L=2, w=[1,1]
    d8 = evaluate_predicates(bytes([1, 1, 1, 2, 2, 2, 2, 1, 1, 2]), 0, 7, 2)
    assert d8["E1"] and not d8["E2"]

    # Witness W9: E4 \ E1 (valid output-byte copy with DIFFERENT BWT letters!)
    #   Same W1: enc = [1,1,2,1,1], q=0 (cyclic prev=1), p=3 (prev=2), L=2, w=[1,1]
    assert d1["E4"] and not d1["E1"]

    # Second-reader regression: 12-byte canonical E6 \ E5 witness demonstrating interior encoded cut
    # offset divergence despite equal total output AND equal exit state:
    #   raw = 0^4 + 1^4 + 0 + 1 => enc = [0,0,0,0,0,1,1,1,1,0,0,1], w=[0,0,1] at q=3 and p=9
    enc_12 = bytes([0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1])
    assert enc_12 == rle1_canonical_encode(bytes([0] * 4 + [1] * 4 + [0, 1]))
    d3_12 = evaluate_predicates(enc_12, 3, 9, 3)
    assert d3_12["E6"] and not d3_12["E5"]
    st_12, outs_12 = rle1_trace(enc_12)
    assert outs_12[3:6] == [bytes([0]), b"", bytes([1])]
    assert outs_12[9:12] == [b"", bytes([0]), bytes([1])]
    assert st_12[6] == st_12[12] == (1, 1)
    assert len(outs_12[3]) == 1 and len(outs_12[9]) == 0  # interior cut after step 0: offset delta 1 != 0

    # Second-reader regression: canonical 00 converse failure (E5 \ E6)
    enc_00 = bytes([0, 0])
    assert is_canonical_rle1(enc_00)
    o00_a, t00_a, ex00_a = rle1_eval(None, enc_00)
    o00_b, t00_b, ex00_b = rle1_eval((0, 1), enc_00)
    assert o00_a == o00_b and t00_a == t00_b and ex00_a != ex00_b
    d2_000 = evaluate_predicates(bytes([0, 0, 0]), 0, 1, 2)
    assert d2_000["E5"] and not d2_000["E6"]

    print(
        f"[S4 PASS] 8-level RLE1 lattice verified across {pair_checks} state-word pairs; "
        f"all canonical bzip2 RLE1 separation, incomparability, and interior-cut witnesses verified."
    )


# ---------------------------------------------------------------------------
# Suite S5: Exact relative entry-tag collapse & literal-phase formula
# ---------------------------------------------------------------------------

def suite_s5():
    """Exhaustively verify Theorem 5.1 (Exact Mod-5 Literal-Phase Collapse Theorem):
      For ANY word w = a^{k_0} u of length L >= 1 over ANY alphabet A:
        - If k_0 == L (unary): literal-phase output lambda((a,m), a^L) depends ONLY on
          floor((m + L) / 5), giving at most 2 literal output classes (and 1 if L mod 5 in {0,1} or a==1),
          while composable equivalence (output + exit state) has 4 distinct literal classes!
        - If k_0 < L (w = a^{k_0} c v with c != a): let r = k_0 mod 5.
          The 4 literal phases m in {0,1,2,3} collapse into at most:
            r=0 -> 1 class:  {0,1,2,3}
            r=1 -> 2 classes: {0,1,2}, {3}
            r=2 -> 3 classes: {0,1}, {2}, {3}
            r=3 -> 3 classes: {0}, {1}, {2,3}
            r=4 -> 2 classes: {0}, {1,2,3}
          In particular, NO word of ANY length over ANY alphabet EVER has 4 distinct
          literal-phase decoded outputs (sharp universal ceiling = 3)!
    """
    PARTITIONS_NON_UNARY = {
        0: ((0, 1, 2, 3),),
        1: ((0, 1, 2), (3,)),
        2: ((0, 1), (2,), (3,)),
        3: ((0,), (1,), (2, 3)),
        4: ((0,), (1, 2, 3)),
    }

    checked_words = 0
    max_non_unary_by_r = {r: 0 for r in range(5)}
    max_unary_by_r = {r: 0 for r in range(5)}
    count_literal_collisions = 0

    for sigma, max_L in ((2, 6), (3, 5), (4, 4)):
        lit_states = [None] + [(b, m) for b in range(sigma) for m in (1, 2, 3)]
        cnt_states = [(b, 4) for b in range(sigma)]
        for L in range(1, max_L + 1):
            for tup in product(range(sigma), repeat=L):
                w = bytes(tup)
                w0 = w[0]
                k0 = 1
                while k0 < L and w[k0] == w0:
                    k0 += 1
                r = k0 % 5

                # Evaluate all literal states
                out_by_m = {}
                comp_by_m = {}
                for s in lit_states:
                    m_eff = s[1] if (s is not None and s[0] == w0) else 0
                    _, tot, ex = rle1_eval(s, w)
                    if m_eff in out_by_m:
                        assert out_by_m[m_eff] == tot
                        assert comp_by_m[m_eff] == (tot, ex)
                    else:
                        out_by_m[m_eff] = tot
                        comp_by_m[m_eff] = (tot, ex)

                n_dist = len(set(out_by_m.values()))
                assert n_dist <= 3, f"Unexpected 4 literal classes on {list(w)}!"

                if k0 == L:
                    # Unary case: depends only on floor((m + L) / 5)
                    for m in range(4):
                        c_cnt = (m + L) // 5
                        exp_len = L + c_cnt * (w0 - 1)
                        assert out_by_m[m] == bytes([w0]) * exp_len
                    assert n_dist <= (1 if (r in (0, 1) or w0 == 1) else 2)
                    assert len(set(comp_by_m.values())) == 4  # composable equivalence DOES have 4 classes!
                    max_unary_by_r[r] = max(max_unary_by_r[r], n_dist)
                else:
                    # Non-unary case: both E4 (output) and E6 (composable) must coarsen PARTITIONS_NON_UNARY[r]
                    part = PARTITIONS_NON_UNARY[r]
                    for block in part:
                        vals = {out_by_m[m] for m in block}
                        assert len(vals) == 1, f"Mod-5 output collapse failed on {list(w)} r={r} block={block}"
                        cvals = {comp_by_m[m] for m in block}
                        assert len(cvals) == 1, f"Mod-5 composable collapse failed on {list(w)} r={r} block={block}"
                    assert n_dist <= len(part)
                    assert len(set(comp_by_m.values())) <= len(part)
                    max_non_unary_by_r[r] = max(max_non_unary_by_r[r], n_dist)

                # Count-to-literal accidental collisions
                lit_out_set = set(out_by_m.values())
                for cs in cnt_states:
                    if rle1_eval(cs, w)[1] in lit_out_set:
                        count_literal_collisions += 1
                checked_words += 1

    # Also test longer runs k0 = 1..15 (non-unary w = a^{k0} c v with arbitrary v) for exact mod-5 periodicity & sharpness
    rng = random.Random(20261209)
    longer_checked = 0
    for k0 in range(1, 16):
        r = k0 % 5
        part = PARTITIONS_NON_UNARY[r]
        for a in (0, 1, 2, 3, 255):
            for c in (0, 1, 2, 3):
                if c == a:
                    continue
                for tail_len in (0, 1, 4):
                    tail = bytes(rng.choice([0, 1, 2, 3, 255]) for _ in range(tail_len))
                    w = bytes([a] * k0 + [c]) + tail
                    eval_by_m = {m: rle1_eval(None if m == 0 else (a, m), w) for m in range(4)}
                    out_by_m = {m: eval_by_m[m][1] for m in range(4)}
                    comp_by_m = {m: (eval_by_m[m][1], eval_by_m[m][2]) for m in range(4)}
                    for block in part:
                        assert len({out_by_m[m] for m in block}) == 1
                        assert len({comp_by_m[m] for m in block}) == 1
                    n_dist = len(set(out_by_m.values()))
                    assert n_dist <= len(part)
                    assert len(set(comp_by_m.values())) <= len(part)
                    max_non_unary_by_r[r] = max(max_non_unary_by_r[r], n_dist)
                    longer_checked += 1

    # Contrast regression: E5 (per-step output equality) does NOT obey Theorem 2's ceiling-3 collapse
    # (on w = [0,0,0,0,0,1], k0 = 5 == 0 mod 5, all 4 literal phases agree under E4/E6 yet have 4 distinct E5 traces)
    w_e5 = bytes([0, 0, 0, 0, 0, 1])
    e5_traces = {rle1_eval(None if m == 0 else (0, m), w_e5)[0] for m in range(4)}
    e6_pairs = {(rle1_eval(None if m == 0 else (0, m), w_e5)[1], rle1_eval(None if m == 0 else (0, m), w_e5)[2]) for m in range(4)}
    assert len(e5_traces) == 4 and len(e6_pairs) == 1

    # Verify exact sharpness for every residue r in {0, 1, 2, 3, 4}!
    expected_sharp_non_unary = {0: 1, 1: 2, 2: 3, 3: 3, 4: 2}
    assert max_non_unary_by_r == expected_sharp_non_unary, f"Got {max_non_unary_by_r}"
    assert max_unary_by_r == {0: 1, 1: 1, 2: 2, 3: 2, 4: 2}, f"Got unary {max_unary_by_r}"

    print(
        f"[S5 PASS] Exact Mod-5 Literal-Phase Collapse (E4 and E6) verified on {checked_words} exhaustive + {longer_checked} longer words; "
        f"sharp ceilings non-unary={max_non_unary_by_r}, unary={max_unary_by_r} (universal ceiling 3, composable unary=4, E5 contrast=4); "
        f"count-to-literal collisions={count_literal_collisions}."
    )


# ---------------------------------------------------------------------------
# Suite S6: Unbounded-past Wheeler-coherence obstruction & Z_cnt + 3-byte law
# ---------------------------------------------------------------------------

def suite_s6():
    # 1) Canonical bzip2 RLE1 unbounded-past obstruction family T_k (left-context depth d = 5k)
    #    raw_k = [0] + [255]*(259*k + 1) + [1, 2] + [0] + [255]*(259*(k + 1)) + [1, 2]
    #    Canonical encoding of 255^(259*k + 1): [255]*(5k + 1)
    #      At q = 1 + 5k: preceding 5k bytes are ALL 255, state is q_bot (literal!), w = [255, 1, 2] -> emits [255, 1, 2] (3 bytes).
    #    Canonical encoding of 255^(259*(k + 1)): [255]*(5k + 5)
    #      At p = (start of 2nd run) + 5k + 4: preceding 5k bytes are ALL 255, state is (255, 4) (count!),
    #      w = [255, 1, 2] -> emits [255]*255 + [1, 2] (257 bytes)!
    tested_depths = []
    for k in (1, 2, 5, 10, 20):
        d = 5 * k
        raw = bytes([0]) + bytes([255]) * (259 * k + 1) + bytes([1, 2, 0]) + bytes([255]) * (259 * (k + 1)) + bytes([1, 2])
        enc = rle1_canonical_encode(raw)
        assert is_canonical_rle1(enc)
        states, outs = rle1_trace(enc)
        q = 1 + 5 * k
        p = 1 + (5 * k + 1) + 3 + (5 * k + 4)
        L = 3
        assert enc[q:q + L] == enc[p:p + L] == bytes([255, 1, 2])
        assert enc[q - d:q] == enc[p - d:p] == bytes([255] * d)  # IDENTICAL left context of depth d = 5k!
        assert states[q] is None and states[p] == (255, 4)
        out_q = b"".join(outs[q:q + L])
        out_p = b"".join(outs[p:p + L])
        assert len(out_q) == 3 and len(out_p) == 257 and out_q != out_p
        tested_depths.append(d)

    # 2) Exact sufficiency of Z_cnt (count-byte positions) + at most 3 preceding bytes:
    #    For any valid RLE1 block `enc`, let Z_cnt = {i : states[i] is not None and states[i][1] == 4}.
    #    Reconstruct exact entering state s_rec(p) using ONLY Z_cnt and enc[max(0, p-3) : p+1]:
    #      - if p in Z_cnt: s_rec(p) = (enc[p - 1], 4)
    #      - else: let prev_cnt = max({z in Z_cnt : z < p}, default=-1).
    #        if p == 0 or p - 1 == prev_cnt: s_rec(p) = None (q_bot!)
    #        else: b = enc[p - 1]; count consecutive copies of b going backwards from p-1,
    #              stopping at prev_cnt (cannot cross a count byte!) and capped at 3 -> s_rec(p) = (b, m)!
    def verify_zcnt_3byte_reconstruction(enc: bytes):
        states, _ = rle1_trace(enc)
        z_cnt = {i for i in range(len(enc)) if states[i] is not None and states[i][1] == 4}
        prev_cnt = -1
        for p in range(len(enc)):
            if p in z_cnt:
                s_rec = (enc[p - 1], 4)
                prev_cnt = p
            else:
                if p == 0 or p - 1 == prev_cnt:
                    s_rec = None
                else:
                    b = enc[p - 1]
                    m = 1
                    while m < 3 and p - 1 - m > prev_cnt and enc[p - 1 - m] == b:
                        m += 1
                    s_rec = (b, m)
            assert s_rec == states[p], f"Reconstruction failed at p={p}: {s_rec} != {states[p]}"

    # Test on the unbounded-past family + 5,000 random canonical RLE1 blocks (mix of binary, small, and 255-heavy runs)
    rng = random.Random(20261209)
    total_positions = 0
    for k in (1, 2, 5, 10):
        raw = bytes([0]) + bytes([255]) * (259 * k + 1) + bytes([1, 2, 0]) + bytes([255]) * (259 * (k + 1)) + bytes([1, 2])
        enc = rle1_canonical_encode(raw)
        verify_zcnt_3byte_reconstruction(enc)
        total_positions += len(enc)

    for trial in range(5000):
        raw_parts = []
        alpha = [0, 1, 2, 255] if trial % 2 == 0 else [0, 1, 2, 3, 4]
        for _ in range(rng.randint(3, 18)):
            sym = rng.choice(alpha)
            rlen = rng.choice([1, 1, 2, 3, 4, 5, 6, 7, 259, 260] if sym == 255 else [1, 1, 2, 3, 4, 5, 6])
            raw_parts.extend([sym] * rlen)
        enc = rle1_canonical_encode(bytes(raw_parts))
        verify_zcnt_3byte_reconstruction(enc)
        total_positions += len(enc)

    # 3) Sharpness of 3 preceding bytes (2 preceding bytes are NOT enough even knowing Z_cnt = empty before q,p!):
    #    Compare m_eff = 2 vs m_eff = 3 with identical 2-byte left context [1, 1] and w = [1, 2]:
    #    enc = [0, 1, 1, 1, 2, 0, 1, 1, 1, 1, 2] (canonical encoding of raw = [0, 1,1,1, 2, 0, 1,1,1,1,1,1]!)
    #      Wait: raw = 0, 1^3, 2, 0, 1^6 => enc = [0, 1,1,1, 2, 0, 1,1,1,1,2] (100% canonical!)
    #      At q = 3: prev 2 bytes are [1, 1], Z_cnt = {10}, neither q nor q-1,q-2 is in Z_cnt, m_eff(q) = 2,
    #                w = [1, 2] emits [1, 2] (len 2).
    #      At p = 9: prev 2 bytes are [1, 1], Z_cnt = {10}, neither p nor p-1,p-2 is in Z_cnt, m_eff(p) = 3,
    #                w = [1, 2] emits [1, 1, 1] (len 3)!
    enc_3b = bytes([0, 1, 1, 1, 2, 0, 1, 1, 1, 1, 2])
    assert is_canonical_rle1(enc_3b)
    st_3b, out_3b = rle1_trace(enc_3b)
    assert enc_3b[3:5] == enc_3b[9:11] == bytes([1, 2])
    assert enc_3b[1:3] == enc_3b[7:9] == bytes([1, 1])  # identical 2-byte left context!
    assert st_3b[3] == (1, 2) and st_3b[9] == (1, 3)
    assert b"".join(out_3b[3:5]) == bytes([1, 2]) and b"".join(out_3b[9:11]) == bytes([1, 1, 1])

    print(
        f"[S6 PASS] Canonical bzip2 RLE1 unbounded-past obstruction verified at left-context depths {tested_depths}; "
        f"Z_cnt + 3-byte exact reconstruction verified on {total_positions} positions across 5,004 blocks; "
        f"3-byte sharpness witness verified."
    )


def main():
    t0 = time.perf_counter()
    suite_s1()
    suite_s2()
    suite_s3()
    suite_s4()
    suite_s5()
    suite_s6()
    elapsed = time.perf_counter() - t0
    print(f"ALL 6 SUITES PASSED in {elapsed:.2f}s.")


if __name__ == "__main__":
    main()
