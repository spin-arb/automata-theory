#!/usr/bin/env python3
"""Exhaustive reference checker and witness generator for:
  transducers-and-sequential-functions--shared-prefix-obstructions-and-checker

Standard library only. Deterministic. Verifies:
  1. Exact minimal child payload & left-cancellativity dichotomy (including
     minimal non-left-cancellative collapse witnesses).
  2. Exact prepend-survival criterion (both left-cancellative and
     non-left-cancellative cases) with minimal counterexamples.
  3. Universal savings obstructions: bijective/group zero-savings transducer
     and rank-1 weight-dependence separation.
  4. Nested shared-prefix DAGs: left-child rank monotonicity, right-child
     rank-expansion obstruction at 2-hop dispatch, associative fusion
     W*(U*V_i) = (W*U)*V_i, and unflattened Theta(D) hop-depth scaling.
  5. Exact RLE1 (4q+1 byte-state and 3q+2 length-state) prefix-rank census
     and nesting witnesses against the pinned mibz2-rle1-pilot rule.
  6. Strict 6-level equivalence separation between decoder-action equality
     and right-end interval-exchange construction-move equality, with exact
     minimal witnesses and exhaustive verification of the same-winner suffix
     splice lemma.
"""

from __future__ import annotations

from collections import Counter, deque
from dataclasses import dataclass
from itertools import product
from typing import Any, Callable, Dict, Iterable, List, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Generic deterministic weighted sequential transducer
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WeightedTransducer:
    states: Tuple[Any, ...]
    alphabet: Tuple[Any, ...]
    delta: Callable[[Any, Any], Any]
    lam: Callable[[Any, Any], Any]
    op: Callable[[Any, Any], Any]
    zero: Any

    def run_word(self, state: Any, word: Sequence[Any]) -> Tuple[Any, Any]:
        q = state
        w = self.zero
        for a in word:
            w = self.op(w, self.lam(q, a))
            q = self.delta(q, a)
        return q, w

    def action_on(self, states: Iterable[Any], word: Sequence[Any]) -> Dict[Any, Tuple[Any, Any]]:
        return {q: self.run_word(q, word) for q in states}

    def reachable_exits(self, states: Iterable[Any], word: Sequence[Any]) -> Set[Any]:
        return {self.run_word(q, word)[0] for q in states}

    def forward_closure(self, seed_states: Iterable[Any]) -> Set[Any]:
        seen = set(seed_states)
        dq = deque(seen)
        while dq:
            q = dq.popleft()
            for a in self.alphabet:
                nxt = self.delta(q, a)
                if nxt not in seen:
                    seen.add(nxt)
                    dq.append(nxt)
        return seen


def all_words(alphabet: Sequence[Any], max_len: int, min_len: int = 0) -> List[Tuple[Any, ...]]:
    out: List[Tuple[Any, ...]] = []
    for L in range(min_len, max_len + 1):
        out.extend(product(alphabet, repeat=L))
    return out


# ---------------------------------------------------------------------------
# Suite 1: Exact minimal child payload & left-cancellativity dichotomy
# ---------------------------------------------------------------------------

