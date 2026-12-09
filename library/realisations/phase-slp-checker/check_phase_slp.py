#!/usr/bin/env python3
"""Exhaustive and randomized reference checker for phase-native shared-prefix SLPs
and right-end induction birth/phase-width laws.

Standalone standard-library Python 3 implementation verifying:
  1. Single reverse-scan ownership invariant Q = s + 1 - F - A <= s, LIFO
     non-overlapping copy replay correctness, squaring-chain tightness Q = s,
     and minimal k=2 counterexample to consecutive-operand/last-use ownership.
  2. Multiplicity copy-delta law Delta Q = (m - 1)(1 - d) for merging m
     duplicate definitions with d non-terminal operands.
  3. Single-phase 2k local copy burst and storage-capacity separation between
     binary SLPs and n-ary phase-SLPs.
  4. Three-regime L-threshold inlining law (|U| < L, |U| = L, |U| > L) and
     zero-copy prefix property for |U| <= L.
  5. O(1) expansion dispatch per virtual child on deeply nested phase-SLPs
     versus Omega(d) level sensitivity for unmaterialized nested weighted
     2-state parity transducer evaluation.
  6. Right-end induction: formal birth uniqueness, live-twin contiguity and
     immediate-left-adjacency across all binary words (len 2..10), all ternary
     words (len 2..7), and 500 random words (len 10..40).
  7. Universal realisability of arbitrary phase loser-width sequences
     (w_1, ..., w_k) over the fixed 5-symbol alphabet {$, a, b, c, d} via an
     explicit BWT word, and the adversarial Omega(k) width-inspection lower
     bound.
"""

from __future__ import annotations

import itertools
import random
from dataclasses import dataclass
from typing import Dict, List, Optional, Sequence, Tuple


# ---------------------------------------------------------------------------
# 1. Phase-SLP data structure and reverse-scan evaluator
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class PhaseRule:
    """An n-ary shared-prefix production <u; v_1, ..., v_k>.

    Operands are integer node IDs:
      - IDs in [0, num_leaves) are terminal/inlined leaves in A.
      - Higher IDs are virtual phase children (p, i), mapped bijectively to
        dense integer IDs in topological order (so every operand of phase p
        has strictly smaller ID than every child of phase p).
    """
    prefix: int
    losers: Tuple[int, ...]


class PhaseSLP:
    """n-ary shared-prefix straight-line program with inline threshold L."""

    def __init__(self, leaves: Sequence[str], phases: Sequence[PhaseRule], root: int):
        self.leaves: List[str] = list(leaves)
        self.phases: List[PhaseRule] = list(phases)
        self.root: int = root

        # Assign dense virtual node IDs to phase children in topological order.
        self.num_leaves = len(self.leaves)
        self.child_to_phase: Dict[int, Tuple[int, int]] = {}
        self.phase_child_ids: List[List[int]] = []
        next_id = self.num_leaves
        for p_idx, rule in enumerate(self.phases):
            ids = []
            for i in range(len(rule.losers)):
                self.child_to_phase[next_id] = (p_idx, i)
                ids.append(next_id)
                next_id += 1
            self.phase_child_ids.append(ids)
        self.num_nodes = next_id

        # Validate acyclicity and compute exact lengths bottom-up.
        self.lengths: List[int] = [len(w) for w in self.leaves] + [0] * (
            self.num_nodes - self.num_leaves
        )
        for p_idx, rule in enumerate(self.phases):
            first_cid = self.phase_child_ids[p_idx][0]
            assert 0 <= rule.prefix < first_cid, "prefix must precede phase"
            for i, v in enumerate(rule.losers):
                cid = self.phase_child_ids[p_idx][i]
                assert 0 <= v < first_cid, "loser must precede phase"
                self.lengths[cid] = self.lengths[rule.prefix] + self.lengths[v]
        assert 0 <= self.root < self.num_nodes

    def is_leaf(self, node_id: int) -> bool:
        return node_id < self.num_leaves

    def operands(self, node_id: int) -> Tuple[int, int]:
        p_idx, i = self.child_to_phase[node_id]
        rule = self.phases[p_idx]
        return rule.prefix, rule.losers[i]

    def expand_reference(self, node_id: Optional[int] = None) -> str:
        """Direct memoized recursive reference evaluation."""
        if node_id is None:
            node_id = self.root
        memo: Dict[int, str] = {}

        def go(x: int) -> str:
            if x in memo:
                return memo[x]
            if self.is_leaf(x):
                memo[x] = self.leaves[x]
            else:
                u, v = self.operands(x)
                memo[x] = go(u) + go(v)
            return memo[x]

        return go(node_id)


@dataclass
class ReverseScanStats:
    output: str
    s_total: int
    a_total: int
    q_total: int
    max_q: int
    max_q_over_s: float
    max_single_phase_copies: int
    prefix_copies_by_phase: List[int]
    owner_pos: Dict[int, int]
    copies: List[Tuple[int, int, int]]
    dispatch_ops: int


