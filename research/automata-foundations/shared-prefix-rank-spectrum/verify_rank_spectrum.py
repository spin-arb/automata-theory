#!/usr/bin/env python3
"""Exhaustive verifier for shared-prefix rank ideals, RLE1 rank spectrum {1,2,5},
and synchronizing decoder-collapse vs. construction-move separation.

Standard library only. Covers obligations O1, O2, O3 frozen in README.md.
"""
from __future__ import annotations

from collections import Counter, deque
from itertools import product
import time


# ==============================================================================
# O1: General monoid laws — Im-inclusion vs. Green's L-preorder, rank ideals,
#     left-prepend vs. right-append equivalence inclusion
# ==============================================================================

def compose_lr(f: tuple[int, ...], g: tuple[int, ...]) -> tuple[int, ...]:
    """Left-to-right composition (f * g)(q) = g(f(q))."""
    return tuple(g[f[q]] for q in range(len(f)))


def verify_o1_t2_exhaustive() -> dict[str, int]:
    """Exhaustively check every submonoid T <= T_2 (all subsets of T_2 containing id
    and closed under composition): verify Im(x) <= Im(y) iff x <=_L^T y."""
    id2 = (0, 1)
    all_t2 = list(product(range(2), repeat=2))  # 4 transformations
    submonoids = 0
    pairs_checked = 0
    for mask in range(1, 1 << len(all_t2)):
        T = [all_t2[i] for i in range(len(all_t2)) if (mask >> i) & 1]
        if id2 not in T:
            continue
        T_set = set(T)
        if not all(compose_lr(x, y) in T_set for x in T for y in T):
            continue
        submonoids += 1
        for x in T:
            for y in T:
                pairs_checked += 1
                im_sub = set(x).issubset(set(y))
                l_pre = any(compose_lr(w, y) == x for w in T)
                assert im_sub == l_pre, f"T={T}, x={x}, y={y}: im_sub={im_sub}, l_pre={l_pre}"
    return {"t2_submonoids": submonoids, "t2_pairs_checked": pairs_checked}


def verify_o1_t3_counterexample() -> dict[str, object]:
    """Verify the minimal |Q|=3, 4-element aperiodic counterexample where
    Im(a) == Im(b) (identical shared-prefix child equivalence for left-cancellative M)
    yet b is NOT <=_L^T a in T = <a, b> U {id}."""
    id3 = (0, 1, 2)
    a = (0, 0, 1)  # Im = {0, 1}
    b = (0, 1, 1)  # Im = {0, 1}
    c0 = (0, 0, 0)
    # Generate submonoid T = <a, b> U {id}
    T = {id3}
    frontier = [id3]
    while frontier:
        cur = frontier.pop()
        for gen in (a, b):
            nxt = compose_lr(cur, gen)
            if nxt not in T:
                T.add(nxt)
                frontier.append(nxt)
    assert T == {id3, a, b, c0}, f"Unexpected T: {T}"
    # Verify aperiodic (all H-classes trivial, i.e., x^2 == x^3 for all x in T)
    for x in T:
        x2 = compose_lr(x, x)
        x3 = compose_lr(x2, x)
        assert x2 == x3, f"Not aperiodic at {x}"
    # Verify Im(a) == Im(b) == {0, 1}
    assert set(a) == set(b) == {0, 1}
    # Verify a <=_L^T b (via a * b = a), but NOT b <=_L^T a
    assert compose_lr(a, b) == a
    a_le_b = any(compose_lr(w, b) == a for w in T)
    b_le_a = any(compose_lr(w, a) == b for w in T)
    assert a_le_b is True
    assert b_le_a is False
    # Verify left-cancellative weighted transducer has identical child equivalence
    # equiv_a == equiv_b across all weighted actions on Q={0,1,2}
    # Test on exhaustive sample of transition maps v in T_3 with zero/unit weights
    for v1 in product(range(3), repeat=3):
        for v2 in product(range(3), repeat=3):
            eq_a = (compose_lr(a, v1) == compose_lr(a, v2))
            eq_b = (compose_lr(b, v1) == compose_lr(b, v2))
            eq_im = all(v1[r] == v2[r] for r in (0, 1))
            assert eq_a == eq_b == eq_im
    return {
        "T_size": len(T),
        "Im_a": sorted(set(a)),
        "Im_b": sorted(set(b)),
        "a_le_L_b": a_le_b,
        "b_le_L_a": b_le_a,
        "t3_child_pairs_verified": 27 * 27,
    }