def suite1_minimality_and_cancellativity() -> Dict[str, Any]:
    # 1a. Verify exact equivalence on left-cancellative monoids (N, +, 0) and
    #     free monoid (B*, concat, "") across multiple non-trivial transducers.
    transducers = [
        # Non-synchronizing + synchronizing mixed 3-state transducer over (N, +, 0)
        WeightedTransducer(
            states=(0, 1, 2),
            alphabet=(0, 1),
            delta=lambda q, a: ((1, 2), (2, 0), (2, 1))[q][a],
            lam=lambda q, a: ((1, 0), (2, 3), (0, 1))[q][a],
            op=lambda x, y: x + y,
            zero=0,
        ),
        # Free-monoid output (B*, concat, "") 3-state transducer
        WeightedTransducer(
            states=(0, 1, 2),
            alphabet=(0, 1),
            delta=lambda q, a: ((0, 1), (2, 1), (0, 2))[q][a],
            lam=lambda q, a: (("x", "y"), ("xy", ""), ("y", "xx"))[q][a],
            op=lambda x, y: x + y,
            zero="",
        ),
    ]
    pairs_checked = 0
    for T in transducers:
        words_u = all_words(T.alphabet, 3, 0)
        words_v = all_words(T.alphabet, 3, 0)
        # Check all non-empty subsets S of Q
        subsets = [
            tuple(q for i, q in enumerate(T.states) if (mask >> i) & 1)
            for mask in range(1, 1 << len(T.states))
        ]
        for S in subsets:
            for U in words_u:
                R = sorted(T.reachable_exits(S, U))
                comp = {V: T.action_on(S, U + V) for V in words_v}
                restr = {V: T.action_on(R, V) for V in words_v}
                for V1 in words_v:
                    for V2 in words_v:
                        assert (comp[V1] == comp[V2]) == (restr[V1] == restr[V2])
                        pairs_checked += 1

    # 1b. General monoid characterization (including non-left-cancellative):
    #     Minimal 1-state, 2-weight counterexample over ({0, 1}, max, 0).
    T_noncanc_1 = WeightedTransducer(
        states=(0,),
        alphabet=("a", "b"),
        delta=lambda q, a: 0,
        lam=lambda q, a: 1 if a == "a" else 0,
        op=max,
        zero=0,
    )
    S1 = (0,)
    U1 = ("a",)
    V1, V2 = ("a",), ("b",)
    R1 = T_noncanc_1.reachable_exits(S1, U1)
    assert R1 == {0}
    assert T_noncanc_1.action_on(R1, V1) != T_noncanc_1.action_on(R1, V2)
    assert T_noncanc_1.action_on(S1, U1 + V1) == T_noncanc_1.action_on(S1, U1 + V2)

    # Verify exact general-monoid left-translation fiber theorem on a 2-state
    # saturating-at-2 transducer over M = ({0, 1, 2}, min(x+y, 2), 0).
    T_sat = WeightedTransducer(
        states=(0, 1),
        alphabet=(0, 1),
        delta=lambda q, a: ((0, 1), (1, 0))[q][a],
        lam=lambda q, a: ((1, 2), (0, 1))[q][a],
        op=lambda x, y: min(x + y, 2),
        zero=0,
    )
    general_pairs = 0
    strict_collapses = 0
    ws = all_words(T_sat.alphabet, 3, 0)
    for mask in range(1, 4):
        S = tuple(q for i, q in enumerate(T_sat.states) if (mask >> i) & 1)
        for U in ws:
            R = T_sat.reachable_exits(S, U)
            # L_S(U, r) = { lam(q, U) : q in S, delta(q, U) = r }
            L_map: Dict[Any, Set[Any]] = {r: set() for r in R}
            for q in S:
                r, w = T_sat.run_word(q, U)
                L_map[r].add(w)
            for v1 in ws:
                a_uv1 = T_sat.action_on(S, U + v1)
                a_v1 = T_sat.action_on(R, v1)
                for v2 in ws:
                    a_uv2 = T_sat.action_on(S, U + v2)
                    a_v2 = T_sat.action_on(R, v2)
                    fiber_eq = all(
                        a_v1[r][0] == a_v2[r][0]
                        and all(T_sat.op(m, a_v1[r][1]) == T_sat.op(m, a_v2[r][1]) for m in L_map[r])
                        for r in R
                    )
                    assert (a_uv1 == a_uv2) == fiber_eq
                    if (a_uv1 == a_uv2) and (a_v1 != a_v2):
                        strict_collapses += 1
                    general_pairs += 1
    assert strict_collapses > 0

    return {
        "left_cancellative_pairs_checked": pairs_checked,
        "non_cancellative_minimal_states": 1,
        "non_cancellative_minimal_weights": 2,
        "general_monoid_pairs_checked": general_pairs,
        "strict_fiber_collapses_observed": strict_collapses,
    }


# ---------------------------------------------------------------------------
# Suite 2: Prepend-survival exact criterion & minimal counterexamples
# ---------------------------------------------------------------------------