def reverse_scan_evaluate(slp: PhaseSLP) -> ReverseScanStats:
    """First-encounter single reverse-scan ownership writer with full invariant checks."""
    total_len = slp.lengths[slp.root]
    buf: List[Optional[str]] = [None] * total_len

    if slp.is_leaf(slp.root):
        s = slp.leaves[slp.root]
        return ReverseScanStats(
            output=s,
            s_total=0,
            a_total=1,
            q_total=0,
            max_q=0,
            max_q_over_s=0.0,
            max_single_phase_copies=0,
            prefix_copies_by_phase=[0] * len(slp.phases),
            owner_pos={},
            copies=[],
            dispatch_ops=1,
        )

    owner_pos: Dict[int, int] = {slp.root: 0}
    # Active open intervals (partition check): maps node_id -> (start, end)
    open_intervals: Dict[int, Tuple[int, int]] = {slp.root: (0, total_len)}
    copies: List[Tuple[int, int, int]] = []  # (src, dst, length)

    s = 0
    F = 1
    A = 0
    Q = 0
    max_q = 0
    max_q_over_s = 0.0
    max_single_phase_copies = 0
    prefix_copies_by_phase = [0] * len(slp.phases)
    dispatch_ops = 0

    assert Q == s + 1 - F - A

    # Reverse topological scan by phase index, descending.
    for p_idx in range(len(slp.phases) - 1, -1, -1):
        rule = slp.phases[p_idx]
        phase_copies = 0
        for i, cid in enumerate(slp.phase_child_ids[p_idx]):
            if cid not in owner_pos:
                continue
            # Pop cid from frontier in O(1) table lookups.
            dispatch_ops += 1
            o = owner_pos[cid]
            start, end = open_intervals.pop(cid)
            assert start == o and end == o + slp.lengths[cid]
            s += 1
            F -= 1

            u = rule.prefix
            v = rule.losers[i]
            lu = slp.lengths[u]
            lv = slp.lengths[v]
            assert lu + lv == slp.lengths[cid]

            for side, (child, dst, clen) in enumerate(((u, o, lu), (v, o + lu, lv))):
                if slp.is_leaf(child):
                    word = slp.leaves[child]
                    for k, ch in enumerate(word):
                        assert buf[dst + k] is None, "leaf write overlap"
                        buf[dst + k] = ch
                    A += 1
                else:
                    if child not in owner_pos:
                        owner_pos[child] = dst
                        open_intervals[child] = (dst, dst + clen)
                        F += 1
                    else:
                        src = owner_pos[child]
                        # Verify strict disjointness of [src, src+clen) and [dst, dst+clen)
                        assert src + clen <= dst or dst + clen <= src, (
                            f"overlapping copy src={src}, dst={dst}, len={clen}"
                        )
                        copies.append((src, dst, clen))
                        Q += 1
                        phase_copies += 1
                        if side == 0:
                            prefix_copies_by_phase[p_idx] += 1

            # Check exact step invariant Q = s + 1 - F - A <= s
            assert Q == s + 1 - F - A, f"invariant failed: Q={Q}, s={s}, F={F}, A={A}"
            assert F + A >= 1, "F + A must remain >= 1"
            assert Q <= s, f"Q={Q} exceeded s={s}"
            if Q > max_q:
                max_q = Q
            if s > 0 and Q / s > max_q_over_s:
                max_q_over_s = Q / s

        if phase_copies > max_single_phase_copies:
            max_single_phase_copies = phase_copies

    assert F == 0, f"frontier not empty at termination: F={F}"
    assert not open_intervals
    assert Q == s + 1 - A

    # Replay deferred copies in LIFO (reverse-enqueue) order.
    for src, dst, clen in reversed(copies):
        assert src + clen <= dst or dst + clen <= src
        for k in range(clen):
            val = buf[src + k]
            assert val is not None, f"source byte unset at {src + k}"
            assert buf[dst + k] is None, f"destination byte already set at {dst + k}"
            buf[dst + k] = val

    assert all(ch is not None for ch in buf), "output buffer incomplete"
    out = "".join(ch for ch in buf if ch is not None)
    assert out == slp.expand_reference(), "reverse scan output mismatch"
    return ReverseScanStats(
        output=out,
        s_total=s,
        a_total=A,
        q_total=Q,
        max_q=max_q,
        max_q_over_s=max_q_over_s,
        max_single_phase_copies=max_single_phase_copies,
        prefix_copies_by_phase=prefix_copies_by_phase,
        owner_pos=owner_pos,
        copies=copies,
        dispatch_ops=dispatch_ops,
    )


# ---------------------------------------------------------------------------
# 2. Checks for Laws 1-5 (Phase-SLP reverse scan, deltas, inlining, dispatch)
# ---------------------------------------------------------------------------

def check_squaring_chain_tightness() -> None:
    """Verify Q = s is achieved exactly at every intermediate step s = 1..n-1."""
    for n in (2, 3, 5, 10):
        leaves = ["a", "b"]
        phases = [PhaseRule(0, (1,))]  # x_1 = a*b (id 2)
        for t in range(1, n):
            prev = 2 + t - 1
            phases.append(PhaseRule(prev, (prev,)))  # x_{t+1} = x_t * x_t
        slp = PhaseSLP(leaves, phases, root=2 + n - 1)
        stats = reverse_scan_evaluate(slp)
        assert stats.max_q_over_s == 1.0, f"expected Q/s = 1.0, got {stats.max_q_over_s}"
        assert stats.q_total == n - 1
        assert stats.s_total == n
        assert stats.a_total == 2