def verify_o1_right_append_equiv_noninclusion() -> dict[str, object]:
    """Minimal |Q|=2 counterexample showing right-append V can break equiv_U <= equiv_{UV}
    even though rank(UV) <= rank(U) always holds."""
    # Q = {0, 1}, U = c0 (image {0}), V = swap (0->1, 1->0), so UV = c1 (image {1}).
    u = (0, 0)      # Im(u) = {0}
    v = (1, 0)      # bijection swap
    uv = compose_lr(u, v)  # (1, 1), Im(uv) = {1}
    assert len(set(uv)) <= len(set(u))  # 1 <= 1
    # Take two suffixes y1, y2 agreeing on {0} (so y1 equiv_u y2) but differing on {1}
    y1 = (0, 0)
    y2 = (0, 1)
    assert compose_lr(u, y1) == compose_lr(u, y2)        # y1 equiv_U y2
    assert compose_lr(uv, y1) != compose_lr(uv, y2)      # NOT y1 equiv_{UV} y2
    return {"u": u, "v": v, "uv": uv, "y1": y1, "y2": y2}


# ==============================================================================
# O2: Exact RLE1 {1, 2, 5} rank spectrum (length 3q+2 and byte 4q+1 automata)
# ==============================================================================

def rle1_states_len(q: int) -> list[tuple]:
    """Minimal 3q+2 state set for RLE1 length transducer over alphabet {0..q-1}."""
    states: list[tuple] = [("S",), ("P",)]
    for c in range(q):
        for k in (1, 2, 3):
            states.append((c, k))
    assert len(states) == 3 * q + 2
    return states


def rle1_step_len(state: tuple, b: int) -> tuple[tuple, int]:
    """Transition + emitted length (matching mibz2-rle1-pilot pilot.py)."""
    if state == ("S",):
        return (b, 1), 1
    if state == ("P",):
        return ("S",), b
    c, k = state
    if b == c:
        return (("P",) if k == 3 else (c, k + 1)), 1
    return (b, 1), 1


def rle1_states_byte(q: int) -> list[tuple]:
    """Minimal 4q+1 state set for RLE1 byte transducer over alphabet {0..q-1}."""
    states: list[tuple] = [("S",)]
    for c in range(q):
        for k in (1, 2, 3):
            states.append((c, k))
        states.append(("P", c))
    assert len(states) == 4 * q + 1
    return states


def rle1_step_byte(state: tuple, b: int) -> tuple[tuple, tuple[int, ...]]:
    """Transition + emitted byte tuple (matching mibz2-rle1-pilot pilot.py)."""
    if state == ("S",):
        return (b, 1), (b,)
    if state[0] == "P":
        c = state[1]
        return ("S",), (c,) * b
    c, k = state
    if b == c:
        return (("P", c) if k == 3 else (c, k + 1)), (b,)
    return (b, 1), (b,)


def run_length_decomp(word: tuple[int, ...]) -> list[tuple[int, int]]:
    """Run-length decomposition [(letter, length), ...]."""
    runs: list[tuple[int, int]] = []
    for b in word:
        if runs and runs[-1][0] == b:
            runs[-1] = (b, runs[-1][1] + 1)
        else:
            runs.append((b, 1))
    return runs


def predicted_rle1_rank(word: tuple[int, ...]) -> int:
    """Predicted exact rank of nonempty word U in RLE1 (both 3q+2 and 4q+1):
    - 5 iff monochromatic (1 run);
    - 2 iff >=2 runs and every internal run m_1..m_{t-1} has m_j mod 5 in {0, 4};
    - 1 iff >=2 runs and some internal run has m_j mod 5 in {1, 2, 3}.
    """
    runs = run_length_decomp(word)
    if len(runs) == 1:
        return 5
    for _, m in runs[1:-1]:
        if (m % 5) in (1, 2, 3):
            return 1
    return 2