def suite2_prepend_survival() -> Dict[str, Any]:
    # 2a. Minimal 2-state left-cancellative context-reduction failure under prepend:
    # Q = {0, 1}, Sigma = {a, b}, M = (N, +, 0), S = {0}
    # delta(0, a)=1, lam(0, a)=0; delta(1, a)=1, lam(1, a)=0
    # delta(0, b)=0, lam(0, b)=0; delta(1, b)=1, lam(1, b)=1
    T_ctx = WeightedTransducer(
        states=(0, 1),
        alphabet=("a", "b"),
        delta=lambda q, c: 1 if c == "a" else q,
        lam=lambda q, c: 1 if (q == 1 and c == "b") else 0,
        op=lambda x, y: x + y,
        zero=0,
    )
    S = (0,)
    U = ("b",)
    P = ("a",)
    V1, V2 = (), ("b",)
    R_immediate = T_ctx.reachable_exits(S, U)
    reach_S = T_ctx.forward_closure(S)
    R_pre = T_ctx.reachable_exits(reach_S, U)
    assert R_immediate == {0}
    assert reach_S == {0, 1}
    assert R_pre == {0, 1}
    assert T_ctx.action_on(S, U + V1) == T_ctx.action_on(S, U + V2)  # agrees without prepend
    assert T_ctx.action_on(S, P + U + V1) != T_ctx.action_on(S, P + U + V2)  # breaks under P="a"

    # 2b. Verify iff criterion over arbitrary subsets and words on a 3-state transducer:
    T3 = WeightedTransducer(
        states=(0, 1, 2),
        alphabet=(0, 1),
        delta=lambda q, a: ((0, 1), (1, 2), (2, 1))[q][a],
        lam=lambda q, a: ((0, 1), (2, 0), (1, 3))[q][a],
        op=lambda x, y: x + y,
        zero=0,
    )
    ws_p = all_words(T3.alphabet, 3, 0)
    ws_u = all_words(T3.alphabet, 2, 0)
    ws_v = all_words(T3.alphabet, 2, 0)
    prepend_checks = 0
    for mask in range(1, 8):
        S3 = tuple(q for i, q in enumerate(T3.states) if (mask >> i) & 1)
        reach3 = T3.forward_closure(S3)
        for U3 in ws_u:
            R_pre3 = T3.reachable_exits(reach3, U3)
            for v1 in ws_v:
                for v2 in ws_v:
                    # Prepend-invariant agreement iff actions agree on R_pre3
                    agrees_all_p = all(
                        T3.action_on(S3, P3 + U3 + v1) == T3.action_on(S3, P3 + U3 + v2)
                        for P3 in ws_p
                    )
                    agrees_rpre = T3.action_on(R_pre3, v1) == T3.action_on(R_pre3, v2)
                    assert agrees_all_p == agrees_rpre
                    prepend_checks += 1

    # 2c. Subtlety for non-left-cancellative M:
    # Even when R_S(U) == R_S^pre(U) (reachable exits do NOT grow!), a left-translation
    # collapse can BREAK under prepend P if S != Reach(S) and Reach(S)\S enters r with
    # a non-absorbing weight!
    # Q = {0, 1}, Sigma = {a, b}, M = ({0, 1}, max, 0), S = {0}.
    # a: 0 -> (1, 0), 1 -> (1, 0)   (P = a moves 0 to 1 with weight 0)
    # b: 0 -> (0, 1), 1 -> (0, 0)   (U = b maps BOTH 0 and 1 to r=0, weight 1 from 0, weight 0 from 1!)
    T_sub = WeightedTransducer(
        states=(0, 1),
        alphabet=("a", "b"),
        delta=lambda q, c: 1 if c == "a" else 0,
        lam=lambda q, c: 1 if (q == 0 and c == "b") else 0,
        op=max,
        zero=0,
    )
    S_sub = (0,)
    U_sub = ("b",)
    P_sub = ("a",)
    # V1 = (), V2 = ("b",): on r=0, V1 gives (0, 0), V2 gives (0, 1).
    # Without prepend: q=0 -> U=b gives (0, 1), which absorbs max(1, 0) == max(1, 1) == 1!
    # With prepend P=a: q=0 -> a gives (1, 0) -> U=b gives (0, 0), which does NOT absorb:
    #   max(0, 0) = 0 != 1 = max(0, 1)!
    assert T_sub.reachable_exits(S_sub, U_sub) == {0}
    assert T_sub.reachable_exits(T_sub.forward_closure(S_sub), U_sub) == {0}  # SAME exit set!
    assert T_sub.action_on(S_sub, U_sub + ()) == T_sub.action_on(S_sub, U_sub + ("b",))
    assert T_sub.action_on(S_sub, P_sub + U_sub + ()) != T_sub.action_on(S_sub, P_sub + U_sub + ("b",))

    # 2d. Positive theorem for non-left-cancellative M when S = Reach(S):
    # Associativity alone guarantees survival under ALL prepends P!
    assoc_checks = 0
    ws_sub = all_words(T_sub.alphabet, 3, 0)
    S_all = T_sub.states
    for u in ws_sub:
        for v1 in ws_sub:
            for v2 in ws_sub:
                if T_sub.action_on(S_all, u + v1) == T_sub.action_on(S_all, u + v2):
                    for p in ws_sub:
                        assert T_sub.action_on(S_all, p + u + v1) == T_sub.action_on(S_all, p + u + v2)
                        assoc_checks += 1

    return {
        "context_failure_witness": "Q={0,1}, S={0}, U=b, P=a, V1=eps, V2=b",
        "iff_checks_3state": prepend_checks,
        "non_canc_same_exit_break_verified": True,
        "non_canc_invariant_S_survival_checks": assoc_checks,
    }


# ---------------------------------------------------------------------------
# Suite 3: Universal savings obstructions (bijective zero-savings)
# ---------------------------------------------------------------------------

def suite3_bijective_zero_savings() -> Dict[str, Any]:
    # 2-state parity weighted transducer: every letter permutes Q={0,1}
    T_bij = WeightedTransducer(
        states=(0, 1),
        alphabet=("a", "b"),
        delta=lambda q, c: (1 - q) if c == "a" else q,
        lam=lambda q, c: (1 if q == 0 else 2) if c == "a" else (1 if q == 0 else 3),
        op=lambda x, y: x + y,
        zero=0,
    )
    words = all_words(T_bij.alphabet, 8, 0)
    for U in words:
        assert len(T_bij.reachable_exits(T_bij.states, U)) == len(T_bij.states) == 2
    # Also verify that distinct child actions on Q stay distinct after U
    short = all_words(T_bij.alphabet, 4, 0)
    distinct_children = len({tuple(T_bij.action_on(T_bij.states, V).items()) for V in short})
    for U in all_words(T_bij.alphabet, 3, 0):
        distinct_composites = len({tuple(T_bij.action_on(T_bij.states, U + V).items()) for V in short})
        assert distinct_composites == distinct_children
    return {
        "words_checked_up_to_len_8": len(words),
        "rank_all_words": 2,
        "distinct_actions_len_le_4": distinct_children,
    }


# ---------------------------------------------------------------------------
# Suite 4: Nested shared-prefix DAGs (left child, right child, fusion, hops)
# ---------------------------------------------------------------------------

