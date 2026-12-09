#!/usr/bin/env python3
"""Exhaustive verification and minimal-witness finder for:
  automata-foundations--wheeler-prefix-acq-and-mark-sync

Standard library only (Python 3.11+). Checks all five theorem suites:
  1. LF-chain terminal-generated length-L prefix-class acquisition (without full SA/LCP),
     exact class-count law K_L = 1 + sum_e min(c(e), max(0, L - Y_e)) <= 1 + (r - 1)L,
     and tight Theta(rL) witness families (multi-symbol and binary).
  2. Primary-seam source safety on cyclic prefix classes, destination-clipping necessity,
     active-class size bound |A_L| <= r, global gap-end theorem, and minimal passive
     copy-landing obstruction.
  3. Exact sparse writer-mark sufficiency laws (overlap & ordinary) and minimal failure
     witnesses for run-end SA positions, grammar-boundary marks, and periodic stride-B marks.
  4. Exact RLE1 output-byte certificate: 4*zeta count-shadow theorem, effective entry tag
     sufficiency, decoded length & cumulative offset law, ordinary monotonicity, and minimal
     output-equality vs exit-state separation witnesses.
  5. Quantitative acquisition & coverage comparison against the k-local run-boundary
     neighbour sweep (including the 22:25 rank_obstruction witness and structured repetitive text).
"""

from bisect import bisect_right
from collections import defaultdict
from itertools import groupby, product
import time


# ---------------------------------------------------------------------------
# Core cyclic BWT / FL / LF / LCP primitives (reference oracle)
# ---------------------------------------------------------------------------

def is_primitive(word):
    n = len(word)
    if n == 0:
        return False
    doubled = word + word
    return doubled.find(word, 1) == n


def cyclic_bwt_oracle(word):
    """Reference cyclic SA, ISA, F, L (BWT), psi (FL), lf, cyclic LCP h, linear run count r."""
    n = len(word)
    rots = [word[i:] + word[:i] for i in range(n)]
    sa = sorted(range(n), key=rots.__getitem__)
    isa = [0] * n
    for rank, pos in enumerate(sa):
        isa[pos] = rank
    first = [word[pos] for pos in sa]
    bwt = [word[pos - 1] for pos in sa]
    psi = [isa[(pos + 1) % n] for pos in sa]
    lf = [isa[(pos - 1) % n] for pos in sa]
    lcp = [0] * n
    for x in range(1, n):
        a, b = rots[sa[x - 1]], rots[sa[x]]
        k = 0
        while k < n and a[k] == b[k]:
            k += 1
        lcp[x] = k
    runs = []
    start = 0
    for ch, grp in groupby(bwt):
        length = sum(1 for _ in grp)
        runs.append((start, start + length - 1, ch))
        start += length
    return {
        "n": n, "word": word, "rots": rots, "sa": sa, "isa": isa,
        "first": first, "bwt": bwt, "psi": psi, "lf": lf, "lcp": lcp,
        "runs": runs, "r": len(runs), "primary": isa[0],
    }


def prefix_classes_from_cutoffs(cutoffs, n):
    """Convert sorted cutoff list B_L (starting with 0) to list of intervals [l, u] and class_of[rank]."""
    intervals = []
    class_of = [0] * n
    for cid, l in enumerate(cutoffs):
        u = cutoffs[cid + 1] - 1 if cid + 1 < len(cutoffs) else n - 1
        intervals.append((l, u))
        for x in range(l, u + 1):
            class_of[x] = cid
    return intervals, class_of


def clipped_mark_contexts(word, mark_positions, L):
    """Acquire L-byte cyclic prefixes at sorted mark_positions using only truncated between-mark spans (00:29 §2)."""
    n = len(word)
    starts = sorted(set(mark_positions))
    clipped = []
    for i, p in enumerate(starts):
        q = starts[(i + 1) % len(starts)]
        width = (q - p) % n or n
        clipped.append((word[p:] + word[:p])[:min(width, L)])
    following = word[:0]
    got = [word[:0]] * len(starts)
    for _ in range(2):
        for j in range(len(starts) - 1, -1, -1):
            following = (clipped[j] + following)[:L]
            got[j] = following
    return dict(zip(starts, got))


def acquire_prefix_cutoffs_no_full_sa(data, L):
    """Constructive Wheeler length-L prefix-class acquisition WITHOUT full SA/LCP.

    Uses ONLY:
      - RLBWT runs (giving r-1 terminals e in E and LF map),
      - run-boundary mark positions (at most 2r) to compute clipped terminal residuals min(L, Y_e)
        via the truncated mark-context sweep,
      - backward LF-walks of length < L - Y_e from each short terminal e (stopping at BWT run heads).
    Returns: (cutoffs, terminals_info, lf_steps_taken).
    """
    n = data["n"]
    first = data["first"]
    bwt = data["bwt"]
    psi = data["psi"]
    lf = data["lf"]
    sa = data["sa"]
    runs = data["runs"]

    # 1. Identify the r - 1 terminals directly from RLBWT runs:
    #    - Type 0: F-bucket boundaries (first[e-1] != first[e])
    #    - Type 1: LF(head_{i+1}(a)) for consecutive runs of the same letter a in BWT
    run_heads_by_char = defaultdict(list)
    run_tails_by_char = defaultdict(list)
    run_head_set = set()
    mark_ranks = {0, n - 1}
    for head, tail, ch in runs:
        run_heads_by_char[ch].append(head)
        run_tails_by_char[ch].append(tail)
        if head > 0:
            run_head_set.add(head)
        mark_ranks.add(head)
        mark_ranks.add(tail)

    terminals = []  # list of (e, kind, u_tail, v_head)
    # Type 0 terminals: F-bucket starts > 0
    for x in range(1, n):
        if first[x - 1] != first[x]:
            terminals.append((x, 0, None, None))
    # Type 1 terminals: LF of non-first run heads of each letter
    for ch, heads in run_heads_by_char.items():
        tails = run_tails_by_char[ch]
        for idx in range(1, len(heads)):
            u_tail = tails[idx - 1]
            v_head = heads[idx]
            e = lf[v_head]
            assert psi[e - 1] == u_tail and psi[e] == v_head
            terminals.append((e, 1, u_tail, v_head))

    # 2. Clipped terminal residuals min(L, Y_e) from truncated mark contexts (ONLY 2r marks, NO full SA/LCP!)
    mark_positions = sorted({sa[x] for x in mark_ranks})
    contexts = clipped_mark_contexts(data["word"], mark_positions, L)

    y_clipped = {}
    for e, kind, u_tail, v_head in terminals:
        if kind == 0:
            y_clipped[e] = 0
        else:
            ca, cb = contexts[sa[u_tail]], contexts[sa[v_head]]
            m = 0
            lim = min(len(ca), len(cb), L - 1)
            while m < lim and ca[m] == cb[m]:
                m += 1
            y_clipped[e] = min(L, 1 + m)

    # 3. Walk backward by LF from each short terminal (Y_e < L), stopping at BWT run head or budget L - Y_e
    cutoffs = {0}
    lf_steps = 0
    for e, kind, _, _ in terminals:
        ye = y_clipped[e]
        if ye >= L:
            continue
        budget = L - ye
        cur = e
        for step in range(budget):
            assert cur not in cutoffs, "LF-chains must be pairwise disjoint!"
            cutoffs.add(cur)
            if step + 1 == budget or cur in run_head_set:
                break
            cur = lf[cur]
            lf_steps += 1

    return sorted(cutoffs), terminals, y_clipped, lf_steps