def rle1_action_len(q: int, word: tuple[int, ...], states: list[tuple]) -> tuple[dict[tuple, tuple], dict[tuple, int]]:
    """Compute full (delta_U, omega_U) on all states for RLE1 length automaton."""
    delta = {}
    omega = {}
    for s in states:
        cur = s
        tot = 0
        for b in word:
            cur, w = rle1_step_len(cur, b)
            tot += w
        delta[s] = cur
        omega[s] = tot
    return delta, omega


def rle1_action_byte(q: int, word: tuple[int, ...], states: list[tuple]) -> tuple[dict[tuple, tuple], dict[tuple, tuple[int, ...]]]:
    """Compute full (delta_U, omega_U) on all states for RLE1 byte automaton."""
    delta = {}
    omega = {}
    for s in states:
        cur = s
        out: list[int] = []
        for b in word:
            cur, em = rle1_step_byte(cur, b)
            out.extend(em)
        delta[s] = cur
        omega[s] = tuple(out)
    return delta, omega


def bfs_reachable_images(q: int, mode: str) -> dict[str, object]:
    """Complete exact BFS of the power-set image automaton over Sigma^+ (all word lengths!)."""
    if mode == "len":
        states = rle1_states_len(q)
        step_fn = lambda s, b: rle1_step_len(s, b)[0]
    else:
        states = rle1_states_byte(q)
        step_fn = lambda s, b: rle1_step_byte(s, b)[0]

    full_q = frozenset(states)
    visited: dict[frozenset[tuple], tuple[int, ...]] = {}
    queue: deque[tuple[frozenset[tuple], tuple[int, ...]]] = deque()

    # Start from all single-letter words (Sigma^+)
    for b in range(q):
        img = frozenset(step_fn(s, b) for s in full_q)
        if img not in visited:
            visited[img] = (b,)
            queue.append((img, (b,)))

    while queue:
        img, witness = queue.popleft()
        for b in range(q):
            nxt = frozenset(step_fn(s, b) for s in img)
            if nxt not in visited:
                visited[nxt] = witness + (b,)
                queue.append((nxt, witness + (b,)))

    rank_counts = Counter(len(img) for img in visited)
    min_sync_len = min(len(w) for img, w in visited.items() if len(img) == 1)
    # Check exact formulas
    expected_total = (8 * q + 3) if mode == "len" else (10 * q + 1)
    expected_r5 = q
    expected_r2 = (4 * q + 1) if mode == "len" else (5 * q)
    expected_r1 = len(states)
    assert set(rank_counts.keys()) == {1, 2, 5}, f"Unexpected ranks: {rank_counts}"
    assert rank_counts[5] == expected_r5
    assert rank_counts[2] == expected_r2
    assert rank_counts[1] == expected_r1
    assert len(visited) == expected_total
    assert min_sync_len == 3
    return {
        "q": q,
        "mode": mode,
        "num_states": len(states),
        "reachable_nonempty_images": len(visited),
        "rank_counts": dict(sorted(rank_counts.items())),
        "reset_threshold": min_sync_len,
    }


