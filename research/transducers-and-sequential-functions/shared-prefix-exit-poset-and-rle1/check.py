#!/usr/bin/env python3
"""Exhaustive verification for shared-prefix restricted action congruence,
cross-phase reachable-exit poset, and exact RLE1 realisation.

Investigation: transducers-and-sequential-functions--shared-prefix-exit-poset-and-rle1
Standard library only; deterministic stdout (saved as report.txt).
"""
from __future__ import annotations

import itertools
from collections import deque
from typing import Dict, FrozenSet, Iterable, List, Optional, Sequence, Tuple

# ---------------------------------------------------------------------------
# 1. Standalone RLE1 definitions (matching pinned mibz2-rle1-pilot & mibz2-cut-cocycle)
# ---------------------------------------------------------------------------

IDLE = ("I",)
PEND = ("P",)  # merged pending state in Q_{3q+2}


def scalar_rle1(w: Tuple[int, ...]) -> Tuple[Tuple[int, ...], bool]:
    """Reference RLE1 decoder: 4 equal symbols c followed by repeat-count symbol v
    emits 4 + v copies of c; ending immediately after 4 equal symbols fails (ok=False)."""
    out: List[int] = []
    i, n = 0, len(w)
    while i < n:
        c = w[i]
        if i + 3 < n and w[i + 1] == c and w[i + 2] == c and w[i + 3] == c:
            if i + 4 >= n:
                return tuple(out), False
            out.extend([c] * (4 + w[i + 4]))
            i += 5
        else:
            out.append(c)
            i += 1
    return tuple(out), True


def states_4q1(q: int) -> Tuple[Tuple, ...]:
    """All 4q+1 states of the counting automaton Q_{4q+1}."""
    res: List[Tuple] = [IDLE]
    for c in range(q):
        for k in (1, 2, 3, 4):
            res.append((c, k))
    return tuple(res)


def states_3q2(q: int) -> Tuple[Tuple, ...]:
    """All 3q+2 states of the Choffrut-minimal length transducer Q_{3q+2}."""
    res: List[Tuple] = [IDLE, PEND]
    for c in range(q):
        for k in (1, 2, 3):
            res.append((c, k))
    return tuple(res)


def step_4q1(state: Tuple, x: int) -> Tuple[Tuple, int]:
    """One input symbol x on Q_{4q+1}: returns (next_state, emitted_length)."""
    if state == IDLE:
        return (x, 1), 1
    c, k = state
    if k == 4:
        return IDLE, x
    if x == c:
        return (c, k + 1), 1
    return (x, 1), 1


def step_4q1_bytes(state: Tuple, x: int) -> Tuple[Tuple, Tuple[int, ...]]:
    """One input symbol x on Q_{4q+1} with exact eager byte output."""
    if state == IDLE:
        return (x, 1), (x,)
    c, k = state
    if k == 4:
        return IDLE, (c,) * x
    if x == c:
        return (c, k + 1), (x,)
    return (x, 1), (x,)


def step_3q2(state: Tuple, x: int) -> Tuple[Tuple, int]:
    """One input symbol x on Q_{3q+2}: returns (next_state, emitted_length)."""
    if state == IDLE:
        return (x, 1), 1
    if state == PEND:
        return IDLE, x
    c, k = state
    if x == c:
        return (PEND if k == 3 else (c, k + 1)), 1
    return (x, 1), 1


def proj_4q1_to_3q2(state: Tuple) -> Tuple:
    if state != IDLE and state[1] == 4:
        return PEND
    return state


def run_len(step_fn, state: Tuple, w: Sequence[int]) -> Tuple[Tuple, int]:
    total = 0
    for x in w:
        state, em = step_fn(state, x)
        total += em
    return state, total


def run_bytes_4q1(state: Tuple, w: Sequence[int]) -> Tuple[Tuple, Tuple[int, ...]]:
    out: List[int] = []
    for x in w:
        state, em = step_4q1_bytes(state, x)
        out.extend(em)
    return state, tuple(out)


def action_on(step_fn, states: Sequence[Tuple], w: Sequence[int]) -> Tuple[Tuple[Tuple, int], ...]:
    """Restricted weighted action Phi(w)|_states as an ordered tuple of (exit_state, emitted_len)."""
    return tuple(run_len(step_fn, s, w) for s in states)


def image_of(step_fn, states: Sequence[Tuple], w: Sequence[int]) -> FrozenSet[Tuple]:
    return frozenset(run_len(step_fn, s, w)[0] for s in states)


def all_words(q: int, min_len: int, max_len: int) -> Iterable[Tuple[int, ...]]:
    for n in range(min_len, max_len + 1):
        yield from itertools.product(range(q), repeat=n)


def fmt_word(w: Sequence[int]) -> str:
    return "".join(str(x) for x in w) if w else "eps"


def fmt_state(s: Tuple) -> str:
    if s == IDLE:
        return "I"
    if s == PEND:
        return "P"
    return f"({s[0]},{s[1]})"


def fmt_set(S: FrozenSet[Tuple]) -> str:
    return "{" + ", ".join(sorted(fmt_state(s) for s in S)) + "}"