def suite4_nesting_tradeoffs() -> Dict[str, Any]:
    # Minimal 2-state transducer exhibiting right-child rank expansion:
    # Q = {0, 1}, Sigma = {w, u, v}, M = (N, +, 0)
    # w: identity permutation, weight 0 (so |R_Q(w)| = 2)
    # u: resets BOTH 0 and 1 to state 0 (so |R_Q(u)| = 1),
    #    BUT lam(0, u) = 1 and lam(1, u) = 5 (weight depends on entering state!)
    # v: 0 -> (1, 2), 1 -> (0, 3)
    T = WeightedTransducer(
        states=(0, 1),
        alphabet=("w", "u", "v"),
        delta=lambda q, c: q if c == "w" else (0 if c == "u" else (1 - q)),
        lam=lambda q, c: 0 if c == "w" else ((1 if q == 0 else 5) if c == "u" else (2 if q == 0 else 3)),
        op=lambda x, y: x + y,
        zero=0,
    )
    Q = T.states

    # 4a. Left-child (winner) rank monotonicity: |R_Q(U*V)| <= |R_Q(U)|
    words3 = all_words(T.alphabet, 3, 0)
    mono_checks = 0
    for U in words3:
        rU = len(T.reachable_exits(Q, U))
        for V in words3:
            rUV = len(T.reachable_exits(Q, U + V))
            assert rUV <= rU
            mono_checks += 1

    # 4b. Right-child rank expansion obstruction at 2-hop dispatch:
    # Inner shared rule X_i = u * v^i has |R_Q(u)| = 1 (child payload size = 1).
    # Outer shared rule Y = <w; X_1, X_2> has |R_Q(w)| = 2.
    # On R_Q(w) = {0, 1}, alpha_{X_i} takes TWO distinct (exit, weight) values!
    W = ("w",)
    U = ("u",)
    Vs = [("v",), ("v", "v"), ("v", "v", "v")]
    assert len(T.reachable_exits(Q, U)) == 1
    assert len(T.reachable_exits(Q, W)) == 2
    for V in Vs:
        X = U + V
        act_X_on_RW = T.action_on(T.reachable_exits(Q, W), X)
        # Distinct values of alpha_X across r in R_Q(W)
        distinct_vals = set(act_X_on_RW.values())
        assert len(distinct_vals) == 2  # Strictly larger than |R_Q(U)| = 1!
        # Verify associative fusion W*(U*V) == (W*U)*V restores child payload size |R_Q(W*U)| = 1
        RWU = T.reachable_exits(Q, W + U)
        assert len(RWU) == 1
        WU_table = T.action_on(Q, W + U)
        V_table = T.action_on(RWU, V)
        for q in Q:
            r, w1 = WU_table[q]
            q2, w2 = V_table[r]
            assert (q2, T.op(w1, w2)) == T.run_word(q, W + U + V)

    # 4c. Depth-D unflattened chain hop count vs flattened 2-hop dispatch:
    # Build chain X_0 = v, X_d = p_d * X_{d-1} with alternating prefixes w, u.
    @dataclass
    class UnflattenedNode:
        prefix: Tuple[str, ...]
        child: Any  # UnflattenedNode or Tuple[str, ...] (leaf word)

    def eval_unflattened(node: Any, q: Any) -> Tuple[Any, int, int]:
        """Returns (exit_state, weight, hops)."""
        if isinstance(node, tuple):
            q2, w2 = T.run_word(q, node)
            return q2, w2, 1
        r, w1 = T.run_word(q, node.prefix)
        q2, w2, hops = eval_unflattened(node.child, r)
        return q2, w1 + w2, 1 + hops

    hop_scaling = {}
    node: Any = ("v",)
    flat_word: Tuple[str, ...] = ("v",)
    for D in range(1, 33):
        pref = ("w",) if (D % 2 == 1) else ("u",)
        node = UnflattenedNode(prefix=pref, child=node)
        flat_word = pref + flat_word
        # Flattened 2-hop representation of pref * old_flat_word
        pref_tbl = T.action_on(Q, pref)
        R_pref = T.reachable_exits(Q, pref)
        child_tbl = T.action_on(R_pref, flat_word[len(pref):])
        for q in Q:
            q_unflat, w_unflat, hops = eval_unflattened(node, q)
            r, w_p = pref_tbl[q]
            q_flat, w_c = child_tbl[r]
            q_ref, w_ref = T.run_word(q, flat_word)
            assert (q_unflat, w_unflat) == (q_flat, w_p + w_c) == (q_ref, w_ref)
            assert hops == D + 1
        if D in (1, 2, 4, 8, 16, 32):
            hop_scaling[D] = D + 1

    return {
        "left_child_monotonicity_checks": mono_checks,
        "right_child_expansion_verified": True,
        "associative_fusion_verified": True,
        "unflattened_hops_by_depth": hop_scaling,
        "flattened_hops_all_depths": 2,
    }


# ---------------------------------------------------------------------------
# Suite 5: Exact RLE1 (4q+1 byte-state and 3q+2 length-state) prefix-rank census
# ---------------------------------------------------------------------------

def unrle_reference(word: Sequence[int]) -> Tuple[Tuple[int, ...], bool]:
    """Exact scalar RLE1 rule from mibz2-rle1-pilot (a14a5a66):
    4 equal bytes c, then count byte v adds v further copies and resets counter.
    Returns (decoded_bytes, is_valid); valid iff not ending in pending count."""
    out: List[int] = []
    run_byte = None
    run_len = 0
    pending = False
    for b in word:
        if pending:
            out.extend([run_byte] * b)
            run_byte = None
            run_len = 0
            pending = False
        else:
            out.append(b)
            if b == run_byte:
                run_len += 1
                if run_len == 4:
                    pending = True
            else:
                run_byte = b
                run_len = 1
    return tuple(out), (not pending)