# ---------------------------------------------------------------------------
# Suite 1: LF-chain acquisition, exact class-count law, and tight Theta(rL)
# ---------------------------------------------------------------------------

def suite_1_acquisition_and_class_count():
    words_checked = 0
    instances_checked = 0
    max_ratio = 0.0
    max_ratio_example = None

    for sigma, max_n in ((2, 11), (3, 7)):
        for n in range(2, max_n + 1):
            for tup in product(range(sigma), repeat=n):
                w = bytes(tup)
                if not is_primitive(w):
                    continue
                data = cyclic_bwt_oracle(w)
                words_checked += 1
                r = data["r"]
                bwt = data["bwt"]
                lf = data["lf"]
                lcp = data["lcp"]
                run_heads = {x for x in range(1, n) if bwt[x - 1] != bwt[x]}
                assert len(run_heads) == r - 1

                # Compute exact chain length c(e) and true Y_e for each terminal
                _, terminals, _, _ = acquire_prefix_cutoffs_no_full_sa(data, n)
                assert len(terminals) == r - 1, f"|E|={len(terminals)} != r-1={r-1}"

                # Verify disjoint chain partition of {1..n-1}
                visited = set()
                chain_len = {}
                true_y = {}
                for e, _, _, _ in terminals:
                    ye = lcp[e]
                    true_y[e] = ye
                    cur = e
                    d = 0
                    while True:
                        assert cur not in visited
                        visited.add(cur)
                        assert lcp[cur] == ye + d
                        d += 1
                        if cur in run_heads:
                            break
                        cur = lf[cur]
                    chain_len[e] = d
                assert visited == set(range(1, n))

                for L in range(1, n + 1):
                    cutoffs_acq, _, y_clip, lf_steps = acquire_prefix_cutoffs_no_full_sa(data, L)
                    cutoffs_true = [0] + [x for x in range(1, n) if lcp[x] < L]
                    assert cutoffs_acq == cutoffs_true, f"Mismatch on {w!r}, L={L}"

                    # Exact class-count identity
                    k_formula = 1 + sum(min(chain_len[e], max(0, L - true_y[e])) for e in true_y)
                    assert len(cutoffs_acq) == k_formula
                    assert k_formula <= min(n, 1 + (r - 1) * L)
                    assert lf_steps <= len(cutoffs_acq) - 1 <= (r - 1) * L
                    instances_checked += 1
                    if L >= 2 and r >= 2:
                        ratio = (k_formula - 1) / ((r - 1) * L)
                        if ratio > max_ratio:
                            max_ratio = ratio
                            max_ratio_example = (w, L, r, k_formula)

    # Tight Theta(rL) witness families:
    # Family A (multi-symbol): T_{k, m} = prod_{j=1}^k (0^m c_j), r = k + 1, n = k(m+1).
    # All k occurrences of 0^m merge into 1 class; every other rotation has a unique c_j in its length-m prefix.
    # Thus K_m = 1 + k*m = 1 + (r - 1)*m, attaining the upper bound 1 + (r - 1)*L with EXACT EQUALITY!
    multi_exact = []
    for k in (4, 8, 16):
        m = 8
        word = b"".join(bytes([0] * m + [j]) for j in range(1, k + 1))
        data = cyclic_bwt_oracle(word)
        cutoffs, _, _, _ = acquire_prefix_cutoffs_no_full_sa(data, m)
        # All k occurrences of 0^m merge into 1 class; every other rotation has a unique c_j in its length-m prefix!
        # Wait: 0^m has length m, so positions at offset 0 of each block start with 0^m (k of them -> 1 class).
        # Offsets 1..m of block j contain c_j at position m-offset < m, so all k*m of them are distinct!
        # Total classes K_m = 1 + k*m = 1 + (r - 1)*m (EXACT TIGHTNESS OF THE UPPER BOUND!)
        assert data["r"] == k + 1
        assert len(cutoffs) == 1 + (data["r"] - 1) * m
        multi_exact.append((k, m, data["r"], len(cutoffs)))

    # Family B (BINARY alphabet!): T_{k, L} = prod_{j=1}^k (0^L 1^j) for L >= k + 2.
    # It has r = 2k + 1 (or 2k) BWT runs, and K_L / (r*L) -> 1/2 as L/k -> infinity!
    binary_tight = []
    for k, L in ((4, 16), (4, 32), (4, 64), (8, 64)):
        word = b"".join(bytes([0] * L + [1] * j) for j in range(1, k + 1))
        assert is_primitive(word)
        data = cyclic_bwt_oracle(word)
        cutoffs, _, _, _ = acquire_prefix_cutoffs_no_full_sa(data, L)
        ratio = len(cutoffs) / (data["r"] * L)
        binary_tight.append((k, L, len(word), data["r"], len(cutoffs), round(ratio, 4)))

    return {
        "words_checked": words_checked,
        "instances_checked": instances_checked,
        "multi_exact": multi_exact,
        "binary_tight": binary_tight,
    }


# ---------------------------------------------------------------------------
# Suite 2: Primary-seam safety, active classes |A_L| <= r, gap-end theorem,
#          and minimal passive copy-landing obstruction
# ---------------------------------------------------------------------------

def lpf_arrays(word):
    """Exact unrestricted overlap and ordinary LPF arrays clipped at primary seam n."""
    n = len(word)
    lpf_ov = [0] * n
    lpf_ord = [0] * n
    for p in range(n):
        best_ov = 0
        best_ord = 0
        for q in range(p):
            w = 0
            lim = n - p
            while w < lim and word[q + w] == word[p + w]:
                w += 1
            if w > best_ov:
                best_ov = w
            w_ord = min(w, p - q)
            if w_ord > best_ord:
                best_ord = w_ord
        lpf_ov[p] = best_ov
        lpf_ord[p] = best_ord
    return lpf_ov, lpf_ord


def greedy_parse_global(lpf, L):
    """Standard unrestricted threshold-L greedy parse returning list of (pos, len)."""
    n = len(lpf)
    copies = []
    p = 0
    while p < n:
        if lpf[p] >= L:
            copies.append((p, lpf[p]))
            p += lpf[p]
        else:
            p += 1
    return copies


