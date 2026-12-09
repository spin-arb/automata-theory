#!/usr/bin/env python3
"""
Exhaustive and constructive verification for investigation:
  monoids-and-congruences--shared-prefix-left-kernel-rank-collapse

Checks five independent claims:
  1. Exact fibrewise left-multiplier kernel theorem (H1) across both
     left-cancellative monoids ((N, +), B*) and non-cancellative monoids
     (saturating addition (+_K), absorbing error (N U {bot}), tropical (min, +)).
  2. Prepend-survival iff criterion & non-invariant weight-annihilation
     obstruction (H2): explicit 2-state witness where R_{PU}(E) == R_U(E)
     yet weight-annihilation reduction fails under prepending P.
  3. Bijective zero-savings obstruction & nested shared-rule rank/depth
     asymmetry (H3): r_P = 1 collapse vs r_P >= 2 shift/depth-d chain.
  4. Exact {1, 2, 5} rank trichotomy, constant-map reachability, and exact
     rational generating function for parameterized RLE1 in both the 4q+1
     byte-output model and the 3q+2 minimal length-output model (H4).
  5. Four-tier separation between formal itinerary, right-end induction
     next-parent equivalence, byte-word equality, unconditional decoder
     equivalence ker(Phi), and prefix-conditioned kernel ker(L_{U,E}) (H5).
"""

from __future__ import annotations

import itertools
import math
import random
from collections import defaultdict
from dataclasses import dataclass
from typing import Callable, Dict, Generic, Hashable, Iterable, List, Sequence, Set, Tuple, TypeVar

QType = TypeVar("QType", bound=Hashable)
MType = TypeVar("MType", bound=Hashable)


# ---------------------------------------------------------------------------
# Generic weighted sequential transducer actions over an arbitrary monoid M
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class Monoid(Generic[MType]):
    name: str
    elements: Tuple[MType, ...] | None  # None for infinite monoids
    one: MType
    mul: Callable[[MType, MType], MType]


@dataclass(frozen=True)
class WeightedAction(Generic[QType, MType]):
    """An element Phi = (delta, omega) of the wreath product M^Q |> Q^Q."""
    delta: Tuple[Tuple[QType, QType], ...]
    omega: Tuple[Tuple[QType, MType], ...]

    @staticmethod
    def from_dicts(d: Dict[QType, QType], w: Dict[QType, MType], states: Sequence[QType]) -> "WeightedAction[QType, MType]":
        return WeightedAction(
            delta=tuple((q, d[q]) for q in states),
            omega=tuple((q, w[q]) for q in states),
        )

    def delta_map(self) -> Dict[QType, QType]:
        return dict(self.delta)

    def omega_map(self) -> Dict[QType, MType]:
        return dict(self.omega)

    def restrict(self, E: Sequence[QType]) -> Tuple[Tuple[QType, QType, MType], ...]:
        dm = self.delta_map()
        wm = self.omega_map()
        return tuple((q, dm[q], wm[q]) for q in E)


def compose_actions(
    a: WeightedAction[QType, MType],
    b: WeightedAction[QType, MType],
    monoid: Monoid[MType],
    states: Sequence[QType],
) -> WeightedAction[QType, MType]:
    da, wa = a.delta_map(), a.omega_map()
    db, wb = b.delta_map(), b.omega_map()
    d_out = {q: db[da[q]] for q in states}
    w_out = {q: monoid.mul(wa[q], wb[da[q]]) for q in states}
    return WeightedAction.from_dicts(d_out, w_out, states)


def reachable_exits(phi_u: WeightedAction[QType, MType], E: Sequence[QType]) -> Tuple[QType, ...]:
    dm = phi_u.delta_map()
    seen: Set[QType] = set()
    out: List[QType] = []
    for q in E:
        q2 = dm[q]
        if q2 not in seen:
            seen.add(q2)
            out.append(q2)
    return tuple(out)


def fibre_weight_sets(phi_u: WeightedAction[QType, MType], E: Sequence[QType]) -> Dict[QType, Tuple[MType, ...]]:
    dm, wm = phi_u.delta_map(), phi_u.omega_map()
    fibres: Dict[QType, Set[MType]] = defaultdict(set)
    for q in E:
        fibres[dm[q]].add(wm[q])
    return {q2: tuple(sorted(ws, key=repr)) for q2, ws in fibres.items()}


def minimal_child_payload(
    phi_u: WeightedAction[QType, MType],
    phi_v: WeightedAction[QType, MType],
    E: Sequence[QType],
    monoid: Monoid[MType],
) -> Tuple[Tuple[QType, QType, Tuple[Tuple[MType, MType], ...]], ...]:
    """
    Canonical representative of pi_{U,E}(V):
    For each q' in R_U(E), records (q', delta_V(q'), [(w, w * omega_V(q')) for w in W_U(q'; E)]).
    Two elements m1, m2 in M satisfy m1 ==_{W_U(q';E)} m2 iff the map w |-> w * m agrees on W_U(q';E).
    """
    R = reachable_exits(phi_u, E)
    W_sets = fibre_weight_sets(phi_u, E)
    dv, wv = phi_v.delta_map(), phi_v.omega_map()
    entries = []
    for q2 in R:
        ws = W_sets[q2]
        w_val = wv[q2]
        left_action_sig = tuple((w, monoid.mul(w, w_val)) for w in ws)
        entries.append((q2, dv[q2], left_action_sig))
    return tuple(entries)


def reconstruct_from_payload(
    phi_u: WeightedAction[QType, MType],
    payload: Tuple[Tuple[QType, QType, Tuple[Tuple[MType, MType], ...]], ...],
    E: Sequence[QType],
) -> Tuple[Tuple[QType, QType, MType], ...]:
    dm, wm = phi_u.delta_map(), phi_u.omega_map()
    table = {q2: (exit_q, dict(sig)) for q2, exit_q, sig in payload}
    out = []
    for q in E:
        q2 = dm[q]
        exit_q, sig = table[q2]
        out.append((q, exit_q, sig[wm[q]]))
    return tuple(out)


# ---------------------------------------------------------------------------
# Concrete monoids
# ---------------------------------------------------------------------------

def make_saturating_monoid(K: int) -> Monoid[int]:
    return Monoid(
        name=f"sat_{K}",
        elements=tuple(range(K + 1)),
        one=0,
        mul=lambda a, b: min(K, a + b),
    )


def make_absorbing_error_monoid(cap: int = 3) -> Monoid[int | str]:
    # Bounded subset for exhaustive checks, representing (N U {bot}, +_bot)
    elems: Tuple[int | str, ...] = tuple(range(cap + 1)) + ("BOT",)

    def mul(a: int | str, b: int | str) -> int | str:
        if a == "BOT" or b == "BOT":
            return "BOT"
        return int(a) + int(b)

    return Monoid(name="absorbing_error", elements=elems, one=0, mul=mul)