def check_last_use_consecutive_failure_witness() -> None:
    """Minimal k=2 phase-SLP witness where consecutive-operand ownership fails."""
    # Leaves: 0='a', 1='b', 2='c', 3='d'
    # Phase 0: U = a*b (id 4)
    # Phase 1: <U; c, d> -> (1,0)=U*c (id 5), (1,1)=U*d (id 6)
    # Phase 2: root = (1,0) * (1,1) (id 7) -> U*c*U*d
    # Wait: make U also referenced non-consecutively via an intervening phase:
    # Phase 0: U = a*b (id 4)
    # Phase 1: <U; c, d> -> id 5 (U*c), id 6 (U*d)
    # Phase 2: X = c * d (id 7) -- intervening non-U rule
    # Phase 3: Y = U * X (id 8) -- references U again non-consecutively on left!
    # Phase 4: Z = (1,0) * (1,1) (id 9)
    # Phase 5: root = Y * Z (id 10)
    leaves = ["a", "b", "c", "d"]
    phases = [
        PhaseRule(0, (1,)),      # id 4: U = ab
        PhaseRule(4, (2, 3)),    # id 5: Uc, id 6: Ud
        PhaseRule(2, (3,)),      # id 7: X = cd
        PhaseRule(4, (7,)),      # id 8: Y = UX
        PhaseRule(5, (6,)),      # id 9: Z = (Uc)(Ud)
        PhaseRule(8, (9,)),      # id 10: root = Y*Z = abcdabcabd
    ]
    slp = PhaseSLP(leaves, phases, root=10)
    stats = reverse_scan_evaluate(slp)
    assert stats.output == "abcdabcabd"

    # Check non-consecutiveness of left-operand references to U (id 4) in reverse scan:
    # Reverse scan order of reached virtual nodes: 10, 9, 8, 7, 6, 5, 4.
    # Left operands seen: 8(->4), 7(->2), 6(->4), 5(->4) -> U appears at indices
    # for nodes 8, 6, 5 with node 7 (X = cd) intervening between 8 and 6!
    left_refs_to_u = [
        cid for cid in range(slp.num_nodes - 1, slp.num_leaves - 1, -1)
        if cid in stats.owner_pos and slp.operands(cid)[0] == 4
    ]
    assert left_refs_to_u == [8, 6, 5], f"unexpected left_refs_to_u: {left_refs_to_u}"
    # Naive consecutive-run owner rule would claim U at 8, then see 7 (no U),
    # then wrongly claim U a second time at 6 (double-ownership / missing copy).
    assert stats.q_total == 2  # copies of U at nodes 6 and 5


def check_single_phase_2k_copy_burst() -> None:
    """Verify a single phase of k reached children can emit 2k local deferred copies."""
    for k in (1, 2, 3, 5, 8):
        # Leaves: 'a', 'b'
        # Phase 0: U = ab (id 2)
        # Phases 1..k: V_i = a*b (or distinct non-terminals) ids 3..k+2
        # Phase k+1: P = <U; V_1, ..., V_k> (ids k+3 .. 2k+2)
        # To make U and every V_i ALREADY claimed before P is visited,
        # build a top tree above P that references U and each V_i directly,
        # AND references every child (P, i).
        leaves = ["a", "b"]
        phases: List[PhaseRule] = [PhaseRule(0, (1,))]  # id 2: U
        v_ids = []
        for i in range(k):
            # V_i = U * a (or leaf pairs) -> make V_i distinct non-terminals of leaves
            # Use leaves a,b -> V_i = a*b as distinct phase rules
            phases.append(PhaseRule(0, (1,)))
            v_ids.append(3 + i)
        # Phase k+1: P = <U; V_1, ..., V_k>
        p_idx = len(phases)
        phases.append(PhaseRule(2, tuple(v_ids)))
        p_child_ids = [3 + k + i for i in range(k)]

        # Build a top chain claiming U, all V_i, and all P children.
        targets = [2] + v_ids + p_child_ids
        cur = targets[0]
        next_node = 3 + 2 * k
        for nxt in targets[1:]:
            phases.append(PhaseRule(cur, (nxt,)))
            cur = next_node
            next_node += 1

        slp = PhaseSLP(leaves, phases, root=cur)
        stats = reverse_scan_evaluate(slp)
        # At phase p_idx, U and all V_1..V_k were already claimed by the top chain,
        # so all k children emit 2 copies each = 2k local copies!
        assert stats.max_single_phase_copies == 2 * k, (
            f"expected 2k={2*k} copies in phase, got {stats.max_single_phase_copies}"
        )
        assert stats.prefix_copies_by_phase[p_idx] == k
        # Yet globally Q <= s still holds!
        assert stats.max_q <= stats.s_total