def suite_2_seam_active_and_passive_obstruction():
    words_checked = 0
    instances_checked = 0
    gap_ends_ov = 0
    gap_ends_ord = 0

    min_dest_clip_witness = None
    min_passive_landing_ov = None
    min_passive_landing_ord = None
    min_passive_mu_jump = None

    for sigma, max_n in ((2, 11), (3, 7)):
        for n in range(2, max_n + 1):
            for tup in product(range(sigma), repeat=n):
                w = bytes(tup)
                if not is_primitive(w):
                    continue
                data = cyclic_bwt_oracle(w)
                words_checked += 1
                sa = data["sa"]
                isa = data["isa"]
                bwt = data["bwt"]
                lcp = data["lcp"]
                r = data["r"]
                primary = data["primary"]
                lpf_ov, lpf_ord = lpf_arrays(w)

                for L in range(1, n + 1):
                    cutoffs = [0] + [x for x in range(1, n) if lcp[x] < L]
                    intervals, class_of = prefix_classes_from_cutoffs(cutoffs, n)
                    mu = [min(sa[x] for x in range(l, u + 1)) for l, u in intervals]

                    # Active classes: contain a BWT run boundary or primary rank
                    active = set()
                    for cid, (l, u) in enumerate(intervals):
                        has_run_bnd = any(bwt[x - 1] != bwt[x] for x in range(l + 1, u + 1))
                        has_primary = (l <= primary <= u)
                        if has_run_bnd or has_primary:
                            active.add(cid)
                    assert len(active) <= r, f"|A_L|={len(active)} > r={r}"

                    # Primary-seam source safety on all valid destinations p <= n - L
                    for p in range(0, n - L + 1):
                        cid = class_of[isa[p]]
                        l, u = intervals[cid]
                        # Every earlier rotation in cyclic class is automatically seam-free
                        for y in range(l, u + 1):
                            q = sa[y]
                            if q < p:
                                assert q + L < n
                                assert w[q:q + L] == w[p:p + L]
                        # Exact overlap & ordinary eligibility via mu[cid]
                        assert (mu[cid] < p) == (lpf_ov[p] >= L)
                        assert (mu[cid] <= p - L) == (lpf_ord[p] >= L)
                        if mu[cid] < p:
                            assert w[mu[cid]:mu[cid] + L] == w[p:p + L]

                    # Destination-clipping necessity witness (p > n - L with mu < p in cyclic class)
                    if min_dest_clip_witness is None and L >= 2:
                        for p in range(n - L + 1, n):
                            cid = class_of[isa[p]]
                            if mu[cid] < p:
                                min_dest_clip_witness = (w, L, p, mu[cid], cid, intervals[cid])
                                break

                    # Global gap-end theorem (both overlap and ordinary)
                    for p in range(1, n - L + 1):
                        if lpf_ov[p - 1] < L <= lpf_ov[p]:
                            assert class_of[isa[p]] in active
                            gap_ends_ov += 1
                        if lpf_ord[p - 1] < L <= lpf_ord[p]:
                            assert class_of[isa[p]] in active
                            gap_ends_ord += 1

                    # Search for minimal passive copy-landing obstruction (L >= 2)
                    if L >= 2:
                        for mode, lpf_arr, holder_name in (
                            ("ov", lpf_ov, "ov"),
                            ("ord", lpf_ord, "ord"),
                        ):
                            copies = greedy_parse_global(lpf_arr, L)
                            for c_pos, c_len in copies:
                                landing = c_pos + c_len
                                if landing <= n - L and lpf_arr[landing] >= L:
                                    cid = class_of[isa[landing]]
                                    if cid not in active:
                                        prev_cid = class_of[isa[landing - 1]]
                                        mu_jump = mu[cid] > mu[prev_cid] + 1
                                        rec = (n, sigma, L, w, c_pos, c_len, landing, cid,
                                               mu[cid], prev_cid, mu[prev_cid], mu_jump)
                                        if holder_name == "ov" and (
                                            min_passive_landing_ov is None or (n, sigma, L) < min_passive_landing_ov[:3]
                                        ):
                                            min_passive_landing_ov = rec
                                        if holder_name == "ord" and (
                                            min_passive_landing_ord is None or (n, sigma, L) < min_passive_landing_ord[:3]
                                        ):
                                            min_passive_landing_ord = rec
                                        if mu_jump and (
                                            min_passive_mu_jump is None or (n, sigma, L) < min_passive_mu_jump[1:4]
                                        ):
                                            min_passive_mu_jump = (mode,) + rec

                    instances_checked += 1

    assert min_dest_clip_witness is not None
    assert min_passive_landing_ov is not None
    assert min_passive_landing_ord is not None
    assert min_passive_mu_jump is not None

    return {
        "words_checked": words_checked,
        "instances_checked": instances_checked,
        "gap_ends_ov": gap_ends_ov,
        "gap_ends_ord": gap_ends_ord,
        "min_dest_clip_witness": min_dest_clip_witness,
        "min_passive_landing_ov": min_passive_landing_ov,
        "min_passive_landing_ord": min_passive_landing_ord,
        "min_passive_mu_jump": min_passive_mu_jump,
    }


# ---------------------------------------------------------------------------
# Suite 3: Sparse writer-mark sufficiency laws & minimal failure witnesses
# ---------------------------------------------------------------------------