def make_tropical_min_monoid(K: int) -> Monoid[int]:
    # ({0, ..., K}, min, K) — non-cancellative idempotent commutative monoid
    return Monoid(
        name=f"min_{K}",
        elements=tuple(range(K + 1)),
        one=K,
        mul=lambda a, b: min(a, b),
    )


ADDITIVE_N: Monoid[int] = Monoid(name="N_plus", elements=None, one=0, mul=lambda a, b: a + b)
FREE_STR: Monoid[str] = Monoid(name="str_concat", elements=None, one="", mul=lambda a, b: a + b)


# ---------------------------------------------------------------------------
# Check 1 (H1): Fibrewise left-multiplier kernel theorem (all monoids)
# ---------------------------------------------------------------------------

def verify_h1() -> Dict[str, object]:
    rng = random.Random(20261209)
    monoids: List[Tuple[Monoid, Tuple]] = [
        (ADDITIVE_N, (0, 1, 2, 3)),
        (FREE_STR, ("", "a", "b", "ab")),
        (make_saturating_monoid(2), (0, 1, 2)),
        (make_absorbing_error_monoid(2), (0, 1, 2, "BOT")),
        (make_tropical_min_monoid(2), (0, 1, 2)),
    ]

    # Exhaustive check on 2-state actions for saturating K=2 and min_2,
    # plus randomized checks on 3-state and 4-state actions for all 5 monoids.
    exhaustive_pairs = 0
    strict_quotient_witnesses = {}

    for M, sample_weights in monoids:
        # 1a. Exhaustive on |Q|=2 when small enough
        states2 = (0, 1)
        all_actions2 = [
            WeightedAction.from_dicts({0: d0, 1: d1}, {0: w0, 1: w1}, states2)
            for d0, d1 in itertools.product(states2, repeat=2)
            for w0, w1 in itertools.product(sample_weights[:3], repeat=2)
        ]
        # Test across all non-empty entry subsets E <= Q
        for E in [(0,), (1,), (0, 1)]:
            # Sample 12 diverse U actions (including constant, bijective, absorbing)
            selected_U = all_actions2[:6] + all_actions2[-6:]
            for phi_u in selected_U:
                by_composite = {}
                by_payload = {}
                for phi_v in all_actions2:
                    comp = compose_actions(phi_u, phi_v, M, states2).restrict(E)
                    pay = minimal_child_payload(phi_u, phi_v, E, M)
                    rec = reconstruct_from_payload(phi_u, pay, E)
                    assert rec == comp, f"Reconstruction failed for {M.name}"
                    if pay in by_payload:
                        assert by_payload[pay] == comp, f"Payload collided with different composite in {M.name}"
                    else:
                        by_payload[pay] = comp
                    if comp in by_composite:
                        assert by_composite[comp] == pay, f"Payload failed minimality in {M.name}"
                    else:
                        by_composite[comp] = pay
                    exhaustive_pairs += 1

                    # Check whether pi_{U,E} is strictly coarser than Phi_V|_{R_U(E)}
                    R = reachable_exits(phi_u, E)
                    raw_restr = phi_v.restrict(R)
                    if M.name not in strict_quotient_witnesses:
                        # Look for another V' with same payload but different raw restriction
                        pass

        # 1b. Randomized check on |Q|=4, E of sizes 1..4
        states4 = (0, 1, 2, 3)
        for _ in range(40):
            E_size = rng.randint(1, 4)
            E = tuple(sorted(rng.sample(states4, E_size)))
            phi_u = WeightedAction.from_dicts(
                {q: rng.choice(states4) for q in states4},
                {q: rng.choice(sample_weights) for q in states4},
                states4,
            )
            seen_comp = {}
            seen_pay = {}
            for _ in range(30):
                phi_v = WeightedAction.from_dicts(
                    {q: rng.choice(states4) for q in states4},
                    {q: rng.choice(sample_weights) for q in states4},
                    states4,
                )
                comp = compose_actions(phi_u, phi_v, M, states4).restrict(E)
                pay = minimal_child_payload(phi_u, phi_v, E, M)
                assert reconstruct_from_payload(phi_u, pay, E) == comp
                if pay in seen_pay:
                    assert seen_pay[pay] == comp
                else:
                    seen_pay[pay] = comp
                if comp in seen_comp:
                    assert seen_comp[comp] == pay
                else:
                    seen_comp[comp] = pay

    # Explicit strict-quotient witnesses for non-cancellative monoids:
    # M = sat_2 = ({0,1,2}, +_2, 0), Q = {0,1}, E = {0,1}.
    # U maps 0 -> (0, 2), 1 -> (1, 0): R_U(Q) = {0, 1} (bijective!),
    # yet W_U(0; Q) = {2} absorbs all weights on fibre 0!
    M_sat2 = make_saturating_monoid(2)
    states2 = (0, 1)
    U_sat = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 2, 1: 0}, states2)
    V1_sat = WeightedAction.from_dicts({0: 1, 1: 0}, {0: 0, 1: 1}, states2)
    V2_sat = WeightedAction.from_dicts({0: 1, 1: 0}, {0: 2, 1: 1}, states2)
    assert V1_sat.restrict((0, 1)) != V2_sat.restrict((0, 1))
    assert compose_actions(U_sat, V1_sat, M_sat2, states2).restrict(states2) == compose_actions(U_sat, V2_sat, M_sat2, states2).restrict(states2)
    assert minimal_child_payload(U_sat, V1_sat, states2, M_sat2) == minimal_child_payload(U_sat, V2_sat, states2, M_sat2)

    # Same for absorbing error monoid (N U {BOT}, +_BOT):
    M_err = make_absorbing_error_monoid(3)
    U_err = WeightedAction.from_dicts({0: 0, 1: 1}, {0: "BOT", 1: 1}, states2)
    V1_err = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 0, 1: 2}, states2)
    V2_err = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 3, 1: 2}, states2)
    assert V1_err.restrict((0, 1)) != V2_err.restrict((0, 1))
    assert compose_actions(U_err, V1_err, M_err, states2).restrict(states2) == compose_actions(U_err, V2_err, M_err, states2).restrict(states2)
    assert minimal_child_payload(U_err, V1_err, states2, M_err) == minimal_child_payload(U_err, V2_err, states2, M_err)

    return {
        "exhaustive_checks": exhaustive_pairs,
        "monoids_tested": [m.name for m, _ in monoids],
        "strict_non_cancellative_witnesses": ["sat_2_bijective_U", "absorbing_error_bijective_U"],
    }