# ---------------------------------------------------------------------------
# Check 1: Transducer agreement (scalar vs Q_{4q+1} vs Q_{3q+2})
# ---------------------------------------------------------------------------

def check_1_agreement() -> None:
    print("=== CHECK 1: Transducer agreement (scalar vs Q_{4q+1} vs Q_{3q+2}) ===")
    for q, upto in ((2, 10), (3, 6)):
        count = 0
        for w in all_words(q, 0, upto):
            out, ok = scalar_rle1(w)
            s4, l4 = run_len(step_4q1, IDLE, w)
            s3, l3 = run_len(step_3q2, IDLE, w)
            ok4 = not (s4 != IDLE and s4[1] == 4)
            ok3 = s3 != PEND
            assert ok == ok4 == ok3, (q, w, ok, ok4, ok3)
            assert l4 == l3, (q, w, l4, l3)
            assert proj_4q1_to_3q2(s4) == s3, (q, w, s4, s3)
            if ok:
                assert len(out) == l4, (q, w, len(out), l4)
            else:
                # scalar_rle1 omits the 4 provisional bytes on RunUnfinished
                assert len(out) + 4 == l4, (q, w, len(out), l4)
            count += 1
        # Also check full state-level agreement on all (state, word) up to min(upto, 5)
        st4 = states_4q1(q)
        pair_count = 0
        for w in all_words(q, 0, min(upto, 5)):
            for s in st4:
                e4, l4 = run_len(step_4q1, s, w)
                e3, l3 = run_len(step_3q2, proj_4q1_to_3q2(s), w)
                assert l4 == l3 and proj_4q1_to_3q2(e4) == e3, (q, s, w)
                pair_count += 1
        print(f"  q={q}: PASS ({count} whole words up to len {upto}; {pair_count} (state, word) pairs)")


# ---------------------------------------------------------------------------
# Check 2: Exact reachable-exit poset via full finite-state BFS over A^+
# ---------------------------------------------------------------------------

def bfs_reachable_exit_sets(step_fn, states: Tuple[Tuple, ...], q: int) -> Dict[FrozenSet[Tuple], Tuple[int, ...]]:
    """Compute exact {delta_U(Q) : U in A^+} via subset BFS (covers ALL words in A^+)."""
    Q_full = frozenset(states)
    found: Dict[FrozenSet[Tuple], Tuple[int, ...]] = {}
    queue: deque[Tuple[FrozenSet[Tuple], Tuple[int, ...]]] = deque()
    for a in range(q):
        img = frozenset(step_fn(s, a)[0] for s in Q_full)
        if img not in found:
            found[img] = (a,)
            queue.append((img, (a,)))
    while queue:
        cur, w = queue.popleft()
        for a in range(q):
            nxt = frozenset(step_fn(s, a)[0] for s in cur)
            if nxt not in found:
                found[nxt] = w + (a,)
                queue.append((nxt, w + (a,)))
    return found


def hasse_covers(sets: Iterable[FrozenSet[Tuple]]) -> List[Tuple[FrozenSet[Tuple], FrozenSet[Tuple]]]:
    """Return all covering pairs (A, B) with A strictly subset of B and no strict intermediate."""
    S_list = list(sets)
    covers = []
    for A in S_list:
        for B in S_list:
            if A < B:
                if not any(A < C < B for C in S_list):
                    covers.append((A, B))
    return covers


def check_2_exit_poset() -> Tuple[Dict[int, Dict[FrozenSet[Tuple], Tuple[int, ...]]], Dict[int, Dict[FrozenSet[Tuple], Tuple[int, ...]]]]:
    print("=== CHECK 2: Exact reachable-exit poset R(q) = {delta_U(Q) : U in A^+} ===")
    posets_4: Dict[int, Dict[FrozenSet[Tuple], Tuple[int, ...]]] = {}
    posets_3: Dict[int, Dict[FrozenSet[Tuple], Tuple[int, ...]]] = {}
    for q in (2, 3, 4, 5):
        r4 = bfs_reachable_exit_sets(step_4q1, states_4q1(q), q)
        r3 = bfs_reachable_exit_sets(step_3q2, states_3q2(q), q)
        posets_4[q] = r4
        posets_3[q] = r3

        ranks4: Dict[int, int] = {}
        for S in r4:
            ranks4[len(S)] = ranks4.get(len(S), 0) + 1
        ranks3: Dict[int, int] = {}
        for S in r3:
            ranks3[len(S)] = ranks3.get(len(S), 0) + 1

        assert ranks4 == {1: 4 * q + 1, 2: 5 * q, 5: q}, (q, ranks4)
        assert len(r4) == 10 * q + 1, (q, len(r4))
        assert ranks3 == {1: 3 * q + 2, 2: 4 * q + 1, 5: q}, (q, ranks3)
        assert len(r3) == 8 * q + 3, (q, len(r3))

        # Check Hasse covering relations
        cov4 = hasse_covers(r4.keys())
        cov3 = hasse_covers(r3.keys())
        # In Q_{4q+1}:
        #   Rank 2 -> Rank 5: each of 5q pairs is covered by 1 cycle => 5q edges.
        #   Rank 1 -> Rank 2: each of 5q pairs covers 2 singletons => 10q edges.
        #   Total covering edges: 15q.
        assert len(cov4) == 15 * q, (q, len(cov4))
        # In Q_{3q+2}:
        #   Rank 2 -> Rank 5: 4q byte-specific pairs each covered by 1 cycle (4q edges)
        #                     + {P, I} covered by all q cycles (q edges) => 5q edges.
        #   Rank 1 -> Rank 2: (4q+1) pairs each cover 2 singletons => 8q+2 edges.
        #   Total covering edges: 13q + 2.
        assert len(cov3) == 13 * q + 2, (q, len(cov3))

        # Verify universal {P, I} bridge in Q_{3q+2}
        pi_set = frozenset({PEND, IDLE})
        assert pi_set in r3
        upper_pi = [S for S in r3 if pi_set < S]
        assert len(upper_pi) == q, (q, upper_pi)

        max_w4 = max(len(w) for w in r4.values())
        max_w3 = max(len(w) for w in r3.values())
        print(
            f"  q={q}: PASS | Q_{{4q+1}}: |R|={len(r4)} (10q+1), ranks={ranks4}, Hasse={len(cov4)} (15q), max_rep={max_w4}"
            f" | Q_{{3q+2}}: |R|={len(r3)} (8q+3), ranks={ranks3}, Hasse={len(cov3)} (13q+2), max_rep={max_w3}"
        )
    return posets_4, posets_3