def suite_3_sparse_writer_marks():
    # 3A: Exhaustive verification of exact IFF laws for ALL subsets M on small primitive words
    iff_subset_checks = 0
    for sigma, max_n in ((2, 7), (3, 5)):
        for n in range(3, max_n + 1):
            for tup in product(range(sigma), repeat=n):
                w = bytes(tup)
                if not is_primitive(w):
                    continue
                data = cyclic_bwt_oracle(w)
                sa = data["sa"]
                isa = data["isa"]
                lcp = data["lcp"]
                lpf_ov, lpf_ord = lpf_arrays(w)
                for L in range(2, n):
                    cutoffs = [0] + [x for x in range(1, n) if lcp[x] < L]
                    intervals, class_of = prefix_classes_from_cutoffs(cutoffs, n)
                    members = [sorted(sa[x] for x in range(l, u + 1)) for l, u in intervals]

                    # Compute exact necessary sets from theorem
                    # Overlap: classes whose 2nd smallest member is <= n - L require mu(C) in M
                    req_ov = {
                        m[0] for m in members
                        if len(m) >= 2 and m[1] <= n - L
                    }
                    # Ordinary: classes with p*_ord = min {p in C cap [0, n-L] : m[0] <= p - L}
                    # require M cap C cap [0, p*_ord - L] != empty
                    req_ord_sets = []
                    for m in members:
                        p_stars = [p for p in m if p <= n - L and m[0] <= p - L]
                        if p_stars:
                            p_star = p_stars[0]
                            req_ord_sets.append({q for q in m if q <= p_star - L})

                    for mask in range(1 << n):
                        M = {i for i in range(n) if (mask >> i) & 1}
                        # Direct semantic test: does M cap C_L(p) contain an earlier usable source?
                        ok_ov = True
                        ok_ord = True
                        for p in range(n - L + 1):
                            cid = class_of[isa[p]]
                            m_in_c = [q for q in members[cid] if q in M]
                            if lpf_ov[p] >= L:
                                if not (m_in_c and m_in_c[0] < p):
                                    ok_ov = False
                            if lpf_ord[p] >= L:
                                if not (m_in_c and m_in_c[0] <= p - L):
                                    ok_ord = False
                        pred_ov = req_ov.issubset(M)
                        pred_ord = all(bool(s & M) for s in req_ord_sets)
                        assert ok_ov == pred_ov
                        assert ok_ord == pred_ord
                        iff_subset_checks += 1

    # 3B: Minimal failure witnesses for run-end SA positions M_run
    min_run_end_fail_active_ov = None
    min_run_end_fail_active_ord = None
    min_run_end_fail_passive_ov = None
    for sigma, max_n in ((2, 12), (3, 7)):
        for n in range(4, max_n + 1):
            if min_run_end_fail_active_ov and min_run_end_fail_active_ord and min_run_end_fail_passive_ov:
                if sigma == 2 and n > max(min_run_end_fail_active_ov[0], min_run_end_fail_active_ord[0], min_run_end_fail_passive_ov[0]):
                    break
            for tup in product(range(sigma), repeat=n):
                w = bytes(tup)
                if not is_primitive(w):
                    continue
                data = cyclic_bwt_oracle(w)
                sa = data["sa"]
                isa = data["isa"]
                bwt = data["bwt"]
                lcp = data["lcp"]
                primary = data["primary"]
                runs = data["runs"]
                # Run-end SA positions (all run heads, run tails, plus primary position 0)
                run_end_ranks = {primary}
                for h, t, _ in runs:
                    run_end_ranks.add(h)
                    run_end_ranks.add(t)
                M_run = {sa[x] for x in run_end_ranks}
                lpf_ov, lpf_ord = lpf_arrays(w)

                for L in range(2, n):
                    cutoffs = [0] + [x for x in range(1, n) if lcp[x] < L]
                    intervals, class_of = prefix_classes_from_cutoffs(cutoffs, n)
                    for cid, (l, u) in enumerate(intervals):
                        is_active = any(bwt[x - 1] != bwt[x] for x in range(l + 1, u + 1)) or (l <= primary <= u)
                        ranks = list(range(l, u + 1))
                        m_pos = sorted(sa[x] for x in ranks if sa[x] in M_run)
                        min_m = m_pos[0] if m_pos else n + 1
                        true_mu = min(sa[x] for x in ranks)
                        for x in ranks:
                            p = sa[x]
                            if p > n - L:
                                continue
                            if lpf_ov[p] >= L and not (min_m < p):
                                rec = (n, sigma, L, w, p, true_mu, (l, u), [sa[y] for y in ranks],
                                       [bwt[y] for y in ranks], sorted(m_pos))
                                if is_active and (min_run_end_fail_active_ov is None or (n, sigma, L) < min_run_end_fail_active_ov[:3]):
                                    min_run_end_fail_active_ov = rec
                                if (not is_active) and (min_run_end_fail_passive_ov is None or (n, sigma, L) < min_run_end_fail_passive_ov[:3]):
                                    min_run_end_fail_passive_ov = rec
                            if lpf_ord[p] >= L and not (min_m <= p - L):
                                rec = (n, sigma, L, w, p, true_mu, (l, u), [sa[y] for y in ranks],
                                       [bwt[y] for y in ranks], sorted(m_pos))
                                if is_active and (min_run_end_fail_active_ord is None or (n, sigma, L) < min_run_end_fail_active_ord[:3]):
                                    min_run_end_fail_active_ord = rec

    assert min_run_end_fail_active_ov is not None
    assert min_run_end_fail_active_ord is not None
    assert min_run_end_fail_passive_ov is not None

    # 3C: Grammar-boundary mismatch witness (same length-L factor across different grammar cuts)
    # Construct primitive word T with explicit non-aligned SLP rule boundaries:
    # Rule A = "0100", Rule B = "1101", Rule C = "0011",
    # T = 0 + A + B + 0 + C + A + 1 = "0 0100 1101 0 0011 0100 1"
    # Wait: let's make it super clean!
    # Rule X = "0110" (len 4), Rule Y = "1001" (len 4), S = X Y 0 Y X 1
    # Check where "1010" or "0100" occurs across completely different rule boundaries!
    # Even cleaner: X = "abac", Y = "caba", T = "0" + X + Y + "1" + "a" + "b" + "a" + "c" ...
    # Let's build binary T with explicit rule boundaries B_gram where w = T[q:q+4] = T[p:p+4],
    # q lies strictly inside a rule (q not in B_gram) while p straddles a rule boundary (p in B_gram or vice versa),
    # and k-local radius k=1 ALSO misses q!
    # Let U = "0110" (L=4):
    # Parse T into blocks: [0011] [0100] [1011] [0001] [1011] [0010] [1101] -> let's test a clean explicit word!
    blocks = [b"1001", b"1010", b"0110", b"0011", b"0101"]
    gram_word = b"".join(blocks)
    assert is_primitive(gram_word)
    gram_boundaries = set()
    off = 0
    for blk in blocks:
        gram_boundaries.add(off)
        off += len(blk)
    gdata = cyclic_bwt_oracle(gram_word)
    L_g = 4
    gcut = [0] + [x for x in range(1, len(gram_word)) if gdata["lcp"][x] < L_g]
    gint, gcls = prefix_classes_from_cutoffs(gcut, len(gram_word))
    gmu = [min(gdata["sa"][x] for x in range(l, u + 1)) for l, u in gint]
    # Find occurrence p in gram_boundaries whose earliest source q = mu[C_L(p)] is NOT in gram_boundaries
    # (and whose factor straddles different grammar boundaries!).
    gram_cross_witness = None
    for p in range(len(gram_word) - L_g + 1):
        cid = gcls[gdata["isa"][p]]
        q = gmu[cid]
        if q < p and q <= p - L_g:
            # Check grammar boundary alignment of [q, q+L) vs [p, p+L)
            q_cuts = sorted(b - q for b in gram_boundaries if q <= b < q + L_g)
            p_cuts = sorted(b - p for b in gram_boundaries if p <= b < p + L_g)
            if q not in gram_boundaries and q_cuts != p_cuts:
                # Verify grammar-boundary marks fail to provide any source < p in class cid
                m_gram_in_c = [gdata["sa"][x] for x in range(gint[cid][0], gint[cid][1] + 1)
                               if gdata["sa"][x] in gram_boundaries]
                if not any(m < p for m in m_gram_in_c):
                    gram_cross_witness = (gram_word, L_g, sorted(gram_boundaries), q, p, q_cuts, p_cuts,
                                          gram_word[q:q + L_g], m_gram_in_c)
                    break
    assert gram_cross_witness is not None

    # 3D: Periodic stride-B writer marks synchronization gap (exact sharp threshold L + B - 1)
    stride_checks = 0
    for B in (2, 3, 4, 5):
        for L in (2, 3, 4, 5):
            # Build primitive word where unique length-L match occurs at q = 1 (not 0 mod B) and p = q + L + B
            # Specifically: 0 + U + 1^{B} + U + 2 where U = 3 4 ... (L distinct symbols)
            # No shift delta in [1..B-1] keeps a length-L match because exact match length is L!
            U = bytes(range(3, 3 + L))
            w = bytes([0]) + U + bytes([1] * B) + U + bytes([2])
            assert is_primitive(w)
            q = 1
            p = 1 + L + B
            assert w[q:q + L] == w[p:p + L]
            assert w[q + L] != w[p + L]
            M_B = {i for i in range(len(w)) if i % B == 0}
            assert q not in M_B
            # Verify no shift delta in [0..B-1] has q+delta in M_B AND length-L match at q+delta, p+delta
            for delta in range(B):
                if (q + delta) in M_B:
                    assert delta >= 1
                    assert w[q + delta:q + delta + L] != w[p + delta:p + delta + L]
            # Conversely, when match length is L + B - 1, there ALWAYS exists delta in [0..B-1]
            # with (q + delta) % B == 0 AND match of length L starting at q + delta!
            U_long = bytes(range(3, 3 + L + B - 1))
            w_long = bytes([0]) + U_long + bytes([1] * B) + U_long + bytes([2])
            p_long = 1 + (L + B - 1) + B
            delta_hit = (-q) % B
            assert 0 <= delta_hit <= B - 1
            assert (q + delta_hit) % B == 0
            assert w_long[q + delta_hit:q + delta_hit + L] == w_long[p_long + delta_hit:p_long + delta_hit + L]
            stride_checks += 1

    return {
        "iff_subset_checks": iff_subset_checks,
        "min_run_end_fail_active_ov": min_run_end_fail_active_ov,
        "min_run_end_fail_active_ord": min_run_end_fail_active_ord,
        "min_run_end_fail_passive_ov": min_run_end_fail_passive_ov,
        "gram_cross_witness": gram_cross_witness,
        "stride_checks": stride_checks,
    }


# ---------------------------------------------------------------------------
# Suite 4: Exact RLE1 output-byte certificate, 4*zeta count-shadow theorem,
#          decoded offset law, and output-equality vs exit-state separation
# ---------------------------------------------------------------------------