def verify_rle1_words_exhaustive(q: int, max_len: int) -> dict[str, object]:
    """Word-by-word exhaustive check of:
    1. Predicted rank formula on BOTH length (3q+2) and byte (4q+1) automata.
    2. Input-kernel compression bound: <=5 distinct input behaviours for length automaton
       on EVERY nonempty word U (determined by first letter u_1 and {default,(u_1,1..3),P}).
    3. Exact weight variability of omega_U on synchronizing words U in L_1.
    """
    st_len = rle1_states_len(q)
    st_byte = rle1_states_byte(q)
    rank_hist = Counter()
    max_len_input_classes = 0
    max_sync_weight_vals = 0
    sync_nonconstant_weight = 0
    total_words = 0

    for n in range(1, max_len + 1):
        for w in product(range(q), repeat=n):
            total_words += 1
            pred = predicted_rle1_rank(w)
            d_len, o_len = rle1_action_len(q, w, st_len)
            d_byte, _ = rle1_action_byte(q, w, st_byte)
            r_len = len(set(d_len.values()))
            r_byte = len(set(d_byte.values()))
            assert r_len == pred, f"len rank mismatch on {w}: got {r_len}, pred {pred}"
            assert r_byte == pred, f"byte rank mismatch on {w}: got {r_byte}, pred {pred}"
            rank_hist[pred] += 1

            # Check <=5 input-class collapse for length action
            a0 = w[0]
            default_states = [s for s in st_len if s not in {(a0, 1), (a0, 2), (a0, 3), ("P",)}]
            ref_pair = (d_len[default_states[0]], o_len[default_states[0]])
            for s in default_states[1:]:
                assert (d_len[s], o_len[s]) == ref_pair
            distinct_rows = len(set((d_len[s], o_len[s]) for s in st_len))
            if distinct_rows > max_len_input_classes:
                max_len_input_classes = distinct_rows
            assert distinct_rows <= 5

            # Check exact <=3 input-class collapse for non-monochromatic words
            runs = run_length_decomp(w)
            if len(runs) >= 2:
                m0 = runs[0][1]
                # Index map on C_{a0}: 0=default (includes S), 1=(a0,1), 2=(a0,2), 3=(a0,3), 4=P
                i_star = (4 - (m0 % 5)) % 5
                def idx_of(st: tuple) -> int:
                    if st == (a0, 1):
                        return 1
                    if st == (a0, 2):
                        return 2
                    if st == (a0, 3):
                        return 3
                    if st == ("P",):
                        return 4
                    return 0
                buckets: dict[str, set[tuple]] = {"lt": set(), "eq": set(), "gt": set()}
                for s in st_len:
                    ix = idx_of(s)
                    tag = "lt" if ix < i_star else ("eq" if ix == i_star else "gt")
                    buckets[tag].add((d_len[s], o_len[s]))
                for tag, vals in buckets.items():
                    assert len(vals) <= 1, f"3-interval theorem failed on {w}: {tag} -> {vals}"
                assert distinct_rows <= (2 if (m0 % 5) in (0, 4) else 3)

            # Check weight variability even when state-synchronized (rank 1)
            if r_len == 1:
                wvals = len(set(o_len.values()))
                if wvals > max_sync_weight_vals:
                    max_sync_weight_vals = wvals
                if wvals > 1:
                    sync_nonconstant_weight += 1

    return {
        "q": q,
        "max_len": max_len,
        "total_words": total_words,
        "rank_hist": dict(sorted(rank_hist.items())),
        "max_len_input_classes": max_len_input_classes,
        "max_sync_weight_vals": max_sync_weight_vals,
        "sync_nonconstant_weight": sync_nonconstant_weight,
    }