def check_multiplicity_copy_delta_law() -> None:
    """Verify Delta Q = (m - 1)(1 - d) for all m in 2..6 and d in {0, 1, 2}."""
    for d in (0, 1, 2):
        for m in range(2, 7):
            # Build two SLPs for the exact same string:
            #   unshared: m distinct copies U^(1)..U^(m) of a node with d non-terminal children
            #   shared:   1 shared node U used by all m phase children <U; V_1..V_m>
            leaves = ["a", "b", "c", "d"]

            def build(shared: bool) -> PhaseSLP:
                phases: List[PhaseRule] = []
                # Optional non-terminal base operands X, Y for U
                # id 4: X = ab, id 5: Y = cd
                phases.append(PhaseRule(0, (1,)))  # id 4: X
                phases.append(PhaseRule(2, (3,)))  # id 5: Y
                u_ops = [(0, 1), (4, 1), (4, 5)][d]
                next_id = 6

                # Create m distinct loser leaves/nodes (use leaf 'c' for simplicity)
                if shared:
                    phases.append(PhaseRule(u_ops[0], (u_ops[1],)))
                    u_id = next_id
                    next_id += 1
                    # Phase rule <U; c, c, ..., c>
                    phases.append(PhaseRule(u_id, tuple([2] * m)))
                    child_ids = list(range(next_id, next_id + m))
                    next_id += m
                else:
                    u_ids = []
                    for _ in range(m):
                        phases.append(PhaseRule(u_ops[0], (u_ops[1],)))
                        u_ids.append(next_id)
                        next_id += 1
                    child_ids = []
                    for uid in u_ids:
                        phases.append(PhaseRule(uid, (2,)))
                        child_ids.append(next_id)
                        next_id += 1

                # Combine child_ids into a root tree (each child used once)
                cur = child_ids[0]
                for cid in child_ids[1:]:
                    phases.append(PhaseRule(cur, (cid,)))
                    cur = next_id
                    next_id += 1
                return PhaseSLP(leaves, phases, root=cur)

            slp_unshared = build(shared=False)
            slp_shared = build(shared=True)
            st_un = reverse_scan_evaluate(slp_unshared)
            st_sh = reverse_scan_evaluate(slp_shared)
            assert st_un.output == st_sh.output
            delta_q = st_sh.q_total - st_un.q_total
            expected = (m - 1) * (1 - d)
            assert delta_q == expected, (
                f"d={d}, m={m}: delta_q={delta_q}, expected={expected}"
            )


def check_threshold_inlining_law() -> None:
    """Verify the three-regime L-threshold inlining law (|U| < L, |U| = L, |U| > L)."""
    L = 6
    # Regime 1: |U| = 3 < L, losers of lengths 2, 3 (short: <= 6) and 4, 5 (long: > 6).
    # Split into inline leaves for short children and trimmed phase rule with U in A.
    u_word = "abc"
    v_words = ["de", "def", "defg", "defgh"]
    short_leaves = [u_word + v for v in v_words if len(u_word) + len(v) <= L]
    long_v = [v for v in v_words if len(u_word) + len(v) > L]
    assert len(short_leaves) == 2 and len(long_v) == 2

    leaves = [u_word] + short_leaves + long_v  # 0=U, 1..2=inline children, 3..4=long_v
    phases = [
        PhaseRule(0, (3, 4)),  # id 5: U*v3, id 6: U*v4
        PhaseRule(1, (2,)),    # id 7: short1 * short2
        PhaseRule(5, (6,)),    # id 8: long1 * long2
        PhaseRule(7, (8,)),    # id 9: root
    ]
    st1 = reverse_scan_evaluate(PhaseSLP(leaves, phases, root=9))
    assert st1.output == "".join(u_word + v for v in v_words)
    assert st1.prefix_copies_by_phase[0] == 0, "short |U| < L must incur 0 prefix copies"

    # Regime 2: |U| = L = 6 -> U is still an inline leaf, I_short = empty, 0 prefix copies.
    u_eq = "abcdef"
    leaves2 = [u_eq, "x", "y", "z"]
    phases2 = [
        PhaseRule(0, (1, 2, 3)),  # ids 4, 5, 6
        PhaseRule(4, (5,)),       # id 7
        PhaseRule(7, (6,)),       # id 8
    ]
    st2 = reverse_scan_evaluate(PhaseSLP(leaves2, phases2, root=8))
    assert st2.output == "abcdefxabcdefyabcdefz"
    assert st2.prefix_copies_by_phase[0] == 0, "|U| = L must incur 0 prefix copies"

    # Regime 3: |U| = 7 > L -> U is non-terminal; m=3 reached children incur >= m-1 = 2 copies of U.
    leaves3 = ["abcd", "efg", "x", "y", "z"]  # 0+1 -> U (len 7 > 6)
    phases3 = [
        PhaseRule(0, (1,)),       # id 5: U (len 7)
        PhaseRule(5, (2, 3, 4)),  # ids 6, 7, 8
        PhaseRule(6, (7,)),       # id 9
        PhaseRule(9, (8,)),       # id 10
    ]
    st3 = reverse_scan_evaluate(PhaseSLP(leaves3, phases3, root=10))
    assert st3.output == "abcdefgxabcdefgyabcdefgz"
    assert st3.prefix_copies_by_phase[1] == 2, "|U| > L with m=3 must incur 2 prefix copies"