# ---------------------------------------------------------------------------
# Check 3: Exact 3x3 prepend rank-collapse law for rank(P * U)
# ---------------------------------------------------------------------------

def classify_case_b(state: Tuple, b: int) -> int:
    """Five entering cases for a word starting with b (works on both Q_{4q+1} and Q_{3q+2})."""
    if state == IDLE:
        return 0
    if state == PEND:
        return 4
    c, k = state
    if k == 4:
        return 4
    return k if c == b else 0


def word_head_info(w: Tuple[int, ...]) -> Tuple[int, int, bool]:
    """Return (first_byte b, head_run_len m, is_pure_run) for nonempty w."""
    b = w[0]
    m = 0
    for x in w:
        if x == b:
            m += 1
        else:
            return b, m, False
    return b, m, True


def predict_prepend_rank(
    R_P: FrozenSet[Tuple],
    U: Tuple[int, ...],
    r_U: int,
) -> int:
    """Closed-form 3x3 law predicting rank(P * U) from R_P = delta_P(Q) and U's head & rank."""
    r_P = len(R_P)
    assert r_P in (1, 2, 5) and r_U in (1, 2, 5)
    if r_P == 1 or r_U == 1:
        return 1
    b, m, is_pure = word_head_info(U)
    if r_U == 5:
        assert is_pure
        # For pure U = b^m, rank(P*U) = |{classify_case_b(s, b) : s in R_P}|.
        # Explicitly by 3x3 cases:
        if r_P == 5:
            # Find the byte c of R_P's 5-cycle
            c_bytes = {s[0] for s in R_P if s not in (IDLE, PEND)}
            assert len(c_bytes) == 1
            c = next(iter(c_bytes))
            return 5 if c == b else 2
        else:
            # r_P == 2: R_P = {x, y} adjacent
            # Same byte b -> 2; otherwise 2 iff one of {x,y} is pending (phase 4 / PEND), else 1
            has_b_nonpend = any(s not in (IDLE, PEND) and s[0] == b and s[1] < 4 for s in R_P)
            has_pend = any(s == PEND or (s != IDLE and s[1] == 4) for s in R_P)
            if has_b_nonpend:
                return 2
            return 2 if has_pend else 1
    # r_U == 2: U = b^m d v unsynchronized, exceptional case i* = (4 - m) mod 5
    assert not is_pure
    i_star = (4 - m) % 5
    if r_P == 5:
        c_bytes = {s[0] for s in R_P if s not in (IDLE, PEND)}
        assert len(c_bytes) == 1
        c = next(iter(c_bytes))
        if c == b:
            return 2
        # C_c hits only cases {0, 4} of b
        return 2 if i_star in (0, 4) else 1
    else:
        # r_P == 2: R_P = {x, y}; rank(P*U) == 2 iff exactly one of cls_b(x), cls_b(y) equals i*
        x, y = tuple(R_P)
        hits = int(classify_case_b(x, b) == i_star) + int(classify_case_b(y, b) == i_star)
        return 2 if hits == 1 else 1