def make_rle1_byte_transducer(q: int) -> WeightedTransducer:
    """4q+1 state byte-output transducer for RLE1 over {0, ..., q-1}."""
    states: List[Any] = ["S"]
    for c in range(q):
        for k in (1, 2, 3):
            states.append(("R", c, k))
        states.append(("P", c))

    def delta(st: Any, b: int) -> Any:
        if st == "S":
            return ("R", b, 1)
        kind = st[0]
        if kind == "P":
            return "S"
        _, c, k = st
        if b == c:
            return ("P", c) if k == 3 else ("R", c, k + 1)
        return ("R", b, 1)

    def lam(st: Any, b: int) -> Tuple[int, ...]:
        if st != "S" and st[0] == "P":
            return (st[1],) * b
        return (b,)

    return WeightedTransducer(
        states=tuple(states),
        alphabet=tuple(range(q)),
        delta=delta,
        lam=lam,
        op=lambda x, y: x + y,
        zero=(),
    )


def make_rle1_length_transducer(q: int) -> WeightedTransducer:
    """3q+2 state length-output transducer for RLE1 over {0, ..., q-1}."""
    states: List[Any] = ["S", "P"]
    for c in range(q):
        for k in (1, 2, 3):
            states.append(("R", c, k))

    def delta(st: Any, b: int) -> Any:
        if st == "S":
            return ("R", b, 1)
        if st == "P":
            return "S"
        _, c, k = st
        if b == c:
            return "P" if k == 3 else ("R", c, k + 1)
        return ("R", b, 1)

    def lam(st: Any, b: int) -> int:
        if st == "P":
            return b
        return 1

    return WeightedTransducer(
        states=tuple(states),
        alphabet=tuple(range(q)),
        delta=delta,
        lam=lam,
        op=lambda x, y: x + y,
        zero=0,
    )