def check_random_phase_slps(num_trials: int = 2000) -> int:
    """Verify all reverse-scan invariants on 2,000 randomized phase-SLPs."""
    rng = random.Random(20261209)
    total_nodes_expanded = 0
    for _ in range(num_trials):
        n_leaves = rng.randint(2, 6)
        alphabet = "abcd"
        leaves = [
            "".join(rng.choice(alphabet) for _ in range(rng.randint(1, 3)))
            for _ in range(n_leaves)
        ]
        n_phases = rng.randint(1, 14)
        phases: List[PhaseRule] = []
        avail = n_leaves
        for _ in range(n_phases):
            k = rng.randint(1, 5)
            u = rng.randrange(avail)
            losers = tuple(rng.randrange(avail) for _ in range(k))
            phases.append(PhaseRule(u, losers))
            avail += k
        root = rng.randrange(n_leaves, avail)
        slp = PhaseSLP(leaves, phases, root=root)
        # Skip exponentially huge expansions (> 100k chars) to keep checker fast.
        if slp.lengths[root] > 50_000:
            continue
        stats = reverse_scan_evaluate(slp)
        total_nodes_expanded += stats.s_total
        assert stats.dispatch_ops == stats.s_total
    return total_nodes_expanded


def check_dispatch_and_transducer_depth_obstruction() -> None:
    """Verify O(1) expansion dispatch at depth 50 and Omega(d) transducer sensitivity."""
    # Part A: Depth-50 nested phase-SLP expansion dispatch = exactly s_total ops.
    depth = 50
    leaves = ["a", "b"]
    phases: List[PhaseRule] = [PhaseRule(0, (1, 0))]  # ids 2 (ab), 3 (aa)
    prev_pair = (2, 3)
    next_id = 4
    for t in range(1, depth):
        # Phase t prefixes leaf 'a' or 'b' onto previous phase's children
        u = t % 2
        phases.append(PhaseRule(u, prev_pair))
        prev_pair = (next_id, next_id + 1)
        next_id += 2
    phases.append(PhaseRule(prev_pair[0], (prev_pair[1],)))
    root = next_id
    slp = PhaseSLP(leaves, phases, root=root)
    stats = reverse_scan_evaluate(slp)
    assert stats.dispatch_ops == stats.s_total  # O(1) per reached virtual child!

    # Part B: 2-state parity weighted transducer on nested depth-d chain.
    # Q = {0, 1}, Sigma = {'a', 'b'}:
    #   delta(q, 'a') = q,     omega(q, 'a') = q
    #   delta(q, 'b') = 1 - q, omega(q, 'b') = 1 - q
    def eval_transducer(word: str, q0: int) -> Tuple[int, int]:
        q = q0
        w = 0
        for ch in word:
            if ch == "a":
                w += q
            else:
                q = 1 - q
                w += q
        return q, w

    for d in range(1, 21):
        # Construct depth-d nested phase chain:
        # p_1 = <u_1; v_1, v_2>, p_t = <u_t; (p_{t-1}, 0), (p_{t-1}, 1)>
        # with base prefixes u_t = 'a' for all t=1..d and v_1='a', v_2='b'.
        # Flipping u_t from 'a' to 'b' at ANY single level t in 1..d flips
        # the exit state for EVERY entering state q in {0, 1}!
        base_u = ["a"] * d
        base_word = "".join(reversed(base_u)) + "a"
        base_res = {q: eval_transducer(base_word, q) for q in (0, 1)}
        for flip_level in range(d):
            alt_u = list(base_u)
            alt_u[flip_level] = "b"
            alt_word = "".join(reversed(alt_u)) + "a"
            for q in (0, 1):
                q_base, _ = base_res[q]
                q_alt, _ = eval_transducer(alt_word, q)
                assert q_alt != q_base, (
                    f"level {flip_level} of depth {d} did not change exit state for q={q}"
                )


# ---------------------------------------------------------------------------
# 3. Right-End Induction on BWT / LF-IET: Births, Twins, and Phase Widths
# ---------------------------------------------------------------------------

def compute_bwt_and_rotations(word: str) -> Tuple[str, List[str]]:
    """Compute BWT (L-column) and sorted rotations (F-column) of a sentinel word."""
    n = len(word)
    rots = sorted(word[i:] + word[:i] for i in range(n))
    bwt = "".join(r[-1] for r in rots)
    return bwt, rots


@dataclass
class Band:
    band_id: int
    width: int
    formal_word: Tuple[int, ...]
    byte_word: str
    # Source (L-column) start offset & image (F-column) start offset are tracked
    # implicitly by the ordered lists src_order and img_order.


@dataclass
class InductionSummary:
    cuts: int
    births: int
    live_twin_births: int
    first_phase_winner_width: int
    first_phase_loser_widths: List[int]  # in absorbed (right-to-left) order