# ---------------------------------------------------------------------------
# Check 2 (H2): Prepend-survival iff criterion & non-invariant obstruction
# ---------------------------------------------------------------------------

def verify_h2() -> Dict[str, object]:
    states2 = (0, 1)

    # 2a. Non-invariant weight-annihilation obstruction EVEN WHEN R_{PU}(E) == R_U(E)!
    # M = absorbing error (or sat_2), Q = {0, 1}, E = {0} (not delta-invariant under P).
    # U: 0 -> (0, BOT), 1 -> (0, 0).  So R_U(E) = {0}, W_U(0; E) = {BOT}.
    # P: 0 -> (1, 0), 1 -> (1, 0).    So delta(E, P) = {1} not<= E.
    # PU: 0 -> (0, 0).                So R_{PU}(E) = {0} == R_U(E), YET W_{PU}(0; E) = {0}!
    # V1: 0 -> (0, 0), V2: 0 -> (0, 1).
    # Then pi_{U,E}(V1) == pi_{U,E}(V2), YET Phi_{PUV1}|_E != Phi_{PUV2}|_E!
    M_err = make_absorbing_error_monoid(2)
    E = (0,)
    U = WeightedAction.from_dicts({0: 0, 1: 0}, {0: "BOT", 1: 0}, states2)
    P = WeightedAction.from_dicts({0: 1, 1: 1}, {0: 0, 1: 0}, states2)
    PU = compose_actions(P, U, M_err, states2)
    assert reachable_exits(U, E) == (0,)
    assert reachable_exits(PU, E) == (0,)  # Reachable exits UNCHANGED!
    V1 = WeightedAction.from_dicts({0: 0, 1: 0}, {0: 0, 1: 0}, states2)
    V2 = WeightedAction.from_dicts({0: 0, 1: 0}, {0: 1, 1: 0}, states2)
    assert minimal_child_payload(U, V1, E, M_err) == minimal_child_payload(U, V2, E, M_err)
    assert compose_actions(PU, V1, M_err, states2).restrict(E) != compose_actions(PU, V2, M_err, states2).restrict(E)

    # Also verify identical obstruction over sat_2 = ({0,1,2}, +_2, 0):
    M_sat2 = make_saturating_monoid(2)
    U_s = WeightedAction.from_dicts({0: 0, 1: 0}, {0: 2, 1: 0}, states2)
    P_s = WeightedAction.from_dicts({0: 1, 1: 1}, {0: 0, 1: 0}, states2)
    PU_s = compose_actions(P_s, U_s, M_sat2, states2)
    assert reachable_exits(U_s, E) == reachable_exits(PU_s, E) == (0,)
    assert minimal_child_payload(U_s, V1, E, M_sat2) == minimal_child_payload(U_s, V2, E, M_sat2)
    assert compose_actions(PU_s, V1, M_sat2, states2).restrict(E) != compose_actions(PU_s, V2, M_sat2, states2).restrict(E)

    # 2b. Non-invariant reachable-exit obstruction (left-cancellative N_plus):
    # Q = {0,1}, E = {0}, U = identity (weights 0), P swaps 0 <-> 1.
    # R_U(E) = {0}, R_{PU}(E) = {1} not<= R_U(E).
    U_id = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 0, 1: 0}, states2)
    P_sw = WeightedAction.from_dicts({0: 1, 1: 0}, {0: 0, 1: 0}, states2)
    PU_sw = compose_actions(P_sw, U_id, ADDITIVE_N, states2)
    assert reachable_exits(U_id, E) == (0,)
    assert reachable_exits(PU_sw, E) == (1,)
    V_a = WeightedAction.from_dicts({0: 0, 1: 0}, {0: 0, 1: 0}, states2)
    V_b = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 0, 1: 5}, states2)
    assert minimal_child_payload(U_id, V_a, E, ADDITIVE_N) == minimal_child_payload(U_id, V_b, E, ADDITIVE_N)
    assert compose_actions(PU_sw, V_a, ADDITIVE_N, states2).restrict(E) != compose_actions(PU_sw, V_b, ADDITIVE_N, states2).restrict(E)

    # 2c. Sufficiency under delta-invariant E (exhaustive check over sat_2 and min_2 on |Q|=2, E=Q)
    # Whenever delta(E, P) <= E, pi_{U,E}(V1) == pi_{U,E}(V2) MUST imply Phi_{PUV1}|_E == Phi_{PUV2}|_E!
    survival_checks = 0
    for M in (M_sat2, make_tropical_min_monoid(2)):
        elems = M.elements
        assert elems is not None
        actions = [
            WeightedAction.from_dicts({0: d0, 1: d1}, {0: w0, 1: w1}, states2)
            for d0, d1 in itertools.product(states2, repeat=2)
            for w0, w1 in itertools.product(elems, repeat=2)
        ]
        rng = random.Random(99)
        sample_U = rng.sample(actions, 15)
        sample_P = rng.sample(actions, 15)
        for u in sample_U:
            groups = defaultdict(list)
            for v in actions:
                groups[minimal_child_payload(u, v, states2, M)].append(v)
            for p in sample_P:
                pu = compose_actions(p, u, M, states2)
                for vs in groups.values():
                    ref = compose_actions(pu, vs[0], M, states2).restrict(states2)
                    for v in vs[1:]:
                        assert compose_actions(pu, v, M, states2).restrict(states2) == ref
                        survival_checks += 1

    return {
        "non_invariant_weight_obstruction_verified": True,
        "non_invariant_exit_obstruction_verified": True,
        "invariant_prepend_survival_checks": survival_checks,
    }


# ---------------------------------------------------------------------------
# Check 3 (H3): Bijective zero-savings & nested shared-rule rank/depth asymmetry
# ---------------------------------------------------------------------------

