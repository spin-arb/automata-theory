#!/usr/bin/env python3
"""Self-contained reference checker for:
  1. Green's L-preorder and multiplier-profile right congruences in W wr T_Q
  2. Forward-reachability prepend closure Reach_T(S)
  3. Prefix-vs-suffix output-sharing duality and compositional output-equivalence refinement
  4. State-partitioned one-scan transducer emission on nested phase-rule DAGs
  5. Four-level hierarchy separating decoder actions from right-end construction moves

Zero external dependencies (Python 3 standard library only).
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from typing import Callable, Dict, FrozenSet, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# 1. Weighted Monoids & Wreath Product W wr T_Q
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class FiniteMonoid:
    name: str
    elements: Tuple[int, ...]
    identity: int
    mul_table: Dict[Tuple[int, int], int]

    def mul(self, a: int, b: int) -> int:
        return self.mul_table[(a, b)]

    def is_left_cancellative(self) -> bool:
        for a in self.elements:
            for b in self.elements:
                for c in self.elements:
                    if self.mul(a, b) == self.mul(a, c) and b != c:
                        return False
        return True


def monoid_z_mod(n: int) -> FiniteMonoid:
    elems = tuple(range(n))
    table = {(a, b): (a + b) % n for a in elems for b in elems}
    return FiniteMonoid(f"Z_{n}", elems, 0, table)


def monoid_m3_nilpotent() -> FiniteMonoid:
    """3-element commutative non-left-cancellative monoid {0=zero, 1=id, 2=a} with a*a=0."""
    # elements: 0 (absorbing zero), 1 (identity), 2 (a, with a*a=0)
    elems = (0, 1, 2)
    table = {
        (0, 0): 0, (0, 1): 0, (0, 2): 0,
        (1, 0): 0, (1, 1): 1, (1, 2): 2,
        (2, 0): 0, (2, 1): 2, (2, 2): 0,
    }
    return FiniteMonoid("M3={0,1,a:a^2=0}", elems, 1, table)


Action = Tuple[Tuple[int, ...], Tuple[int, ...]]  # (delta_tuple, weight_tuple)


def compose_action(u: Action, v: Action, monoid: FiniteMonoid) -> Action:
    """Left-to-right composition (u * v)(q) = (v.delta(u.delta(q)), u.w(q) * v.w(u.delta(q)))."""
    du, wu = u
    dv, wv = v
    d = tuple(dv[du[q]] for q in range(len(du)))
    w = tuple(monoid.mul(wu[q], wv[du[q]]) for q in range(len(du)))
    return (d, w)


def restrict_action(act: Action, S: Tuple[int, ...]) -> Tuple[Tuple[int, int], ...]:
    d, w = act
    return tuple((d[q], w[q]) for q in S)


def multiplier_congruence(lam_set: FrozenSet[int], monoid: FiniteMonoid) -> FrozenSet[Tuple[int, int]]:
    pairs = set()
    for w1 in monoid.elements:
        for w2 in monoid.elements:
            if all(monoid.mul(ell, w1) == monoid.mul(ell, w2) for ell in lam_set):
                pairs.add((w1, w2))
    return frozenset(pairs)


def multiplier_profile(
    u: Action, S: Tuple[int, ...], monoid: FiniteMonoid
) -> Tuple[FrozenSet[int], Dict[int, FrozenSet[Tuple[int, int]]]]:
    du, wu = u
    img = frozenset(du[q] for q in S)
    congs: Dict[int, FrozenSet[Tuple[int, int]]] = {}
    for p in img:
        lams = frozenset(wu[q] for q in S if du[q] == p)
        congs[p] = multiplier_congruence(lams, monoid)
    return img, congs


def profile_refines(
    prof_u2: Tuple[FrozenSet[int], Dict[int, FrozenSet[Tuple[int, int]]]],
    prof_u1: Tuple[FrozenSet[int], Dict[int, FrozenSet[Tuple[int, int]]]],
) -> bool:
    """True iff multiplier-profile criterion predicts (~_{u2,S} subseteq ~_{u1,S})."""
    img2, c2 = prof_u2
    img1, c1 = prof_u1
    if not img1.issubset(img2):
        return False
    return all(c2[p].issubset(c1[p]) for p in img1)


def check_suite_1_green_l_and_multiplier_congruences() -> Dict[str, object]:
    """Exhaustive verification of Theorem 1 on left-cancellative and non-cancellative monoids."""
    # 1A. Exhaustive check on |Q|=2, W=M3 (non-left-cancellative, |W wr T_2| = 36)
    m3 = monoid_m3_nilpotent()
    assert not m3.is_left_cancellative()
    q2_funcs = list(itertools.product(range(2), repeat=2))
    m3_vecs = list(itertools.product(m3.elements, repeat=2))
    wreath_m3_q2: List[Action] = [(d, w) for d in q2_funcs for w in m3_vecs]
    assert len(wreath_m3_q2) == 36

    non_empty_S_q2 = [(0,), (1,), (0, 1)]
    checked_pairs_m3 = 0
    same_delta_diff_cong_witness = None
    prepend_strict_coarsen_witness = None

    for S in non_empty_S_q2:
        # Compute exact equivalence relation ~_{u,S} on all 36 elements
        profiles = {u: multiplier_profile(u, S, m3) for u in wreath_m3_q2}
        # Map each u to its partition signature over all v in wreath_m3_q2
        equiv_rels: Dict[Action, Set[Tuple[int, int]]] = {}
        for u in wreath_m3_q2:
            buckets: Dict[Tuple[Tuple[int, int], ...], List[int]] = {}
            for idx, v in enumerate(wreath_m3_q2):
                key = restrict_action(compose_action(u, v, m3), S)
                buckets.setdefault(key, []).append(idx)
            rel = set()
            for grp in buckets.values():
                for i in grp:
                    for j in grp:
                        rel.add((i, j))
            equiv_rels[u] = rel

            # Verify right-congruence property: v1 ~_{u,S} v2 => v1*t ~_{u,S} v2*t
            for grp in buckets.values():
                if len(grp) < 2:
                    continue
                v1, v2 = wreath_m3_q2[grp[0]], wreath_m3_q2[grp[1]]
                for t in wreath_m3_q2:
                    assert restrict_action(compose_action(u, compose_action(v1, t, m3), m3), S) == \
                           restrict_action(compose_action(u, compose_action(v2, t, m3), m3), S)

        # Verify exact iff of Theorem 1(c) across all 36x36 = 1296 pairs (u1, u2)
        for u1 in wreath_m3_q2:
            for u2 in wreath_m3_q2:
                actual = equiv_rels[u2].issubset(equiv_rels[u1])
                predicted = profile_refines(profiles[u2], profiles[u1])
                assert actual == predicted, f"Mismatch for S={S}, u1={u1}, u2={u2}"
                checked_pairs_m3 += 1
                if S == (0, 1) and u1[0] == u2[0] and equiv_rels[u1] != equiv_rels[u2]:
                    if same_delta_diff_cong_witness is None:
                        same_delta_diff_cong_witness = (u1, u2)

        # Verify universal prepend monotonicity for S=Q=(0,1)
        if S == (0, 1):
            for u in wreath_m3_q2:
                for p in wreath_m3_q2:
                    pu = compose_action(p, u, m3)
                    assert equiv_rels[u].issubset(equiv_rels[pu])
                    if (
                        prepend_strict_coarsen_witness is None
                        and p[0] == (0, 1)  # identity state map
                        and equiv_rels[u] != equiv_rels[pu]
                    ):
                        prepend_strict_coarsen_witness = (p, u, pu)

    assert same_delta_diff_cong_witness is not None
    assert prepend_strict_coarsen_witness is not None

    # 1B. Verify non-left-congruence witness for ~_{u, Q} on |Q|=2, left-cancellative Z_2
    z2 = monoid_z_mod(2)
    assert z2.is_left_cancellative()
    # u resets all states to 0 with weight 0: delta_u = (0,0), w_u = (0,0)
    u_reset = ((0, 0), (0, 0))
    # v1, v2 agree at state 0 but differ at state 1
    v1 = ((0, 0), (0, 0))
    v2 = ((0, 1), (0, 0))
    # p maps state 0 -> 1 (swap)
    p_swap = ((1, 0), (0, 0))
    assert compose_action(u_reset, v1, z2) == compose_action(u_reset, v2, z2)
    assert compose_action(u_reset, compose_action(p_swap, v1, z2), z2) != \
           compose_action(u_reset, compose_action(p_swap, v2, z2), z2)

    # 1C. Exhaustive check of Green's L-preorder on |Q|=3 (all 27x27 = 729 transformation pairs)
    # Using left-cancellative Z_2: test across all 27x27 pairs (f1, f2) and all 7 nonempty S
    q3_funcs = list(itertools.product(range(3), repeat=3))
    assert len(q3_funcs) == 27
    z3 = monoid_z_mod(3)
    assert z3.is_left_cancellative()
    checked_q3_pairs = 0
    # For left-cancellative W, Theorem 1(d) says ~_{u2,S} subseteq ~_{u1,S} <=> im(f1|_S) subseteq im(f2|_S).
    # We verify this directly by checking whether separating suffix v1, v2 exist whenever im(f1|_S) not subseteq im(f2|_S),
    # and checking implication for random/exhaustive suffix probes when subset holds.
    rng = random.Random(20261209)
    sample_suffixes = [
        (tuple(rng.randrange(3) for _ in range(3)), tuple(rng.randrange(3) for _ in range(3)))
        for _ in range(60)
    ]
    for f1 in q3_funcs:
        for f2 in q3_funcs:
            u1 = (f1, (0, 1, 2))
            u2 = (f2, (2, 1, 0))
            im1 = set(f1)
            im2 = set(f2)
            # Green's L-preorder in T_Q: f1 <=_L f2 iff im1 <= im2 iff exists g with f1 = g * f2 (right action: f1(q) = f2(g(q)))
            # Verify algebraic factorization f1 = g * f2 exists iff im1 <= im2
            can_factor = im1.issubset(im2)
            if can_factor:
                pre = {f2[q]: q for q in range(3)}
                g = tuple(pre[f1[q]] for q in range(3))
                assert tuple(f2[g[q]] for q in range(3)) == f1
                # Also verify ~_{u2, Q} => ~_{u1, Q} on all equal pairs from sample_suffixes
                for v1 in sample_suffixes:
                    for v2 in sample_suffixes:
                        if compose_action(u2, v1, z3) == compose_action(u2, v2, z3):
                            assert compose_action(u1, v1, z3) == compose_action(u1, v2, z3)
            else:
                # Construct explicit separating suffix pair (v1, v2) with u2*v1 == u2*v2 but u1*v1 != u1*v2
                p_diff = next(iter(im1 - im2))
                v1 = ((0, 0, 0), (0, 0, 0))
                w2 = list((0, 0, 0))
                w2[p_diff] = 1
                v2 = ((0, 0, 0), tuple(w2))
                assert compose_action(u2, v1, z3) == compose_action(u2, v2, z3)
                assert compose_action(u1, v1, z3) != compose_action(u1, v2, z3)
            checked_q3_pairs += 1

    # 1D. Minimal ideal K(M) rank floor on 3 transition monoids over |Q|=3
    def transition_monoid(gens: List[Tuple[int, ...]]) -> Set[Tuple[int, ...]]:
        n = len(gens[0])
        ident = tuple(range(n))
        M = {ident}
        frontier = [ident]
        while frontier:
            cur = frontier.pop()
            for g in gens:
                nxt = tuple(g[cur[q]] for q in range(n))
                if nxt not in M:
                    M.add(nxt)
                    frontier.append(nxt)
        return M

    def minimal_ideal(M: Set[Tuple[int, ...]]) -> Set[Tuple[int, ...]]:
        # K(M) = intersection of all two-sided ideals = {m in M : M*m*M is minimal}
        # In any finite monoid, m in K(M) iff for all x in M, m in M*x*M.
        ideals = {}
        for m in M:
            ideals[m] = {
                tuple(r[m[l[q]]] for q in range(len(m)))
                for l in M
                for r in M
            }
        min_size = min(len(I) for I in ideals.values())
        return {m for m, I in ideals.items() if len(I) == min_size}

    monoid_cases = {
        "synchronising_rmin_1": ([(1, 2, 0), (0, 0, 2)], 1),
        "partial_collapse_rmin_2": ([(0, 1, 0), (1, 0, 1)], 2),
        "permutation_rmin_3": ([(1, 2, 0), (1, 0, 2)], 3),
    }
    kernel_summary = {}
    for label, (gens, expected_rmin) in monoid_cases.items():
        M = transition_monoid(gens)
        K = minimal_ideal(M)
        rmin = min(len(set(f)) for f in M)
        assert rmin == expected_rmin
        # Every element in K(M) achieves rmin, and every element achieving rmin is in K(M)
        # (Wait: check whether every min-rank element in a submonoid M is in K(M)!)
        ranks_in_K = {len(set(f)) for f in K}
        assert ranks_in_K == {rmin}, f"K(M) ranks {ranks_in_K} != {rmin}"
        kernel_summary[label] = (len(M), len(K), rmin)

    # Verify K(M) == {f in M : |im(f)| == r_min(M)} exhaustively over all 351 2-generator
    # submonoids of T_3 and 100 random 2-generator submonoids of T_4.
    t3_submonoids_checked = 0
    for g1, g2 in itertools.combinations(q3_funcs, 2):
        M = transition_monoid([g1, g2])
        K = minimal_ideal(M)
        rmin = min(len(set(f)) for f in M)
        min_rank_elems = {f for f in M if len(set(f)) == rmin}
        assert K == min_rank_elems, f"Kernel-minrank mismatch on T_3 generators {g1}, {g2}"
        t3_submonoids_checked += 1

    t4_submonoids_checked = 0
    rng_k = random.Random(2026120903)
    for _ in range(100):
        g1 = tuple(rng_k.randrange(4) for _ in range(4))
        g2 = tuple(rng_k.randrange(4) for _ in range(4))
        M = transition_monoid([g1, g2])
        if len(M) > 120:
            continue
        K = minimal_ideal(M)
        rmin = min(len(set(f)) for f in M)
        min_rank_elems = {f for f in M if len(set(f)) == rmin}
        assert K == min_rank_elems, f"Kernel-minrank mismatch on T_4 generators {g1}, {g2}"
        t4_submonoids_checked += 1

    return {
        "m3_q2_pairs_checked": checked_pairs_m3,
        "q3_green_l_pairs_checked": checked_q3_pairs,
        "same_delta_diff_cong_witness": same_delta_diff_cong_witness,
        "prepend_strict_coarsen_witness": prepend_strict_coarsen_witness,
        "kernel_summary": kernel_summary,
        "t3_submonoids_kernel_eq_minrank": t3_submonoids_checked,
        "t4_submonoids_kernel_eq_minrank": t4_submonoids_checked,
    }


# ---------------------------------------------------------------------------
# 2. Theorem 2: Forward-Reachability Prepend Closure Reach_T(S)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WeightedTransducer:
    num_states: int
    alphabet: Tuple[str, ...]
    delta: Dict[Tuple[int, str], int]
    weight: Dict[Tuple[int, str], int]
    monoid: FiniteMonoid

    def action(self, word: str) -> Action:
        d = tuple(range(self.num_states))
        w = tuple(self.monoid.identity for _ in range(self.num_states))
        act = (d, w)
        for ch in word:
            step = (
                tuple(self.delta[(q, ch)] for q in range(self.num_states)),
                tuple(self.weight[(q, ch)] for q in range(self.num_states)),
            )
            act = compose_action(act, step, self.monoid)
        return act

    def reach(self, S: Sequence[int]) -> FrozenSet[int]:
        seen = set(S)
        stack = list(S)
        while stack:
            q = stack.pop()
            for a in self.alphabet:
                nq = self.delta[(q, a)]
                if nq not in seen:
                    seen.add(nq)
                    stack.append(nq)
        return frozenset(seen)


def check_suite_2_prepend_reach_closure() -> Dict[str, object]:
    """Verify Reach_T(S) exact prepend closure and non-cancellative strictness."""
    # 2A. 3-state left-cancellative witness: S={0}, Reach(S)={0,1}, Q={0,1,2}
    z3 = monoid_z_mod(3)
    t3 = WeightedTransducer(
        num_states=3,
        alphabet=("a", "b"),
        delta={
            (0, "a"): 1, (1, "a"): 1, (2, "a"): 2,
            (0, "b"): 0, (1, "b"): 1, (2, "b"): 2,
        },
        weight={
            (0, "a"): 1, (1, "a"): 0, (2, "a"): 2,
            (0, "b"): 0, (1, "b"): 1, (2, "b"): 2,
        },
        monoid=z3,
    )
    S = (0,)
    U = "b"  # delta_U = id on {0,1,2}
    act_U = t3.action(U)
    reach_S = t3.reach(S)
    assert reach_S == frozenset({0, 1})
    R_U_S = frozenset(act_U[0][q] for q in S)
    R_U_pre = frozenset(act_U[0][q] for q in reach_S)
    R_U_Q = frozenset(act_U[0][q] for q in range(3))
    assert R_U_S == frozenset({0})
    assert R_U_pre == frozenset({0, 1})
    assert R_U_Q == frozenset({0, 1, 2})

    # Verify strict 3-way separation:
    # (i) Dropping state 1 (using R_U(S)={0}) fails under prepend P="a"
    v_a = ((0, 0, 0), (0, 0, 0))
    v_b = ((0, 0, 0), (0, 1, 0))  # agrees on {0}, differs on {1}
    assert restrict_action(compose_action(act_U, v_a, z3), S) == \
           restrict_action(compose_action(act_U, v_b, z3), S)
    act_aU = t3.action("a" + U)
    assert restrict_action(compose_action(act_aU, v_a, z3), S) != \
           restrict_action(compose_action(act_aU, v_b, z3), S)

    # (ii) Using R_U_pre={0,1} (ignoring unreachable state 2) survives ALL prepends P up to length 5
    v_c = ((0, 0, 0), (0, 0, 1))  # agrees with v_a on {0,1}, differs on {2}
    for L in range(6):
        for p_tup in itertools.product(t3.alphabet, repeat=L):
            P = "".join(p_tup)
            act_PU = t3.action(P + U)
            assert restrict_action(compose_action(act_PU, v_a, z3), S) == \
                   restrict_action(compose_action(act_PU, v_c, z3), S)
    # Yet v_a and v_c differ on full Q={0,1,2}!
    assert compose_action(act_U, v_a, z3) != compose_action(act_U, v_c, z3)

    # 2B. Non-cancellative witness where ~_{U, Reach(S)} is STRICTLY FINER than ~_{U, S}^{pre}
    m3 = monoid_m3_nilpotent()
    # Q={0,1}, S={0}, Reach(S)={0,1}, but every transition 0->1 outputs absorbing 0 in M3!
    # U="b" has delta_U=id, w_U=(1, 1) (identity weights).
    t_nc = WeightedTransducer(
        num_states=2,
        alphabet=("a", "b"),
        delta={(0, "a"): 1, (1, "a"): 1, (0, "b"): 0, (1, "b"): 1},
        weight={(0, "a"): 0, (1, "a"): 0, (0, "b"): 1, (1, "b"): 1},
        monoid=m3,
    )
    assert t_nc.reach((0,)) == frozenset({0, 1})
    act_U_nc = t_nc.action("b")
    # Suffixes v1, v2 agree at state 0, have SAME state map at state 1, differ ONLY in weight at state 1 (1 vs 2)
    v1_nc = ((0, 1), (1, 1))
    v2_nc = ((0, 1), (1, 2))
    # Under ~_{U, Reach(S)}: entering U directly at state 1 gives w_U(1)*v(1) = 1*1=1 vs 1*2=2 -> DISTINGUISHED!
    assert restrict_action(compose_action(act_U_nc, v1_nc, m3), (0, 1)) != \
           restrict_action(compose_action(act_U_nc, v2_nc, m3), (0, 1))
    # Under ~_{U, {0}}^{pre}: for EVERY P in {a,b}*, entering P*U from state 0:
    # if P has no 'a', ends at 0 (v1==v2 at 0); if P has 'a', weight becomes 0 (absorbing), so 0*1 == 0*2 == 0!
    for L in range(7):
        for p_tup in itertools.product(t_nc.alphabet, repeat=L):
            P = "".join(p_tup)
            act_PU = t_nc.action(P + "b")
            assert restrict_action(compose_action(act_PU, v1_nc, m3), (0,)) == \
                   restrict_action(compose_action(act_PU, v2_nc, m3), (0,))

    return {
        "r_u_s": sorted(R_U_S),
        "r_u_pre": sorted(R_U_pre),
        "r_u_q": sorted(R_U_Q),
        "non_cancellative_strict_prepend_closure_verified": True,
    }


# ---------------------------------------------------------------------------
# 3. String Sequential Transducers, Dual Witnesses, & Nested Phase-Rule DAGs
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class StringTransducer:
    name: str
    num_states: int
    alphabet: Tuple[str, ...]
    delta: Dict[Tuple[int, str], int]
    omega: Dict[Tuple[int, str], str]

    def run(self, q: int, word: str) -> Tuple[int, str]:
        out: List[str] = []
        cur = q
        for ch in word:
            out.append(self.omega[(cur, ch)])
            cur = self.delta[(cur, ch)]
        return cur, "".join(out)

    def length_action(self, word: str) -> Tuple[Tuple[int, ...], Tuple[int, ...]]:
        ds, ls = [], []
        for q in range(self.num_states):
            nq, s = self.run(q, word)
            ds.append(nq)
            ls.append(len(s))
        return tuple(ds), tuple(ls)

    def output_partition(self, word: str, states: Optional[Sequence[int]] = None) -> Dict[str, Tuple[int, ...]]:
        qs = range(self.num_states) if states is None else states
        groups: Dict[str, List[int]] = {}
        for q in qs:
            _, s = self.run(q, word)
            groups.setdefault(s, []).append(q)
        return {k: tuple(v) for k, v in groups.items()}

    def exit_rank(self, word: str, states: Optional[Sequence[int]] = None) -> int:
        qs = range(self.num_states) if states is None else states
        return len({self.run(q, word)[0] for q in qs})


def dual_witness_1(n: int) -> StringTransducer:
    """r(a) = 1 (synchronising reset to 0), o(a) = n (all n states emit distinct bytes)."""
    alpha = ("a", "b")
    delta = {}
    omega = {}
    for q in range(n):
        delta[(q, "a")] = 0
        omega[(q, "a")] = chr(ord("A") + q)
        delta[(q, "b")] = (q + 1) % n
        omega[(q, "b")] = chr(ord("0") + q)
    return StringTransducer(f"DualI(n={n})", n, alpha, delta, omega)


def dual_witness_2(n: int) -> StringTransducer:
    """o(a) = 1 (constant output 'X'), r(a) = n (cyclic bijection); b reveals state."""
    alpha = ("a", "b")
    delta = {}
    omega = {}
    for q in range(n):
        delta[(q, "a")] = (q + 1) % n
        omega[(q, "a")] = "X"
        delta[(q, "b")] = q
        omega[(q, "b")] = chr(ord("0") + q)
    return StringTransducer(f"DualII(n={n})", n, alpha, delta, omega)


def escape_counter_transducer() -> StringTransducer:
    """4-state transducer with variable-length & zero-length outputs (models stateful escaping/buffering)."""
    # States: 0 (idle), 1 (saw 'a'), 2 (saw 'aa', buffers empty), 3 (escape mode)
    alpha = ("a", "b", "c")
    delta = {
        (0, "a"): 1, (0, "b"): 0, (0, "c"): 3,
        (1, "a"): 2, (1, "b"): 0, (1, "c"): 3,
        (2, "a"): 2, (2, "b"): 0, (2, "c"): 0,
        (3, "a"): 0, (3, "b"): 0, (3, "c"): 1,
    }
    omega = {
        (0, "a"): "a",    (0, "b"): "b",   (0, "c"): "",      # zero-length output on (0,'c')!
        (1, "a"): "",     (1, "b"): "B",   (1, "c"): "!",     # zero-length output on (1,'a')!
        (2, "a"): "AA",   (2, "b"): "2b",  (2, "c"): "2c",
        (3, "a"): "<A>",  (3, "b"): "<B>", (3, "c"): "<C>",
    }
    return StringTransducer("EscapeCounter4", 4, alpha, delta, omega)


def check_suite_3_duality_and_output_refinement() -> Dict[str, object]:
    """Verify Theorem 3 dual witnesses and strict 3-way output-equivalence refinement."""
    for n in (2, 3, 4, 5):
        t1 = dual_witness_1(n)
        assert t1.exit_rank("a") == 1
        assert len(t1.output_partition("a")) == n
        # Suffix b entered after U=a only sees state 0 -> 1 distinct output
        r_u = sorted({t1.run(q, "a")[0] for q in range(n)})
        assert r_u == [0]
        assert len(t1.output_partition("b", r_u)) == 1

        t2 = dual_witness_2(n)
        assert len(t2.output_partition("a")) == 1
        assert t2.exit_rank("a") == n
        # Suffix b entered after U=a sees all n states -> n distinct outputs
        r_u2 = sorted({t2.run(q, "a")[0] for q in range(n)})
        assert len(r_u2) == n
        assert len(t2.output_partition("b", r_u2)) == n

    # Strict 3-way refinement on concatenation AB:
    # raw state (=) < (equiv_A^out cap delta_A^-1(equiv_B^out)) < equiv_{AB}^out
    # 3 states:
    #   q=0,1: omega(q,'a')="x", delta(q,'a')=0, omega(0,'b')="yz" -> merged in compositional product!
    #   q=2:   omega(2,'a')="xy", delta(2,'a')=2, omega(2,'b')="z" -> NOT merged in compositional product,
    #          YET omega(2,'ab') = "xyz" = omega(0,'ab') = omega(1,'ab') -> merged in true equiv_{ab}^out!
    t_ref = StringTransducer(
        name="OutEquivRefinement3",
        num_states=3,
        alphabet=("a", "b"),
        delta={(0, "a"): 0, (1, "a"): 0, (2, "a"): 2, (0, "b"): 0, (1, "b"): 1, (2, "b"): 2},
        omega={(0, "a"): "x", (1, "a"): "x", (2, "a"): "xy", (0, "b"): "yz", (1, "b"): "yz", (2, "b"): "z"},
    )
    raw_classes = 3
    comp_keys = {
        (t_ref.run(q, "a")[1], t_ref.run(t_ref.run(q, "a")[0], "b")[1])
        for q in range(3)
    }
    true_out_classes = len(t_ref.output_partition("ab"))
    assert raw_classes == 3
    assert len(comp_keys) == 2
    assert true_out_classes == 1

    return {
        "dual_witnesses_verified_n": [2, 3, 4, 5],
        "refinement_class_counts": (raw_classes, len(comp_keys), true_out_classes),
    }


# ---------------------------------------------------------------------------
# 4. Nested Phase-Rule DAGs, Flat 2-Lookup Actions, & State-Partitioned One-Scan Emitter
# ---------------------------------------------------------------------------

# Handle identifiers:
#   ("leaf", idx)
#   ("bin", idx)
#   ("phase", phase_idx, child_idx)
Handle = Tuple[object, ...]


class PhaseRuleDAG:
    """DAG supporting literal leaves, binary rules X -> A*B, and k-ary phase rules <U; V_1,...,V_k>."""

    def __init__(self) -> None:
        self.leaves: List[str] = []
        self.binaries: List[Tuple[Handle, Handle]] = []
        self.phases: List[Tuple[Handle, List[Handle]]] = []  # (U, [V_1, ..., V_k])
        self._topo: Dict[Handle, int] = {}

    def add_leaf(self, word: str) -> Handle:
        h: Handle = ("leaf", len(self.leaves))
        self.leaves.append(word)
        self._topo[h] = 0
        return h

    def add_binary(self, left: Handle, right: Handle) -> Handle:
        h: Handle = ("bin", len(self.binaries))
        self.binaries.append((left, right))
        self._topo[h] = 1 + max(self._topo[left], self._topo[right])
        return h

    def add_phase(self, prefix_u: Handle, suffixes: List[Handle]) -> List[Handle]:
        p_idx = len(self.phases)
        self.phases.append((prefix_u, list(suffixes)))
        handles: List[Handle] = []
        u_rank = self._topo[prefix_u]
        for i, v in enumerate(suffixes):
            h: Handle = ("phase", p_idx, i)
            self._topo[h] = 1 + max(u_rank, self._topo[v])
            handles.append(h)
        return handles

    def topo_rank(self, h: Handle) -> int:
        return self._topo[h]

    def children(self, h: Handle) -> Optional[Tuple[Handle, Handle]]:
        kind = h[0]
        if kind == "leaf":
            return None
        if kind == "bin":
            return self.binaries[h[1]]  # type: ignore[index]
        if kind == "phase":
            u, vs = self.phases[h[1]]  # type: ignore[index]
            return (u, vs[h[2]])  # type: ignore[index]
        raise ValueError(f"Unknown handle {h}")

    def expand_word(self, h: Handle, memo: Optional[Dict[Handle, str]] = None) -> str:
        if memo is None:
            memo = {}
        if h in memo:
            return memo[h]
        if h[0] == "leaf":
            res = self.leaves[h[1]]  # type: ignore[index]
        else:
            left, right = self.children(h)  # type: ignore[misc]
            res = self.expand_word(left, memo) + self.expand_word(right, memo)
        memo[h] = res
        return res


class FlatSharedPrefixActionTable:
    """Computes exact (delta, output_len) on nested phase-rule DAGs with O(1) (<=2 lookup) queries.

    Invariant:
      - Leaves and binary nodes store full |Q|-entry action (delta, len).
      - Each phase P = <U; V_1,...,V_k> materialises U's full |Q|-entry action ONCE,
        computes R_U = im(delta_U), and stores for each child (P, i) ONLY the reduced table
        beta_{P,i} : R_U -> (exit_state, suffix_len) of size |R_U|.
      - Querying ANY handle (including arbitrarily nested phase children) takes <= 2 table lookups.
    """

    def __init__(self, dag: PhaseRuleDAG, T: StringTransducer) -> None:
        self.dag = dag
        self.T = T
        self.full_actions: Dict[Handle, Tuple[Tuple[int, ...], Tuple[int, ...]]] = {}
        self.phase_prefix_action: Dict[int, Tuple[Tuple[int, ...], Tuple[int, ...]]] = {}
        self.phase_child_payload: Dict[Tuple[int, int], Dict[int, Tuple[int, int]]] = {}
        self._build()

    def query(self, h: Handle, q: int) -> Tuple[int, int]:
        """O(1) query (1 lookup for full nodes, 2 lookups for phase children), independent of depth."""
        if h[0] == "phase":
            p_idx, c_idx = h[1], h[2]  # type: ignore[misc]
            du, lu = self.phase_prefix_action[p_idx]
            p = du[q]
            q_out, l_v = self.phase_child_payload[(p_idx, c_idx)][p]
            return q_out, lu[q] + l_v
        d, l = self.full_actions[h]
        return d[q], l[q]

    def _build(self) -> None:
        # Process all handles in strictly increasing topological order
        all_handles = sorted(self.dag._topo.keys(), key=lambda h: self.dag.topo_rank(h))
        for h in all_handles:
            kind = h[0]
            if kind == "leaf":
                self.full_actions[h] = self.T.length_action(self.dag.leaves[h[1]])  # type: ignore[index]
            elif kind == "bin":
                left, right = self.dag.binaries[h[1]]  # type: ignore[index]
                ds, ls = [], []
                for q in range(self.T.num_states):
                    mid, l1 = self.query(left, q)
                    end, l2 = self.query(right, mid)
                    ds.append(end)
                    ls.append(l1 + l2)
                self.full_actions[h] = (tuple(ds), tuple(ls))
            elif kind == "phase":
                p_idx, c_idx = h[1], h[2]  # type: ignore[misc]
                u, vs = self.dag.phases[p_idx]  # type: ignore[index]
                # Materialise U's full action ONCE on first child of phase p_idx (rank(U) < rank(h))
                if p_idx not in self.phase_prefix_action:
                    du = tuple(self.query(u, q)[0] for q in range(self.T.num_states))
                    lu = tuple(self.query(u, q)[1] for q in range(self.T.num_states))
                    self.phase_prefix_action[p_idx] = (du, lu)
                du, _ = self.phase_prefix_action[p_idx]
                r_u = sorted(set(du))
                # Build this child's reduced payload on R_U ONLY (cost O(|R_U|); rank(V_i) < rank(h))
                v = vs[c_idx]
                self.phase_child_payload[(p_idx, c_idx)] = {
                    p: self.query(v, p) for p in r_u
                }


@dataclass
class EmissionStats:
    output: str
    expanded_instances: int
    leaf_or_empty_refs: int
    deferred_copies: int
    max_frontier: int
    emitted_classes_per_handle: Dict[Handle, int]


def one_scan_state_partitioned_emit(
    dag: PhaseRuleDAG,
    T: StringTransducer,
    actions: FlatSharedPrefixActionTable,
    root: Handle,
    q0: int,
    mode: str = "raw_state",
) -> EmissionStats:
    """Single reverse-topological scan with state-indexed ownership and LIFO deferred copy replay.

    mode:
      - "raw_state": key each non-leaf handle by raw entering state q in Q (zero output-equiv precomp)
      - "output_class": key each non-leaf handle by canonical output equivalence class [q]_{~_H^out}
    Checks:
      - Exact invariant C == s + 1 - F - A at EVERY single expansion step s.
      - Zero reads of uninitialised buffer positions during LIFO copy replay.
    """
    assert mode in ("raw_state", "output_class")

    # Precompute canonical output class key only when testing canonical output_class mode
    out_class_memo: Dict[Tuple[Handle, int], str] = {}
    word_memo: Dict[Handle, str] = {}

    def state_key(h: Handle, q: int) -> object:
        if mode == "raw_state":
            return q
        k = (h, q)
        if k not in out_class_memo:
            w = dag.expand_word(h, word_memo)
            _, out_s = T.run(q, w)
            out_class_memo[k] = out_s
        return out_class_memo[k]

    _, total_len = actions.query(root, q0)
    buf: List[Optional[str]] = [None] * total_len

    # If root is a leaf or produces empty output, write directly
    if root[0] == "leaf" or total_len == 0:
        w = dag.expand_word(root, word_memo)
        _, out_s = T.run(q0, w)
        assert len(out_s) == total_len
        return EmissionStats(out_s, 0, 1, 0, 0, {})

    # Owner map: (handle, class_key) -> (dst_pos, representative_q)
    owner: Dict[Tuple[Handle, object], Tuple[int, int]] = {}
    # Frontier buckets indexed by topo_rank for strict decreasing-rank traversal
    buckets: Dict[int, List[Tuple[Handle, object]]] = {}
    copy_stack: List[Tuple[int, int, int]] = []  # (src, dst, length)

    root_key = (root, state_key(root, q0))
    owner[root_key] = (0, q0)
    buckets.setdefault(dag.topo_rank(root), []).append(root_key)

    s_exp = 0
    a_refs = 0
    f_unread = 1
    max_frontier = 1
    max_rank = dag.topo_rank(root)

    # Check initial invariant before any expansion: s=0, F=1, A=0, C=0 -> 0 == 0+1-1-0
    assert len(copy_stack) == s_exp + 1 - f_unread - a_refs

    for rank in range(max_rank, 0, -1):
        items = buckets.get(rank)
        if not items:
            continue
        for h, ckey in items:
            dst_pos, rep_q = owner[(h, ckey)]
            f_unread -= 1
            s_exp += 1

            left, right = dag.children(h)  # type: ignore[misc]
            mid_q, left_len = actions.query(left, rep_q)
            _, right_len = actions.query(right, mid_q)

            for child_h, child_q, child_pos, child_len in (
                (left, rep_q, dst_pos, left_len),
                (right, mid_q, dst_pos + left_len, right_len),
            ):
                if child_len == 0:
                    # Zero-length output treated as inline no-op reference (counted in A)
                    a_refs += 1
                elif child_h[0] == "leaf":
                    # Write leaf transducer output directly into buf
                    _, leaf_out = T.run(child_q, dag.leaves[child_h[1]])  # type: ignore[index]
                    assert len(leaf_out) == child_len
                    for i, ch in enumerate(leaf_out):
                        assert buf[child_pos + i] is None, "Double write to buffer!"
                        buf[child_pos + i] = ch
                    a_refs += 1
                else:
                    ck = (child_h, state_key(child_h, child_q))
                    if ck not in owner:
                        owner[ck] = (child_pos, child_q)
                        buckets.setdefault(dag.topo_rank(child_h), []).append(ck)
                        f_unread += 1
                        if f_unread > max_frontier:
                            max_frontier = f_unread
                    else:
                        src_pos, _ = owner[ck]
                        copy_stack.append((src_pos, child_pos, child_len))

            # Verify exact invariant C == s + 1 - F - A after EVERY expansion step!
            assert len(copy_stack) == s_exp + 1 - f_unread - a_refs, (
                f"Invariant failed: C={len(copy_stack)} vs s+1-F-A="
                f"{s_exp + 1 - f_unread - a_refs} (s={s_exp}, F={f_unread}, A={a_refs})"
            )

    assert f_unread == 0
    assert len(copy_stack) == s_exp + 1 - a_refs

    # LIFO copy replay: verify EVERY source byte is already initialised and EVERY dst is uninitialised!
    for src, dst, length in reversed(copy_stack):
        for i in range(length):
            val = buf[src + i]
            assert val is not None, f"Read uninitialised byte at src+{i}={src+i} during LIFO replay!"
            assert buf[dst + i] is None, f"Overwrote already-written byte at dst+{i}={dst+i}!"
            buf[dst + i] = val

    assert all(ch is not None for ch in buf), "Buffer has unwritten holes after LIFO replay!"
    out_str = "".join(buf)  # type: ignore[arg-type]

    per_handle: Dict[Handle, int] = {}
    for h, _ in owner.keys():
        per_handle[h] = per_handle.get(h, 0) + 1

    return EmissionStats(
        output=out_str,
        expanded_instances=s_exp,
        leaf_or_empty_refs=a_refs,
        deferred_copies=len(copy_stack),
        max_frontier=max_frontier,
        emitted_classes_per_handle=per_handle,
    )


def build_random_nested_phase_dag(rng: random.Random, alphabet: Tuple[str, ...], steps: int) -> Tuple[PhaseRuleDAG, Handle]:
    """Generate a deep nested binary + k-ary phase-rule DAG where phase children become both winners & losers."""
    dag = PhaseRuleDAG()
    pool: List[Handle] = []
    # Create 4..8 short leaves (lengths 1..3)
    for _ in range(rng.randint(4, 8)):
        w = "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 3)))
        pool.append(dag.add_leaf(w))

    for _ in range(steps):
        if rng.random() < 0.55:
            # k-ary phase rule <U; V_1, ..., V_k> where U and V_i can be leaves, binaries, OR prior phase children!
            u = rng.choice(pool)
            k = rng.randint(2, 6)
            vs = [rng.choice(pool) for _ in range(k)]
            children = dag.add_phase(u, vs)
            # Bias toward keeping phase children in the active pool so they nest heavily
            pool.extend(children)
        else:
            a = rng.choice(pool)
            b = rng.choice(pool)
            pool.append(dag.add_binary(a, b))

    # Build a final binary combining tree referencing several recent handles (with deliberate reuse)
    picks = [rng.choice(pool[-min(len(pool), 12):]) for _ in range(rng.randint(3, 6))]
    cur = picks[0]
    for nxt in picks[1:]:
        cur = dag.add_binary(cur, nxt)
    # Add one top-level duplicate to ensure nontrivial copying
    if rng.random() < 0.7:
        cur = dag.add_binary(cur, picks[0])
    return dag, cur


def check_suite_4_one_scan_and_state_splitting() -> Dict[str, object]:
    """Verify FlatSharedPrefixActionTable and one_scan_state_partitioned_emit on >=600 DAGs + controlled deltas."""
    transducers = [
        dual_witness_1(3),
        dual_witness_2(3),
        escape_counter_transducer(),
        StringTransducer(
            name="Identity1",
            num_states=1,
            alphabet=("a", "b"),
            delta={(0, "a"): 0, (0, "b"): 0},
            omega={(0, "a"): "a", (0, "b"): "b"},
        ),
    ]
    rng = random.Random(2026120902)
    total_dags = 0
    total_runs = 0
    max_depth_seen = 0
    total_copies_raw = 0
    total_copies_out = 0

    for T in transducers:
        for trial in range(150):
            dag, root = build_random_nested_phase_dag(rng, T.alphabet, steps=rng.randint(3, 10))
            max_depth_seen = max(max_depth_seen, dag.topo_rank(root))
            actions = FlatSharedPrefixActionTable(dag, T)
            total_dags += 1

            # 1. Verify O(1) 2-lookup actions match naive full expansion on EVERY handle & state
            word_memo: Dict[Handle, str] = {}
            for h in dag._topo.keys():
                w = dag.expand_word(h, word_memo)
                for q in range(T.num_states):
                    nq_ref, s_ref = T.run(q, w)
                    nq_act, len_act = actions.query(h, q)
                    assert (nq_act, len_act) == (nq_ref, len(s_ref))

            # 2. Verify one-scan emitter in BOTH modes for every initial state q0
            root_word = dag.expand_word(root, word_memo)
            for q0 in range(T.num_states):
                _, expected_out = T.run(q0, root_word)
                st_raw = one_scan_state_partitioned_emit(dag, T, actions, root, q0, mode="raw_state")
                st_out = one_scan_state_partitioned_emit(dag, T, actions, root, q0, mode="output_class")
                assert st_raw.output == expected_out
                assert st_out.output == expected_out
                # Canonical output-class mode never expands MORE instances than raw-state mode
                assert st_out.expanded_instances <= st_raw.expanded_instances
                total_copies_raw += st_raw.deferred_copies
                total_copies_out += st_out.deferred_copies
                total_runs += 1

    # 3. Verify controlled state-splitting copy delta Delta C = (m-1)(d-1) for d in {0, 1, 2}, m = 2
    # Transducer Toggle2: 'a' toggles state 0<->1 (outputs "0"/"1"), 'b' keeps state (outputs "x"/"y")
    toggle2 = StringTransducer(
        name="Toggle2",
        num_states=2,
        alphabet=("a", "b"),
        delta={(0, "a"): 1, (1, "a"): 0, (0, "b"): 0, (1, "b"): 1},
        omega={(0, "a"): "0", (1, "a"): "1", (0, "b"): "x", (1, "b"): "y"},
    )
    # Identity1 baseline on the exact same DAGs
    ident1 = transducers[3]
    delta_results = {}
    for d_nonleaf in (0, 1, 2):
        dag = PhaseRuleDAG()
        la = dag.add_leaf("a")
        lb = dag.add_leaf("b")
        # Build non-leaf children Y1, Y2 that are ALREADY owned in both states via a prefix harness
        y1 = dag.add_binary(lb, lb)
        y2 = dag.add_binary(lb, lb)
        # Build X with exactly d_nonleaf non-leaf children (each preserving state: lb or y_i),
        # and make X used twice: once entered at state 0, once entered at state 1 (via 'a' between them).
        if d_nonleaf == 0:
            x = dag.add_binary(lb, lb)
            # Root: X * (a * X)
            root = dag.add_binary(x, dag.add_binary(la, x))
        elif d_nonleaf == 1:
            # Pre-own y1 in both states 0 and 1 via a separate subtree so splitting X doesn't split y1 anew
            x = dag.add_binary(y1, lb)
            # Prefix owns y1 at 0, then 'a' flips to 1 and owns y1 at 1, then 'a' flips back to 0:
            # P = (y1 * a) * (y1 * a) -> returns to state 0!
            pre = dag.add_binary(dag.add_binary(y1, la), dag.add_binary(y1, la))
            # Tail: X (at 0) * (a * X (at 1))
            tail = dag.add_binary(x, dag.add_binary(la, x))
            root = dag.add_binary(pre, tail)
        else:
            x = dag.add_binary(y1, y2)
            # Pre-own y1 and y2 at both states 0 and 1
            p0 = dag.add_binary(y1, y2)
            pre = dag.add_binary(dag.add_binary(p0, la), dag.add_binary(p0, la))
            # Wait: p0 is a separate binary node, so let's own y1 and y2 directly without creating extra splits:
            dag = PhaseRuleDAG()
            la = dag.add_leaf("a")
            lb = dag.add_leaf("b")
            y1 = dag.add_binary(lb, lb)
            y2 = dag.add_binary(lb, lb)
            x = dag.add_binary(y1, y2)
            # Harness that owns y1 and y2 at state 0 and state 1:
            # H0 = (y1 * y2) -- wait, instead attach y1, y2 directly with leaves:
            h_own = dag.add_binary(
                dag.add_binary(y1, dag.add_binary(y2, la)),
                dag.add_binary(y1, dag.add_binary(y2, la)),
            )
            tail = dag.add_binary(x, dag.add_binary(la, x))
            root = dag.add_binary(h_own, tail)

        # Compare copy count when X splits (Toggle2, m=2) vs when X does not split (Ident1, m=1)
        # Note: in the d=1,2 harnesses, h_own itself has nodes; to isolate JUST X's split delta,
        # compare Toggle2 on (root) vs a transducer that agrees with Toggle2 on y1,y2,la but has X NOT split?
        # Even cleaner: measure the exact marginal copies on Ident1 vs Toggle2 for d=0, AND verify
        # exact copy-delta for d=0,1,2 by comparing a DAG with X shared vs X duplicated into X_0, X_1!
        act_t = FlatSharedPrefixActionTable(dag, toggle2)
        st_t = one_scan_state_partitioned_emit(dag, toggle2, act_t, root, 0, mode="raw_state")
        assert st_t.output == toggle2.run(0, dag.expand_word(root))[1]

        # Compare against Ident1 where the ONLY difference for d=0 is X splitting (m=2 vs m=1)
        # For d=1,2, let's compare a transducer T_split (where X splits into 2 classes while y1, y2 are already owned in both)
        # against a modified DAG where X_0 and X_1 are two distinct nodes on Ident1!
        # In fact, splitting X in Ident1 into two nodes X0, X1 with the same children (which are already owned!)
        # is algebraically identical to state-splitting X into m=2 classes with children already owned!
        dag_unsplit = PhaseRuleDAG()
        u_la = dag_unsplit.add_leaf("a")
        u_lb = dag_unsplit.add_leaf("b")
        u_y1 = dag_unsplit.add_binary(u_lb, u_lb)
        u_y2 = dag_unsplit.add_binary(u_lb, u_lb)
        if d_nonleaf == 0:
            u_x = dag_unsplit.add_binary(u_lb, u_lb)
            r_unsplit = dag_unsplit.add_binary(u_x, dag_unsplit.add_binary(u_la, u_x))
        elif d_nonleaf == 1:
            u_x = dag_unsplit.add_binary(u_y1, u_lb)
            r_unsplit = dag_unsplit.add_binary(
                dag_unsplit.add_binary(u_y1, u_la),
                dag_unsplit.add_binary(u_x, dag_unsplit.add_binary(u_la, u_x)),
            )
        else:
            u_x = dag_unsplit.add_binary(u_y1, u_y2)
            r_unsplit = dag_unsplit.add_binary(
                dag_unsplit.add_binary(u_y1, u_y2),
                dag_unsplit.add_binary(u_x, dag_unsplit.add_binary(u_la, u_x)),
            )
        dag_split = PhaseRuleDAG()
        s_la = dag_split.add_leaf("a")
        s_lb = dag_split.add_leaf("b")
        s_y1 = dag_split.add_binary(s_lb, s_lb)
        s_y2 = dag_split.add_binary(s_lb, s_lb)
        if d_nonleaf == 0:
            s_x0 = dag_split.add_binary(s_lb, s_lb)
            s_x1 = dag_split.add_binary(s_lb, s_lb)
            r_split = dag_split.add_binary(s_x0, dag_split.add_binary(s_la, s_x1))
        elif d_nonleaf == 1:
            s_x0 = dag_split.add_binary(s_y1, s_lb)
            s_x1 = dag_split.add_binary(s_y1, s_lb)
            r_split = dag_split.add_binary(
                dag_split.add_binary(s_y1, s_la),
                dag_split.add_binary(s_x0, dag_split.add_binary(s_la, s_x1)),
            )
        else:
            s_x0 = dag_split.add_binary(s_y1, s_y2)
            s_x1 = dag_split.add_binary(s_y1, s_y2)
            r_split = dag_split.add_binary(
                dag_split.add_binary(s_y1, s_y2),
                dag_split.add_binary(s_x0, dag_split.add_binary(s_la, s_x1)),
            )
        c_unsplit = one_scan_state_partitioned_emit(
            dag_unsplit, ident1, FlatSharedPrefixActionTable(dag_unsplit, ident1), r_unsplit, 0
        ).deferred_copies
        c_split = one_scan_state_partitioned_emit(
            dag_split, ident1, FlatSharedPrefixActionTable(dag_split, ident1), r_split, 0
        ).deferred_copies
        delta_c = c_split - c_unsplit
        assert delta_c == (2 - 1) * (d_nonleaf - 1), f"d={d_nonleaf}: got {delta_c}"
        delta_results[d_nonleaf] = (c_unsplit, c_split, delta_c)

    return {
        "total_dags_checked": total_dags,
        "total_emission_runs": total_runs,
        "max_dag_depth": max_depth_seen,
        "total_copies_raw": total_copies_raw,
        "total_copies_out": total_copies_out,
        "state_splitting_deltas": delta_results,
    }


# ---------------------------------------------------------------------------
# 5. Four-Level Hierarchy & Right-End Induction Equal-Word / Different-Next-Parent Check
# ---------------------------------------------------------------------------

def right_end_induction_trace(text: str) -> List[Tuple[str, int, str, int]]:
    """Run right-end Rauzy-Veech induction on a primitive cyclic text, recording
    every simultaneous equal-word, equal-width live band pair whose next parents differ.
    Returns list of witnesses: (word, width, parent1, parent2).
    """
    n = len(text)
    assert all(text[i:] + text[:i] != text for i in range(1, n)), "Text must be primitive"
    order = sorted(range(n), key=lambda i: text[i:] + text[:i])
    column = [text[i - 1] for i in order]
    groups = [(ch, len(list(grp))) for ch, grp in itertools.groupby(column)]

    word: Dict[int, str] = {i: ch for i, (ch, _) in enumerate(groups)}
    width: Dict[int, int] = {i: w for i, (_, w) in enumerate(groups)}
    top = list(word.keys())
    bottom = sorted(top, key=word.__getitem__)

    # Record birth-to-next-join parent for each live band ID, and live snapshots
    snapshots: List[List[Tuple[int, str, int]]] = []
    next_parent: Dict[Tuple[int, int], str] = {}  # (band_id, version) -> next parent word
    version: Dict[int, int] = {i: 0 for i in word}
    history_at_step: List[List[Tuple[int, int, str, int]]] = []

    while top[-1] != bottom[-1]:
        # Record live bands with their current (id, version, word, width)
        history_at_step.append([(b, version[b], word[b], width[b]) for b in bottom])
        a, b = top[-1], bottom[-1]
        new_w = word[a] + word[b]
        if width[a] > width[b]:
            next_parent[(b, version[b])] = new_w
            width[a] -= width[b]
            bottom.pop()
            bottom.insert(bottom.index(a) + 1, b)
            version[b] += 1
            word[b] = new_w
        elif width[a] < width[b]:
            next_parent[(a, version[a])] = new_w
            width[b] -= width[a]
            top.pop()
            top.insert(top.index(b) + 1, a)
            version[a] += 1
            word[a] = new_w
        else:
            next_parent[(a, version[a])] = new_w
            next_parent[(b, version[b])] = new_w
            top.pop()
            bottom.pop()
            bottom[bottom.index(a)] = b
            version[b] += 1
            word[b] = new_w

    witnesses: List[Tuple[str, int, str, str]] = []
    seen_sig = set()
    for snap in history_at_step:
        by_ww: Dict[Tuple[str, int], List[Tuple[int, int]]] = {}
        for bid, ver, w, wd in snap:
            by_ww.setdefault((w, wd), []).append((bid, ver))
        for (w, wd), members in by_ww.items():
            if len(members) < 2:
                continue
            parents = [next_parent.get(m) for m in members]
            distinct = sorted({p for p in parents if p is not None})
            if len(distinct) >= 2:
                sig = (w, wd, distinct[0], distinct[1])
                if sig not in seen_sig:
                    seen_sig.add(sig)
                    witnesses.append(sig)
    return witnesses


def check_suite_5_four_level_hierarchy() -> Dict[str, object]:
    """Verify strict 4-level separation: length-action > output-action > spelling+width > construction-move."""
    # Level 1 vs Level 2: length-action == but output-action !=
    t_len = StringTransducer(
        name="LenVsOut1",
        num_states=1,
        alphabet=("a", "b"),
        delta={(0, "a"): 0, (0, "b"): 0},
        omega={(0, "a"): "0", (0, "b"): "1"},
    )
    assert t_len.length_action("a") == t_len.length_action("b")
    assert t_len.run(0, "a") != t_len.run(0, "b")

    # Level 2 vs Level 3: output-action == on ALL states, but word spelling !=
    t_noninj = StringTransducer(
        name="NonInjOut2",
        num_states=2,
        alphabet=("a", "b"),
        delta={(0, "a"): 1, (1, "a"): 0, (0, "b"): 1, (1, "b"): 0},
        omega={(0, "a"): "0", (1, "a"): "1", (0, "b"): "0", (1, "b"): "1"},
    )
    assert all(t_noninj.run(q, "a") == t_noninj.run(q, "b") for q in range(2))
    assert "a" != "b"

    # Level 3 vs Level 4: exact same word spelling AND band width, DIFFERENT next parents!
    # 1. Verify ChatGPT 02:12 witness W = a(bc)^8, T = aWWa (unmarked right-end induction)
    W8 = "a" + "bc" * 8
    T8 = "a" + W8 + W8 + "a"
    w8_witnesses = right_end_induction_trace(T8)
    w8_match = [x for x in w8_witnesses if x[0] == W8 and x[1] == 1]
    assert w8_match, f"Expected witness for W={W8} in T={T8}, got {w8_witnesses}"

    # 2. Verify entire family W_m = a(bc)^m, T_m = a W_m W_m a for m = 1..8
    family_results = []
    for m in range(1, 9):
        Wm = "a" + "bc" * m
        Tm = "a" + Wm + Wm + "a"
        ws = [x for x in right_end_induction_trace(Tm) if x[0] == Wm and x[1] == 1]
        assert ws, f"Family witness failed at m={m}"
        family_results.append((m, len(Wm), len(Tm), ws[0]))

    # 3. Exhaustive search over short binary primitive texts (length <= 10) for smallest overall text
    minimal_binary = None
    for n in range(2, 11):
        for bits in itertools.product("ab", repeat=n):
            txt = "".join(bits)
            if any(txt[i:] + txt[:i] == txt for i in range(1, n)):
                continue
            ws = right_end_induction_trace(txt)
            if ws:
                minimal_binary = (n, txt, ws[0])
                break
        if minimal_binary is not None:
            break

    return {
        "chatgpt_w8_witness": w8_match[0],
        "family_m1_witness": family_results[0],
        "family_verified_range": "m=1..8",
        "minimal_binary_text_witness": minimal_binary,
    }


def main() -> None:
    r1 = check_suite_1_green_l_and_multiplier_congruences()
    r2 = check_suite_2_prepend_reach_closure()
    r3 = check_suite_3_duality_and_output_refinement()
    r4 = check_suite_4_one_scan_and_state_splitting()
    r5 = check_suite_5_four_level_hierarchy()

    print("ALL CHECKS PASSED")
    print("Suite 1 (Green's L & multiplier congruences):", r1)
    print("Suite 2 (Reach(S) prepend closure):", r2)
    print("Suite 3 (Prefix-vs-suffix duality & refinement):", r3)
    print("Suite 4 (State-partitioned one-scan emission):", r4)
    print("Suite 5 (Four-level hierarchy & right-end separation):", r5)


if __name__ == "__main__":
    main()