def suite5_rle1_rank_census() -> Dict[str, Any]:
    # 5a. Cross-check both RLE1 transducers against scalar unrle_reference
    for q, max_len in ((2, 10), (3, 6)):
        Tb = make_rle1_byte_transducer(q)
        Tl = make_rle1_length_transducer(q)
        assert len(Tb.states) == 4 * q + 1
        assert len(Tl.states) == 3 * q + 2
        for w in all_words(range(q), max_len, 0):
            ref_bytes, ref_valid = unrle_reference(w)
            qb, out_b = Tb.run_word("S", w)
            ql, out_l = Tl.run_word("S", w)
            assert out_b == ref_bytes
            assert out_l == len(ref_bytes)
            assert (qb == "S" or qb[0] != "P") == ref_valid
            assert (ql != "P") == ref_valid

    # 5b. Exact rank distribution |R_Q(U)| across all non-empty words
    census: Dict[str, Any] = {}
    for q, max_len in ((2, 10), (3, 6)):
        Tb = make_rle1_byte_transducer(q)
        Tl = make_rle1_length_transducer(q)
        byte_ranks_by_len: Dict[int, Dict[int, int]] = {}
        len_ranks_by_len: Dict[int, Dict[int, int]] = {}
        shortest_rank1_byte = None
        shortest_rank1_len = None
        def predicted_rle1_rank(word: Sequence[int]) -> int:
            # Run-length decomposition c_1^{e_1} ... c_t^{e_t}
            runs: List[int] = []
            prev = None
            cnt = 0
            for ch in word:
                if ch == prev:
                    cnt += 1
                else:
                    if prev is not None:
                        runs.append(cnt)
                    prev = ch
                    cnt = 1
            runs.append(cnt)
            if len(runs) == 1:
                return 5
            if all((e % 5) in (0, 4) for e in runs[1:-1]):
                return 2
            return 1

        for L in range(1, max_len + 1):
            cb: Counter[int] = Counter()
            cl: Counter[int] = Counter()
            for U in product(range(q), repeat=L):
                pred = predicted_rle1_rank(U)
                rb = len(Tb.reachable_exits(Tb.states, U))
                rl = len(Tl.reachable_exits(Tl.states, U))
                assert rb == pred and rl == pred, f"Rank mismatch on {U}: byte={rb}, len={rl}, pred={pred}"
                cb[rb] += 1
                cl[rl] += 1
                if rb == 1 and shortest_rank1_byte is None:
                    shortest_rank1_byte = U
                if rl == 1 and shortest_rank1_len is None:
                    shortest_rank1_len = U
            byte_ranks_by_len[L] = dict(sorted(cb.items()))
            len_ranks_by_len[L] = dict(sorted(cl.items()))
        census[f"q={q}"] = {
            "byte_states": len(Tb.states),
            "length_states": len(Tl.states),
            "shortest_rank1_byte": shortest_rank1_byte,
            "shortest_rank1_length": shortest_rank1_len,
            "byte_ranks_by_len": byte_ranks_by_len,
            "length_ranks_by_len": len_ranks_by_len,
        }

    # Verify large-alphabet (q=256: 1025 byte states, 770 length states) witnesses
    Tb256 = make_rle1_byte_transducer(256)
    Tl256 = make_rle1_length_transducer(256)
    assert len(Tb256.states) == 1025 and len(Tl256.states) == 770
    for word_256, exp_rank in (
        ((42,), 5),
        ((42, 42, 42, 42, 42), 5),
        ((42, 99), 2),
        ((42, 99, 99, 99, 99, 7), 2),  # interior run length 4 == 4 (mod 5)
        ((42, 99, 99, 99, 99, 99, 7), 2),  # interior run length 5 == 0 (mod 5)
        ((42, 99, 7), 1),  # interior run length 1 == 1 (mod 5)
        ((42, 99, 99, 99, 7), 1),  # interior run length 3 == 3 (mod 5)
    ):
        assert len(Tb256.reachable_exits(Tb256.states, word_256)) == exp_rank
        assert len(Tl256.reachable_exits(Tl256.states, word_256)) == exp_rank
    census["q=256_witnesses_verified"] = 7

    # 5c. Specific RLE1 witnesses (q=2, length transducer, 8 states):
    Tl2 = make_rle1_length_transducer(2)
    Tb2 = make_rle1_byte_transducer(2)
    # 01 has rank 2 (NOT rank 1!): exits {"S", ("R", 1, 1)}
    r_01 = Tl2.reachable_exits(Tl2.states, (0, 1))
    assert r_01 == {"S", ("R", 1, 1)} and len(r_01) == 2
    # 010 has rank 1 (exit ("R", 0, 1)), yet non-constant weight!
    act_010 = Tl2.action_on(Tl2.states, (0, 1, 0))
    assert {q2 for q2, _ in act_010.values()} == {("R", 0, 1)}
    assert len({w for _, w in act_010.values()}) == 2  # weights {2, 3}
    # Monochromatic c^n has rank 5 for all n = 1..20, yet constant weight for c=1 (all n)
    # and for c=0 whenever 5 | n!
    for n in range(1, 21):
        assert len(Tl2.reachable_exits(Tl2.states, (0,) * n)) == 5
        assert len(Tl2.reachable_exits(Tl2.states, (1,) * n)) == 5
        assert len({w for _, w in Tl2.action_on(Tl2.states, (1,) * n).values()}) == 1
        if n % 5 == 0:
            assert len({w for _, w in Tl2.action_on(Tl2.states, (0,) * n).values()}) == 1
        else:
            assert len({w for _, w in Tl2.action_on(Tl2.states, (0,) * n).values()}) > 1

    # 5d. RLE1 right-child rank expansion witness:
    # W = (0,) has rank 5 on Tl2 (exits {"S", "P", ("R",0,1), ("R",0,2), ("R",0,3)}).
    # U = (0, 1, 0) has rank 1 on Tl2 (exit {("R",0,1)}).
    # Yet alpha_{U * V} restricted to R_Q(W) takes 2 distinct (exit, len) values
    # because ("R",0,3) in R_Q(W) yields weight 2 on (0,1,0) while ("R",0,1) yields weight 3!
    RW_0 = Tl2.reachable_exits(Tl2.states, (0,))
    assert len(RW_0) == 5
    act_010_on_RW = Tl2.action_on(RW_0, (0, 1, 0))
    assert len(set(act_010_on_RW.values())) == 2  # (('R',0,1), 2) from P vs (('R',0,1), 3) from others!

    # 5e. Shortest distinct words U != V with IDENTICAL full RLE1 length action alpha_U == alpha_V (q=2)
    seen_actions: Dict[Any, Tuple[int, ...]] = {}
    shortest_equal_action_pair = None
    for L in range(1, 9):
        for w in product(range(2), repeat=L):
            key = tuple((q, Tl2.run_word(q, w)) for q in Tl2.states)
            if key in seen_actions:
                shortest_equal_action_pair = (seen_actions[key], w)
                break
            seen_actions[key] = w
        if shortest_equal_action_pair is not None:
            break
    assert shortest_equal_action_pair is not None
    # Also find shortest pair of equal length with identical full RLE1 length action
    shortest_same_len_action_pair = None
    for L in range(1, 9):
        by_act: Dict[Any, Tuple[int, ...]] = {}
        for w in product(range(2), repeat=L):
            key = tuple((q, Tl2.run_word(q, w)) for q in Tl2.states)
            if key in by_act:
                shortest_same_len_action_pair = (by_act[key], w)
                break
            by_act[key] = w
        if shortest_same_len_action_pair is not None:
            break
    assert shortest_same_len_action_pair is not None

    # And shortest pair agreeing on R_Q(010) = {("R",0,1)} while differing globally on Q!
    R_010 = Tl2.reachable_exits(Tl2.states, (0, 1, 0))
    assert R_010 == {("R", 0, 1)}
    restricted_only_pair = None
    for L in range(1, 6):
        ws_L = list(product(range(2), repeat=L))
        for i, v1 in enumerate(ws_L):
            for v2 in ws_L[i + 1:]:
                if (
                    Tl2.action_on(R_010, v1) == Tl2.action_on(R_010, v2)
                    and Tl2.action_on(Tl2.states, v1) != Tl2.action_on(Tl2.states, v2)
                ):
                    restricted_only_pair = (v1, v2)
                    break
            if restricted_only_pair is not None:
                break
        if restricted_only_pair is not None:
            break
    assert restricted_only_pair is not None

    census["rle1_010_on_RW0_distinct_outputs"] = len(set(act_010_on_RW.values()))
    census["rle1_010_on_RW0_values"] = sorted(set(act_010_on_RW.values()), key=str)
    census["shortest_equal_full_action_pair_q2_len"] = shortest_equal_action_pair
    census["shortest_same_len_equal_full_action_pair_q2_len"] = shortest_same_len_action_pair
    census["shortest_R010_equal_global_diff_pair_q2_len"] = restricted_only_pair
    return census