def rle1_encode_canonical(raw):
    """Canonical bzip2 RLE1 encoder: runs of length >= 4 encode as b*4 + count (width - 4), split at 255."""
    out = bytearray()
    for val, grp in groupby(raw):
        rem = sum(1 for _ in grp)
        while rem > 0:
            chunk = min(rem, 255)
            out.extend([val] * min(chunk, 4))
            if chunk >= 4:
                out.append(chunk - 4)
            rem -= chunk
    return bytes(out)


def rle1_trace(enc):
    """Run bzip2 RLE1 decoder on enc, returning per-encoded-position:
       entry_state[i], exit_state[i+1], emitted[i], is_count[i], out_pos[i].
       Returns None if enc is invalid (ends in state (b, 4)).
    """
    n = len(enc)
    last = None
    run = 0
    entry = []
    emitted = []
    is_count = []
    out_pos = []
    cur_out = 0
    for x in enc:
        entry.append((last, run))
        out_pos.append(cur_out)
        if run == 4:
            chunk = bytes([last]) * x
            emitted.append(chunk)
            is_count.append(True)
            cur_out += x
            last = None
            run = 0
        else:
            run = run + 1 if x == last else 1
            last = x
            emitted.append(bytes([x]))
            is_count.append(False)
            cur_out += 1
    if run == 4:
        return None  # truncated RLE1 stream (missing count byte)
    entry.append((last, run))  # exit state at position n
    out_pos.append(cur_out)
    return {
        "entry": entry, "emitted": emitted, "is_count": is_count,
        "out_pos": out_pos, "total_out": cur_out,
    }


def effective_entry_tag(entry_state, w):
    """Exact effective RLE1 entry tag tau_w(s) for encoded window w of length L."""
    last, run = entry_state
    L = len(w)
    if run == 4:
        return ("COUNT", last)
    a = w[0]
    if last != a or run == 0:
        return ("FRESH",)
    # leading run length of a in w
    rho = 0
    while rho < L and w[rho] == a:
        rho += 1
    # Count byte triggered strictly inside w iff 4 - run < L and run + rho >= 4?
    # Careful! A count byte occurs at offset d = 4 - run inside w iff d < L AND the first d bytes of w are all a!
    # i.e. rho >= 4 - run AND 4 - run < L!
    d = 4 - run
    if d < L and rho >= d:
        return ("RUN", run)
    return ("FRESH",)


def suite_4_rle1_certificate():
    streams_checked = 0
    pairs_checked = 0
    shadow_bound_checks = 0
    min_output_vs_exit_sep = None
    min_output_vs_exit_sep_L4 = None
    min_encoded_vs_decoded_fail = None
    min_overlap_period_trap = None

    # Generate all canonical RLE1 streams from raw strings over {0, 1, 2} (plus targeted streams with counts)
    raw_pool = set()
    for raw_len in range(2, 11):
        for tup in product((0, 1), repeat=raw_len):
            raw_pool.add(bytes(tup))
    for raw_len in range(2, 8):
        for tup in product((0, 1, 2), repeat=raw_len):
            raw_pool.add(bytes(tup))
    # Add targeted raw streams producing count bytes 0, 1, 2, 3, 4, 5 and the 22:25 witness
    raw_pool.add(bytes([1, 1, 1, 2, 2, 2, 2, 2, 1, 2]))  # encodes to 1112222112 (22:25 witness!)
    raw_pool.add(bytes([1] * 5 + [2] + [1] * 5 + [0]))
    raw_pool.add(bytes([1] * 6 + [2, 1, 1, 1, 1, 1, 2]))
    raw_pool.add(bytes([1] * 4 + [1] * 1 + [2, 1, 1, 1, 1, 2]))
    raw_pool.add(bytes([0] * 5 + [1, 0, 0, 0, 0, 0, 1]))
    raw_pool.add(bytes([2] * 6 + [1, 1, 1, 1, 2, 2, 2, 2, 2, 2, 1]))

    enc_pool = sorted({rle1_encode_canonical(raw) for raw in raw_pool})
    # Verify 22:25 witness is included
    assert bytes([1, 1, 1, 2, 2, 2, 2, 1, 1, 2]) in enc_pool

    for enc in enc_pool:
        n = len(enc)
        tr = rle1_trace(enc)
        assert tr is not None
        streams_checked += 1
        Z = [j for j in range(n) if tr["is_count"][j]]
        zeta = len(Z)

        # Verify decoded offset & length formula for every position and span
        for p in range(n + 1):
            delta_p = sum(enc[j] - 1 for j in Z if j < p)
            assert tr["out_pos"][p] == p + delta_p

        for L in range(1, min(6, n) + 1):
            # Shadow S_Z^{(L)} = union_{d=0}^{min(3, L-1)} (Z - d)
            max_d = min(3, L - 1)
            shadow_L = {j - d for j in Z for d in range(max_d + 1) if j - d >= 0}
            assert len(shadow_L) <= min(4, L) * zeta

            # Check non-FRESH tag count across entire block <= len(shadow_L) <= 4*zeta
            non_fresh = 0
            for i in range(n - L + 1):
                w = enc[i:i + L]
                tag = effective_entry_tag(tr["entry"][i], w)
                if tag != ("FRESH",):
                    assert i in shadow_L, f"Non-FRESH at {i} outside shadow_L on {enc!r}, L={L}"
                    non_fresh += 1
                # Decoded length formula
                dec_i = b"".join(tr["emitted"][i:i + L])
                exp_len = L + sum(enc[j] - 1 for j in Z if i <= j < i + L)
                assert len(dec_i) == exp_len
            assert non_fresh <= min(4, L) * zeta
            shadow_bound_checks += 1

            # Group valid positions by length-L encoded word
            by_word = defaultdict(list)
            for i in range(n - L + 1):
                by_word[enc[i:i + L]].append(i)

            for w, positions in by_word.items():
                if len(positions) < 2:
                    continue
                for idx_q in range(len(positions)):
                    q = positions[idx_q]
                    emit_q = tr["emitted"][q:q + L]
                    dec_q = b"".join(emit_q)
                    tag_q = effective_entry_tag(tr["entry"][q], w)
                    exit_q = tr["entry"][q + L]
                    for idx_p in range(idx_q + 1, len(positions)):
                        p = positions[idx_p]
                        emit_p = tr["emitted"][p:p + L]
                        dec_p = b"".join(emit_p)
                        tag_p = effective_entry_tag(tr["entry"][p], w)
                        exit_p = tr["entry"][p + L]
                        pairs_checked += 1

                        # Law 4A: Same effective entry tag ALWAYS implies per-step emission equality
                        # (hence whole decoded-byte equality and interior encoded-cut offset equality)
                        # AND strict decoded progress out_pos(q) < out_pos(p) whenever q < p.
                        if tag_q == tag_p:
                            assert emit_q == emit_p, f"Per-step mismatch with same tag on {enc!r} L={L} q={q} p={p}"
                            assert dec_q == dec_p, f"Tag collision on {enc!r} L={L} q={q} p={p}"
                            assert tr["out_pos"][q] < tr["out_pos"][p], (
                                f"Zero-lag overlap under same tag on {enc!r} L={L} q={q} p={p}"
                            )
                            # Law 4A+: Whenever L >= 4 OR w is non-monochromatic, same effective entry tag
                            # ALSO unconditionally preserves the RLE1 exit state s(q+L) == s(p+L)!
                            if L >= 4 or len(set(w)) >= 2:
                                assert exit_q == exit_p, (
                                    f"Exit state mismatch with same tag on {enc!r} L={L} q={q} p={p}"
                                )
                        # Law 4B: Outside shadow_L ALWAYS implies FRESH, per-step equality & strict progress
                        if q not in shadow_L and p not in shadow_L:
                            assert tag_q == ("FRESH",) and tag_p == ("FRESH",)
                            assert emit_q == emit_p and dec_q == dec_p
                            assert tr["out_pos"][q] < tr["out_pos"][p]
                            if L >= 4 or len(set(w)) >= 2:
                                assert exit_q == exit_p
                        # Law 4C: Encoded ordinary (q + L <= p) ALWAYS implies decoded ordinary
                        if q + L <= p:
                            assert tr["out_pos"][q] + len(dec_q) <= tr["out_pos"][p]

                        # Witness: encoded equal, decoded UNEQUAL
                        if dec_q != dec_p:
                            rec = (n, L, enc, q, p, w, tr["entry"][q], tr["entry"][p], dec_q, dec_p)
                            if min_encoded_vs_decoded_fail is None or (n, L) < min_encoded_vs_decoded_fail[:2]:
                                min_encoded_vs_decoded_fail = rec

                        # Witness: encoded equal AND decoded output-byte equal, YET exit states DIFFER!
                        if dec_q == dec_p and exit_q != exit_p:
                            rec = (n, L, enc, q, p, w, tr["entry"][q], tr["entry"][p],
                                   dec_q, exit_q, exit_p, tag_q, tag_p)
                            if min_output_vs_exit_sep is None or (n, L) < min_output_vs_exit_sep[:2]:
                                min_output_vs_exit_sep = rec
                            if L >= 4 and (min_output_vs_exit_sep_L4 is None or (n, L) < min_output_vs_exit_sep_L4[:2]):
                                min_output_vs_exit_sep_L4 = rec

                        # Witness: encoded-overlapping (q < p < q+L) with identical encoded word,
                        # where decoded output equality holds yet decoded overlap shift != p - q
                        if q < p < q + L and dec_q == dec_p:
                            enc_shift = p - q
                            dec_shift = tr["out_pos"][p] - tr["out_pos"][q]
                            if dec_shift != enc_shift:
                                rec = (n, L, enc, q, p, w, enc_shift, dec_shift, dec_q)
                                if min_overlap_period_trap is None or (n, L) < min_overlap_period_trap[:2]:
                                    min_overlap_period_trap = rec

    # Exhaustive all-state-pair check over Q_RLE1 (sigma=3, L<=5) confirming Theorem 4 holds
    # for arbitrary valid RLE1 entry states (not just those reachable in short canonical blocks)
    q_states = [(None, 0)] + [(a, r) for a in range(3) for r in (1, 2, 3, 4)]
    all_state_word_checks = 0
    for L in range(1, 6):
        for wtup in product(range(3), repeat=L):
            w = bytes(wtup)
            mono = (len(set(w)) == 1)
            traces = []
            for s in q_states:
                last, run = s
                emits = []
                for b in w:
                    if run == 4:
                        emits.append(bytes([last]) * b)
                        last, run = None, 0
                    else:
                        run = run + 1 if b == last else 1
                        last = b
                        emits.append(bytes([b]))
                traces.append((effective_entry_tag(s, w), tuple(emits), (last, run)))
            for i in range(len(q_states)):
                t1, em1, ex1 = traces[i]
                for j in range(i + 1, len(q_states)):
                    t2, em2, ex2 = traces[j]
                    if t1 == t2:
                        assert em1 == em2
                        if L >= 4 or not mono:
                            assert ex1 == ex2
            all_state_word_checks += 1

    assert min_encoded_vs_decoded_fail is not None
    assert min_output_vs_exit_sep is not None
    assert min_output_vs_exit_sep_L4 is not None

    return {
        "streams_checked": streams_checked,
        "pairs_checked": pairs_checked,
        "shadow_bound_checks": shadow_bound_checks,
        "all_state_word_checks": all_state_word_checks,
        "min_encoded_vs_decoded_fail": min_encoded_vs_decoded_fail,
        "min_output_vs_exit_sep": min_output_vs_exit_sep,
        "min_output_vs_exit_sep_L4": min_output_vs_exit_sep_L4,
        "min_overlap_period_trap": min_overlap_period_trap,
    }