def check_3_prepend_collapse(posets_4, posets_3) -> None:
    print("=== CHECK 3: Exact 3x3 prepend rank-collapse law for rank(P * U) ===")
    for name, step_fn, states_fn in (("Q_{4q+1}", step_4q1, states_4q1), ("Q_{3q+2}", step_3q2, states_3q2)):
        for q, max_len in ((2, 6), (3, 4)):
            st = states_fn(q)
            words = list(all_words(q, 1, max_len))
            imgs = {w: image_of(step_fn, st, w) for w in words}
            matrix_counts: Dict[Tuple[int, int, int], int] = {}
            for P in words:
                R_P = imgs[P]
                r_P = len(R_P)
                for U in words:
                    r_U = len(imgs[U])
                    pred = predict_prepend_rank(R_P, U, r_U)
                    actual = len(image_of(step_fn, tuple(R_P), U))
                    assert pred == actual, (name, q, P, U, R_P, r_U, pred, actual)
                    key = (r_P, r_U, actual)
                    matrix_counts[key] = matrix_counts.get(key, 0) + 1
            print(f"  {name}, q={q}, len 1..{max_len}: PASS ({len(words)**2} pairs); (r_P, r_U -> r_PU) counts:")
            for k in sorted(matrix_counts):
                print(f"    ({k[0]}, {k[1]} -> {k[2]}): {matrix_counts[k]}")

        # Also check full BFS transition-monoid representatives for q=2,3,4
        for q in (2, 3, 4):
            st = states_fn(q)
            reps = list((posets_4 if name == "Q_{4q+1}" else posets_3)[q].values())
            for P in reps:
                R_P = image_of(step_fn, st, P)
                for U in reps:
                    r_U = len(image_of(step_fn, st, U))
                    pred = predict_prepend_rank(R_P, U, r_U)
                    actual = len(image_of(step_fn, tuple(R_P), U))
                    assert pred == actual, (name, q, P, U)
            print(f"  {name}, q={q}, all {len(reps)**2} poset-representative pairs: PASS")


# ---------------------------------------------------------------------------
# Check 4: Restricted right-congruence, separation closure cl_T(R), cross-phase transfer
# ---------------------------------------------------------------------------

def find_separation_closure(step_fn, all_st: Tuple[Tuple, ...], R: FrozenSet[Tuple], q: int, max_len: int) -> Tuple[FrozenSet[Tuple], Dict[Tuple, Tuple[Tuple[int, ...], Tuple[int, ...]]]]:
    """For each state s in Q \\ R, search words up to max_len for a pair (V1, V2) with
    Phi(V1)|_R == Phi(V2)|_R and Phi(V1)(s) != Phi(V2)(s).
    States with NO witness found form an upper bound on cl_T(R); if every s not in R gets a
    witness, we have a constructive proof that cl_T(R) == R."""
    R_ord = tuple(sorted(R, key=fmt_state))
    outside = [s for s in all_st if s not in R]
    witnesses: Dict[Tuple, Tuple[Tuple[int, ...], Tuple[int, ...]]] = {}
    # Group words by Phi(V)|_R
    by_R: Dict[Tuple, List[Tuple[int, ...]]] = {}
    for w in all_words(q, 1, max_len):
        key = action_on(step_fn, R_ord, w)
        bucket = by_R.setdefault(key, [])
        for prev in bucket:
            for s in list(outside):
                if s not in witnesses:
                    if run_len(step_fn, s, prev) != run_len(step_fn, s, w):
                        witnesses[s] = (prev, w)
        bucket.append(w)
        if len(witnesses) == len(outside):
            break
    unseparated = frozenset(s for s in all_st if s in R or s not in witnesses)
    return unseparated, witnesses