def verify_rle1_nested_shared_prefix(q: int = 3) -> dict[str, int]:
    """Verify exactness of shared-prefix composition and 2-level nesting on RLE1 length
    and byte transducers:
    - Phase P1 = <U1; V1_1, ..., V1_k> stores alpha_{U1} once and rho_{1,i} = alpha_{V1_i}|_{R(U1)}
    - Phase P2 uses (P1, i) BOTH as a loser (under new winner U2) and as a winner (for new losers V2_j),
      and under arbitrary left-prepends W.
    Verify O(1) 2-lookup evaluation matches direct full-word execution on ALL states Q.
    """
    st_len = rle1_states_len(q)
    st_byte = rle1_states_byte(q)
    # Representative prefixes covering all three rank strata {5, 2, 1}:
    # rank 5: (0,), (0,0,0,0,0)
    # rank 2: (0,1), (0,1,1,1,1,2)
    # rank 1: (0,1,0), (0,1,2)
    prefixes = [(0,), (0, 0, 0, 0, 0), (0, 1), (0, 1, 1, 1, 1, 2), (0, 1, 0), (0, 1, 2)]
    suffixes = [(0,), (1,), (2,), (0, 1), (1, 1, 1, 1, 2), (2, 0, 1)]
    prepends = [(0,), (1,), (0, 1), (2, 1, 0), (1, 1, 1, 1)]

    checks = 0
    for mode, states, act_fn in (
        ("len", st_len, rle1_action_len),
        ("byte", st_byte, rle1_action_byte),
    ):
        combine = (lambda x, y: x + y)
        # Build P1 phases
        p1_store = {}
        for u1 in prefixes:
            du1, ou1 = act_fn(q, u1, states)
            ru1 = sorted(set(du1.values()), key=str)
            assert len(ru1) == predicted_rle1_rank(u1)
            children = {}
            for v1 in suffixes:
                dv1, ov1 = act_fn(q, v1, states)
                # Store ONLY restricted payload on R(u1)
                rho = {r: (dv1[r], ov1[r]) for r in ru1}
                children[v1] = rho
                # Check direct composition U1 * V1 matches 2-lookup evaluation
                duv, ouv = act_fn(q, u1 + v1, states)
                for s in states:
                    r = du1[s]
                    ex, wt = rho[r]
                    assert (ex, combine(ou1[s], wt)) == (duv[s], ouv[s])
                    checks += 1
                # Check left-prepend W * (U1 * V1) survives without widening rho
                for w in prepends:
                    dw, ow = act_fn(q, w, states)
                    dwuv, owuv = act_fn(q, w + u1 + v1, states)
                    for s in states:
                        mid = dw[s]
                        r = du1[mid]
                        assert r in rho  # survival invariant
                        ex, wt = rho[r]
                        assert (ex, combine(combine(ow[s], ou1[mid]), wt)) == (dwuv[s], owuv[s])
                        checks += 1
            p1_store[u1] = (du1, ou1, ru1, children)

        # Level-2 nesting: (P1, (u1, v1)) as LOSER under U2, and as WINNER for V2
        for u2 in prefixes[:4]:
            du2, ou2, ru2, _ = p1_store[u2]
            for u1 in (prefixes[0], prefixes[2], prefixes[4]):
                du1, ou1, _, ch1 = p1_store[u1]
                for v1 in suffixes[:3]:
                    rho1 = ch1[v1]
                    # Compute P2 child payload ONLY on R(u2) using O(1) 2-lookup on P1
                    rho2 = {}
                    for r2 in ru2:
                        r1 = du1[r2]
                        ex1, wt1 = rho1[r1]
                        rho2[r2] = (ex1, combine(ou1[r2], wt1))
                    # Verify P2 evaluation of U2 * (U1 * V1)
                    dfull, ofull = act_fn(q, u2 + u1 + v1, states)
                    for s in states:
                        r2 = du2[s]
                        ex2, wt2 = rho2[r2]
                        assert (ex2, combine(ou2[s], wt2)) == (dfull[s], ofull[s])
                        checks += 1

                    # Also test (P1, (u1, v1)) as WINNER U' of a new phase P3 with loser v2
                    # Compute U' action via O(1) 2-lookup on P1, check rank monotonicity
                    dup = {s: rho1[du1[s]][0] for s in states}
                    oup = {s: combine(ou1[s], rho1[du1[s]][1]) for s in states}
                    rup = sorted(set(dup.values()), key=str)
                    assert len(rup) <= len(set(du1.values()))  # rank monotonicity
                    for v2 in suffixes[:2]:
                        dv2, ov2 = act_fn(q, v2, states)
                        rho3 = {rp: (dv2[rp], ov2[rp]) for rp in rup}
                        df3, of3 = act_fn(q, u1 + v1 + v2, states)
                        for s in states:
                            rp = dup[s]
                            ex3, wt3 = rho3[rp]
                            assert (ex3, combine(oup[s], wt3)) == (df3[s], of3[s])
                            checks += 1

    return {"nested_composition_state_checks": checks}


# ==============================================================================
# O3: Right-end induction — synchronizing rank-1 decoder collapse vs.
#     future construction-move divergence (minimal witness search)
# ==============================================================================

def bwt_ranks(text: tuple[int, ...]) -> list[int]:
    n = len(text)
    return sorted(range(n), key=lambda i: text[i:] + text[:i])