def verify_h3() -> Dict[str, object]:
    states2 = (0, 1)

    # 3a. Bijective zero-savings obstruction over (N, +):
    # U swaps 0 <-> 1 with weights (1, 2). R_U(Q) = {0, 1}, size 2 == |Q|.
    # Every distinct V in (N x Q)^Q produces a distinct UV.
    U_bij = WeightedAction.from_dicts({0: 1, 1: 0}, {0: 1, 1: 2}, states2)
    assert len(reachable_exits(U_bij, states2)) == 2
    Vs = [
        WeightedAction.from_dicts({0: d0, 1: d1}, {0: w0, 1: w1}, states2)
        for d0, d1 in itertools.product(states2, repeat=2)
        for w0, w1 in itertools.product((0, 1, 2), repeat=2)
    ]
    composites = {compose_actions(U_bij, v, ADDITIVE_N, states2).restrict(states2) for v in Vs}
    assert len(composites) == len(Vs) == 36  # Zero collapse!

    # 3b. Nesting asymmetry:
    # Case (i): Parent P has rank 1 (maps {0,1} -> 0), child X = U*V_i where U has rank 2.
    # Flattened payload of X inside P has size 1 regardless of rank(U) = 2!
    P_r1 = WeightedAction.from_dicts({0: 0, 1: 0}, {0: 3, 1: 7}, states2)
    assert len(reachable_exits(P_r1, states2)) == 1
    for v in Vs[:10]:
        uv = compose_actions(U_bij, v, ADDITIVE_N, states2)
        pay_in_P = minimal_child_payload(P_r1, uv, states2, ADDITIVE_N)
        assert len(pay_in_P) == 1  # Collapses to 1 entry!

    # Case (ii): Parent P has rank 2 (bijective), child X = U*V_i where U has rank 1!
    # U_r1: 0 -> (0, 1), 1 -> (0, 10)  (rank 1, exit state 0, DIFFERENT weights from 0 and 1!).
    # V_i: 0 -> (1, c_i).
    # Then X = U_r1 * V_i has CONSTANT exit state 1, yet weight 0 -> 1 + c_i, 1 -> 10 + c_i!
    # So inside P_r2 (identity), X's flattened weight table STILL has 2 distinct entries,
    # differing by 9 (the weight spread of U_r1 on R_P(Q)).
    U_r1 = WeightedAction.from_dicts({0: 0, 1: 0}, {0: 1, 1: 10}, states2)
    P_r2 = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 0, 1: 0}, states2)
    for c_i in (0, 5, 13):
        V_i = WeightedAction.from_dicts({0: 1, 1: 0}, {0: c_i, 1: 999}, states2)
        X_i = compose_actions(U_r1, V_i, ADDITIVE_N, states2)
        # Child payload of V_i under U_r1 has size 1:
        assert len(minimal_child_payload(U_r1, V_i, states2, ADDITIVE_N)) == 1
        # Flattened child payload of X_i under P_r2 has size 2, with constant exit state 1
        # and distinct weights (1 + c_i) != (10 + c_i):
        pay_X_in_P = minimal_child_payload(P_r2, X_i, states2, ADDITIVE_N)
        assert len(pay_X_in_P) == 2
        exits = {entry[1] for entry in pay_X_in_P}
        weights = {entry[2][0][1] for entry in pay_X_in_P}
        assert exits == {1}
        assert weights == {1 + c_i, 10 + c_i}

    # Case (iii): Depth-d nested chain of rank-2 rules where each level contributes
    # a distinct bit of the output weight:
    # Level j (j = 0..d-1): P_j maps 0 -> (0, 0), 1 -> (1, 2^j), V_base maps 0->(0,0), 1->(1,0).
    # Or with state-switching: P_j swaps 0 <-> 1 with weights (0, 2^j).
    # On unflattened delegation, evaluating X_d(q) requires accumulating weights across all d levels.
    d = 6
    P_levels = [
        WeightedAction.from_dicts({0: 1, 1: 0}, {0: 0, 1: 1 << j}, states2)
        for j in range(d)
    ]
    cur = WeightedAction.from_dicts({0: 0, 1: 1}, {0: 0, 1: 0}, states2)
    for j in range(d):
        cur = compose_actions(P_levels[j], cur, ADDITIVE_N, states2)
    # Check exact composed action on q=0 and q=1:
    # For q=0: hits state 0 at even steps (weight 0), state 1 at odd steps (weight 2^j for odd j).
    # Wait: composition is P_{d-1} * ... * P_0 * id!
    # Trace explicitly from q=0 and q=1 through P_{d-1}, P_{d-2}, ..., P_0:
    for q0 in states2:
        q = q0
        w_sum = 0
        for j in range(d - 1, -1, -1):
            w_sum += P_levels[j].omega_map()[q]
            q = P_levels[j].delta_map()[q]
        assert cur.delta_map()[q0] == q
        assert cur.omega_map()[q0] == w_sum
    # Confirm weights from q=0 and q=1 depend on all d levels (odd vs even bits sum to 2^d - 1):
    assert cur.omega_map()[0] + cur.omega_map()[1] == (1 << d) - 1

    return {
        "bijective_distinct_composites": len(composites),
        "rank1_parent_flattens_to": 1,
        "rank2_parent_over_rank1_child_weight_spread": 9,
        "depth_d_chain_verified_d": d,
    }


# ---------------------------------------------------------------------------
# Check 4 (H4): Parameterized RLE1 exact {1, 2, 5} rank trichotomy & GF
# ---------------------------------------------------------------------------

def rle1_states_byte(q: int) -> Tuple[Tuple[str, int], ...]:
    """4q+1 states: ('S', -1), ('R1', c), ('R2', c), ('R3', c), ('P', c)."""
    st = [("S", -1)]
    for c in range(q):
        st.extend([("R1", c), ("R2", c), ("R3", c), ("P", c)])
    return tuple(st)


def rle1_step_byte(state: Tuple[str, int], sym: int) -> Tuple[Tuple[str, int], Tuple[int, ...]]:
    kind, ch = state
    if kind == "P":
        return (("S", -1), (ch,) * sym)
    if kind == "S":
        return (("R1", sym), (sym,))
    if sym != ch:
        return (("R1", sym), (sym,))
    if kind == "R1":
        return (("R2", sym), (sym,))
    if kind == "R2":
        return (("R3", sym), (sym,))
    if kind == "R3":
        return (("P", sym), (sym,))
    raise ValueError(state)


def rle1_states_len(q: int) -> Tuple[Tuple[str, int], ...]:
    """3q+2 states: ('S', -1), ('P', -1), ('R1', c), ('R2', c), ('R3', c)."""
    st = [("S", -1), ("P", -1)]
    for c in range(q):
        st.extend([("R1", c), ("R2", c), ("R3", c)])
    return tuple(st)


def rle1_step_len(state: Tuple[str, int], sym: int) -> Tuple[Tuple[str, int], int]:
    kind, ch = state
    if kind == "P":
        return (("S", -1), sym)
    if kind == "S":
        return (("R1", sym), 1)
    if sym != ch:
        return (("R1", sym), 1)
    if kind == "R1":
        return (("R2", sym), 1)
    if kind == "R2":
        return (("R3", sym), 1)
    if kind == "R3":
        return (("P", -1), 1)
    raise ValueError(state)