def check_4_congruence_and_closure(posets_4, posets_3) -> None:
    print("=== CHECK 4: Restricted right-congruence, separation closure cl_T(R), cross-phase transfer ===")
    # 4a. Verify cl_{3q+2}(R) == R for EVERY reachable exit set R in R_{3q+2}(q), q=2,3!
    for q, max_len in ((2, 6), (3, 6)):
        st3 = states_3q2(q)
        r3 = posets_3[q]
        for R in sorted(r3.keys(), key=lambda X: (len(X), fmt_set(X))):
            cl_R, wits = find_separation_closure(step_3q2, st3, R, q, max_len)
            assert cl_R == R, (q, R, cl_R)
            # Verify every witness independently and check right-congruence preservation
            R_ord = tuple(sorted(R, key=fmt_state))
            for s, (v1, v2) in wits.items():
                assert action_on(step_3q2, R_ord, v1) == action_on(step_3q2, R_ord, v2)
                assert run_len(step_3q2, s, v1) != run_len(step_3q2, s, v2)
                # Right congruence: append every letter a in 0..q-1
                for a in range(q):
                    assert action_on(step_3q2, R_ord, v1 + (a,)) == action_on(step_3q2, R_ord, v2 + (a,))
        print(f"  Q_{{3q+2}}, q={q}: PASS — cl(R) == R constructively proved for all {len(r3)} reachable exit sets!")

    # 4b. Contrast Q_{4q+1} under length semantics: whenever (b,4) in R, ALL (c,4) lie in cl(R)!
    for q, max_len in ((2, 6), (3, 6)):
        st4 = states_4q1(q)
        r4 = posets_4[q]
        pending_all = frozenset((c, 4) for c in range(q))
        for R in r4.keys():
            cl_R, _ = find_separation_closure(step_4q1, st4, R, q, max_len)
            expected = (R | pending_all) if (R & pending_all) else R
            assert cl_R == expected, (q, R, cl_R, expected)
        print(
            f"  Q_{{4q+1}} (length weight), q={q}: PASS — cl(R) == R U {{(c,4)}} when R has a pending state, else R (all {len(r4)} sets)!"
        )

    # 4c. Cross-phase transfer soundness (R_{U2} <= R_{U1}) and obstruction (R_{U2} not<= R_{U1}) on Q_{3q+2}, q=2
    st3 = states_3q2(2)
    r3 = posets_3[2]
    inc_pairs = 0
    noninc_pairs = 0
    for R1, U1 in r3.items():
        cl1, wits1 = find_separation_closure(step_3q2, st3, R1, 2, 6)
        assert cl1 == R1
        for R2, U2 in r3.items():
            if R2 <= R1:
                # Every word V's action on U2*V is obtained by restricting Phi(V)|_{R1} to R2
                for V in all_words(2, 1, 4):
                    act_R1 = {s: run_len(step_3q2, s, V) for s in R1}
                    for s0 in st3:
                        e_u2, l_u2 = run_len(step_3q2, s0, U2)
                        e_proj, l_proj = act_R1[e_u2]
                        e_dir, l_dir = run_len(step_3q2, s0, U2 + V)
                        assert (e_proj, l_u2 + l_proj) == (e_dir, l_dir)
                inc_pairs += 1
            else:
                # Pick s in R2 \ R1; its witness (v1, v2) has Phi(U1 v1) == Phi(U1 v2) yet Phi(U2 v1) != Phi(U2 v2)
                s = next(iter(R2 - R1))
                v1, v2 = wits1[s]
                assert action_on(step_3q2, st3, U1 + v1) == action_on(step_3q2, st3, U1 + v2)
                assert action_on(step_3q2, st3, U2 + v1) != action_on(step_3q2, st3, U2 + v2)
                noninc_pairs += 1
    print(f"  Cross-phase transfer (Q_{{3q+2}}, q=2): PASS ({inc_pairs} inclusion pairs sound; {noninc_pairs} non-inclusion pairs separated)")


# ---------------------------------------------------------------------------
# Check 5: Cross-byte {P, I} bridge dichotomy (Q_{3q+2} length vs Q_{4q+1} bytes)
# ---------------------------------------------------------------------------

def check_5_pi_bridge() -> None:
    print("=== CHECK 5: Cross-byte {P, I} bridge dichotomy (Q_{3q+2} length vs Q_{4q+1} bytes) ===")
    q = 2
    U1 = (1, 0, 0, 0, 0, 0)  # d1 b1^5 = 1 0^5 -> exits {(0,4), I} in Q_{4q+1}, {P, I} in Q_{3q+2}
    U2 = (0, 1, 1, 1, 1, 1)  # d2 b2^5 = 0 1^5 -> exits {(1,4), I} in Q_{4q+1}, {P, I} in Q_{3q+2}
    R1_3 = image_of(step_3q2, states_3q2(q), U1)
    R2_3 = image_of(step_3q2, states_3q2(q), U2)
    R1_4 = image_of(step_4q1, states_4q1(q), U1)
    R2_4 = image_of(step_4q1, states_4q1(q), U2)
    assert R1_3 == R2_3 == frozenset({PEND, IDLE})
    assert R1_4 == frozenset({(0, 4), IDLE})
    assert R2_4 == frozenset({(1, 4), IDLE})
    assert R1_4 != R2_4
    # In Q_{3q+2} (length), for EVERY child V up to length 6, Phi(V)|_{R1_3} == Phi(V)|_{R2_3}.
    for V in all_words(q, 1, 6):
        act_pi = {s: run_len(step_3q2, s, V) for s in R1_3}
        for s0 in states_3q2(q):
            e2, l2 = run_len(step_3q2, s0, U2)
            assert (act_pi[e2][0], l2 + act_pi[e2][1]) == run_len(step_3q2, s0, U2 + V)
    # In Q_{4q+1} (exact bytes), V = (1,) emits byte 0 from (0,4) vs byte 1 from (1,4)!
    V = (1,)
    b1 = run_bytes_4q1((0, 4), V)
    b2 = run_bytes_4q1((1, 4), V)
    assert b1 == (IDLE, (0,)) and b2 == (IDLE, (1,)) and b1 != b2
    print(
        f"  U1={fmt_word(U1)}, U2={fmt_word(U2)}: PASS | Q_{{3q+2}} R1=R2={fmt_set(R1_3)} (exact length reuse);"
        f" Q_{{4q+1}} R1={fmt_set(R1_4)} != R2={fmt_set(R2_4)}, V={fmt_word(V)} bytes {b1[1]} != {b2[1]}"
    )


# ---------------------------------------------------------------------------
# Check 6: Joint image-kernel compression of rank-5 RLE1 phases
# ---------------------------------------------------------------------------

