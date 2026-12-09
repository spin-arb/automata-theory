#!/usr/bin/env python3
"""Deterministic verification suite for shared-prefix weighted transducer actions.

Implements Checks 1-6 from the frozen protocol in
research/composition-and-summaries/shared-prefix-transducer-actions/README.md.
Standard library only.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from typing import Any, Callable, Dict, Iterable, List, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# Generic deterministic weighted sequential transducer
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class WeightedTransducer:
    states: Tuple[Any, ...]
    alphabet: Tuple[Any, ...]
    step: Callable[[Any, Any], Tuple[Any, Any]]  # (q, a) -> (q', weight)
    mul: Callable[[Any, Any], Any]               # monoid product
    one: Any                                     # monoid identity

    def run_from(self, q: Any, word: Sequence[Any]) -> Tuple[Any, Any]:
        w = self.one
        cur = q
        for ch in word:
            cur, step_w = self.step(cur, ch)
            w = self.mul(w, step_w)
        return cur, w

    def action(self, word: Sequence[Any], entering: Iterable[Any] | None = None) -> Dict[Any, Tuple[Any, Any]]:
        dom = self.states if entering is None else tuple(entering)
        return {q: self.run_from(q, word) for q in dom}

    def reachable_exits(self, u: Sequence[Any], entering: Iterable[Any] | None = None) -> Tuple[Any, ...]:
        dom = self.states if entering is None else tuple(entering)
        seen = []
        seen_set = set()
        for q in dom:
            s, _ = self.run_from(q, u)
            if s not in seen_set:
                seen_set.add(s)
                seen.append(s)
        return tuple(seen)

    def left_multipliers(
        self, u: Sequence[Any], entering: Iterable[Any] | None = None
    ) -> Dict[Any, Tuple[Any, ...]]:
        dom = self.states if entering is None else tuple(entering)
        buckets: Dict[Any, Set[Any]] = {}
        for q in dom:
            s, w = self.run_from(q, u)
            buckets.setdefault(s, set()).add(w)
        return {s: tuple(sorted(ws, key=repr)) for s, ws in buckets.items()}

    def canonical_child_payload(
        self,
        u: Sequence[Any],
        v: Sequence[Any],
        entering: Iterable[Any] | None = None,
        left_cancellative: bool = True,
    ) -> Tuple[Tuple[Any, Any, Any], ...]:
        """Exact canonical child payload for V under shared prefix U on entering set E.

        Returns sorted tuple of (s, delta(s, V), weight_rep) over s in R_E(U).
        When left_cancellative is True, weight_rep is lambda(s, V).
        Otherwise weight_rep is the map a -> a * lambda(s, V) on A_E(U, s).
        """
        mults = self.left_multipliers(u, entering)
        entries = []
        for s in sorted(mults.keys(), key=repr):
            t, wv = self.run_from(s, v)
            if left_cancellative:
                rep: Any = wv
            else:
                rep = tuple((a, self.mul(a, wv)) for a in mults[s])
            entries.append((s, t, rep))
        return tuple(entries)

    def reconstruct_from_shared(
        self,
        header_u: Dict[Any, Tuple[Any, Any]],
        child_payload: Dict[Any, Tuple[Any, Any]],
        entering: Iterable[Any] | None = None,
    ) -> Dict[Any, Tuple[Any, Any]]:
        """Reconstruct Phi(U * V)|_E from H(U) and restricted child payload on R_E(U)."""
        dom = header_u.keys() if entering is None else entering
        out: Dict[Any, Tuple[Any, Any]] = {}
        for q in dom:
            s, wu = header_u[q]
            t, wv = child_payload[s]
            out[q] = (t, self.mul(wu, wv))
        return out


# ---------------------------------------------------------------------------
# RLE1 eager counting automaton & scalar reference (from mibz2-rle1-pilot / cut-cocycle)
# ---------------------------------------------------------------------------

def unrle_scalar_reference(word: Sequence[int]) -> Tuple[int, bool]:
    """Direct scalar transcription of bzip2 RLE1 length & validity (eager emission).

    Returns (emitted_length, finished_ok).
    After 4 equal bytes, the 5th byte v adds v copies and resets the run.
    Ending at phase 4 means RunUnfinished (finished_ok = False).
    """
    out_len = 0
    prev = -1
    run = 0
    for b in word:
        if run == 4:
            out_len += b
            prev = -1
            run = 0
        else:
            out_len += 1
            if b == prev:
                run += 1
            else:
                prev = b
                run = 1
    return out_len, (run != 4)


def make_rle1_transducer(q: int) -> WeightedTransducer:
    """Eager RLE1 length transducer over alphabet {0, ..., q-1} with 4q+1 states.

    State encoding: None = Idle (I), (c, k) for c in 0..q-1 and k in 1..4.
    """
    states: List[Any] = [None]
    for c in range(q):
        for k in range(1, 5):
            states.append((c, k))
    alphabet = tuple(range(q))

    def step(st: Any, b: int) -> Tuple[Any, int]:
        if st is None:
            return (b, 1), 1
        c, k = st
        if k == 4:
            return None, b
        if b == c:
            return (c, k + 1), 1
        return (b, 1), 1

    return WeightedTransducer(
        states=tuple(states),
        alphabet=alphabet,
        step=step,
        mul=lambda x, y: x + y,
        one=0,
    )


def rle1_is_equal_or_adjacent(s1: Any, s2: Any) -> bool:
    if s1 == s2:
        return True
    if s1 is None and s2 is not None and s2[1] in (1, 4):
        return True
    if s2 is None and s1 is not None and s1[1] in (1, 4):
        return True
    if s1 is not None and s2 is not None and s1[0] == s2[0] and abs(s1[1] - s2[1]) == 1:
        return True
    return False


# ---------------------------------------------------------------------------
# Compact 2-counter RLE1 child payload for homogeneous prefix U = b^m
# ---------------------------------------------------------------------------

def rle1_homogeneous_compact_payload(
    td: WeightedTransducer, b: int, v: Sequence[int]
) -> Tuple[Any, ...]:
    """2-counter compact representation of Phi(V)|_{R_Q(b^m)} for U = b^m.

    R_Q(b^m) = {I, (b,1), (b,2), (b,3), (b,4)}.
    """
    if len(v) == 0:
        return ("empty",)
    if v[0] != b:
        # On first byte c != b, phases 0..3 all go to (c,1) with +1; phase 4 goes to I with +c.
        c = v[0]
        rest = v[1:]
        ex_a, len_a = td.run_from((c, 1), rest)
        ex_b, len_b = td.run_from(None, rest)
        return ("diff", ex_a, ex_b, 1 + len_a, c + len_b)
    # v starts with b: split v = b^m' (single run) or b^m' d rest (break)
    m = 0
    while m < len(v) and v[m] == b:
        m += 1
    if m == len(v):
        return ("same_run", m)
    d = v[m]
    rest = v[m + 1:]
    ex_a, len_a = td.run_from((d, 1), rest)
    ex_b, len_b = td.run_from(None, rest)
    n_val = m + (b - 1) * (m // 5) + 1 + len_a
    d_val = (d - 1) + len_b - len_a
    return ("same_break", m % 5, ex_a, ex_b, n_val, d_val)


def eval_rle1_homogeneous_compact(b: int, payload: Tuple[Any, ...]) -> Dict[Any, Tuple[Any, int]]:
    """Reconstruct exact Phi(V)|_{R_Q(b^m)} from its 2-counter compact payload."""
    phases = [None, (b, 1), (b, 2), (b, 3), (b, 4)]
    tag = payload[0]
    if tag == "empty":
        return {p: (p, 0) for p in phases}
    if tag == "diff":
        _, ex_a, ex_b, l0, l4 = payload
        return {
            None: (ex_a, l0),
            (b, 1): (ex_a, l0),
            (b, 2): (ex_a, l0),
            (b, 3): (ex_a, l0),
            (b, 4): (ex_b, l4),
        }
    if tag == "same_run":
        _, m = payload
        out = {}
        for i, p in enumerate(phases):
            ex_phase = (i + m) % 5
            ex_state = None if ex_phase == 0 else (b, ex_phase)
            length = m + (b - 1) * ((m + i) // 5)
            out[p] = (ex_state, length)
        return out
    assert tag == "same_break"
    _, m_mod5, ex_a, ex_b, n_val, d_val = payload
    i_star = (4 - m_mod5) % 5
    out = {}
    for i, p in enumerate(phases):
        eps = (b - 1) if (m_mod5 + i) >= 5 else 0
        ex_state = ex_b if i == i_star else ex_a
        length = n_val + eps + (d_val if i == i_star else 0)
        out[p] = (ex_state, length)
    return out


# ---------------------------------------------------------------------------
# Materialised nested shared-prefix structure (O(1) query at arbitrary depth)
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class SharedPhaseHeader:
    full_action: Dict[Any, Tuple[Any, Any]]   # Phi(U)|_Q
    reachable_exits: Tuple[Any, ...]          # R_Q(U)


@dataclass(frozen=True)
class MaterialisedSharedChild:
    header: SharedPhaseHeader
    child_table: Dict[Any, Tuple[Any, Any]]   # Phi(V)|_{R_Q(U)}

    def eval_state(self, q: Any, mul: Callable[[Any, Any], Any]) -> Tuple[Any, Any]:
        """Strictly O(1): 2 table lookups + 1 monoid product."""
        s, wu = self.header.full_action[q]
        t, wv = self.child_table[s]
        return t, mul(wu, wv)


def build_phase_header_from_callable(
    states: Sequence[Any], eval_fn: Callable[[Any], Tuple[Any, Any]]
) -> SharedPhaseHeader:
    full = {q: eval_fn(q) for q in states}
    seen = []
    seen_set = set()
    for q in states:
        s = full[q][0]
        if s not in seen_set:
            seen_set.add(s)
            seen.append(s)
    return SharedPhaseHeader(full_action=full, reachable_exits=tuple(seen))


def build_materialised_child(
    header: SharedPhaseHeader,
    child_eval_fn: Callable[[Any], Tuple[Any, Any]],
) -> MaterialisedSharedChild:
    """Build child payload in O(|R_Q(U)|) calls to child_eval_fn."""
    table = {s: child_eval_fn(s) for s in header.reachable_exits}
    return MaterialisedSharedChild(header=header, child_table=table)


# ---------------------------------------------------------------------------
# Helper: all words up to length L
# ---------------------------------------------------------------------------

def all_words(alphabet: Sequence[Any], min_len: int, max_len: int) -> Iterable[Tuple[Any, ...]]:
    for length in range(min_len, max_len + 1):
        yield from itertools.product(alphabet, repeat=length)


# ---------------------------------------------------------------------------
# Check 1: General canonical quotient (left-cancellative & non-left-cancellative)
# ---------------------------------------------------------------------------

def run_check_1() -> List[str]:
    lines = ["=== Check 1: General canonical child quotient (left-cancellative & non-left-cancellative) ==="]

    # 1a. Non-synchronising 3-state additive transducer
    def step_nonsync(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return (q + 1) % 3, q + 1
        return q, (2 * q + 1)

    td_ns = WeightedTransducer(
        states=(0, 1, 2), alphabet=(0, 1), step=step_nonsync, mul=lambda x, y: x + y, one=0
    )

    # 1b. Synchronising 3-state additive transducer (word (0, 1) resets all states to 0)
    def step_sync(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return (0 if q != 2 else 1), q + 1
        return 0, q + 2

    td_s = WeightedTransducer(
        states=(0, 1, 2), alphabet=(0, 1), step=step_sync, mul=lambda x, y: x + y, one=0
    )

    # 1c. 2-state Boolean-OR transducer (non-left-cancellative: 1 OR x = 1)
    # State 0 --a/1--> 0, 0 --b/0--> 1
    # State 1 --a/1--> 0, 1 --b/1--> 1
    # Note: on U = (0,), both 0 and 1 exit at 0 with weight 1, so A_Q(U, 0) = {1} erases lambda(0, V)!
    def step_bool_or(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return 0, 1
        return 1, q  # from 0 emits 0, from 1 emits 1

    td_or = WeightedTransducer(
        states=(0, 1), alphabet=(0, 1), step=step_bool_or, mul=lambda x, y: x | y, one=0
    )

    # 1d. 2-state tropical max transducer (non-left-cancellative: max(5, x) = 5 for x <= 5)
    def step_max(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return (q ^ 1), (3 if q == 0 else 1)
        return q, (0 if q == 0 else 2)

    td_max = WeightedTransducer(
        states=(0, 1), alphabet=(0, 1), step=step_max, mul=max, one=0
    )

    configs = [
        ("3-state non-sync additive", td_ns, True, 3, 3),
        ("3-state sync additive", td_s, True, 3, 3),
        ("2-state Boolean-OR (non-left-canc)", td_or, False, 3, 4),
        ("2-state tropical-max (non-left-canc)", td_max, False, 3, 4),
    ]

    for name, td, lc, max_u, max_v in configs:
        checked_pairs = 0
        strict_quotient_cases = 0
        # Check all non-empty subsets E of Q
        subsets = [
            sub
            for r in range(1, len(td.states) + 1)
            for sub in itertools.combinations(td.states, r)
        ]
        vs = list(all_words(td.alphabet, 0, max_v))
        for e_set in subsets:
            for u in all_words(td.alphabet, 0, max_u):
                # Map each V to full composite action Phi(U*V)|_E, and to canonical payload
                act_classes: Dict[Any, Set[Tuple[int, ...]]] = {}
                pay_classes: Dict[Any, Set[Tuple[int, ...]]] = {}
                raw_classes: Dict[Any, Set[Tuple[int, ...]]] = {}
                for v in vs:
                    act_key = tuple(sorted(td.action(u + v, e_set).items()))
                    pay_key = td.canonical_child_payload(u, v, e_set, left_cancellative=lc)
                    raw_key = td.canonical_child_payload(u, v, e_set, left_cancellative=True)
                    act_classes.setdefault(act_key, set()).add(v)
                    pay_classes.setdefault(pay_key, set()).add(v)
                    raw_classes.setdefault(raw_key, set()).add(v)
                # Partition equality check: Phi(U*V1)|_E == Phi(U*V2)|_E iff canonical payload matches
                act_part = {frozenset(c) for c in act_classes.values()}
                pay_part = {frozenset(c) for c in pay_classes.values()}
                assert act_part == pay_part, f"Quotient mismatch on {name}, E={e_set}, U={u}"
                checked_pairs += 1
                if not lc and len(pay_classes) < len(raw_classes):
                    strict_quotient_cases += 1
        lines.append(
            f"  [PASS] {name}: {checked_pairs} (E, U) contexts verified exhaustively"
            + (f"; strict left-multiplier compression in {strict_quotient_cases} contexts" if not lc else "")
        )

    # Explicit Boolean-OR witness: U = (0,), E = {0, 1}, V1 = (), V2 = (0,)
    u_w, v1_w, v2_w = (0,), (), (0,)
    assert td_or.action(u_w + v1_w) == td_or.action(u_w + v2_w) == {0: (0, 1), 1: (0, 1)}
    assert td_or.action(v1_w, (0,)) != td_or.action(v2_w, (0,))  # (0, 0) vs (0, 1)
    assert td_or.canonical_child_payload(u_w, v1_w, left_cancellative=False) == td_or.canonical_child_payload(
        u_w, v2_w, left_cancellative=False
    )
    lines.append(
        "  [PASS] Boolean-OR witness: U=(0,), V1=(), V2=(0,) have identical Phi(U*V)={0:(0,1),1:(0,1)} "
        "and identical left-multiplier payload despite distinct Phi(V)|_{R_Q(U)} ((0,0) vs (0,1))"
    )
    return lines


# ---------------------------------------------------------------------------
# Check 2: General full-rank-r lower bound (r = 2, 3, 4)
# ---------------------------------------------------------------------------

def run_check_2() -> List[str]:
    lines = ["=== Check 2: General full-rank-r lower bound (r = 2, 3, 4) ==="]
    for r in (2, 3, 4):
        # r-state transducer over {0, 1}:
        # Letter 0 cycles states q -> (q + 1) mod r with weight 0.
        # Letter 1 stays in q -> q with weight 1 if q == 0 else 0.
        # Then word g_j = 0^{r-j} 1 0^j fixes EVERY state q -> q and adds weight 1 ONLY at state j!
        def make_step(n_states: int) -> Callable[[int, int], Tuple[int, int]]:
            def step(q: int, a: int) -> Tuple[int, int]:
                if a == 0:
                    return (q + 1) % n_states, 0
                return q, (1 if q == 0 else 0)
            return step

        td = WeightedTransducer(
            states=tuple(range(r)),
            alphabet=(0, 1),
            step=make_step(r),
            mul=lambda x, y: x + y,
            one=0,
        )
        u = (0,)  # permutation on Q: |R_Q(U)| = r
        exits = td.reachable_exits(u)
        assert len(exits) == r
        generators = []
        for j in range(r):
            g_j = (0,) * ((r - j) % r) + (1,) + (0,) * j
            act = td.action(g_j)
            # Every state returns to itself
            assert all(act[q][0] == q for q in range(r))
            vec = tuple(act[q][1] for q in range(r))
            expected = tuple(1 if q == j else 0 for q in range(r))
            assert vec == expected
            generators.append(g_j)

        # Verify full grid {0, 1, 2}^r realised with identical exit maps
        realised_vecs = set()
        for coeffs in itertools.product(range(3), repeat=r):
            word = ()
            for j, c in enumerate(coeffs):
                word += generators[j] * c
            act_v = td.action(word, exits)
            assert all(act_v[s][0] == s for s in exits)
            vec = tuple(act_v[q][1] for q in range(r))
            assert vec == coeffs
            realised_vecs.add(vec)
        assert len(realised_vecs) == 3 ** r
        lines.append(
            f"  [PASS] r={r}: |R_Q(U)|={r}, realised all {len(realised_vecs)} lattice points in {{0,1,2}}^{r} "
            f"with identity exit map (basis words g_j = 0^((r-j) mod r) 1 0^j)"
        )
    return lines


# ---------------------------------------------------------------------------
# Check 3: RLE1 three-regime classification, reconstruction & sharp rank dichotomy
# ---------------------------------------------------------------------------

def run_check_3() -> List[str]:
    lines = ["=== Check 3: RLE1 three-regime reconstruction & sharp rank-1 vs rank-2 dichotomy ==="]

    # 3a. Verify RLE1 transducer matches scalar rule exhaustively
    for q, max_len in ((2, 10), (3, 6)):
        td = make_rle1_transducer(q)
        count = 0
        for w in all_words(td.alphabet, 0, max_len):
            ref_len, ref_ok = unrle_scalar_reference(w)
            st, td_len = td.run_from(None, w)
            td_ok = not (st is not None and st[1] == 4)
            assert td_len == ref_len and td_ok == ref_ok, f"Mismatch on q={q}, w={w}"
            count += 1
        lines.append(f"  [PASS] RLE1 transcription matches scalar rule on all {count} words (q={q}, len <= {max_len})")

    # 3b. Exhaustive 3-regime classification |R_Q(U)| in {1, 2, 5} & reconstruction check
    for q, u_max, v_max in ((2, 6, 6), (3, 3, 4)):
        td = make_rle1_transducer(q)
        regime_counts = {1: 0, 2: 0, 5: 0}
        pairs_checked = 0
        vs = list(all_words(td.alphabet, 0, v_max))
        # Precompute full actions of V for speed
        v_actions = {v: td.action(v) for v in vs}
        for u in all_words(td.alphabet, 1, u_max):
            header_u = td.action(u)
            exits = td.reachable_exits(u)
            r_size = len(exits)
            assert r_size in (1, 2, 5), f"Unexpected |R_Q(U)|={r_size} for U={u}"
            regime_counts[r_size] += 1
            if r_size == 2:
                assert rle1_is_equal_or_adjacent(exits[0], exits[1])
            if r_size == 5:
                assert len(set(u)) == 1  # homogeneous iff |R_Q(U)| == 5
            else:
                assert len(set(u)) >= 2
            # Verify shared-prefix reconstruction for every V in vs
            for v in vs:
                child_tbl = {s: v_actions[v][s] for s in exits}
                recon = td.reconstruct_from_shared(header_u, child_tbl)
                direct = td.action(u + v)
                assert recon == direct, f"Reconstruction mismatch q={q}, U={u}, V={v}"
                pairs_checked += 1
        lines.append(
            f"  [PASS] q={q}: |U| in 1..{u_max} regimes |R_Q(U)|={{1:{regime_counts[1]}, 2:{regime_counts[2]}, 5:{regime_counts[5]}}}; "
            f"exact shared-prefix reconstruction on {pairs_checked} (U, V) pairs across all {len(td.states)} states"
        )

    # 3c. Verify homogeneous-prefix 2-counter collapse (|R_Q(b^m)| = 5 -> 2 counters)
    for q, v_max in ((2, 8), (3, 5)):
        td = make_rle1_transducer(q)
        checked = 0
        for b in range(q):
            phases = (None, (b, 1), (b, 2), (b, 3), (b, 4))
            for v in all_words(td.alphabet, 0, v_max):
                direct = td.action(v, phases)
                compact = rle1_homogeneous_compact_payload(td, b, v)
                recon = eval_rle1_homogeneous_compact(b, compact)
                assert recon == direct, f"Homogeneous collapse mismatch q={q}, b={b}, v={v}"
                checked += 1
        lines.append(
            f"  [PASS] RLE1 homogeneous-prefix 2-counter collapse verified on {checked} (b, V) pairs (q={q}, |V| <= {v_max})"
        )

    # 3d. Verify sharp rank-2 lower bound for EVERY adjacent exit pair and every b != d in 0..255
    # Even when all suffixes V(x, y) are themselves synchronising!
    td256 = make_rle1_transducer(256)
    # Test all 5 cyclic adjacent phase pairs {I,(c,1)}, {(c,1),(c,2)}, {(c,2),(c,3)}, {(c,3),(c,4)}, {(c,4),I}
    # across all 256 bytes c (with d = (c + 1) % 256)
    adj_checked = 0
    for c in range(256):
        d = (c + 1) % 256
        for k in range(5):
            s_lo = None if k == 0 else (c, k)
            s_hi = None if k == 4 else (c, k + 1)
            # Prefix c^{(3-k) mod 5} d maps (s_lo, s_hi) -> ((d, 1), I)
            prefix = (c,) * ((3 - k) % 5) + (d,)
            loop1 = (d, d, d, c, c, c, c, d)
            loop2 = (d, d, d, d, d)
            # Suffix c at the end synchronises BOTH tracks ((d, 1) and I) to (c, 1)!
            pts = set()
            base_exit = None
            for x in range(4):
                for y in range(4):
                    v = prefix + loop1 * x + loop2 * y + (c,)
                    ex1, l1 = td256.run_from(s_lo, v)
                    ex2, l2 = td256.run_from(s_hi, v)
                    # Both tracks synchronise to the exact same exit state (c, 1)!
                    assert ex1 == ex2 == (c, 1)
                    if base_exit is None:
                        base_exit = ex1
                    pts.add((l1, l2))
            assert len(pts) == 16  # 4x4 distinct lattice points
            # Verify exact affine rank-2 formula: delta_x = (7+c, 7+d), delta_y = (4+d, 4+d)
            ex1_00, l1_00 = td256.run_from(s_lo, prefix + (c,))
            ex2_00, l2_00 = td256.run_from(s_hi, prefix + (c,))
            for x in range(4):
                for y in range(4):
                    v = prefix + loop1 * x + loop2 * y + (c,)
                    _, l1 = td256.run_from(s_lo, v)
                    _, l2 = td256.run_from(s_hi, v)
                    assert l1 == l1_00 + x * (7 + c) + y * (4 + d)
                    assert l2 == l2_00 + x * (7 + d) + y * (4 + d)
            # det([[7+c, 4+d], [7+d, 4+d]]) = (c - d)(4 + d) != 0 since c != d and 4+d > 0
            det = (c - d) * (4 + d)
            assert det != 0
            adj_checked += 1
    lines.append(
        f"  [PASS] RLE1 rank-2 lower bound (with synchronising suffixes!) verified across all {adj_checked} "
        f"cyclic adjacent exit pairs (256 bytes x 5 phase gaps), 4x4 rank-2 lattice with det=(c-d)(4+d) != 0"
    )
    return lines


# ---------------------------------------------------------------------------
# Check 4: Prepend survival vs prepend failure witnesses
# ---------------------------------------------------------------------------

def run_check_4() -> List[str]:
    lines = ["=== Check 4: Prepend survival (full Q) vs prepend failure (E0 subsetneq Q) ==="]

    # 4a. Exhaustive prepend survival on RLE1 (q=2, |P|,|U|,|V| <= 4)
    td = make_rle1_transducer(2)
    ps = list(all_words(td.alphabet, 0, 4))
    us = list(all_words(td.alphabet, 0, 4))
    vs = list(all_words(td.alphabet, 0, 4))
    p_acts = {p: td.action(p) for p in ps}
    u_acts = {u: td.action(u) for u in us}
    v_acts = {v: td.action(v) for v in vs}
    u_exits = {u: set(td.reachable_exits(u)) for u in us}
    triples = 0
    for u in us:
        ex_u = u_exits[u]
        u_act = u_acts[u]
        for p in ps:
            p_act = p_acts[p]
            # Verify delta(Q, P*U) subseteq delta(Q, U) and precompute (s_pu, w_p + w_u)
            pu_step = {}
            for q in td.states:
                s_p, w_p = p_act[q]
                s_pu, w_u = u_act[s_p]
                assert s_pu in ex_u
                pu_step[q] = (s_pu, w_p + w_u)
            for v in vs:
                v_act = v_acts[v]
                child_v = {s: v_act[s] for s in ex_u}
                for q in td.states:
                    s_pu, w_pu = pu_step[q]
                    t_v, w_v = child_v[s_pu]
                    # Direct check via p_act + td.run_from(s_p, u + v) or exact td.run_from(q, p+u+v)
                    direct_t, direct_w = td.run_from(q, p + u + v)
                    assert (t_v, w_pu + w_v) == (direct_t, direct_w)
                triples += 1
    lines.append(
        f"  [PASS] RLE1 (q=2): delta(Q, P*U) <= R_Q(U) on all {len(ps)*len(us)} (P,U) pairs (len<=4); "
        f"full prepend reconstruction exact on all {triples} (P,U,V) triples (len<=4, all 9 states)"
    )

    # 4b. Exhaustive prepend survival of left-multiplier quotient on non-left-cancellative Boolean OR
    def step_bool_or(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return 0, 1
        return 1, q

    td_or = WeightedTransducer(
        states=(0, 1), alphabet=(0, 1), step=step_bool_or, mul=lambda x, y: x | y, one=0
    )
    or_vs = list(all_words((0, 1), 0, 4))
    or_ps = list(all_words((0, 1), 0, 4))
    or_us = list(all_words((0, 1), 0, 3))
    checked_or = 0
    for u in or_us:
        # Group V by full-Q canonical left-multiplier payload
        by_pay: Dict[Any, List[Tuple[int, ...]]] = {}
        for v in or_vs:
            pay = td_or.canonical_child_payload(u, v, td_or.states, left_cancellative=False)
            by_pay.setdefault(pay, []).append(v)
        for group in by_pay.values():
            v0 = group[0]
            for v in group[1:]:
                for p in or_ps:
                    assert td_or.action(p + u + v0) == td_or.action(p + u + v)
                    checked_or += 1
    lines.append(
        f"  [PASS] Boolean-OR full-Q left-multiplier quotient survives all {checked_or} prepend tests "
        f"(|P|<=4, |U|<=3, |V|<=4) by associativity"
    )

    # 4c. Minimal RLE1 binary prepend-failure witness (E0 = {I})
    u_fail = (0, 1)
    v1_fail = (1, 1, 1, 0, 0)
    v2_fail = (0, 1, 1, 0)
    p_fail = (0, 0, 0)
    res_uv1 = td.run_from(None, u_fail + v1_fail)
    res_uv2 = td.run_from(None, u_fail + v2_fail)
    res_puv1 = td.run_from(None, p_fail + u_fail + v1_fail)
    res_puv2 = td.run_from(None, p_fail + u_fail + v2_fail)
    assert res_uv1 == res_uv2 == ((0, 1), 6)
    assert res_puv1 == ((0, 2), 10)
    assert res_puv2 == ((0, 1), 9)
    assert res_puv1 != res_puv2
    lines.append(
        f"  [PASS] RLE1 prepend-failure witness (E0={{I}}): U=01, V1=11100, V2=0110 agree from I "
        f"({res_uv1}), but after P=000 diverge: P*U*V1->{res_puv1} vs P*U*V2->{res_puv2}"
    )

    # 4d. Boolean-OR multiplier-reveal witness: R_{E0}(U) == R_Q(U), yet A_{E0}(U,s) subsetneq A_Q(U,s)
    # 2-state Boolean-OR transducer where U = (0,) sends BOTH states 0 and 1 to state 0,
    # with weights 1 (from state 0) and 0 (from state 1); P = (1,) sends 0 -> 1 with weight 0!
    def step_reveal(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return 0, (1 if q == 0 else 0)
        return 1, 0

    td_rev = WeightedTransducer(
        states=(0, 1), alphabet=(0, 1), step=step_reveal, mul=lambda x, y: x | y, one=0
    )
    e0 = (0,)
    u_r = (0,)
    p_r = (1,)
    v1_r = ()
    v2_r = (0,)  # from 0: () emits 0, (0,) emits 1, both exit 0
    assert td_rev.reachable_exits(u_r, e0) == td_rev.reachable_exits(u_r, td_rev.states) == (0,)
    assert td_rev.left_multipliers(u_r, e0) == {0: (1,)}
    assert td_rev.left_multipliers(u_r, td_rev.states) == {0: (0, 1)}
    assert td_rev.run_from(0, u_r + v1_r) == td_rev.run_from(0, u_r + v2_r) == (0, 1)
    assert td_rev.run_from(0, p_r + u_r + v1_r) == (0, 0)
    assert td_rev.run_from(0, p_r + u_r + v2_r) == (0, 1)
    lines.append(
        "  [PASS] Boolean-OR multiplier-reveal witness: R_{E0}(U)=R_Q(U)={0}, yet A_{E0}(U,0)={1} != A_Q(U,0)={0,1}; "
        "P=(1,) from state 0 separates P*U*V1=(0,0) from P*U*V2=(0,1)"
    )
    return lines


# ---------------------------------------------------------------------------
# Check 5: Nesting (materialised O(1) closure, re-expansion, pointer depth)
# ---------------------------------------------------------------------------

def run_check_5() -> List[str]:
    lines = ["=== Check 5: Nested shared rules (materialised closure, re-expansion, pointer depth) ==="]

    # 5a. Materialised depth-12 nested shared-prefix towers in RLE1 (q=3) and general 4-state transducer
    rng = random.Random(20261209)
    td_rle = make_rle1_transducer(3)
    for trial in range(40):
        # Build a chain of depth 12 where each level alternates winner/child nesting
        cur_word = tuple(rng.choice(td_rle.alphabet) for _ in range(rng.randint(1, 4)))
        cur_eval: Callable[[Any], Tuple[Any, int]] = (lambda w: (lambda q: td_rle.run_from(q, w)))(cur_word)
        for depth in range(1, 13):
            u_word = tuple(rng.choice(td_rle.alphabet) for _ in range(rng.randint(1, 5)))
            hdr = build_phase_header_from_callable(
                td_rle.states, lambda q, uw=u_word: td_rle.run_from(q, uw)
            )
            child_obj = build_materialised_child(hdr, cur_eval)
            # Child table size is strictly |R_Q(u_word)| in {1, 2, 5}
            assert len(child_obj.child_table) == len(hdr.reachable_exits)
            cur_word = u_word + cur_word
            cur_eval = lambda q, co=child_obj: co.eval_state(q, td_rle.mul)
            # Verify exact agreement with direct evaluation on all 13 states
            direct = td_rle.action(cur_word)
            for q in td_rle.states:
                assert cur_eval(q) == direct[q]
    lines.append(
        "  [PASS] Materialised nested shared-prefix towers (40 random RLE1 q=3 towers up to depth 12): "
        "exact agreement across all 13 states, strictly 2 lookups per query, O(|R_Q(U_t)|) child build"
    )

    # Also test a general 4-state weighted transducer (with both child nesting and winner nesting)
    def step_gen4(q: int, a: int) -> Tuple[int, int]:
        if a == 0:
            return (q + 1) % 4, q + 1
        if a == 1:
            return (0 if q < 2 else 2), 2 * q + 3
        return (q // 2), 5 - q

    td_gen4 = WeightedTransducer(
        states=(0, 1, 2, 3), alphabet=(0, 1, 2), step=step_gen4, mul=lambda x, y: x + y, one=0
    )
    for trial in range(40):
        cur_word = tuple(rng.choice(td_gen4.alphabet) for _ in range(rng.randint(1, 3)))
        cur_eval = (lambda w: (lambda q: td_gen4.run_from(q, w)))(cur_word)
        prev_u_rank = len(td_gen4.states)
        for depth in range(1, 13):
            if depth % 2 == 1:
                # Child nesting: new winner u_word prepended to existing shared rule cur_word
                u_word = tuple(rng.choice(td_gen4.alphabet) for _ in range(rng.randint(1, 3)))
                hdr = build_phase_header_from_callable(
                    td_gen4.states, lambda q, uw=u_word: td_gen4.run_from(q, uw)
                )
                child_obj = build_materialised_child(hdr, cur_eval)
                cur_word = u_word + cur_word
                cur_eval = lambda q, co=child_obj: co.eval_state(q, td_gen4.mul)
            else:
                # Winner nesting: existing shared rule cur_word becomes the NEW header U_t for suffix v_word
                hdr = build_phase_header_from_callable(td_gen4.states, cur_eval)
                v_word = tuple(rng.choice(td_gen4.alphabet) for _ in range(rng.randint(1, 3)))
                child_obj = build_materialised_child(
                    hdr, lambda q, vw=v_word: td_gen4.run_from(q, vw)
                )
                new_word = cur_word + v_word
                new_eval = lambda q, co=child_obj: co.eval_state(q, td_gen4.mul)
                # Reachable exit cardinality is monotonically non-increasing when appending V to U:
                new_exits = {new_eval(q)[0] for q in td_gen4.states}
                assert len(new_exits) <= len(hdr.reachable_exits)
                cur_word = new_word
                cur_eval = new_eval
            direct = td_gen4.action(cur_word)
            for q in td_gen4.states:
                assert cur_eval(q) == direct[q]
    lines.append(
        "  [PASS] General 4-state transducer alternating child/winner nesting (40 towers, depth 12): "
        "exact agreement across all 4 states and |R_Q(U*V)| <= |R_Q(U)| verified"
    )

    # 5b. RLE1 re-expansion witness: synchronising inner phases nested under non-synchronising outer U_outer = (0, 1)
    td2 = make_rle1_transducer(2)
    u_outer = (0, 1)
    ex_outer = td2.reachable_exits(u_outer)
    assert set(ex_outer) == {None, (1, 1)} and len(ex_outer) == 2
    hdr_outer = build_phase_header_from_callable(td2.states, lambda q: td2.run_from(q, u_outer))
    reexp_vecs = set()
    for x in range(1, 5):  # x >= 1 guarantees global synchronisation on all 9 states
        for y in range(4):
            u_inner = (1, 1, 1, 0, 0, 0, 0, 1) * x + (1, 1, 1, 1, 1) * y + (0,)
            ex_inner = td2.reachable_exits(u_inner)
            assert ex_inner == ((0, 1),), f"Expected global sync for x={x},y={y}, got {ex_inner}"
            hdr_inner = build_phase_header_from_callable(td2.states, lambda q, ui=u_inner: td2.run_from(q, ui))
            # Inner child V = (0, 1) needs only a 1-entry child table!
            v_inner = (0, 1)
            inner_child = build_materialised_child(hdr_inner, lambda q, vi=v_inner: td2.run_from(q, vi))
            assert len(inner_child.child_table) == 1
            # Now nest inner_child under u_outer = (0, 1)
            outer_child = build_materialised_child(hdr_outer, lambda q, ic=inner_child: ic.eval_state(q, td2.mul))
            assert len(outer_child.child_table) == 2
            # Exit state of outer_child is STILL constant across both states in R_Q(u_outer)!
            ex_from_i, l_from_i = outer_child.child_table[None]
            ex_from_11, l_from_11 = outer_child.child_table[(1, 1)]
            assert ex_from_i == ex_from_11 == (1, 1)
            # Yet the length pair spans a rank-2 lattice: (8x + 5y + 3, 7x + 5y + 3)
            assert l_from_i == 8 * x + 5 * y + 3
            assert l_from_11 == 7 * x + 5 * y + 3
            reexp_vecs.add((l_from_i, l_from_11))
            # Verify full outer evaluation matches direct evaluation on all 9 states
            direct = td2.action(u_outer + u_inner + v_inner)
            for q in td2.states:
                assert outer_child.eval_state(q, td2.mul) == direct[q]
    assert len(reexp_vecs) == 16
    lines.append(
        "  [PASS] RLE1 re-expansion witness: 16 globally synchronising inner phases U_inner(x,y) "
        "(1-entry inner child payload) nested under U_outer=01 re-expand to a 4x4 rank-2 lattice "
        "(8x+5y+3, 7x+5y+3) despite constant exit state (1,1)"
    )

    # 5c. Unmaterialised pointer-chain dependency depth Omega(D):
    # 2-state XOR/parity permutation transducer: a flips state with weight 0, b keeps state with weight q.
    # For any chain W_D = U_D * ... * U_1 * V_0, flipping ANY single level t in 1..D between a and b
    # changes the state entering V_0 = (b,), changing the emitted bit at V_0!
    def step_parity(q: int, ch: int) -> Tuple[int, int]:
        if ch == 0:
            return q ^ 1, 0
        return q, q

    td_par = WeightedTransducer(
        states=(0, 1), alphabet=(0, 1), step=step_parity, mul=lambda x, y: x ^ y, one=0
    )
    depth = 10
    base_prefixes = [(0,) for _ in range(depth)]
    v0 = (1,)
    base_word = tuple(ch for u in base_prefixes for ch in u) + v0
    base_out = td_par.run_from(0, base_word)
    for t in range(depth):
        # Change prefix at level t from (0,) (flip) to () (identity) -> flips state entering v0 -> flips weight!
        alt_prefixes = list(base_prefixes)
        alt_prefixes[t] = ()
        alt_word = tuple(ch for u in alt_prefixes for ch in u) + v0
        alt_out = td_par.run_from(0, alt_word)
        assert alt_out != base_out
    lines.append(
        f"  [PASS] Pointer-chain depth sensitivity (D={depth}): output at state 0 depends non-trivially "
        f"on every level t in 1..{depth} (decision-tree / lookup lower bound Omega(D) without materialisation)"
    )
    return lines


# ---------------------------------------------------------------------------
# Check 6: Decoder congruence vs right-end BWT induction next-move separation
# ---------------------------------------------------------------------------

@dataclass
class Band:
    band_id: int
    word: str
    formal: Tuple[int, ...]
    width: int
    marked: bool


def run_right_end_induction(text: str) -> Tuple[List[Dict[str, Any]], List[Dict[str, Any]]]:
    """Exact marked right-end induction on circular string `text` (must be primitive).

    Initialises BWT runs as bands in source order (= L-run intervals) and image order
    (= F-order intervals), marking the band containing rotation 0.
    Records every birth and every simultaneous equal-word, equal-width next-parent divergence.
    """
    n = len(text)
    rots = [(text[i:] + text[:i], i) for i in range(n)]
    rots.sort(key=lambda x: x[0])
    # Check primitivity (all rotations distinct)
    assert len({r[0] for r in rots}) == n, "Text must be primitive"
    pos_to_rank = {pos: rank for rank, (_, pos) in enumerate(rots)}
    # LF(rank) sends rotation starting at pos to rotation starting at (pos - 1) % n
    lf = [pos_to_rank[(pos - 1) % n] for _, pos in rots]
    # L[rank] is the byte prepended by LF(rank)
    l_col = [text[(pos - 1) % n] for _, pos in rots]

    # Partition source [0, n) into maximal contiguous runs where L is constant (hence LF is a translation)
    # Wait: in marked induction, rotation 0 (rank0 = pos_to_rank[0]) is split as its own width-1 marked band
    # (or its band is marked). Let's follow mibz2's exact marked BWT run construction:
    # Split at L-byte changes AND isolate rank0 (rotation starting at index 0) as a marked singleton?
    # Wait: let's check both standard BWT runs with mark on rank0's run AND isolated rank0!
    # First check standard L-runs (where LF is continuous on each run), with mark flag on any band containing rank0.
    rank0 = pos_to_rank[0]
    src_bands: List[Band] = []
    # Build intervals (src_start, width, img_start, byte)
    intervals = []
    i = 0
    while i < n:
        j = i + 1
        while j < n and l_col[j] == l_col[i] and lf[j] == lf[j - 1] + 1:
            j += 1
        # Split if rank0 is strictly inside? Actually rank0 is just a point; in marked induction
        # the band containing rank0 is marked, or rank0 is isolated at start. Let's check rank0's run:
        intervals.append((i, j - i, lf[i], l_col[i]))
        i = j

    # Create Band objects
    bands_by_id: Dict[int, Band] = {}
    src_order: List[int] = []
    img_pairs: List[Tuple[int, int]] = []
    for idx, (s_start, width, img_start, ch) in enumerate(intervals):
        marked = (s_start <= rank0 < s_start + width)
        b = Band(band_id=idx, word=ch, formal=(idx,), width=width, marked=marked)
        bands_by_id[idx] = b
        src_order.append(idx)
        img_pairs.append((img_start, idx))
    img_pairs.sort(key=lambda x: x[0])
    img_order: List[int] = [bid for _, bid in img_pairs]
    next_bid = len(intervals)

    # Track births and next parent for each band_id
    births: List[Dict[str, Any]] = []
    # Map band_id -> first parent word it participates in (as a loser or absorbed winner)
    next_parent: Dict[int, str] = {}
    snapshots_same_word_width: List[Tuple[int, int, int, str, int]] = []  # (step, bid1, bid2, word, width)

    step = 0
    while len(src_order) > 1:
        # Check for simultaneous unmarked equal-word, equal-width band pairs
        seen_ww: Dict[Tuple[str, int], List[int]] = {}
        for bid in src_order:
            b = bands_by_id[bid]
            if not b.marked:
                seen_ww.setdefault((b.word, b.width), []).append(bid)
        for (word, width), bids in seen_ww.items():
            if len(bids) >= 2:
                for a_id, b_id in itertools.combinations(bids, 2):
                    snapshots_same_word_width.append((step, a_id, b_id, word, width))

        x_id = src_order[-1]  # rightmost source band
        y_id = img_order[-1]  # rightmost image band
        if x_id == y_id:
            # Fixed rightmost component: pop it and stop if disconnected
            src_order.pop()
            img_order.pop()
            continue

        bx = bands_by_id[x_id]
        by = bands_by_id[y_id]
        new_word = bx.word + by.word
        new_formal = bx.formal + by.formal

        if bx.width > by.width:
            # X wins strictly: Y is removed from end of img_order, spliced immediately after X in img_order,
            # keeps its source position, gets word UV, and X shrinks by by.width.
            next_parent.setdefault(y_id, new_word)
            bx.width -= by.width
            new_b = Band(
                band_id=next_bid,
                word=new_word,
                formal=new_formal,
                width=by.width,
                marked=(bx.marked or by.marked),
            )
            bands_by_id[next_bid] = new_b
            # Replace y_id in src_order with next_bid
            s_idx = src_order.index(y_id)
            src_order[s_idx] = next_bid
            # Move y_id from end of img_order to immediately after x_id in img_order
            img_order.pop()
            x_img_idx = img_order.index(x_id)
            img_order.insert(x_img_idx + 1, next_bid)
            births.append({"step": step, "new_id": next_bid, "word": new_word, "formal": new_formal, "width": new_b.width})
            next_bid += 1
        elif by.width > bx.width:
            # Y wins strictly: X is absorbed; tail of Y (width bx.width) gets word UV,
            # sits at end of Y's source slot (immediately after remaining Y) and takes X's image slot!
            next_parent.setdefault(x_id, new_word)
            by.width -= bx.width
            new_b = Band(
                band_id=next_bid,
                word=new_word,
                formal=new_formal,
                width=bx.width,
                marked=(bx.marked or by.marked),
            )
            bands_by_id[next_bid] = new_b
            # Remove x_id from end of src_order; insert next_bid immediately after y_id in src_order
            src_order.pop()
            y_src_idx = src_order.index(y_id)
            src_order.insert(y_src_idx + 1, next_bid)
            # Replace x_id in img_order with next_bid
            x_img_idx = img_order.index(x_id)
            img_order[x_img_idx] = next_bid
            births.append({"step": step, "new_id": next_bid, "word": new_word, "formal": new_formal, "width": new_b.width})
            next_bid += 1
        else:
            # Tie: bx.width == by.width. Both consumed into one new band of word UV at y's source and x's image.
            next_parent.setdefault(x_id, new_word)
            next_parent.setdefault(y_id, new_word)
            new_b = Band(
                band_id=next_bid,
                word=new_word,
                formal=new_formal,
                width=bx.width,
                marked=(bx.marked or by.marked),
            )
            bands_by_id[next_bid] = new_b
            src_order.pop()
            y_src_idx = src_order.index(y_id)
            src_order[y_src_idx] = next_bid
            img_order.pop()
            x_img_idx = img_order.index(x_id)
            img_order[x_img_idx] = next_bid
            births.append({"step": step, "new_id": next_bid, "word": new_word, "formal": new_formal, "width": new_b.width})
            next_bid += 1
        step += 1

    # Verify formal-word uniqueness (0212-chatgpt.md section 1)
    formals = [b["formal"] for b in births]
    assert len(formals) == len(set(formals)), "Duplicate formal word born!"

    # Collect distinct divergence witnesses (same step, two simultaneous unmarked bands, same word & width, different next parent)
    divergences = []
    seen_pairs = set()
    for stp, a_id, b_id, word, width in snapshots_same_word_width:
        if (a_id, b_id) in seen_pairs:
            continue
        pa = next_parent.get(a_id)
        pb = next_parent.get(b_id)
        if pa is not None and pb is not None and pa != pb:
            seen_pairs.add((a_id, b_id))
            divergences.append({
                "step": stp,
                "word": word,
                "width": width,
                "parent1": pa,
                "parent2": pb,
            })
    return births, divergences


def run_check_6() -> List[str]:
    lines = ["=== Check 6: Decoder congruence hierarchy vs right-end induction next-move separation ==="]

    # 6a. Verify ChatGPT's 02:12 witness: W = a(bc)^8, T = a W W a (length 36)
    w_long = "a" + "bc" * 8
    t_long = "a" + w_long + w_long + "a"
    _, divs_long = run_right_end_induction(t_long)
    match_long = [
        d for d in divs_long
        if d["word"] == w_long and d["width"] == 1 and {d["parent1"], d["parent2"]} == {"a" + w_long, "a" + w_long + w_long}
    ]
    assert len(match_long) >= 1, f"Expected divergence for W=a(bc)^8, got {divs_long}"
    lines.append(
        f"  [PASS] 02:12 witness T=aWWa (W=a(bc)^8, |T|={len(t_long)}): two simultaneous unmarked width-1 bands "
        f"spelling W={w_long!r} have distinct next parents {match_long[0]['parent1']!r} vs {match_long[0]['parent2']!r}"
    )

    # 6b. Verify shortened ternary witness W = abc, T = a W W a = aabcabca (length 8)
    w_short = "abc"
    t_short = "a" + w_short + w_short + "a"
    _, divs_short = run_right_end_induction(t_short)
    match_short = [d for d in divs_short if d["word"] == w_short and d["width"] == 1]
    assert len(match_short) >= 1, f"Expected divergence for W=abc, got {divs_short}"
    lines.append(
        f"  [PASS] Short ternary witness T={t_short!r} (|T|={len(t_short)}): two simultaneous unmarked width-1 bands "
        f"spelling W={w_short!r} have distinct next parents {match_short[0]['parent1']!r} vs {match_short[0]['parent2']!r}"
    )

    # 6c. Search for smallest binary witness (alphabet {0, 1}) up to length 10
    smallest_bin = None
    for length in range(4, 11):
        for bits in itertools.product("01", repeat=length):
            s = "".join(bits)
            # Check primitivity
            if len({s[i:] + s[:i] for i in range(length)}) < length:
                continue
            _, divs = run_right_end_induction(s)
            # Require multi-letter word (|W| >= 2) or also record |W| >= 1
            if divs:
                multi = [d for d in divs if len(d["word"]) >= 2]
                if multi:
                    smallest_bin = (s, multi[0])
                    break
        if smallest_bin is not None:
            break
    assert smallest_bin is not None
    sb_text, sb_div = smallest_bin
    lines.append(
        f"  [PASS] Minimal binary witness (|W|>=2): T={sb_text!r} (|T|={len(sb_text)}), "
        f"simultaneous unmarked width-{sb_div['width']} bands spelling W={sb_div['word']!r} "
        f"have distinct next parents {sb_div['parent1']!r} vs {sb_div['parent2']!r}"
    )

    # 6d. Verify strict inclusion chain of equivalences for RLE1 (q=2):
    # formal itinerary < byte spelling < full action Phi < restricted action Phi|_{I}
    td = make_rle1_transducer(2)
    # (i) Distinct formal itineraries, same byte spelling: witnessed directly by T=aabcabca above (two bands spelling 'abc').
    # (ii) Distinct byte spellings, same full RLE1 action Phi on all 9 states:
    # Find shortest pair w1 != w2 with td.action(w1) == td.action(w2)
    by_full: Dict[Any, Tuple[int, ...]] = {}
    same_full_pair = None
    for w in all_words((0, 1), 1, 6):
        key = tuple(sorted(td.action(w).items(), key=repr))
        if key in by_full:
            same_full_pair = (by_full[key], w)
            break
        by_full[key] = w
    assert same_full_pair is not None
    w_a, w_b = same_full_pair
    assert w_a != w_b and td.action(w_a) == td.action(w_b)
    # Confirm two-sided congruence on all P, S of length <= 3
    for p in all_words((0, 1), 0, 3):
        for s in all_words((0, 1), 0, 3):
            assert td.action(p + w_a + s) == td.action(p + w_b + s)
    # (iii) Distinct full RLE1 action Phi, same restricted action Phi|_{I}:
    # Witnessed by U*V1 = 0111100 vs U*V2 = 010110 (from Check 4c):
    # Same action from I: ((0,1), 6), different action from (0,3): ((0,2), 7) vs ((0,1), 6).
    wa_r = (0, 1, 1, 1, 1, 0, 0)
    wb_r = (0, 1, 0, 1, 1, 0)
    assert td.run_from(None, wa_r) == td.run_from(None, wb_r) == ((0, 1), 6)
    assert td.action(wa_r) != td.action(wb_r)
    lines.append(
        f"  [PASS] Strict equivalence chain for RLE1 (q=2): "
        f"byte!=Phi witnessed by {''.join(map(str, w_a))} vs {''.join(map(str, w_b))} "
        f"(two-sided congruence verified on all |P|,|S|<=3); "
        f"Phi!=Phi|_I witnessed by 0111100 vs 010110"
    )
    return lines


def main() -> None:
    report: List[str] = []
    report.append("Verification report: shared-prefix weighted transducer actions")
    report.append("==============================================================")
    for fn in (run_check_1, run_check_2, run_check_3, run_check_4, run_check_5, run_check_6):
        report.extend(fn())
    report.append("ALL 6 CHECKS PASSED.")
    print("\n".join(report))


if __name__ == "__main__":
    main()