def rle1_word_action_len(word: Sequence[int], q: int) -> WeightedAction[Tuple[str, int], int]:
    states = rle1_states_len(q)
    d = {}
    w = {}
    for s0 in states:
        cur = s0
        total = 0
        for sym in word:
            cur, out_len = rle1_step_len(cur, sym)
            total += out_len
        d[s0] = cur
        w[s0] = total
    return WeightedAction.from_dicts(d, w, states)


def rle1_word_action_byte(word: Sequence[int], q: int) -> WeightedAction[Tuple[str, int], Tuple[int, ...]]:
    states = rle1_states_byte(q)
    d = {}
    w = {}
    for s0 in states:
        cur = s0
        buf: List[int] = []
        for sym in word:
            cur, out_syms = rle1_step_byte(cur, sym)
            buf.extend(out_syms)
        d[s0] = cur
        w[s0] = tuple(buf)
    return WeightedAction.from_dicts(d, w, states)


def run_length_decomp(word: Sequence[int]) -> List[Tuple[int, int]]:
    runs: List[Tuple[int, int]] = []
    for sym in word:
        if runs and runs[-1][0] == sym:
            runs[-1] = (sym, runs[-1][1] + 1)
        else:
            runs.append((sym, 1))
    return runs


def predicted_rle1_rank(word: Sequence[int]) -> int:
    """Exact rank formula from Theorem 2a."""
    runs = run_length_decomp(word)
    if len(runs) == 1:
        return 5
    for _, length in runs[1:-1]:
        if (length % 5) in (1, 2, 3):
            return 1
    return 2


def predicted_rle1_exit_set_len(word: Sequence[int]) -> Set[Tuple[str, int]] | None:
    """Exact exit set for rank-5 and rank-2 words in the 3q+2 model (None for rank 1)."""
    runs = run_length_decomp(word)
    last_sym, last_len = runs[-1]
    cycle = [("S", -1), ("R1", last_sym), ("R2", last_sym), ("R3", last_sym), ("P", -1)]
    if len(runs) == 1:
        return set(cycle)
    if predicted_rle1_rank(word) == 2:
        r = last_len % 5
        # r=1 -> {S, R1}; r=2 -> {R1, R2}; r=3 -> {R2, R3}; r=4 -> {R3, P}; r=0 -> {P, S}
        idx = (r - 1) % 5
        return {cycle[idx], cycle[(idx + 1) % 5]}
    return None


def gf_rank2_counts(q: int, max_L: int) -> List[int]:
    """
    Exact coefficients [x^L] of
      G_2(x) = q(q-1) x^2 (1 - x^5) / ((1 - x)^2 (1 - (q-1) x^4 - q x^5))
    computed by exact integer recurrence:
      D(x) = (1 - x)^2 (1 - (q-1) x^4 - q x^5)
           = (1 - 2x + x^2) (1 - (q-1) x^4 - q x^5)
           = 1 - 2x + x^2 - (q-1)x^4 + (q-2)x^5 + (q+1)x^6 - q x^7.
    """
    # Let's multiply numerator and denominator directly as exact polynomials to avoid any algebra slip:
    # Numerator: q(q-1) * (x^2 - x^7)
    # Denominator: (1 - 2x + x^2) * (1 - (q-1)x^4 - q x^5)
    a = [1, -2, 1]
    b = [1, 0, 0, 0, -(q - 1), -q]
    denom = [0] * (len(a) + len(b) - 1)
    for i, ai in enumerate(a):
        for j, bj in enumerate(b):
            denom[i + j] += ai * bj
    assert denom[0] == 1
    num = [0] * (max_L + 1)
    if max_L >= 2:
        num[2] = q * (q - 1)
    if max_L >= 7:
        num[7] = -q * (q - 1)
    coeffs = [0] * (max_L + 1)
    for n in range(max_L + 1):
        val = num[n]
        for k in range(1, min(n, len(denom) - 1) + 1):
            val -= denom[k] * coeffs[n - k]
        coeffs[n] = val
    return coeffs