def check_6_joint_kernel() -> None:
    print("=== CHECK 6: Joint image-kernel compression of rank-5 RLE1 phases ===")
    for q, max_len in ((2, 6), (3, 5)):
        checked_non_b = 0
        checked_multi = 0
        for b in range(q):
            # Ordered 5-cycle C_b = [I, (b,1), (b,2), (b,3), P]
            C_b = (IDLE, (b, 1), (b, 2), (b, 3), PEND)
            for V in all_words(q, 1, max_len):
                act = action_on(step_3q2, C_b, V)
                first, r, is_pure = word_head_info(V)
                if first != b:
                    # States I, (b,1), (b,2), (b,3) must ALL have identical (exit, len)!
                    assert act[0] == act[1] == act[2] == act[3], (q, b, V, act)
                    assert len(set(act)) <= 2, (q, b, V, act)
                    checked_non_b += 1
                if not is_pure:
                    # Write V = b^{r_b} d v with d != b (r_b = 0 if first != b)
                    r_b = r if first == b else 0
                    d = V[r_b]
                    assert d != b
                    v_tail = V[r_b + 1 :]
                    A, L_A = run_len(step_3q2, (d, 1), v_tail)
                    B, L_B = run_len(step_3q2, IDLE, v_tail)
                    N = r_b + (b - 1) * (r_b // 5) + 1 + L_A
                    D = (d - 1) + L_B - L_A
                    i_star = (4 - r_b) % 5
                    for i in range(5):
                        eps_i = (b - 1) if ((r_b % 5) + i >= 5) else 0
                        pred_len = N + eps_i + (D if i == i_star else 0)
                        pred_exit = B if i == i_star else A
                        assert act[i] == (pred_exit, pred_len), (q, b, V, i, act[i], (pred_exit, pred_len))
                    checked_multi += 1
        print(
            f"  q={q}, len 1..{max_len}: PASS ({checked_non_b} non-b children <=2 values with fixed (4,1) kernel;"
            f" {checked_multi} multi-letter children reproduced by 2-counter (r mod 5, A, B; N, D))"
        )


# ---------------------------------------------------------------------------
# Check 7: Minimal global action-vs-word and local-vs-global collision witnesses
# ---------------------------------------------------------------------------

def check_7_minimal_collisions() -> None:
    print("=== CHECK 7: Minimal global action-vs-word and local-vs-global collision witnesses ===")
    for q, max_len in ((2, 6), (3, 4)):
        st3 = states_3q2(q)
        seen_global: Dict[Tuple, Tuple[int, ...]] = {}
        first_global: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None
        for w in all_words(q, 1, max_len):
            act = action_on(step_3q2, st3, w)
            if act in seen_global:
                if first_global is None:
                    first_global = (seen_global[act], w)
            else:
                seen_global[act] = w
        assert first_global is not None, (q, "no global collision found")
        w1, w2 = first_global
        assert w1 != w2 and action_on(step_3q2, st3, w1) == action_on(step_3q2, st3, w2)
        print(f"  q={q} shortest global Phi_len collision: {fmt_word(w1)} vs {fmt_word(w2)} (lens {len(w1)}, {len(w2)})")

        # Also check shortest local-only collisions on C_0 (rank 5) and {I, (1,1)} (rank 2)
        for label, U_win, U_other in (
            ("rank-5 C_0", (0,), (1,)),
            ("rank-2 {I,(1,1)}", (0, 1), (1, 0)),
        ):
            R_U = tuple(sorted(image_of(step_3q2, st3, U_win), key=fmt_state))
            seen_loc: Dict[Tuple, List[Tuple[int, ...]]] = {}
            found_loc: Optional[Tuple[Tuple[int, ...], Tuple[int, ...]]] = None
            for w in all_words(q, 1, max_len):
                act_R = action_on(step_3q2, R_U, w)
                act_G = action_on(step_3q2, st3, w)
                for prev in seen_loc.get(act_R, []):
                    if action_on(step_3q2, st3, prev) != act_G:
                        if action_on(step_3q2, st3, U_other + prev) != action_on(step_3q2, st3, U_other + w):
                            found_loc = (prev, w)
                            break
                if found_loc is not None:
                    break
                seen_loc.setdefault(act_R, []).append(w)
            assert found_loc is not None, (q, label)
            v1, v2 = found_loc
            assert action_on(step_3q2, st3, U_win + v1) == action_on(step_3q2, st3, U_win + v2)
            assert action_on(step_3q2, st3, v1) != action_on(step_3q2, st3, v2)
            assert action_on(step_3q2, st3, U_other + v1) != action_on(step_3q2, st3, U_other + v2)
            print(
                f"  q={q} shortest local-only collision on {label} (U={fmt_word(U_win)}, breaks under U'={fmt_word(U_other)}):"
                f" {fmt_word(v1)} vs {fmt_word(v2)} (lens {len(v1)}, {len(v2)})"
            )


# ---------------------------------------------------------------------------
# Check 8: Nested RLE1 phase-rule witnesses & non-left-cancellative contrast
# ---------------------------------------------------------------------------

def check_8_nesting_and_noncancellative() -> None:
    print("=== CHECK 8: Nested RLE1 phase-rule witnesses & non-left-cancellative contrast ===")
    st3 = states_3q2(2)

    # 8a. Right-extension associative collapse: (U V_i) Y = U (V_i Y)
    U = (0, 1)  # rank 2, R_U = {I, (1,1)}
    R_U = tuple(sorted(image_of(step_3q2, st3, U), key=fmt_state))
    assert len(R_U) == 2
    V_list = [(1,), (1, 1), (1, 1, 1), (0,)]
    Y = (0, 1, 1)
    for V in V_list:
        # 2-hop composition using U once + composed tail Phi(V Y)|_{R_U} of size 2
        tail_VY = {s: run_len(step_3q2, s, V + Y) for s in R_U}
        for s0 in st3:
            e_u, l_u = run_len(step_3q2, s0, U)
            e_2hop, l_tail = tail_VY[e_u]
            assert (e_2hop, l_u + l_tail) == run_len(step_3q2, s0, U + V + Y)
    print(f"  8a. Right-extension collapse (U={fmt_word(U)}, |R_U|=2, 4 children, Y={fmt_word(Y)}): PASS (2 hops, 2 entries)")

    # 8b. Left-extension with SAME inner prefix: X (U V_i) = (XU) V_i
    # Case i: X = (1,) (rank 5), U = (0, 1) (rank 2, m=1 => i*=3 not in {0,4}) => rank(XU) drops to 1!
    X_drop = (1,)
    R_XU_drop = image_of(step_3q2, st3, X_drop + U)
    assert len(R_XU_drop) == 1
    q_xu = next(iter(R_XU_drop))
    for V in V_list:
        scalar_V = run_len(step_3q2, q_xu, V)
        for s0 in st3:
            e_xu, l_xu = run_len(step_3q2, s0, X_drop + U)
            assert e_xu == q_xu
            assert (scalar_V[0], l_xu + scalar_V[1]) == run_len(step_3q2, s0, X_drop + U + V)
    print(
        f"  8b. Same-prefix left-extension X={fmt_word(X_drop)} * (U={fmt_word(U)} V_i): PASS"
        f" (rank drops 5,2 -> 1 at {fmt_state(q_xu)}; 1 scalar entry per child, 2 hops)"
    )

    # 8c. Left-extension with DISTINCT inner rank-2 prefixes under rank-5 outer prefix X = (0,):
    # X = (0,) has R_X = C_0 (size 5).
    # Choose distinct inner prefixes U_1 = (0, 1) (rank 2, R={I,(1,1)}),
    # U_2 = (0, 0, 1) (rank 2, R={I,(1,1)}), U_3 = (0, 0, 0, 1) (rank 2, R={I,(1,1)}),
    # and U_4 = (0, 1, 1) (rank 2, R={(1,1),(1,2)}).
    # Verify that on R_X = C_0, each Phi(U_i V_i)|_{C_0} takes >2 distinct (exit, len) values
    # when V_i is chosen, even though each inner child V_i only needed |R_{U_i}| = 2 entries!
    X = (0,)
    C_0 = tuple(sorted(image_of(step_3q2, st3, X), key=fmt_state))
    assert len(C_0) == 5
    inner_cases = [
        ((0, 1), (1, 1, 1, 0)),      # U1=01, V1=1110
        ((0, 0, 1), (1, 1, 1, 0)),   # U2=001, V2=1110
        ((0, 0, 0, 1), (1, 1, 1, 0)),# U3=0001, V3=1110
    ]
    # Note: on C_0, U_i V_i with U_i = 0^m 1 has different exceptional index i* = (4-m) mod 5!
    # Check 3-hop evaluation X -> U_i -> V_i vs 2-hop flattened Phi(U_i V_i)|_{C_0}.
    distinct_kernels = set()
    for U_i, V_i in inner_cases:
        R_Ui = tuple(sorted(image_of(step_3q2, st3, U_i), key=fmt_state))
        assert len(R_Ui) == 2
        act_Vi_on_RUi = {s: run_len(step_3q2, s, V_i) for s in R_Ui}
        # Confirm 2 entries of V_i are distinct (so 2 is tight)
        assert len(set(act_Vi_on_RUi.values())) == 2
        # Confirm 3-hop X -> U_i -> V_i matches direct X + U_i + V_i on all of Q_{3q+2}
        for s0 in st3:
            e1, l1 = run_len(step_3q2, s0, X)
            e2, l2 = run_len(step_3q2, e1, U_i)
            e3, l3 = act_Vi_on_RUi[e2]
            assert (e3, l1 + l2 + l3) == run_len(step_3q2, s0, X + U_i + V_i)
        # Check distinct values of flattened Phi(U_i V_i)|_{C_0} (3 distinct values on C_0 because
        # carry eps_i takes 2 values AND exceptional index i* shifts for each m=1,2,3!)
        flat = action_on(step_3q2, C_0, U_i + V_i)
        # Partition of C_0 by equal flat values
        parts = tuple(sorted(frozenset(j for j, v in enumerate(flat) if v == val) for val in set(flat)))
        distinct_kernels.add(parts)
        assert len(set(flat)) >= 3, (U_i, V_i, flat)
    assert len(distinct_kernels) == len(inner_cases)
    print(
        f"  8c. Rank-5 outer X={fmt_word(X)} over 3 distinct rank-2 inner prefixes: PASS"
        f" (each V_i needs 2 tight entries at 3 hops, while flattened Phi(U_i V_i)|_{{C_0}} has >=3 distinct values and 3 distinct kernels)"
    )

    # 8d. Non-left-cancellative weight monoid contrast: W = ({0, 1}, max, 0)
    # 2-state transducer Q = {0, 1}, Sigma = {a, b}:
    #   on a: 0 -> (0, 1), 1 -> (0, 1)  [U = a has R_U = {0}, weight 1 from every state!]
    #   on b: 0 -> (0, 0), 1 -> (1, 0)
    #   on c: 0 -> (0, 1), 1 -> (1, 1)
    # Compare V1 = b and V2 = c:
    #   On R_U = {0}: Phi(b)(0) = (0, 0) != (0, 1) = Phi(c)(0), so V1 !equiv_{R_U} V2!
    #   Yet Phi(a b)(q) = (0, max(1, 0)) = (0, 1) = (0, max(1, 1)) = Phi(a c)(q) for ALL q!
    def step_max(s: int, ch: str) -> Tuple[int, int]:
        if ch == "a":
            return 0, 1
        if ch == "b":
            return s, 0
        if ch == "c":
            return s, 1
        raise ValueError(ch)

    def run_max(s: int, w: str) -> Tuple[int, int]:
        wt = 0
        for ch in w:
            s, em = step_max(s, ch)
            wt = max(wt, em)
        return s, wt

    assert run_max(0, "b") == (0, 0) and run_max(0, "c") == (0, 1)
    assert run_max(0, "b") != run_max(0, "c")  # distinct on R_a = {0}
    for q0 in (0, 1):
        assert run_max(q0, "ab") == (0, 1) == run_max(q0, "ac")  # identical after U = a!
    print("  8d. Non-left-cancellative W=({0,1}, max, 0): PASS (b !=_{R_a} c yet Phi(ab) == Phi(ac) on all Q)")


# ---------------------------------------------------------------------------
# Check 9 (stricter post-freeze addition): Non-trivial separation closure on Q_{3q+2}
# ---------------------------------------------------------------------------

def check_9_separation_closure_dichotomy() -> None:
    print("=== CHECK 9 (stricter addition): Non-trivial separation closure for state I in Q_{3q+2} ===")
    # 9a. For q=2: V1=0001111101 vs V2=1111010101 agree on ALL 6 non-I, non-P states,
    #     disagree on I and P => I not in cl(Q \ {I, P})!
    v1 = (0, 0, 0, 1, 1, 1, 1, 1, 0, 1)
    v2 = (1, 1, 1, 1, 0, 1, 0, 1, 0, 1)
    st2 = states_3q2(2)
    mid = tuple(s for s in st2 if s not in (IDLE, PEND))
    assert action_on(step_3q2, mid, v1) == action_on(step_3q2, mid, v2)
    assert run_len(step_3q2, IDLE, v1) == ((1, 1), 10)
    assert run_len(step_3q2, IDLE, v2) == ((1, 1), 9)
    assert run_len(step_3q2, PEND, v1) == ((1, 1), 9)
    assert run_len(step_3q2, PEND, v2) == ((1, 1), 10)
    print(
        f"  9a. q=2 witness {fmt_word(v1)} vs {fmt_word(v2)}: PASS"
        " (identical on all 6 states Q\\{I,P}; separates I: 10 vs 9, and P: 9 vs 10)"
    )

    # 9b. Exhaustive check that NO pair up to length 7 (q=2) separates I from Q\{I},
    #     matching the algebraic proof that I in cl(Q\{I}) for all q>=2.
    R_no_I = frozenset(st2) - {IDLE}
    cl_no_I, _ = find_separation_closure(step_3q2, st2, R_no_I, 2, 7)
    assert IDLE in cl_no_I
    # 9c. For q=3, R_3 = {(0,1), (1,1), (2,1)}: check I in cl(R_3) over all words len<=5
    st3 = states_3q2(3)
    R_3 = frozenset({(0, 1), (1, 1), (2, 1)})
    cl_R3, _ = find_separation_closure(step_3q2, st3, R_3, 3, 5)
    assert IDLE in cl_R3
    print("  9b/c. Non-trivial closure verified: I in cl(Q\\{I}) (q=2, len<=7) and I in cl({(0,1),(1,1),(2,1)}) (q=3, len<=5): PASS")


def main() -> None:
    check_1_agreement()
    posets_4, posets_3 = check_2_exit_poset()
    check_3_prepend_collapse(posets_4, posets_3)
    check_4_congruence_and_closure(posets_4, posets_3)
    check_5_pi_bridge()
    check_6_joint_kernel()
    check_7_minimal_collisions()
    check_8_nesting_and_noncancellative()
    check_9_separation_closure_dichotomy()
    print("\nALL 9 CHECKS PASSED.")


if __name__ == "__main__":
    main()