def is_primitive(text: tuple[int, ...]) -> bool:
    n = len(text)
    doubled = text + text
    for shift in range(1, n):
        if doubled[shift : shift + n] == text:
            return False
    return True


def right_end_induction_twins(text: tuple[int, ...], marked: bool) -> list[dict[str, object]]:
    """Run exact right-end induction on a primitive cyclic word `text` (matching
    lmmx/mibz2 cells_birth_geometry_check.py) and collect every event where two
    simultaneous unmarked equal-word, equal-width bands later receive distinct
    first-use parent words."""
    n = len(text)
    if not is_primitive(text):
        return []
    sa = bwt_ranks(text)
    p = sa.index(0)
    last = tuple(text[i - 1] for i in sa)
    cuts = {0, n}
    cuts.update(i for i in range(1, n) if last[i] != last[i - 1])
    if marked:
        cuts.update((p, p + 1))
    cuts_sorted = sorted(cuts)
    widths = [b - a for a, b in zip(cuts_sorted, cuts_sorted[1:])]
    labels = [last[x : x + 1] for x in cuts_sorted[:-1]]
    sources = list(range(len(widths)))
    images = sorted(sources, key=labels.__getitem__)
    carries = [marked and c == p for c in cuts_sorted[:-1]]

    words: list[tuple[int, ...]] = list(labels)
    raw_id = list(sources)
    first_use: dict[int, tuple[int, ...]] = {}
    snapshots: list[tuple[tuple[int, ...], int, tuple[int, ...]]] = []

    while sources[-1] != images[-1]:
        left, right = sources[-1], images[-1]
        key = words[raw_id[left]] + words[raw_id[right]]
        born = len(words)
        for old in (raw_id[left], raw_id[right]):
            first_use.setdefault(old, key)
        words.append(key)

        lsize, rsize = widths[left], widths[right]
        if rsize > lsize:
            widths[right] -= lsize
            survivor = left
            sources.pop()
            sources.insert(sources.index(right) + 1, left)
        elif rsize < lsize:
            widths[left] -= rsize
            survivor = right
            images.pop()
            images.insert(images.index(left) + 1, right)
        else:
            images.pop()
            sources.pop()
            sources[sources.index(right)] = left
            survivor = left
        raw_id[survivor] = born
        carries[survivor] = carries[left] or carries[right]

        # Record any simultaneous unmarked equal-word, equal-width twin group
        groups: dict[tuple[tuple[int, ...], int], list[int]] = {}
        for v in sources:
            if not carries[v]:
                groups.setdefault((words[raw_id[v]], widths[v]), []).append(raw_id[v])
        for (w_word, w_width), ids in groups.items():
            if len(ids) >= 2:
                snapshots.append((w_word, w_width, tuple(sorted(ids))))

    # Check which twin groups actually diverge at their next parent
    seen = set()
    divergences = []
    for w_word, w_width, ids in snapshots:
        if (w_word, w_width, ids) in seen:
            continue
        seen.add((w_word, w_width, ids))
        parents = [first_use.get(i) for i in ids]
        if all(par is not None for par in parents) and len(set(parents)) >= 2:
            divergences.append(
                {
                    "word": w_word,
                    "width": w_width,
                    "rle1_rank": predicted_rle1_rank(w_word),
                    "parents": sorted(set(parents)),
                }
            )
    return divergences