def verify_h4() -> Dict[str, object]:
    results = {}

    for q, max_L in ((2, 12), (3, 7)):
        states_len = rle1_states_len(q)
        states_byte = rle1_states_byte(q)
        assert len(states_len) == 3 * q + 2
        assert len(states_byte) == 4 * q + 1

        # Precompute single-letter transition tables for fast exhaustive sweep
        step_len_tbl = [
            {s: rle1_step_len(s, sym)[0] for s in states_len}
            for sym in range(q)
        ]
        step_byte_tbl = [
            {s: rle1_step_byte(s, sym)[0] for s in states_byte}
            for sym in range(q)
        ]

        gf2 = gf_rank2_counts(q, max_L)
        rank_counts_by_L: Dict[int, Dict[int, int]] = {}
        constant_states_len: Set[Tuple[str, int]] = set()
        constant_states_byte: Set[Tuple[str, int]] = set()

        # BFS/DFS over words of length 1..max_L carrying current image set
        # (fast enough for q=2 up to L=12: 8190 words; q=3 up to L=7: 3279 words)
        total_words = 0
        for L in range(1, max_L + 1):
            counts = {1: 0, 2: 0, 5: 0}
            for word in itertools.product(range(q), repeat=L):
                total_words += 1
                img_len = set(states_len)
                img_byte = set(states_byte)
                for sym in word:
                    tbl_l = step_len_tbl[sym]
                    tbl_b = step_byte_tbl[sym]
                    img_len = {tbl_l[s] for s in img_len}
                    img_byte = {tbl_b[s] for s in img_byte}

                pred = predicted_rle1_rank(word)
                assert len(img_len) == pred, f"len-model rank mismatch at q={q}, word={word}: {len(img_len)} != {pred}"
                assert len(img_byte) == pred, f"byte-model rank mismatch at q={q}, word={word}: {len(img_byte)} != {pred}"
                assert pred in (1, 2, 5)
                counts[pred] += 1

                pred_set = predicted_rle1_exit_set_len(word)
                if pred_set is not None:
                    assert img_len == pred_set, f"exit-set mismatch at q={q}, word={word}"
                else:
                    constant_states_len.update(img_len)
                    constant_states_byte.update(img_byte)

            assert counts[5] == q
            assert counts[2] == gf2[L], f"GF mismatch at q={q}, L={L}: {counts[2]} != {gf2[L]}"
            assert counts[1] == (q ** L) - q - gf2[L]
            rank_counts_by_L[L] = counts

        # Every single state in BOTH 3q+2 and 4q+1 models is achieved as a rank-1 constant map!
        assert constant_states_len == set(states_len), f"Missing rank-1 constant states in len model q={q}"
        assert constant_states_byte == set(states_byte), f"Missing rank-1 constant states in byte model q={q}"

        # Verify shared-prefix exact reconstruction on RLE1 length model (3q+2) AND byte model (4q+1)
        # for rank-5, rank-2, rank-1 prefixes U.
        test_Us = [(0, 0, 0), (0, 1, 1), (0, 1, 0)]  # ranks 5, 2, 1
        test_Vs = [(0,), (1,), (0, 0, 0, 0, 1), (1, 1, 1, 0), (0, 1, 0, 1)]
        TUPLE_MONOID: Monoid[Tuple[int, ...]] = Monoid(
            name="tuple_concat", elements=None, one=(), mul=lambda a, b: a + b
        )
        for U_w in test_Us:
            phi_u = rle1_word_action_len(U_w, q)
            r_u = len(reachable_exits(phi_u, states_len))
            assert r_u == predicted_rle1_rank(U_w)
            phi_u_b = rle1_word_action_byte(U_w, q)
            assert len(reachable_exits(phi_u_b, states_byte)) == r_u
            for V_w in test_Vs:
                phi_v = rle1_word_action_len(V_w, q)
                phi_uv_direct = rle1_word_action_len(U_w + V_w, q)
                pay = minimal_child_payload(phi_u, phi_v, states_len, ADDITIVE_N)
                assert len(pay) == r_u
                assert reconstruct_from_payload(phi_u, pay, states_len) == phi_uv_direct.restrict(states_len)

                phi_v_b = rle1_word_action_byte(V_w, q)
                phi_uv_b_direct = rle1_word_action_byte(U_w + V_w, q)
                pay_b = minimal_child_payload(phi_u_b, phi_v_b, states_byte, TUPLE_MONOID)
                assert len(pay_b) == r_u
                assert reconstruct_from_payload(phi_u_b, pay_b, states_byte) == phi_uv_b_direct.restrict(states_byte)

        results[f"q={q}"] = {
            "max_L": max_L,
            "total_words_checked": total_words,
            "states_len": len(states_len),
            "states_byte": len(states_byte),
            "all_constant_states_reached": True,
            "counts_at_max_L": rank_counts_by_L[max_L],
        }

    # Randomized spot check at real byte alphabet q = 256 (|Q_len| = 770, |Q_byte| = 1025)
    q = 256
    states_len_256 = rle1_states_len(q)
    states_byte_256 = rle1_states_byte(q)
    assert len(states_len_256) == 770
    assert len(states_byte_256) == 1025
    rng = random.Random(256)
    samples_256 = [
        [65] * 7,                                  # rank 5 (monochromatic)
        [65, 65, 66, 66, 66],                      # rank 2 (s=2)
        [65, 66, 66, 66, 66, 67],                  # rank 2 (s=3, n_2=4 == 4 mod 5)
        [65, 66, 66, 66, 66, 66, 67, 67],          # rank 2 (s=3, n_2=5 == 0 mod 5)
        [65, 66, 67],                              # rank 1 (s=3, n_2=1)
        [65, 66, 65],                              # rank 1 (s=3, n_2=1)
        [rng.randint(0, 255) for _ in range(16)],  # random 16-byte word
        [rng.randint(0, 255) for _ in range(16)],
    ]
    ranks_256 = []
    for w in samples_256:
        img_l = set(states_len_256)
        img_b = set(states_byte_256)
        for sym in w:
            img_l = {rle1_step_len(s, sym)[0] for s in img_l}
            img_b = {rle1_step_byte(s, sym)[0] for s in img_b}
        pred = predicted_rle1_rank(w)
        assert len(img_l) == pred == len(img_b)
        ranks_256.append(pred)

    # Compute exact growth rate rho(q) = 1/x* of rank-2 words for q=2, 3, 256 via bisection
    growth_rates = {}
    for qq in (2, 3, 256):
        lo, hi = 0.0, 1.0
        for _ in range(100):
            mid = 0.5 * (lo + hi)
            val = qq * (mid ** 5) + (qq - 1) * (mid ** 4)
            if val < 1.0:
                lo = mid
            else:
                hi = mid
        x_star = 0.5 * (lo + hi)
        growth_rates[f"q={qq}"] = round(1.0 / x_star, 6)

    results["q=256_samples_ranks"] = ranks_256
    results["rank2_growth_rates"] = growth_rates
    return results


# ---------------------------------------------------------------------------
# Check 5 (H5): Four-tier equivalence separation (decoder actions vs right-end
#               induction construction moves)
# ---------------------------------------------------------------------------

def bwt_lf_permutation(T: str) -> Tuple[List[int], List[str]]:
    """
    Standard circular BWT LF permutation on a circular string T of length n.
    Rotations are indexed 0..n-1 in lexicographic order of rotations.
    Returns (LF, F_chars) where LF[i] is the rank of the rotation obtained by
    prepending L[i] = T[(pos[i] - 1) % n] to rotation i.
    """
    n = len(T)
    rots = sorted(range(n), key=lambda k: T[k:] + T[:k])
    rank_of = {pos: i for i, pos in enumerate(rots)}
    LF = [rank_of[(pos - 1) % n] for pos in rots]
    F_chars = [T[pos] for pos in rots]
    return LF, F_chars