# ---------------------------------------------------------------------------
# Suite 5: Quantitative comparison against k-local run-boundary neighbour sweep
# ---------------------------------------------------------------------------

def k_local_lpf(word, sa, k, ordinary=True):
    n = len(word)
    best = [0] * n
    for x, p in enumerate(sa):
        for y in range(max(0, x - k), min(n, x + k + 1)):
            q = sa[y]
            if q >= p:
                continue
            lim = min(n - p, p - q) if ordinary else (n - p)
            w = 0
            while w < lim and word[q + w] == word[p + w]:
                w += 1
            if w > best[p]:
                best[p] = w
    return best


def greedy_with_class_table(word, data, L, active_only=False, ordinary=True):
    """Fixed-length-L greedy copy discovery using ONLY prefix-class ID + mu_L(C)
    (optionally restricted to the <= r active classes A_L), extending matches greedily
    from the single produced source q = mu_L(C) (or fixed length L).
    """
    n = data["n"]
    sa = data["sa"]
    isa = data["isa"]
    bwt = data["bwt"]
    primary = data["primary"]
    cutoffs, _, _, lf_steps = acquire_prefix_cutoffs_no_full_sa(data, L)
    intervals, class_of = prefix_classes_from_cutoffs(cutoffs, n)
    mu = [min(sa[x] for x in range(l, u + 1)) for l, u in intervals]
    active = set()
    for cid, (l, u) in enumerate(intervals):
        if any(bwt[x - 1] != bwt[x] for x in range(l + 1, u + 1)) or (l <= primary <= u):
            active.add(cid)

    # Mode A: fixed-L copy (no LCE extension needed at all — pure O(1) prefix-class lookup!)
    copies_fixed = []
    p = 0
    while p <= n - L:
        cid = class_of[isa[p]]
        q = mu[cid]
        allowed = (cid in active) if active_only else True
        ok = allowed and ((q <= p - L) if ordinary else (q < p))
        if ok:
            copies_fixed.append((p, q, L))
            p += L
        else:
            p += 1

    # Mode B: copy from q = mu[cid] extended maximally (direct byte compare from single source q)
    copies_ext = []
    p = 0
    while p <= n - L:
        cid = class_of[isa[p]]
        q = mu[cid]
        allowed = (cid in active) if active_only else True
        ok = allowed and ((q <= p - L) if ordinary else (q < p))
        if ok:
            lim = min(n - p, p - q) if ordinary else (n - p)
            w = L
            while w < lim and word[q + w] == word[p + w]:
                w += 1
            copies_ext.append((p, q, w))
            p += w
        else:
            p += 1

    return {
        "K_L": len(intervals),
        "A_L": len(active),
        "lf_steps": lf_steps,
        "fixed_copied": sum(l for _, _, l in copies_fixed),
        "fixed_count": len(copies_fixed),
        "ext_copied": sum(l for _, _, l in copies_ext),
        "ext_count": len(copies_ext),
    }