# ---------------------------------------------------------------------------
# Suite 6: Decoder-action vs construction-move separation (right-end induction)
# ---------------------------------------------------------------------------

def rotation_ranks(text: bytes) -> List[int]:
    n = len(text)
    return sorted(range(n), key=lambda i: text[i:] + text[:i])


def is_primitive(text: bytes) -> bool:
    n = len(text)
    return n > 0 and (text + text).find(text, 1) == n


def trace_right_end(text: bytes, marked: bool) -> Dict[str, Any]:
    """Exact right-end interval-exchange induction matching
    cells_birth_geometry_check.py (mibz2 commit 5a0146ee)."""
    n = len(text)
    sa = rotation_ranks(text)
    p = sa.index(0)
    last = bytes(text[i - 1] for i in sa)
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

    words = labels.copy()
    raw_id = sources.copy()
    splits: Dict[bytes, Tuple[bytes, bytes]] = {}
    first_parent: Dict[int, bytes] = {}
    # Snapshots of simultaneous unmarked bands with same word
    snapshots_same_word_same_width: List[Tuple[bytes, int, Tuple[int, ...]]] = []
    snapshots_same_word_diff_width: List[Tuple[bytes, Tuple[int, ...], Tuple[int, ...]]] = []
    same_winner_phases_verified = 0
    cuts_in_phases = 0

    # We also run a parallel macro-splice shadow state to verify the same-winner
    # suffix splice lemma on every maximal phase!
    while sources[-1] != images[-1]:
        # Record any simultaneous unmarked bands sharing a word before this cut
        by_word: Dict[bytes, List[Tuple[int, int]]] = {}
        for slot in sources:
            if not carries[slot]:
                by_word.setdefault(words[raw_id[slot]], []).append((raw_id[slot], widths[slot]))
        for w_bytes, items in by_word.items():
            if len(items) >= 2:
                ws_set = {w for _, w in items}
                if len(ws_set) > 1:
                    snapshots_same_word_diff_width.append(
                        (w_bytes, tuple(rid for rid, _ in items), tuple(w for _, w in items))
                    )
                by_w: Dict[int, List[int]] = {}
                for rid, w_val in items:
                    by_w.setdefault(w_val, []).append(rid)
                for w_val, rids in by_w.items():
                    if len(rids) >= 2:
                        snapshots_same_word_same_width.append((w_bytes, w_val, tuple(rids)))

        # Check if a multi-cut same-winner suffix splice applies from this state
        winner = sources[-1]
        if not carries[winner]:
            # Maximal unmarked image suffix (excluding winner) with total width < widths[winner]
            k = 0
            total_m = 0
            while k < len(images):
                cand = images[-1 - k]
                if cand == winner or carries[cand]:
                    break
                if total_m + widths[cand] >= widths[winner]:
                    break
                total_m += widths[cand]
                k += 1
            if k >= 2:
                # Compute predicted state after macro-splice in ONE shot
                pred_widths = widths.copy()
                pred_widths[winner] -= total_m
                suffix = images[-k:]
                pred_images = images[:-k]
                win_img_idx = pred_images.index(winner)
                # Each scalar cut removes rightmost image band and inserts it immediately after winner.
                # Removing last (images[-1]), then images[-2], ..., images[-k] inserts them after winner
                # in order: images[-k], ..., images[-2], images[-1] = suffix in its existing order!
                pred_images = pred_images[: win_img_idx + 1] + suffix + pred_images[win_img_idx + 1 :]
                pred_sources = sources.copy()
                pred_words_by_slot = {s: words[raw_id[s]] for s in sources}
                u_word = pred_words_by_slot[winner]
                for s in suffix:
                    pred_words_by_slot[s] = u_word + pred_words_by_slot[s]
                pred_carries = carries.copy()

                # Now execute k scalar cuts and assert EXACT equality!
                for _ in range(k):
                    left, right = sources[-1], images[-1]
                    assert left == winner
                    key = words[raw_id[left]] + words[raw_id[right]]
                    born = len(words)
                    children = (raw_id[left], raw_id[right])
                    comp = (words[children[0]], words[children[1]])
                    assert splits.setdefault(key, comp) == comp
                    for old in children:
                        first_parent.setdefault(old, key)
                    words.append(key)
                    lsize, rsize = widths[left], widths[right]
                    assert lsize > rsize
                    widths[left] -= rsize
                    images.pop()
                    images.insert(images.index(left) + 1, right)
                    raw_id[right] = born
                    carries[right] = carries[left] or carries[right]
                assert widths == pred_widths
                assert images == pred_images
                assert sources == pred_sources
                assert carries == pred_carries
                assert {s: words[raw_id[s]] for s in sources} == pred_words_by_slot
                same_winner_phases_verified += 1
                cuts_in_phases += k
                continue

        # Ordinary single scalar cut
        left, right = sources[-1], images[-1]
        key = words[raw_id[left]] + words[raw_id[right]]
        born = len(words)
        children = (raw_id[left], raw_id[right])
        comp = (words[children[0]], words[children[1]])
        assert splits.setdefault(key, comp) == comp
        for old in children:
            first_parent.setdefault(old, key)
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

    # Analyze recorded snapshots for divergence of next parents
    divergences_any_len = []
    divergences_compound = []  # |W| >= 2 (so canonical split exists!)
    same_parent_distinct_bands = []
    for w_bytes, w_val, rids in snapshots_same_word_same_width:
        parents = [first_parent.get(r) for r in rids]
        if len(set(parents)) >= 2:
            divergences_any_len.append((w_bytes, w_val, tuple(parents)))
            if len(w_bytes) >= 2:
                divergences_compound.append((w_bytes, w_val, tuple(parents)))
        elif len(rids) >= 2 and parents[0] is not None:
            same_parent_distinct_bands.append((w_bytes, w_val, parents[0]))

    return {
        "divergences_any_len": divergences_any_len,
        "divergences_compound": divergences_compound,
        "same_word_diff_width": snapshots_same_word_diff_width,
        "same_parent_distinct_bands": same_parent_distinct_bands,
        "same_winner_phases_verified": same_winner_phases_verified,
        "cuts_in_phases": cuts_in_phases,
    }