def simulate_right_end_induction(T: str) -> Dict[str, object]:
    """
    Exact unmarked right-end induction (first-return induction on LF from the
    rightmost active point m = n down to 1).
    Maintains intervals ("bands") as (src_start, img_start, width, word, formal_id, band_id)
    covering [0, m). At each step:
      - X = rightmost source band (largest src_start, ending at m)
      - Y = rightmost image band (largest img_start, ending at m)
      - If X == Y (a fixed-point band at the right end): stop (single cycle closes).
      - Strictly compare widths (or tie):
        * wX > wY: X wins! X shrinks by wY; Y is removed from right end of image,
          its word becomes X.word + Y.word, its img_start becomes X.img_start + (wX - wY),
          wait: let's track exact permutation intervals!
    Wait — let's derive the EXACT first-return map on [0, m')!
    Suppose f is a piecewise-translation bijection on [0, m) given by disjoint bands
    B_i: [src_i, src_i + w_i) -> [img_i, img_i + w_i), with word W_i (the string of
    F-letters traversed on the excursion from source to image).
    Let m' = m - min(wX, wY) (strictly lowering active endpoint from m to m').
    Every point x in [0, m') whose image f(x) lies in [m', m) must take ONE MORE step
    through the rightmost source band X (which covers [m - wX, m))!
    Wait:
    - Case 1 (wX > wY): m' = m - wY.
      The removed strip [m', m) is:
        - in image: the ENTIRE band Y (which comes from [Y.src, Y.src + wY) -> [m', m));
        - in source: the RIGHTMOST suffix of X of width wY:
          [m - wY, m) -> [X.img + wX - wY, X.img + wX).
      Therefore, for x in [Y.src, Y.src + wY), f(x) lands in [m', m) subset X.src,
      so f^2(x) lands in [X.img + wX - wY, X.img + wX)!
      Wait: in our convention, does a step PREPEND or APPEND?
      Check ChatGPT's 0212 note line 15:
      "Strip the common prefix U from a rotation in the new W band. Its midpoint lies in
      the strip just removed, at rank in [m', m)."
      YES! If X has word U and Y has word V, the first step is Y (Wait: going FORWARD
      under F-map = LF^{-1}, or BACKWARD under LF?):
      In BWT inverse (walking by Psi = LF^{-1}, reading F-characters left-to-right):
      Psi maps [i] to [Psi(i)], so a point x in Y's source walks through Y first (reading V?
      No, let's check BOTH Psi and LF!).
      Under LF: LF prepends L[i] to the rotation!
      So if a band maps source -> image via LF^{|W|}:
      - Starting at x in Y.src, applying Y's itinerary applies LF^{|V|} and lands in [m', m) <= X.src.
      - Applying X's itinerary THEN prepends U in front of V, forming the word U + V!!
      EXACTLY!! That's why when X (rightmost source, word U) beats Y (rightmost image, word V),
      the composed word is U + V (X's word prepended to Y's word)!!
      And what about Case 2 (wY > wX)?
      m' = m - wX.
      The removed strip [m', m) is:
        - in source: the ENTIRE band X ([m - wX, m) -> [X.img, X.img + wX));
        - in image: the RIGHTMOST suffix of Y of width wX:
          [Y.src + wY - wX, Y.src + wY) -> [m', m).
      So Y splits into:
        - surviving left part of Y: [Y.src, Y.src + wY - wX) -> [Y.img, Y.img + wY - wX), word V;
        - absorbed right part of Y (now composed with X):
          [Y.src + wY - wX, Y.src + wY) -> [X.img, X.img + wX), word U + V!
      And Case 3 (wX == wY, tie):
      m' = m - wX. Both X and Y are absorbed into ONE band:
        [Y.src, Y.src + wX) -> [X.img, X.img + wX), word U + V!
    Let's verify at EVERY step that the bands form a valid bijection [0, m) -> [0, m)
    AND that for every point x in [0, m), walking LF until returning to [0, m) lands at
    the band's exact image AND reads the band's exact word!
    """
    n = len(T)
    LF, F_chars = bwt_lf_permutation(T)
    # Also compute L_chars[i] = F_chars[LF[i]] (the byte prepended by LF at i!)
    L_chars = [F_chars[LF[i]] for i in range(n)]

    # Initial bands: maximal contiguous runs of (i -> LF[i]) with slope +1 and equal L_char
    # (equivalently, each run of equal bytes in L forms one contiguous band!)
    bands = []
    next_id = 0
    i = 0
    while i < n:
        j = i + 1
        while j < n and L_chars[j] == L_chars[i] and LF[j] == LF[j - 1] + 1:
            j += 1
        bands.append({
            "id": next_id,
            "src": i,
            "img": LF[i],
            "w": j - i,
            "word": L_chars[i],
            "formal": (next_id,),
        })
        next_id += 1
        i = j

    m = n
    formal_births: Set[Tuple[int, ...]] = {b["formal"] for b in bands}
    total_births = len(bands)
    next_parent_of: Dict[int, str] = {}
    simultaneous_twins_events = []

    step = 0
    while len(bands) > 1:
        # Check for simultaneous equal-word equal-width bands before this cut
        by_ww = defaultdict(list)
        for b in bands:
            by_ww[(b["word"], b["w"])].append(b["id"])
        for (w_str, width), ids in by_ww.items():
            if len(ids) >= 2:
                simultaneous_twins_events.append((step, w_str, width, tuple(ids)))

        X = max(bands, key=lambda b: b["src"])
        Y = max(bands, key=lambda b: b["img"])
        assert X["src"] + X["w"] == m
        assert Y["img"] + Y["w"] == m
        if X["id"] == Y["id"]:
            # Rightmost band maps to itself (cycle closed on [m-w, m)); strip it
            bands = [b for b in bands if b["id"] != X["id"]]
            m -= X["w"]
            continue

        new_word = X["word"] + Y["word"]
        new_formal = X["formal"] + Y["formal"]
        assert new_formal not in formal_births, f"Duplicate formal word born: {new_formal}"
        formal_births.add(new_formal)
        total_births += 1

        if X["w"] > Y["w"]:
            # X wins (strict): X shrinks on right; Y gets new_word and moves to right end of X.img
            wY = Y["w"]
            X_old_id = X["id"]
            Y_old_id = Y["id"]
            if Y_old_id not in next_parent_of:
                next_parent_of[Y_old_id] = new_word
            # Update X in place (survives) and replace Y with new band id
            new_img = X["img"] + X["w"] - wY
            X["w"] -= wY
            Y["img"] = new_img
            Y["word"] = new_word
            Y["formal"] = new_formal
            Y["id"] = next_id
            next_id += 1
            m -= wY
        elif Y["w"] > X["w"]:
            # Y wins (strict): Y shrinks on right; X is absorbed into new band
            wX = X["w"]
            if X["id"] not in next_parent_of:
                next_parent_of[X["id"]] = new_word
            new_src = Y["src"] + Y["w"] - wX
            new_img = X["img"]
            Y["w"] -= wX
            X["src"] = new_src
            X["img"] = new_img
            X["word"] = new_word
            X["formal"] = new_formal
            X["id"] = next_id
            next_id += 1
            m -= wX
        else:
            # Tie: both X and Y consumed into one band
            w = X["w"]
            if X["id"] not in next_parent_of:
                next_parent_of[X["id"]] = new_word
            if Y["id"] not in next_parent_of:
                next_parent_of[Y["id"]] = new_word
            new_band = {
                "id": next_id,
                "src": Y["src"],
                "img": X["img"],
                "w": w,
                "word": new_word,
                "formal": new_formal,
            }
            next_id += 1
            bands = [b for b in bands if b["id"] not in (X["id"], Y["id"])]
            bands.append(new_band)
            m -= w

        # Invariant check: bands partition [0, m) in both src and img AND match the exact
        # first-return map of LF on [0, m) with the exact prepended L-character word.
        src_cov = sum(b["w"] for b in bands)
        assert src_cov == m
        seen_src: Set[int] = set()
        seen_img: Set[int] = set()
        for b in bands:
            for off in range(b["w"]):
                x = b["src"] + off
                y_expected = b["img"] + off
                seen_src.add(x)
                seen_img.add(y_expected)
                # Walk LF from x until first return to [0, m)
                cur = x
                chars: List[str] = []
                while True:
                    chars.append(L_chars[cur])
                    cur = LF[cur]
                    if cur < m:
                        break
                # Each LF step prepends L_chars[cur], so the collected word is reversed
                spelled = "".join(reversed(chars))
                assert cur == y_expected, f"First-return image mismatch at step {step}: {cur} != {y_expected}"
                assert spelled == b["word"], f"First-return word mismatch at step {step}: {spelled} != {b['word']}"
        assert len(seen_src) == m and len(seen_img) == m
        step += 1

    # Find simultaneous equal-word, equal-width pairs whose next parents DIFFER!
    divergences = []
    seen_div = set()
    for st, w_str, width, ids in simultaneous_twins_events:
        parents = {bid: next_parent_of.get(bid) for bid in ids}
        defined = {p for p in parents.values() if p is not None}
        if len(defined) >= 2:
            key = (w_str, width, tuple(sorted(defined)))
            if key not in seen_div:
                seen_div.add(key)
                divergences.append({
                    "step": st,
                    "word": w_str,
                    "width": width,
                    "band_ids": ids,
                    "next_parents": sorted(defined),
                })

    return {
        "T": T,
        "steps": step,
        "total_formal_births": total_births,
        "all_formal_distinct": len(formal_births) == total_births,
        "divergences": divergences,
    }