def suite_5_sweep_comparison():
    results = []

    # Benchmark 1: exact 22:25 rank_obstruction witness (k=4, L=16)
    k_w, L_w, m_w, d_w, b_w = 4, 16, 160, 32, 16
    u = bytes(range(64, 64 + m_w))
    bridge = bytes(range(32, 32 + b_w))
    e, a, cs, h = bytes([0]), bytes([1]), range(2, 2 + k_w), bytes([2 + k_w])
    w_obs = u + a + bridge + u[:d_w] + e + bridge + u + h + b"".join(u[1:] + bytes([c]) for c in cs)
    assert is_primitive(w_obs)

    # Benchmark 2: structured repetitive JSON-like text (byte alphabet, realistic grammar-crossing repeats)
    records = []
    for i in range(40):
        kind = ("item", "node", "edge", "meta")[i % 4]
        tag = ("alpha", "beta", "gamma")[i % 3]
        records.append(f'{{"id":{i:03d},"type":"{kind}","tag":"{tag}","val":{100 + (i % 7)}}}\n'.encode())
    w_json = b"".join(records)
    assert is_primitive(w_json)

    for name, word, L in (
        ("22:25_rank_obstruction", w_obs, 16),
        ("structured_json_proxy_L8", w_json, 8),
        ("structured_json_proxy_L16", w_json, 16),
    ):
        data = cyclic_bwt_oracle(word)
        n = data["n"]
        r = data["r"]
        sa = data["sa"]
        lpf_ov, lpf_ord = lpf_arrays(word)
        global_greedy_ord = sum(l for _, l in greedy_parse_global(lpf_ord, L))

        row = {"name": name, "n": n, "r": r, "L": L, "global_greedy_ord": global_greedy_ord}
        for k in (1, 2, 4):
            lk = k_local_lpf(word, sa, k, ordinary=True)
            cov = sum(l for _, l in greedy_parse_global(lk, L))
            m_k = sum(1 for p in range(n) if lpf_ord[p] >= L and lk[p] < L)
            row[f"k{k}_cov"] = cov
            row[f"k{k}_M_k"] = m_k
            row[f"k{k}_phi_bound"] = 2 * k * r

        full_res = greedy_with_class_table(word, data, L, active_only=False, ordinary=True)
        act_res = greedy_with_class_table(word, data, L, active_only=True, ordinary=True)
        row["full"] = full_res
        row["active_only"] = act_res
        # On 22:25 witness, verify Wheeler full prefix-class fixed-L AND extended BOTH strictly beat k=4!
        if name == "22:25_rank_obstruction":
            assert row["k4_cov"] == 716
            assert full_res["ext_copied"] > row["k4_cov"]
            assert full_res["fixed_copied"] > row["k4_cov"]
        results.append(row)

    return results


def verify_explicit_witnesses():
    """Verify the exact human-readable tables for the key minimal witnesses."""
    # 1. Minimal active-class run-end failure witness: T = 0101101, L = 2 (n = 7, r = 2)
    w1 = bytes([0, 1, 0, 1, 1, 0, 1])
    d1 = cyclic_bwt_oracle(w1)
    assert d1["sa"] == [5, 0, 2, 4, 6, 1, 3]
    assert d1["bwt"] == [1, 1, 1, 1, 0, 0, 0]
    assert d1["runs"] == [(0, 3, 1), (4, 6, 0)]
    assert d1["lcp"] == [0, 4, 2, 0, 5, 3, 1]
    c1, _, _, _ = acquire_prefix_cutoffs_no_full_sa(d1, 2)
    assert c1 == [0, 3, 6]
    # Class 1 ("10") = ranks [3, 5], SA = [4, 6, 1], BWT = [1, 0, 0]: active (spans run join 3|4).
    # Run-end marks in Class 1 are {4, 6} (both >= 4), missing unique earlier ordinary source q = 1 at interior rank 5!
    # Also k = 1 neighbour sweep at p = 4 (rank 3) sees only ranks {2, 3, 4} and misses q = 1!
    assert k_local_lpf(w1, d1["sa"], 1, ordinary=False)[4] == 0
    assert k_local_lpf(w1, d1["sa"], 1, ordinary=True)[4] == 0

    # 2. 22:25 RLE1 witness: T = 1112222112 (canonical encoding of 1112222212)
    w_rle = bytes([1, 1, 1, 2, 2, 2, 2, 1, 1, 2])
    tr = rle1_trace(w_rle)
    assert tr is not None
    assert [j for j, c in enumerate(tr["is_count"]) if c] == [7]  # single count byte at position 7 (zeta = 1)
    assert effective_entry_tag(tr["entry"][1], w_rle[1:4]) == ("FRESH",)
    assert effective_entry_tag(tr["entry"][7], w_rle[7:10]) == ("COUNT", 2)
    assert b"".join(tr["emitted"][1:4]) == bytes([1, 1, 2])
    assert b"".join(tr["emitted"][7:10]) == bytes([2, 1, 2])
    # Position 8 ("12") is outside count shadow {4, 5, 6, 7}, so tag is FRESH and matches position 2 ("12")!
    assert effective_entry_tag(tr["entry"][2], w_rle[2:4]) == ("FRESH",)
    assert effective_entry_tag(tr["entry"][8], w_rle[8:10]) == ("FRESH",)
    assert b"".join(tr["emitted"][2:4]) == b"".join(tr["emitted"][8:10]) == bytes([1, 2])


    # 3. Canonical RLE1 whole-copy / continuation / interior-cut / tau_w / overlap regressions:
    # 3a. (dec, exit) equal, per-step & interior cut offsets UNEQUAL (L=3, canonical 000001111001):
    enc_a = rle1_encode_canonical(bytes([0, 0, 0, 0, 1, 1, 1, 1, 0, 1]))
    assert enc_a == bytes([0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1])
    tr_a = rle1_trace(enc_a)
    assert enc_a[3:6] == enc_a[9:12] == bytes([0, 0, 1])
    assert tr_a["emitted"][3:6] == [b"\x00", b"", b"\x01"]
    assert tr_a["emitted"][9:12] == [b"", b"\x00", b"\x01"]
    assert b"".join(tr_a["emitted"][3:6]) == b"".join(tr_a["emitted"][9:12]) == b"\x00\x01"
    assert tr_a["entry"][6] == tr_a["entry"][12] == (1, 1)
    assert (tr_a["out_pos"][4] - tr_a["out_pos"][3]) == 1 != 0 == (tr_a["out_pos"][10] - tr_a["out_pos"][9])
    assert effective_entry_tag(tr_a["entry"][3], enc_a[3:6]) == ("RUN", 3)
    assert effective_entry_tag(tr_a["entry"][9], enc_a[9:12]) == ("COUNT", 1)

    # 3b. Same (dec, exit) != per-step separation at L=4 (canonical 000001211110012):
    enc_b = rle1_encode_canonical(bytes([0, 0, 0, 0, 1, 2, 1, 1, 1, 1, 0, 1, 2]))
    assert enc_b == bytes([0, 0, 0, 0, 0, 1, 2, 1, 1, 1, 1, 0, 0, 1, 2])
    tr_b = rle1_trace(enc_b)
    assert enc_b[3:7] == enc_b[11:15] == bytes([0, 0, 1, 2])
    assert tr_b["emitted"][3:7] == [b"\x00", b"", b"\x01", b"\x02"]
    assert tr_b["emitted"][11:15] == [b"", b"\x00", b"\x01", b"\x02"]
    assert b"".join(tr_b["emitted"][3:7]) == b"".join(tr_b["emitted"][11:15]) == b"\x00\x01\x02"
    assert tr_b["entry"][7] == tr_b["entry"][15] == (2, 1)
    assert effective_entry_tag(tr_b["entry"][3], enc_b[3:7]) == ("RUN", 3)
    assert effective_entry_tag(tr_b["entry"][11], enc_b[11:15]) == ("COUNT", 1)

    # 3c. Strictness of tau_w even when BOTH per-step emissions AND exit match at L=4 (111112341234):
    enc_c = rle1_encode_canonical(bytes([1, 1, 1, 1, 1, 2, 3, 4, 1, 2, 3, 4]))
    assert enc_c == bytes([1, 1, 1, 1, 1, 2, 3, 4, 1, 2, 3, 4])
    tr_c = rle1_trace(enc_c)
    assert enc_c[4:8] == enc_c[8:12] == bytes([1, 2, 3, 4])
    assert tr_c["emitted"][4:8] == tr_c["emitted"][8:12] == [b"\x01", b"\x02", b"\x03", b"\x04"]
    assert tr_c["entry"][8] == tr_c["entry"][12] == (4, 1)
    assert effective_entry_tag(tr_c["entry"][4], enc_c[4:8]) == ("COUNT", 1)
    assert effective_entry_tag(tr_c["entry"][8], enc_c[8:12]) == ("FRESH",)

    # 3d. Converse separation (per-step & tau_w equal, exit UNEQUAL) on minimal canonical 00:
    enc_d = rle1_encode_canonical(bytes([0, 0]))
    assert enc_d == bytes([0, 0])
    tr_d = rle1_trace(enc_d)
    assert tr_d["emitted"][0:1] == tr_d["emitted"][1:2] == [b"\x00"]
    assert effective_entry_tag(tr_d["entry"][0], enc_d[0:1]) == ("FRESH",)
    assert effective_entry_tag(tr_d["entry"][1], enc_d[1:2]) == ("FRESH",)
    assert tr_d["entry"][1] == (0, 1) != (0, 2) == tr_d["entry"][2]

    # 3e. Zero-lag overlap collapse under dec alone (1111000000, L=5, q=4, p=5), rejected by tau_w:
    enc_e = rle1_encode_canonical(bytes([1, 1, 1, 1, 0, 0, 0, 0]))
    assert enc_e == bytes([1, 1, 1, 1, 0, 0, 0, 0, 0, 0])
    tr_e = rle1_trace(enc_e)
    assert enc_e[4:9] == enc_e[5:10] == bytes([0, 0, 0, 0, 0])
    assert b"".join(tr_e["emitted"][4:9]) == b"".join(tr_e["emitted"][5:10]) == bytes([0, 0, 0, 0])
    assert tr_e["out_pos"][4] == tr_e["out_pos"][5] == 4
    assert effective_entry_tag(tr_e["entry"][4], enc_e[4:9]) == ("COUNT", 1)
    assert effective_entry_tag(tr_e["entry"][5], enc_e[5:10]) == ("FRESH",)

    # 3f. Same-tau_w encoded overlap shift != decoded overlap shift (canonical 0000011000001100000):
    enc_f = rle1_encode_canonical(bytes([0] * 4 + [1, 1] + [0] * 4 + [1, 1] + [0] * 4))
    assert enc_f == bytes([0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0, 1, 1, 0, 0, 0, 0, 0])
    tr_f = rle1_trace(enc_f)
    assert enc_f[1:11] == enc_f[8:18]
    assert effective_entry_tag(tr_f["entry"][1], enc_f[1:11]) == ("RUN", 1)
    assert effective_entry_tag(tr_f["entry"][8], enc_f[8:18]) == ("RUN", 1)
    assert (8 - 1) == 7 != 6 == (tr_f["out_pos"][8] - tr_f["out_pos"][1])