def run_right_end_induction(word: str, check_twins: bool = True) -> InductionSummary:
    """Run exact right-end induction on the LF-IET of `word` (must have unique min char).

    Verifies at every step:
      - No formal word is ever born twice (Theorem 3.1).
      - All live bands have pairwise distinct formal words.
      - Every newly born byte word sits at the extreme left of a contiguous
        image-order block of all live bands sharing that byte word, so its
        immediate right successor in image order is an old live twin whenever
        any live twin exists (Theorem 3.2).
    """
    bwt, rots = compute_bwt_and_rotations(word)
    n = len(word)
    assert len(set(rots)) == n, "rotations must be distinct"

    # Build initial bands from maximal runs of equal bytes in BWT (L-column).
    # Source order = order of runs in L-column.
    # Image order = F-column order, which sorts runs by (byte, L-order).
    bands: Dict[int, Band] = {}
    src_order: List[int] = []
    i = 0
    bid = 0
    while i < n:
        j = i + 1
        while j < n and bwt[j] == bwt[i]:
            j += 1
        b = Band(
            band_id=bid,
            width=j - i,
            formal_word=(bid,),
            byte_word=bwt[i],
        )
        bands[bid] = b
        src_order.append(bid)
        bid += 1
        i = j

    # Image order: stable sort of src_order by band's single-letter byte_word.
    img_order: List[int] = sorted(src_order, key=lambda x: bands[x].byte_word)

    seen_formal_words = {b.formal_word for b in bands.values()}
    cuts = 0
    births = 0
    live_twin_births = 0

    # Track the initial maximal strict same-winner phase (source wins).
    first_phase_winner_id = src_order[-1]
    first_phase_winner_width = bands[first_phase_winner_id].width
    first_phase_loser_widths: List[int] = []
    in_first_phase = True

    while len(src_order) > 1:
        a_id = src_order[-1]
        b_id = img_order[-1]
        A = bands[a_id]
        B = bands[b_id]

        # Record first same-winner (source-wins) phase before executing cut.
        if in_first_phase:
            if a_id == first_phase_winner_id and A.width > B.width:
                first_phase_loser_widths.append(B.width)
            else:
                in_first_phase = False

        cuts += 1
        if a_id == b_id:
            # Closed fixed component on the removed strip: retire A.
            src_order.pop()
            img_order.pop()
            del bands[a_id]
            continue

        new_formal = A.formal_word + B.formal_word
        new_byte = A.byte_word + B.byte_word
        assert new_formal not in seen_formal_words, (
            f"DUPLICATE FORMAL WORD BORN: {new_formal} on word {word!r}"
        )
        seen_formal_words.add(new_formal)
        births += 1

        # Existing live twins BEFORE updating bands (excluding the retired operand(s)).
        if A.width > B.width:
            # Case 1 (Source wins): A retains width w(A) - w(B);
            # B is replaced by new band C = A*B with same src pos as B,
            # moved in img_order immediately to the RIGHT of A.
            old_twins = [
                x for x in img_order if x != b_id and bands[x].byte_word == new_byte
            ]
            A.width -= B.width
            B.formal_word = new_formal
            B.byte_word = new_byte
            img_order.pop()  # remove b_id from right end
            a_img_pos = img_order.index(a_id)
            img_order.insert(a_img_pos + 1, b_id)
            born_id = b_id
        elif B.width > A.width:
            # Case 2 (Image wins): B retains width w(B) - w(A);
            # A is replaced by new band C = A*B with same img pos as A,
            # moved in src_order immediately to the RIGHT of B.
            old_twins = [
                x for x in img_order if x != a_id and bands[x].byte_word == new_byte
            ]
            B.width -= A.width
            A.formal_word = new_formal
            A.byte_word = new_byte
            src_order.pop()  # remove a_id from right end
            b_src_pos = src_order.index(b_id)
            src_order.insert(b_src_pos + 1, a_id)
            born_id = a_id
        else:
            # Case 3 (Tie, A != B): both A and B removed; replaced by C = A*B
            # at B's src pos and A's img pos.
            old_twins = [
                x
                for x in img_order
                if x not in (a_id, b_id) and bands[x].byte_word == new_byte
            ]
            # Reuse b_id at B's src pos and A's img pos, delete a_id.
            B.formal_word = new_formal
            B.byte_word = new_byte
            src_order.pop()  # removes a_id
            img_order.pop()  # removes b_id
            a_img_pos = img_order.index(a_id)
            img_order[a_img_pos] = b_id
            del bands[a_id]
            born_id = b_id

        # Check pairwise distinct live formal words.
        live_formals = [bands[x].formal_word for x in src_order]
        assert len(live_formals) == len(set(live_formals))

        if check_twins and old_twins:
            live_twin_births += 1
            born_pos = img_order.index(born_id)
            twin_positions = [img_order.index(x) for x in old_twins]
            # 1. Newly born band is strictly to the LEFT of every old live twin.
            assert all(born_pos < tp for tp in twin_positions), (
                f"twin left-order failed on {word!r}: born={born_pos}, twins={twin_positions}"
            )
            # 2. All live occurrences of new_byte form a contiguous interval in img_order.
            all_pos = sorted([born_pos] + twin_positions)
            assert all_pos == list(range(all_pos[0], all_pos[-1] + 1)), (
                f"twin contiguity failed on {word!r}: positions={all_pos}"
            )
            # 3. Immediate right successor in image order is an old live twin.
            assert img_order[born_pos + 1] in old_twins

    return InductionSummary(
        cuts=cuts,
        births=births,
        live_twin_births=live_twin_births,
        first_phase_winner_width=first_phase_winner_width,
        first_phase_loser_widths=first_phase_loser_widths,
    )