def suite6_decoder_vs_construction_separation() -> Dict[str, Any]:
    # Exhaustive search over all primitive texts for q=2 (n<=11) and q=3 (n<=7)
    # to find exact minimal witnesses AND verify the same-winner suffix splice lemma!
    min_div_any: Dict[bool, Any] = {False: None, True: None}
    min_div_compound: Dict[bool, Any] = {False: None, True: None}
    min_same_word_diff_width: Dict[bool, Any] = {False: None, True: None}
    min_same_parent_distinct: Dict[bool, Any] = {False: None, True: None}
    total_traces = 0
    total_phases = 0
    total_cuts_in_phases = 0

    for q, max_n in ((2, 11), (3, 7)):
        alphabet = b"abc"[:q]
        for n in range(2, max_n + 1):
            for tup in product(alphabet, repeat=n):
                text = bytes(tup)
                if not is_primitive(text):
                    continue
                for marked in (False, True):
                    res = trace_right_end(text, marked)
                    total_traces += 1
                    total_phases += res["same_winner_phases_verified"]
                    total_cuts_in_phases += res["cuts_in_phases"]
                    if res["divergences_any_len"] and min_div_any[marked] is None:
                        min_div_any[marked] = (text.decode(), res["divergences_any_len"][0])
                    if res["divergences_compound"] and min_div_compound[marked] is None:
                        min_div_compound[marked] = (text.decode(), res["divergences_compound"][0])
                    if res["same_word_diff_width"] and min_same_word_diff_width[marked] is None:
                        w_b, _, ws = res["same_word_diff_width"][0]
                        min_same_word_diff_width[marked] = (text.decode(), w_b.decode(), ws)
                    if res["same_parent_distinct_bands"] and min_same_parent_distinct[marked] is None:
                        w_b, w_v, par = res["same_parent_distinct_bands"][0]
                        min_same_parent_distinct[marked] = (text.decode(), w_b.decode(), w_v, par.decode())

    # Verify the 02:12 family W_k = a(bc)^k, T_k = a W_k W_k a for k=1..20 (incl. k=8, |W_8|=17)
    # and W = ab (T = aababa)
    family_verified = 0
    for w in [b"ab"] + [b"a" + b"bc" * k for k in range(1, 21)]:
        t = b"a" + w + w + b"a"
        res = trace_right_end(t, True)
        found = [
            (wb, wv, pars)
            for wb, wv, pars in res["divergences_compound"]
            if wb == w and wv == 1 and set(pars) == {b"a" + w, b"a" + w + w}
        ]
        assert found, f"Missing expected divergence for w={w}"
        family_verified += 1

    return {
        "total_primitive_traces_verified": total_traces,
        "total_same_winner_phases_verified": total_phases,
        "total_cuts_verified_in_phases": total_cuts_in_phases,
        "min_div_any_len_unmarked": min_div_any[False],
        "min_div_any_len_marked": min_div_any[True],
        "min_div_compound_unmarked": min_div_compound[False],
        "min_div_compound_marked": min_div_compound[True],
        "min_same_word_diff_width_marked": min_same_word_diff_width[True],
        "min_same_parent_distinct_marked": min_same_parent_distinct[True],
        "0212_family_verified_count": family_verified,
    }


def main() -> None:
    print("=== Suite 1: Minimal child payload & left-cancellativity dichotomy ===")
    r1 = suite1_minimality_and_cancellativity()
    for k, v in r1.items():
        print(f"  {k}: {v}")

    print("\n=== Suite 2: Prepend-survival criterion & counterexamples ===")
    r2 = suite2_prepend_survival()
    for k, v in r2.items():
        print(f"  {k}: {v}")

    print("\n=== Suite 3: Bijective zero-savings obstruction ===")
    r3 = suite3_bijective_zero_savings()
    for k, v in r3.items():
        print(f"  {k}: {v}")

    print("\n=== Suite 4: Nested shared-prefix DAG tradeoffs ===")
    r4 = suite4_nesting_tradeoffs()
    for k, v in r4.items():
        print(f"  {k}: {v}")

    print("\n=== Suite 5: Exact RLE1 prefix-rank census & witnesses ===")
    r5 = suite5_rle1_rank_census()
    for k, v in r5.items():
        print(f"  {k}: {v}")

    print("\n=== Suite 6: Decoder-action vs construction-move separation ===")
    r6 = suite6_decoder_vs_construction_separation()
    for k, v in r6.items():
        print(f"  {k}: {v}")

    print("\nALL 6 SUITES PASSED.")


if __name__ == "__main__":
    main()