def verify_o3_synchronizing_witnesses() -> dict[str, object]:
    """Verify the pinned ChatGPT witness T = a(a(bc)^8)^2 a is rank-1 synchronizing
    in RLE1, and exhaustively search for minimal-length synchronizing witnesses over
    binary (q=2) and ternary (q=3) alphabets."""
    # 1. Pinned witness W = a(bc)^8, T = a W W a (a=0, b=1, c=2)
    w_pinned = (0,) + (1, 2) * 8
    t_pinned = (0,) + w_pinned + w_pinned + (0,)
    divs_pinned = [
        d for d in right_end_induction_twins(t_pinned, marked=True)
        if d["word"] == w_pinned and d["width"] == 1
    ]
    assert len(divs_pinned) >= 1
    assert divs_pinned[0]["rle1_rank"] == 1
    assert set(divs_pinned[0]["parents"]) == {(0,) + w_pinned, (0,) + w_pinned + w_pinned}

    # 2. Exhaustive minimal witness search over binary (q=2, n<=12) and ternary (q=3, n<=8)
    best_by_mode: dict[str, dict[str, object] | None] = {}
    for q, max_n in ((2, 12), (3, 8)):
        for marked in (False, True):
            label = f"q={q},marked={marked}"
            found = None
            for n in range(4, max_n + 1):
                for x in product(range(q), repeat=n):
                    # Symmetry break: canonical rotation starts with 0
                    if x[0] != 0:
                        continue
                    divs = [
                        d for d in right_end_induction_twins(x, marked=marked)
                        if d["rle1_rank"] == 1
                    ]
                    if divs:
                        found = {"text": x, "length": n, "divergence": divs[0]}
                        break
                if found is not None:
                    break
            best_by_mode[label] = found

    return {
        "pinned_witness_len": len(t_pinned),
        "pinned_word_len": len(w_pinned),
        "pinned_rle1_rank": divs_pinned[0]["rle1_rank"],
        "minimal_synchronizing_witnesses": best_by_mode,
    }


def verify_o2_weight_tightness() -> dict[str, object]:
    """Verify exact tightness of the <=3 weight-value bound on synchronizing words
    and <=2 weight-value bound on monochromatic words in RLE1 length automaton."""
    st3 = rle1_states_len(3)
    # w = (2, 0, 1): rank 1, constant exit (1, 1), 3 distinct weights {2, 3, 4}
    w_sync = (2, 0, 1)
    d_s, o_s = rle1_action_len(3, w_sync, st3)
    assert set(d_s.values()) == {(1, 1)}
    assert sorted(set(o_s.values())) == [2, 3, 4]
    # Monochromatic w = (2,): rank 5, 2 distinct weights {1, 2}
    w_mono = (2,)
    d_m, o_m = rle1_action_len(3, w_mono, st3)
    assert len(set(d_m.values())) == 5
    assert sorted(set(o_m.values())) == [1, 2]
    return {
        "sync_3weight_word": w_sync,
        "sync_exit": (1, 1),
        "sync_weights": sorted(set(o_s.values())),
        "mono_2weight_word": w_mono,
        "mono_rank": len(set(d_m.values())),
        "mono_weights": sorted(set(o_m.values())),
    }


def main() -> None:
    t0 = time.monotonic()
    print("=== O1: General Monoid Laws ===")
    o1_t2 = verify_o1_t2_exhaustive()
    print("T_2 exhaustive Im <= vs L-preorder:", o1_t2)
    o1_t3 = verify_o1_t3_counterexample()
    print("T_3 minimal counterexample:", o1_t3)
    o1_ra = verify_o1_right_append_equiv_noninclusion()
    print("T_2 right-append equiv non-inclusion:", o1_ra)

    print("\n=== O2: Exact RLE1 {1, 2, 5} Rank Spectrum ===")
    for q in (2, 3, 4, 5):
        for mode in ("len", "byte"):
            res = bfs_reachable_images(q, mode)
            print(f"BFS {mode:4s} q={q}: {res}")

    for q, max_len in ((2, 11), (3, 7), (4, 5)):
        res = verify_rle1_words_exhaustive(q, max_len)
        print(f"Words q={q} len<= {max_len}: {res}")

    tight = verify_o2_weight_tightness()
    print("Weight tightness witnesses:", tight)

    nest = verify_rle1_nested_shared_prefix(q=3)
    print("Nested shared-prefix composition checks:", nest)

    print("\n=== O3: Synchronizing Decoder Collapse vs. Construction Moves ===")
    o3 = verify_o3_synchronizing_witnesses()
    print("Pinned witness:", {k: v for k, v in o3.items() if k != "minimal_synchronizing_witnesses"})
    for k, v in o3["minimal_synchronizing_witnesses"].items():
        print(f"  Minimal ({k}): {v}")

    elapsed = time.monotonic() - t0
    print(f"\nALL CHECKS PASSED in {elapsed:.2f}s")


if __name__ == "__main__":
    main()