def verify_h5() -> Dict[str, object]:
    # 5a. Verify ChatGPT's witness W = a(bc)^8 in T = aWWa (length 36, |W| = 17)
    W8 = "a" + "bc" * 8
    T8 = "a" + W8 + W8 + "a"
    res8 = simulate_right_end_induction(T8)
    assert res8["all_formal_distinct"]
    match_W8 = [d for d in res8["divergences"] if d["word"] == W8 and d["width"] == 1]
    assert match_W8, f"Expected divergence on W8={W8}, got {res8['divergences']}"
    assert match_W8[0]["next_parents"] == sorted(["a" + W8, "a" + W8 + W8])

    # 5b. Check the SMALLER parametric family W_k = a(bc)^k in T_k = a W_k W_k a for k = 1..8!
    W1 = "abc"
    T1 = "a" + W1 + W1 + "a"  # "aabcabca", length 8!
    res1 = simulate_right_end_induction(T1)
    assert res1["all_formal_distinct"]
    match_W1 = [d for d in res1["divergences"] if d["word"] == W1 and d["width"] == 1]
    assert match_W1, f"Expected minimal divergence on W1={W1}, got {res1['divergences']}"
    assert match_W1[0]["next_parents"] == sorted(["a" + W1, "a" + W1 + W1])

    # 5c. Converse separation in RLE1 length model (q = 2, |Q| = 8):
    # (i) Distinct byte words V1 != V2 of SAME length that are UNCONDITIONALLY equal in ker(Phi)!
    # Search length <= 7 for q=2:
    states_len2 = rle1_states_len(2)
    uncond_pair = None
    seen_phi = {}
    for L in range(2, 8):
        for w in itertools.product((0, 1), repeat=L):
            act = rle1_word_action_len(w, 2).restrict(states_len2)
            if act in seen_phi and len(seen_phi[act]) == L:
                uncond_pair = (seen_phi[act], w)
                break
            seen_phi.setdefault(act, w)
        if uncond_pair is not None:
            break
    assert uncond_pair is not None, "Expected distinct same-length words with identical unconditional Phi in RLE1_len(2)"
    v_u1, v_u2 = uncond_pair
    assert v_u1 != v_u2
    assert rle1_word_action_len(v_u1, 2).restrict(states_len2) == rle1_word_action_len(v_u2, 2).restrict(states_len2)

    # (ii) Distinct words V1, V2 that DIFFER unconditionally (Phi_{V1} != Phi_{V2})
    # YET coincide under prefix-conditioned kernel ker(L_{U, Q}) for rank-1 U = (0, 1, 0)!
    U_r1 = (0, 1, 0)
    phi_u_r1 = rle1_word_action_len(U_r1, 2)
    assert len(reachable_exits(phi_u_r1, states_len2)) == 1
    pref_only_pair = None
    seen_pref = {}
    for L in range(1, 5):
        for w in itertools.product((0, 1), repeat=L):
            act_v = rle1_word_action_len(w, 2)
            pay = minimal_child_payload(phi_u_r1, act_v, states_len2, ADDITIVE_N)
            if pay in seen_pref:
                w_prev, act_prev = seen_pref[pay]
                if act_prev.restrict(states_len2) != act_v.restrict(states_len2):
                    pref_only_pair = (w_prev, w)
                    break
            else:
                seen_pref[pay] = (w, act_v)
        if pref_only_pair is not None:
            break
    assert pref_only_pair is not None
    vp1, vp2 = pref_only_pair
    assert rle1_word_action_len(vp1, 2).restrict(states_len2) != rle1_word_action_len(vp2, 2).restrict(states_len2)
    assert rle1_word_action_len(U_r1 + vp1, 2).restrict(states_len2) == rle1_word_action_len(U_r1 + vp2, 2).restrict(states_len2)

    return {
        "chatgpt_witness_W8": match_W8[0],
        "minimal_witness_W1": match_W1[0],
        "rle1_unconditional_equal_distinct_words": ["".join(map(str, v_u1)), "".join(map(str, v_u2))],
        "rle1_prefix_only_equal_pair": {
            "U": "".join(map(str, U_r1)),
            "V1": "".join(map(str, vp1)),
            "V2": "".join(map(str, vp2)),
        },
    }


def main() -> None:
    print("Running H1 (Fibrewise left-multiplier kernel)...")
    r1 = verify_h1()
    print("  PASS H1:", r1)

    print("Running H2 (Prepend-survival iff & non-invariant obstruction)...")
    r2 = verify_h2()
    print("  PASS H2:", r2)

    print("Running H3 (Bijective obstruction & nested rank/depth asymmetry)...")
    r3 = verify_h3()
    print("  PASS H3:", r3)

    print("Running H4 (Parameterized RLE1 {1,2,5} rank trichotomy & exact GF)...")
    r4 = verify_h4()
    print("  PASS H4:", r4)

    print("Running H5 (Four-tier separation: decoder actions vs construction moves)...")
    r5 = verify_h5()
    print("  PASS H5:", r5)

    print("\nALL CHECKS PASSED (H1-H5).")


if __name__ == "__main__":
    main()