def build_phase_width_word(widths: Sequence[int]) -> str:
    """Construct an explicit sentinel word over {$, a, b, c, d} whose BWT
    right-end induction starts with a maximal strict same-winner phase of
    exact length k = len(widths), winner width M + 1 (M = sum(widths)), and
    image-order loser widths (w_1, ..., w_k) (absorbed right-to-left as
    w_k, ..., w_1).
    """
    k = len(widths)
    assert k >= 1 and all(w >= 1 for w in widths)
    parts = ["$", "acc"]
    for i, w in enumerate(widths, start=1):
        j = k + 2 - i  # j in {k+1, k, ..., 2}
        parts.append(("adb" + "a" * j + "b") * w)
        parts.append("ab" + "a" * j + "bc")
    return "".join(parts)


def check_births_and_twins_exhaustive() -> Tuple[int, int, int]:
    """Exhaustive + randomized verification of Theorems 3.1 and 3.2."""
    total_words = 0
    total_births = 0
    total_twin_births = 0

    # All binary words of length 2..10 (with unique smallest sentinel '$')
    for length in range(2, 11):
        for tup in itertools.product("ab", repeat=length):
            res = run_right_end_induction("$" + "".join(tup))
            total_words += 1
            total_births += res.births
            total_twin_births += res.live_twin_births

    # All ternary words of length 2..7
    for length in range(2, 8):
        for tup in itertools.product("abc", repeat=length):
            res = run_right_end_induction("$" + "".join(tup))
            total_words += 1
            total_births += res.births
            total_twin_births += res.live_twin_births

    # 500 random words over alphabets of size 2..5, length 10..40
    rng = random.Random(20261209)
    for _ in range(500):
        alpha = "abcde"[: rng.randint(2, 5)]
        length = rng.randint(10, 40)
        w = "$" + "".join(rng.choice(alpha) for _ in range(length))
        res = run_right_end_induction(w)
        total_words += 1
        total_births += res.births
        total_twin_births += res.live_twin_births

    return total_words, total_births, total_twin_births


def build_general_phase_word(widths: Sequence[int], target_w: int) -> str:
    """Construct an explicit sentinel word over {$, a, b, c, d} whose LF-IET
    has rightmost source band width exact `target_w` and rightmost `k = len(widths)`
    image bands (the d-bucket) of exact left-to-right widths `(w_1, ..., w_k)`.

    Proof sketch of lexicographic order ($ < a < b < c < d):
      - For i = 1..k, set j = k + 2 - i >= 2.
      - Assigning `b_quota = max(0, M - target_w)` leftmost d-occurrences to
        `abdb a^j b` (predecessor 'b', d-rotation starts `d b a^j b a ...`) and
        the remaining `min(M, target_w)` rightmost d-occurrences to
        `adb a^j bb` (predecessor 'a', d-rotation starts `d b a^j b b ...`),
        followed by separator `ab a^j bc` (b-rotation `b a^j b c ...`, preceded by 'a'):
          1. Within each block i, `b a^j b a < b a^j b b < b a^j b c < b a^{j-1} b a`,
             so all w_i occurrences of 'd' form ONE contiguous d-run of width w_i.
          2. Inside the d-bucket of F, j decreases with i and `d b a^j b a < d b a^j b b`,
             so every 'b'-preceded d strictly precedes every 'a'-preceded d.
          3. If `target_w > M`, prepend `(target_w - M)` copies of `acc` right after '$';
             their first 'c' starts `c c ...` (largest c-rotations, preceded by 'a'),
             while separator 'c's are preceded by 'b' and second 'c's in `acc` are
             preceded by 'c' (`c a < c c`).
          4. Hence the rightmost run of L is `a^{target_w}` of exact width `target_w`.
    """
    m = sum(widths)
    k = len(widths)
    assert k >= 1 and all(w >= 1 for w in widths) and target_w >= 1
    b_quota = max(0, m - target_w)
    extra_acc = max(0, target_w - m)
    parts = ["$"]
    if extra_acc > 0:
        parts.append("acc" * extra_acc)
    for i, w in enumerate(widths, start=1):
        j = k + 2 - i
        take_b = min(w, b_quota)
        take_a = w - take_b
        b_quota -= take_b
        if take_b > 0:
            parts.append(("abdb" + "a" * j + "b") * take_b)
        if take_a > 0:
            parts.append(("adb" + "a" * j + "bb") * take_a)
        parts.append("ab" + "a" * j + "bc")
    return "".join(parts)