def main():
    t0 = time.perf_counter()
    s1 = suite_1_acquisition_and_class_count()
    t1 = time.perf_counter()
    print(f"[Suite 1 PASS] {s1['words_checked']} primitive words, {s1['instances_checked']} (word, L) instances")
    print(f"  Multi-symbol exact K_L = 1 + (r-1)L witnesses (k, L, r, K_L): {s1['multi_exact']}")
    print(f"  Binary Theta(rL) witnesses (k, L, n, r, K_L, K_L/(rL)): {s1['binary_tight']}")

    s2 = suite_2_seam_active_and_passive_obstruction()
    t2 = time.perf_counter()
    print(f"[Suite 2 PASS] {s2['words_checked']} words, {s2['instances_checked']} instances, "
          f"{s2['gap_ends_ov']} ov / {s2['gap_ends_ord']} ord gap-ends in A_L")
    print(f"  Min dest-clipping witness (w, L, p, mu, cid, iv): {s2['min_dest_clip_witness']}")
    print(f"  Min passive copy-landing (ov):  {s2['min_passive_landing_ov']}")
    print(f"  Min passive copy-landing (ord): {s2['min_passive_landing_ord']}")
    print(f"  Min passive mu-jump (mode, ...): {s2['min_passive_mu_jump']}")

    s3 = suite_3_sparse_writer_marks()
    t3 = time.perf_counter()
    print(f"[Suite 3 PASS] {s3['iff_subset_checks']:,} exhaustive mark-subset IFF checks, "
          f"{s3['stride_checks']} stride-(B,L) synchronization checks")
    print(f"  Min run-end fail (active, ov):  {s3['min_run_end_fail_active_ov']}")
    print(f"  Min run-end fail (active, ord): {s3['min_run_end_fail_active_ord']}")
    print(f"  Min run-end fail (passive, ov): {s3['min_run_end_fail_passive_ov']}")
    print(f"  Grammar-crossing witness:       {s3['gram_cross_witness']}")

    s4 = suite_4_rle1_certificate()
    t4 = time.perf_counter()
    print(f"[Suite 4 PASS] {s4['streams_checked']} canonical RLE1 streams, {s4['pairs_checked']:,} matched pairs, "
          f"{s4['shadow_bound_checks']} shadow checks, {s4['all_state_word_checks']} all-state words")
    print(f"  Min encoded==decoded!= witness: {s4['min_encoded_vs_decoded_fail']}")
    print(f"  Min output==exit!= (all L):     {s4['min_output_vs_exit_sep']}")
    print(f"  Min output==exit!= (L>=4):      {s4['min_output_vs_exit_sep_L4']}")
    print(f"  Min overlap dec-shift witness:  {s4['min_overlap_period_trap']}")

    s5 = suite_5_sweep_comparison()
    t5 = time.perf_counter()
    print("[Suite 5 PASS] Sweep comparison:")
    for row in s5:
        print(f"  {row['name']}: n={row['n']}, r={row['r']}, L={row['L']}, global_ord={row['global_greedy_ord']}")
        print(f"    k-local cov/M_k: k=1: {row['k1_cov']}/{row['k1_M_k']}, "
              f"k=2: {row['k2_cov']}/{row['k2_M_k']}, k=4: {row['k4_cov']}/{row['k4_M_k']}")
        f = row["full"]
        a = row["active_only"]
        print(f"    Wheeler full (K_L={f['K_L']}, LF_steps={f['lf_steps']}): fixed={f['fixed_copied']} ({f['fixed_count']}c), ext={f['ext_copied']} ({f['ext_count']}c)")
        print(f"    Wheeler active (|A_L|={a['A_L']}): fixed={a['fixed_copied']} ({a['fixed_count']}c), ext={a['ext_copied']} ({a['ext_count']}c)")

    verify_explicit_witnesses()
    print("[Explicit Witnesses PASS] 0101101 run-end table, 1112222112 RLE1 shadow table, and canonical RLE1 separation regressions verified")
    print("ALL 5 SUITES + EXPLICIT WITNESSES PASSED")


if __name__ == "__main__":
    main()