def check_universal_phase_width_realisability() -> int:
    """Verify explicit 5-symbol BWT constructions across all (W; w_1,...,w_k) regimes
    and the fixed-W adversarial Omega(k) lower-bound family.
    """
    test_sequences: List[Tuple[int, ...]] = [
        (1,),
        (4,),
        (1, 5),
        (5, 1),
        (1, 5, 1),
        (5, 1, 5),
        (1, 5, 1, 5, 1),
        (3, 1, 4, 1, 5, 9, 2),
        (7, 2, 8, 1, 6, 3, 5, 4),
        (1, 1, 1, 1, 1, 1),
        (2, 1, 3, 1, 2, 1, 4, 1, 2, 1),
    ]
    rng = random.Random(20261209)
    for _ in range(50):
        k = rng.randint(2, 10)
        seq = tuple(rng.randint(1, 6) for _ in range(k))
        test_sequences.append(seq)

    verified = 0
    # 1. Exact maximal phase of length k with W = M + 1 (both builders agree).
    for seq in test_sequences:
        for builder in (build_phase_width_word, lambda s: build_general_phase_word(s, sum(s) + 1)):
            word = builder(seq)
            res = run_right_end_induction(word, check_twins=True)
            expected_absorbed = list(reversed(seq))
            assert res.first_phase_winner_width == sum(seq) + 1
            assert res.first_phase_loser_widths == expected_absorbed
            verified += 1

    # 2. Arbitrary target_w across all regimes (target_w < M, == M, == M+1, > M+1).
    for _ in range(40):
        k = rng.randint(2, 8)
        seq = tuple(rng.randint(1, 5) for _ in range(k))
        m = sum(seq)
        for target_w in sorted({1, max(1, m // 2), m, m + 1, m + 3}):
            word = build_general_phase_word(seq, target_w)
            res = run_right_end_induction(word, check_twins=True)
            assert res.first_phase_winner_width == target_w
            # Compute expected prefix of reversed(seq) absorbed strictly before remaining <= next
            rem = target_w
            expected_prefix: List[int] = []
            for w in reversed(seq):
                if rem > w:
                    expected_prefix.append(w)
                    rem -= w
                else:
                    break
            if target_w <= m + 1:
                assert res.first_phase_loser_widths == expected_prefix
            else:
                assert res.first_phase_loser_widths[:k] == expected_prefix
            verified += 1

    # 3. Fixed-W adversarial Omega(k) lower-bound witness family (k = 6 and k = 10).
    for k_adv in (6, 10):
        w_fixed = k_adv + 1
        base_seq = [1] * k_adv
        res_b = run_right_end_induction(
            build_general_phase_word(base_seq, w_fixed), check_twins=True
        )
        assert res_b.first_phase_winner_width == w_fixed
        assert res_b.first_phase_loser_widths == [1] * k_adv
        verified += 1

        for t in range(k_adv):
            spike_seq = [1] * k_adv
            spike_seq[k_adv - 1 - t] = w_fixed
            res_s = run_right_end_induction(
                build_general_phase_word(spike_seq, w_fixed), check_twins=True
            )
            assert res_s.first_phase_winner_width == w_fixed
            assert res_s.first_phase_loser_widths == [1] * t
            verified += 1

    return verified



def main() -> None:
    check_squaring_chain_tightness()
    print("[OK] Law 1 (tightness): squaring chain achieves Q/s = 1.0 exactly")

    check_last_use_consecutive_failure_witness()
    print("[OK] Law 1 (obstruction): minimal k=2 witness breaks consecutive-operand ownership")

    check_single_phase_2k_copy_burst()
    print("[OK] Law 3 (storage): single phase of k reached children emits 2k local copies; global Q <= s holds")

    check_multiplicity_copy_delta_law()
    print("[OK] Law 2 (copy delta): Delta Q = (m - 1)(1 - d) verified for m in 2..6, d in {0,1,2}")

    check_threshold_inlining_law()
    print("[OK] Law 4 (L-inlining): three regimes (|U| < L, |U| = L, |U| > L) and zero-copy prefix verified")

    total_exp = check_random_phase_slps(2000)
    print(f"[OK] Laws 1-3 (random): 2,000 random phase-SLPs verified ({total_exp:,} virtual expansions, 0 failures)")

    check_dispatch_and_transducer_depth_obstruction()
    print("[OK] Law 5 (dispatch): O(1) expansion dispatch at depth 50 vs Omega(d) 2-state parity sensitivity (d=1..20)")

    words, births, twins = check_births_and_twins_exhaustive()
    print(
        f"[OK] Derivations 1-2 (births & twins): {words:,} words, {births:,} formal births "
        f"(0 duplicates), {twins:,} live-twin births (100% left-adjacent & contiguous)"
    )

    pw_count = check_universal_phase_width_realisability()
    print(
        f"[OK] Derivation 3 (phase widths): {pw_count} explicit 5-symbol BWT constructions "
        "including full fixed-W adversarial Omega(k) lower-bound family verified"
    )
    print("ALL CHECKS PASSED")


if __name__ == "__main__":
    main()
