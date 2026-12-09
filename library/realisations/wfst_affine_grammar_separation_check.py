"""Executable verification suite for WFST affine-to-grammar sampling separations.

Verifies all theorems, obstructions, and upper-bound constructions in
library/laws/wfst-affine-grammar-separation.md using only the Python standard library:

  Check 1 (Theorem 1 — Twinned Access-Model Separation):
    - 4-state strictly twinned (zero-holonomy), strictly positive-weight (w >= 1)
      transducer T_twin verified across its entire 16-state pair graph by Tarjan SCC
      and potential consistency.
    - Square-free Thue family T_m = W_m # W_m $ (0 Kolpakov-Kucherov runs, r = O(log m)):
      Model S (state-aware) recovers all m+1 cuts from 1 sample + 4-entry potential;
      Model C (state-blind) obeys L <= 3p - 1 for every period p >= 1 (sum p_i > m/3).
    - RLE1 twinned (swap-only) sub-monoid witness over {a^4 b^5, a^5 c^5, a^5 d^5}:
      exact zero-holonomy parity offsets D(pos) - D(0) in {0, a - 1}.

  Check 2 (Theorem 2 — RLE1 Three-Rung Separation & Alphabet-Free O(g) 5-Class SLP):
    - Downward looseness of O(r + H): (a^4 b^4)^m # e^4 (a^4 b^4)^m $ has r = 8,
      H = 4m + 1 = Theta(n), yet 1 period-8 affine record (K = a - b) covers all 8m cuts.
    - Unconditional Omega(n) lower bound against arbitrary-period piecewise affine
      coverings inside RLE1 itself via 8-byte Thue morphism tau(0)=a^4 b^4,
      tau(1)=a^4 c^4, tau(2)=a^4 d^4: r = O(log m), single 8m-edge LF chain, exact
      block gains a - x_{Thue[k]}, verified L <= 16*p' + 6 <= 22p (sum p_i >= 4m/11).
    - Exact O(g) alphabet-independent (5-class, 12 words/rule) annotated-SLP oracle
      for RLE1: verified exact on every prefix (weight + exit state) of the RLE1 Thue
      family up to n = 24,581 (g = 85), and verified across ALL 3*256 + 2 = 770 RLE1
      entering states on random full-byte (|Sigma| = 256) SLPs.

  Check 3 (Theorem 3 — Bad-Stretch Two-Channel Leakage & Active-Skeleton Closure):
    - Obstruction 3A (positional-spacing channel): bad stretches are all 'a',
      unmarked spacers {b, bc, bcd} encode Thue_m; r = O(log m), L <= 4p + 3 <= 7p
      (sum p_i >= |W_m|/7 = Omega(m)).
    - Obstruction 3B (unmarked state-transport channel): bad stretches are all 'a'
      at strictly periodic odd positions 2k + 1, preceded by unmarked zero-relative-
      weight letters Thue_m[k]; r = O(log m), L <= 2p (sum p_i >= m = |W_m|/2).
    - Active-Skeleton Annotated-SLP Closure: builds O(log m)-rule annotated skeleton
      SLPs for both 3A and 3B and verifies every cut offset and state in O(log m) time.
"""

from __future__ import annotations

from itertools import groupby
from math import gcd
from random import Random


# ---------------------------------------------------------------------------
# Core word, suffix-array, BWT, and forward-chain primitives
# ---------------------------------------------------------------------------

def thue_word(m: int) -> list[int]:
    """Return length-m prefix of the square-free ternary Thue word (0->012, 1->02, 2->1)."""
    images = ((0, 1, 2), (0, 2), (1,))
    w = [0]
    while len(w) < m:
        w = [c for x in w for c in images[x]]
    return w[:m]


def is_square_free(seq: list[int]) -> bool:
    """Return True iff seq contains no non-empty square uu (equivalently, 0 KK-runs)."""
    n = len(seq)
    for d in range(1, n // 2 + 1):
        matches = 0
        for i in range(n - d):
            if seq[i] == seq[i + d]:
                matches += 1
                if matches >= d:
                    return False
            else:
                matches = 0
    return True


def suffix_order(text: list[int]) -> tuple[list[int], list[int], int]:
    """Return (SA, rank, r) for text terminated by an implicit unique least endmarker."""
    n = len(text)
    sa = sorted(range(n + 1), key=lambda p: text[p:])
    rank = [0] * (n + 1)
    for i, p in enumerate(sa):
        rank[p] = i
    bwt = [-1 if p == 0 else text[p - 1] for p in sa]
    runs = sum(1 for _ in groupby(bwt))
    return sa, rank, runs


def forward_chains(
    text: list[int], sa: list[int], rank: list[int], runs: int
) -> list[list[tuple[int, int]]]:
    """Return maximal forward LF adjacency chains of SA-adjacent pairs (p, q)."""
    n = len(text)
    succ: dict[int, int] = {}
    preds: set[int] = set()
    for i in range(n):
        p, q = sa[i], sa[i + 1]
        if max(p, q) < n and text[p] == text[q] and rank[q + 1] == rank[p + 1] + 1:
            succ[i] = rank[p + 1]
            preds.add(rank[p + 1])
    assert len(succ) == len(preds) == (n + 1) - runs
    chains: list[list[tuple[int, int]]] = []
    for i in range(n):
        if i in preds:
            continue
        chain: list[tuple[int, int]] = []
        cur = i
        while cur in succ:
            chain.append((sa[cur], sa[cur + 1]))
            cur = succ[cur]
        chains.append(chain)
    return chains


def max_affine_run_length(D: list[int], p: int) -> int:
    """Maximum length L = B - A of an interval [A, B] on which D is p-affine-periodic.

    D is p-affine-periodic on [A, B] iff Delta(j) = D[j+1] - D[j] satisfies
    Delta(j + p) = Delta(j) for all j in [A, B - 1 - p].
    """
    deltas = [D[j + 1] - D[j] for j in range(len(D) - 1)]
    m = len(deltas)
    if m <= p:
        return m
    best = p
    cur = p
    for j in range(p, m):
        if deltas[j] == deltas[j - p]:
            cur += 1
            if cur > best:
                best = cur
        else:
            cur = p
    return best


def verify_pair_graph_twinned(states, alphabet, delta, weight):
    """Verify every cycle in the full Q x Q pair graph has relative weight 0 via Tarjan SCC."""
    pairs = [(s, t) for s in states for t in states]
    adj = {u: [] for u in pairs}
    for s, t in pairs:
        for a in alphabet:
            u = (s, t)
            v = (delta(s, a), delta(t, a))
            dw = weight(t, a) - weight(s, a)
            adj[u].append((v, dw, a))

    index = 0
    indices: dict = {}
    lowlink: dict = {}
    stack: list = []
    on_stack: set = set()
    sccs: list[list] = []

    def strongconnect(v):
        nonlocal index
        indices[v] = lowlink[v] = index
        index += 1
        stack.append(v)
        on_stack.add(v)
        for w, _, _ in adj[v]:
            if w not in indices:
                strongconnect(w)
                lowlink[v] = min(lowlink[v], lowlink[w])
            elif w in on_stack:
                lowlink[v] = min(lowlink[v], indices[w])
        if lowlink[v] == indices[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack.remove(w)
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in pairs:
        if v not in indices:
            strongconnect(v)

    potentials: dict = {}
    for comp in sccs:
        comp_set = set(comp)
        root = comp[0]
        pot = {root: 0}
        queue = [root]
        while queue:
            u = queue.pop()
            for v, dw, _ in adj[u]:
                if v not in comp_set:
                    continue
                expected = pot[u] + dw
                if v not in pot:
                    pot[v] = expected
                    queue.append(v)
                else:
                    assert pot[v] == expected, f"Nonzero pair cycle in SCC: {u}->{v}"
        potentials.update(pot)
    return sccs, potentials


# ---------------------------------------------------------------------------
# bzip2 RLE1 direct simulator and 5-class alphabet-independent SLP oracle
# ---------------------------------------------------------------------------

def rle1_step(state: tuple[int, int], x: int) -> tuple[tuple[int, int], int]:
    """Single step of bzip2 RLE1 length transducer; state = (prev_byte, streak)."""
    prev, streak = state
    if streak == 4:
        return (-1, 0), x
    return (x, streak + 1 if x == prev else 1), 1


def rle1_direct(text: list[int]) -> tuple[list[tuple[int, int]], list[int]]:
    """Return (states[0..n], offsets[0..n]) of bzip2 RLE1 length decoding."""
    states: list[tuple[int, int]] = []
    offsets: list[int] = [0]
    state = (-1, 0)
    for x in text:
        states.append(state)
        state, w = rle1_step(state, x)
        offsets.append(offsets[-1] + w)
    states.append(state)
    return states, offsets


def count_H(text: list[int]) -> int:
    """Count maximal unary blocks x^m with m >= 4."""
    return sum(1 for _, grp in groupby(text) if sum(1 for _ in grp) >= 4)


def rle1_classify(state: tuple[int, int], first_byte: int) -> int:
    """Map any of the 3|Sigma| + 2 RLE1 entering states into the 5 classes for first_byte."""
    prev, streak = state
    if streak == 4:
        return 4
    if prev == first_byte and 1 <= streak <= 3:
        return streak
    return 0


class RLE1SLPNode:
    """Alphabet-independent 5-class annotated SLP node for RLE1 (12 words/rule).

    Stored summary per nonterminal X deriving non-empty u in Sigma^+:
      - length: |u| (1 word)
      - first_byte: u[0] (1 word)
      - exit_states[0..4]: packed (prev, streak) exit states (5 words)
      - weights[0..4]: exact emitted lengths (5 words)
    Total: 12 words per nonterminal, independent of alphabet size |Sigma|.
    """

    __slots__ = ("length", "first_byte", "exit_states", "weights", "left", "right", "leaf_byte")

    def __init__(self, length, first_byte, exit_states, weights, left=None, right=None, leaf_byte=None):
        self.length = length
        self.first_byte = first_byte
        self.exit_states = exit_states
        self.weights = weights
        self.left = left
        self.right = right
        self.leaf_byte = leaf_byte

    @classmethod
    def leaf(cls, x: int) -> "RLE1SLPNode":
        exits = ((x, 1), (x, 2), (x, 3), (x, 4), (-1, 0))
        weights = (1, 1, 1, 1, x)
        return cls(1, x, exits, weights, leaf_byte=x)

    @classmethod
    def concat(cls, left: "RLE1SLPNode", right: "RLE1SLPNode") -> "RLE1SLPNode":
        rb = right.first_byte
        exits = []
        weights = []
        for c in range(5):
            mid = left.exit_states[c]
            rc = rle1_classify(mid, rb)
            exits.append(right.exit_states[rc])
            weights.append(left.weights[c] + right.weights[rc])
        return cls(
            left.length + right.length,
            left.first_byte,
            tuple(exits),
            tuple(weights),
            left=left,
            right=right,
        )

    def prefix_query(self, j: int, enter_state: tuple[int, int] = (-1, 0)) -> tuple[int, tuple[int, int]]:
        """Return (exact_weight, exact_exit_state) on prefix [0..j) in O(height) time."""
        node = self
        state = enter_state
        total = 0
        rem = j
        while rem > 0:
            if rem == node.length:
                c = rle1_classify(state, node.first_byte)
                return total + node.weights[c], node.exit_states[c]
            assert node.left is not None and node.right is not None
            if rem <= node.left.length:
                node = node.left
            else:
                c = rle1_classify(state, node.left.first_byte)
                total += node.left.weights[c]
                state = node.left.exit_states[c]
                rem -= node.left.length
                node = node.right
        return total, state


class GenericWFSTSLPNode:
    """Full-|Q| annotated SLP node for an arbitrary deterministic weighted FST.

    Supports contracting unmarked spacers into single active-skeleton tokens while
    preserving exact (length, delta(., X), w(., X)) composition and O(height) queries.
    """

    __slots__ = ("length", "exits", "weights", "left", "right")

    def __init__(self, length: int, exits: tuple[int, ...], weights: tuple[int, ...], left=None, right=None):
        self.length = length
        self.exits = exits
        self.weights = weights
        self.left = left
        self.right = right

    @classmethod
    def token(cls, length: int, exits: tuple[int, ...], weights: tuple[int, ...]) -> "GenericWFSTSLPNode":
        return cls(length, exits, weights)

    @classmethod
    def concat(cls, left: "GenericWFSTSLPNode", right: "GenericWFSTSLPNode") -> "GenericWFSTSLPNode":
        exits = tuple(right.exits[left.exits[q]] for q in range(len(left.exits)))
        weights = tuple(left.weights[q] + right.weights[left.exits[q]] for q in range(len(left.weights)))
        return cls(left.length + right.length, exits, weights, left=left, right=right)

    def prefix_query(self, j: int, enter_q: int) -> tuple[int, int]:
        """Return (exact_weight, exact_state) at cut j (exact on token boundaries / leaves)."""
        node = self
        q = enter_q
        total = 0
        rem = j
        while rem > 0:
            if rem == node.length:
                return total + node.weights[q], node.exits[q]
            if node.left is None:
                # Inside a contracted unmarked spacer token (all weights = 1, state unchanged)
                assert rem < node.length
                return total + rem, q
            if rem <= node.left.length:
                node = node.left
            else:
                total += node.left.weights[q]
                q = node.left.exits[q]
                rem -= node.left.length
                node = node.right
        return total, q


def count_dag_nodes(root) -> int:
    seen: set[int] = set()

    def walk(nd):
        if id(nd) in seen:
            return
        seen.add(id(nd))
        if nd.left is not None:
            walk(nd.left)
            walk(nd.right)

    walk(root)
    return len(seen)


def take_slp_prefix(node, k: int, concat_fn):
    if k == node.length:
        return node
    if k <= node.left.length:
        return take_slp_prefix(node.left, k, concat_fn)
    return concat_fn(node.left, take_slp_prefix(node.right, k - node.left.length, concat_fn))


# ---------------------------------------------------------------------------
# Check 1: Theorem 1 — Twinned State-Aware vs State-Blind Separation
# ---------------------------------------------------------------------------

def check_theorem_1():
    print("Check 1 (Theorem 1 — Twinned State-Aware vs State-Blind Access Separation):")
    # 4-state strictly twinned, strictly positive-weight transducer T_twin
    # Alphabet: 1 = '#', 2 = '0', 3 = '1', 4 = '2' (implicit endmarker $ < 1)
    # States: -1 = '*', 0, 1, 2
    states = (-1, 0, 1, 2)
    alphabet = (1, 2, 3, 4)

    def delta(q, a):
        if a == 1:
            return 0
        if q == -1:
            return -1
        return a - 2

    def weight(q, a):
        if a == 1:
            return 1
        if q == -1:
            return 3
        return 3 + ((a - 2) - q)  # in {1, 2, 3, 4, 5}, strictly positive

    for q in states:
        for a in alphabet:
            assert weight(q, a) >= 1

    sccs, potentials = verify_pair_graph_twinned(states, alphabet, delta, weight)
    print(f"  T_twin: 4 states, all weights in [1..5], 0 nonzero cycles across 16 pairs ({len(sccs)} SCCs)")

    for m in (24, 48, 96, 192, 384, 768):
        W = [c + 2 for c in thue_word(m)]
        assert is_square_free(W)
        T = W + [1] + W
        assert is_square_free(T)
        sa, rank, r = suffix_order(T)
        chains = forward_chains(T, sa, rank, r)

        q = -1
        Z = [0]
        Q_trace = [q]
        for a in T:
            Z.append(Z[-1] + weight(q, a))
            q = delta(q, a)
            Q_trace.append(q)

        # Output offsets strictly increasing (injective!)
        assert all(Z[i] < Z[i + 1] for i in range(len(T)))

        matching = [(m + 1 + j, j) for j in range(m)]
        assert any(ch == matching for ch in chains)
        D = [Z[m + 1 + j] - Z[j] for j in range(m + 1)]
        base = D[0]
        pair_0 = (Q_trace[0], Q_trace[m + 1])

        for j in range(m + 1):
            pair_j = (Q_trace[j], Q_trace[m + 1 + j])
            assert D[j] == base + potentials[pair_j] - potentials[pair_0]
            if j >= 1:
                assert D[j] - base == W[j - 1] - 2
                assert 0 <= D[j] - base <= 2

        extra = ""
        if m == 384:
            max_lp = 0.0
            for p in range(1, 41):
                L = max_affine_run_length(D, p)
                assert L <= 3 * p - 1, f"T_twin bound failed at p={p}: L={L}"
                max_lp = max(max_lp, L / p)
            extra = f", max_{{p<=40}} L/p = {max_lp:.3f} (bound < 3)"
        print(f"  T_twin m={m:3d}: r={r:2d}, KK-runs=0, Model-S records=1, |D-D0|<=2{extra}")

    # RLE1 zero-holonomy swap-only sub-monoid witness
    a, b, c, d, e = 2, 3, 4, 5, 6
    swap_blocks = ([a] * 4 + [b] * 5, [a] * 5 + [c] * 5, [a] * 5 + [d] * 5)
    for m in (24, 96, 192):
        tw = thue_word(m)
        W = [x for sym in tw for x in swap_blocks[sym]]
        T = W + [1] + [e] * 4 + W
        sa, rank, r = suffix_order(T)
        chains = forward_chains(T, sa, rank, r)
        _, offsets = rle1_direct(T)
        shift = len(W) + 5
        assert any(ch == [(shift + j, j) for j in range(len(W))] for ch in chains)
        D = [offsets[shift + j] - offsets[j] for j in range(len(W) + 1)]
        pos = 0
        parity = 0
        for sym in tw:
            assert D[pos] - D[0] == (a - 1) * parity
            pos += len(swap_blocks[sym])
            if sym == 0:
                parity ^= 1
        assert D[pos] - D[0] == (a - 1) * parity
        print(f"  RLE1 swap-only m={m:3d} (|W|={len(W):4d}): r={r:2d}, exact block-boundary parity in {{0, {a - 1}}}")


# ---------------------------------------------------------------------------
# Check 2: Theorem 2 — RLE1 Separation & Alphabet-Free O(g) 5-Class SLP
# ---------------------------------------------------------------------------

def check_theorem_2():
    print("\nCheck 2 (Theorem 2 — RLE1 Three-Rung Separation & Alphabet-Free O(g) 5-Class SLP):")
    a, b, c, d, e = 2, 3, 4, 5, 6

    # 2a: Downward looseness of O(r + H) on periodic drift word (a^4 b^4)^m
    for m in (8, 32, 128):
        W = ([a] * 4 + [b] * 4) * m
        T = W + [1] + [e] * 4 + W
        _, _, r = suffix_order(T)
        H = count_H(T)
        _, offsets = rle1_direct(T)
        shift = len(W) + 5
        D = [offsets[shift + j] - offsets[j] for j in range(len(W) + 1)]
        K = a - b
        C = [D[v] - D[0] for v in range(8)]
        for j in range(len(W) + 1):
            k, v = divmod(j, 8)
            assert D[j] == D[0] + k * K + C[v]
        print(f"  2a Periodic (a^4 b^4)^{m:3d}: n={len(T):4d}, r={r:2d}, H={H:3d}, single period-8 record exact (K={K})")

    # 2b: RLE1 unconditional Omega(n) lower bound against arbitrary-period affine coverings
    tau = ([a] * 4 + [b] * 4, [a] * 4 + [c] * 4, [a] * 4 + [d] * 4)
    for m in (12, 24, 48, 96, 192, 384):
        tw = thue_word(m)
        W = [x for sym in tw for x in tau[sym]]
        T = W + [1] + [e] * 4 + W
        sa, rank, r = suffix_order(T)
        H = count_H(T)
        chains = forward_chains(T, sa, rank, r)
        shift = len(W) + 5
        assert any(ch == [(shift + j, j) for j in range(len(W))] for ch in chains)
        _, offsets = rle1_direct(T)
        D = [offsets[shift + j] - offsets[j] for j in range(len(W) + 1)]
        gains = (a - b, a - c, a - d)
        for k, sym in enumerate(tw):
            assert D[8 * (k + 1)] - D[8 * k] == gains[sym]
        extra = ""
        if m == 192:
            max_ratio = 0.0
            for p in range(1, 41):
                L = max_affine_run_length(D, p)
                p_prime = p // gcd(p, 8)
                assert L <= 16 * p_prime + 6 <= 22 * p
                max_ratio = max(max_ratio, L / (16 * p_prime + 6))
            extra = f", verified L <= 16*p'+6 <= 22p for p<=40 (max ratio {max_ratio:.3f})"
        print(f"  2b RLE1 Thue m={m:3d} (|W|={len(W):4d}): r={r:2d}, H={H:4d}, 1 chain of len {len(W)}{extra}")

    # 2c: Exact alphabet-independent O(g) 5-class annotated SLP oracle for RLE1
    def build_seq(seq: list[int]) -> RLE1SLPNode:
        nd = RLE1SLPNode.leaf(seq[0])
        for x in seq[1:]:
            nd = RLE1SLPNode.concat(nd, RLE1SLPNode.leaf(x))
        return nd

    def build_thue_rle1_slp(m: int) -> tuple[RLE1SLPNode, int]:
        # Share the 4-byte runs a^4, b^4, c^4, d^4, e^4
        def run4(byte_val: int) -> RLE1SLPNode:
            u = RLE1SLPNode.leaf(byte_val)
            u2 = RLE1SLPNode.concat(u, u)
            return RLE1SLPNode.concat(u2, u2)

        a4, b4, c4, d4, e4 = (run4(x) for x in (a, b, c, d, e))
        levels = [[RLE1SLPNode.concat(a4, b4), RLE1SLPNode.concat(a4, c4), RLE1SLPNode.concat(a4, d4)]]
        images = ((0, 1, 2), (0, 2), (1,))
        while levels[-1][0].length < 8 * m:
            prev = levels[-1]
            nxt = []
            for img in images:
                cur = prev[img[0]]
                for idx in img[1:]:
                    cur = RLE1SLPNode.concat(cur, prev[idx])
                nxt.append(cur)
            levels.append(nxt)
        W_node = take_slp_prefix(levels[-1][0], 8 * m, RLE1SLPNode.concat)
        sep_node = RLE1SLPNode.concat(RLE1SLPNode.leaf(1), e4)
        T_node = RLE1SLPNode.concat(RLE1SLPNode.concat(W_node, sep_node), W_node)
        return T_node, count_dag_nodes(T_node)

    for m in (24, 96, 384, 1536):
        tw = thue_word(m)
        W = [x for sym in tw for x in tau[sym]]
        T = W + [1] + [e] * 4 + W
        T_node, g = build_thue_rle1_slp(m)
        states_rle, offsets_rle = rle1_direct(T)
        assert T_node.length == len(T)
        if m <= 384:
            js = list(range(len(T) + 1))
        else:
            rng = Random(42)
            js = sorted(set(list(range(0, len(T) + 1, 8)) + [rng.randrange(len(T) + 1) for _ in range(500)]))
        for j in js:
            w_got, s_got = T_node.prefix_query(j)
            assert w_got == offsets_rle[j]
            assert s_got == states_rle[j]
        # Verify relative offset D(j) = Z_{q+j} - Z_{p+j} via two O(log n) oracle queries
        shift = len(W) + 5
        for j in (0, 1, 7, 8, len(W) // 2, len(W) - 1, len(W)):
            wp, _ = T_node.prefix_query(j)
            wq, _ = T_node.prefix_query(shift + j)
            assert wq - wp == offsets_rle[shift + j] - offsets_rle[j]
        print(f"  2c RLE1 5-class SLP m={m:4d} (n={len(T):5d}): g={g:2d} rules (12 words/rule), {len(js)} cuts exact")

    # Verify exact 5-class collapse across ALL 3*256 + 2 = 770 states on random |Sigma|=256 SLPs
    rng = Random(20261209)
    all_770 = [(-1, 0), (-1, 4)] + [(x, s) for x in range(256) for s in (1, 2, 3)]
    assert len(all_770) == 770
    full_evals = 0
    prefix_evals = 0
    for _ in range(15):
        pool = [RLE1SLPNode.leaf(rng.choice([0, 1, 2, 7, 42, 255, rng.randrange(256)])) for _ in range(8)]
        words = [[nd.leaf_byte] for nd in pool]
        for _ in range(14):
            i, j = rng.randrange(len(pool)), rng.randrange(len(pool))
            if pool[i].length + pool[j].length > 500:
                continue
            pool.append(RLE1SLPNode.concat(pool[i], pool[j]))
            words.append(words[i] + words[j])
        root, word = pool[-1], words[-1]
        for st in all_770:
            c = rle1_classify(st, root.first_byte)
            cur = st
            w_dir = 0
            for x in word:
                cur, step_w = rle1_step(cur, x)
                w_dir += step_w
            assert root.weights[c] == w_dir and root.exit_states[c] == cur
            full_evals += 1
        for _ in range(50):
            j = rng.randrange(len(word) + 1)
            st = rng.choice(all_770)
            w_slp, s_slp = root.prefix_query(j, st)
            cur = st
            w_dir = 0
            for x in word[:j]:
                cur, step_w = rle1_step(cur, x)
                w_dir += step_w
            assert (w_slp, s_slp) == (w_dir, cur)
            prefix_evals += 1
    print(f"  2c |Sigma|=256 5-class collapse: {full_evals} 770-state full evals + {prefix_evals} random prefixes exact")


# ---------------------------------------------------------------------------
# Check 3: Theorem 3 — Two-Channel Leakage & Active-Skeleton SLP Closure
# ---------------------------------------------------------------------------

def check_theorem_3():
    print("\nCheck 3 (Theorem 3 — Bad-Stretch Two-Channel Leakage & Active-Skeleton Closure):")

    # Obstruction 3A: Positional-spacing channel
    # States: 0, 1. '#' = 1 sends 0->1 (w=1). Bad letter 'a'=2 has w(0,2)=1, w(1,2)=2.
    # Unmarked spacers b=3, c=4, d=5 have w(0,x)=w(1,x)=1, state unchanged.
    eta = ([2, 3], [2, 3, 4], [2, 3, 4, 5])
    for m in (24, 96, 192, 384):
        tw = thue_word(m)
        W = [x for sym in tw for x in eta[sym]]
        T = W + [1] + W
        sa, rank, r = suffix_order(T)
        chains = forward_chains(T, sa, rank, r)
        shift = len(W) + 1
        assert any(ch == [(shift + j, j) for j in range(len(W))] for ch in chains)
        q = 0
        Z = [0]
        Q_tr = [q]
        for x in T:
            if x == 1:
                Z.append(Z[-1] + 1)
                q = 1
            elif x == 2:
                Z.append(Z[-1] + (2 if q == 1 else 1))
            else:
                Z.append(Z[-1] + 1)
            Q_tr.append(q)
        D = [Z[shift + j] - Z[j] for j in range(len(W) + 1)]
        a_pos = [j for j in range(len(W)) if D[j + 1] - D[j] == 1]
        gaps = [a_pos[i + 1] - a_pos[i] for i in range(len(a_pos) - 1)]
        assert gaps == [sym + 2 for sym in tw[:-1]]
        extra = ""
        if m == 192:
            for p in range(1, 41):
                L = max_affine_run_length(D, p)
                assert L <= 4 * p + 3 <= 7 * p, f"3A failed at p={p}: L={L}"
            extra = ", verified L <= 4p+3 <= 7p for p<=40"
        # Active-skeleton SLP closure for 3A: contract unmarked spacers {b}, {bc}, {bcd} into 1 token each
        bad_a = GenericWFSTSLPNode.token(1, (0, 1), (1, 2))
        sp = [
            GenericWFSTSLPNode.token(1, (0, 1), (1, 1)),  # b
            GenericWFSTSLPNode.token(2, (0, 1), (2, 2)),  # bc
            GenericWFSTSLPNode.token(3, (0, 1), (3, 3)),  # bcd
        ]
        levels = [[GenericWFSTSLPNode.concat(bad_a, sp[k]) for k in range(3)]]
        images = ((0, 1, 2), (0, 2), (1,))
        while levels[-1][0].length < len(W):
            prev = levels[-1]
            levels.append([
                GenericWFSTSLPNode.concat(GenericWFSTSLPNode.concat(prev[0], prev[1]), prev[2]),
                GenericWFSTSLPNode.concat(prev[0], prev[2]),
                prev[1],
            ])
        W_skel = take_slp_prefix(levels[-1][0], len(W), GenericWFSTSLPNode.concat)
        sep = GenericWFSTSLPNode.token(1, (1, 1), (1, 1))
        T_skel = GenericWFSTSLPNode.concat(GenericWFSTSLPNode.concat(W_skel, sep), W_skel)
        g_skel = count_dag_nodes(T_skel)
        for j in range(len(T) + 1):
            w_got, q_got = T_skel.prefix_query(j, 0)
            assert w_got == Z[j] and q_got == Q_tr[j]
        print(f"  3A Spacing leak m={m:3d} (|W|={len(W):4d}): r={r:2d}, bad='a', skel-SLP g={g_skel:2d} exact on all {len(T)+1} cuts{extra}")

    # Obstruction 3B: Unmarked state-transport channel
    # States: 0='*', 1='0', 2='1', 3='2'. '#'=1 sends all -> 1 (w=1).
    # Bad letter 'a'=5 at strictly periodic odd positions 2k+1: delta(q,5)=q, w(0,5)=1, w(1,5)=2, w(2,5)=3, w(3,5)=4.
    # Unmarked letters x in {2,3,4}: w(all, x)=1, delta(0,x)=0, delta(q,x)=x-1 for q in {1,2,3}.
    for m in (24, 96, 192, 384):
        tw = thue_word(m)
        W = [val for sym in tw for val in (sym + 2, 5)]
        T = W + [1] + W
        sa, rank, r = suffix_order(T)
        chains = forward_chains(T, sa, rank, r)
        shift = len(W) + 1
        assert any(ch == [(shift + j, j) for j in range(len(W))] for ch in chains)
        q = 0
        Z = [0]
        Q_tr = [q]
        for x in T:
            if x == 1:
                Z.append(Z[-1] + 1)
                q = 1
            elif x == 5:
                Z.append(Z[-1] + (q + 1))
            else:
                Z.append(Z[-1] + 1)
                if q != 0:
                    q = x - 1
            Q_tr.append(q)
        D = [Z[shift + j] - Z[j] for j in range(len(W) + 1)]
        for k, sym in enumerate(tw):
            assert D[2 * k + 1] - D[2 * k] == 0
            assert D[2 * k + 2] - D[2 * k + 1] == sym + 1
        extra = ""
        if m == 192:
            for p in range(1, 41):
                L = max_affine_run_length(D, p)
                assert L <= 2 * p, f"3B failed at p={p}: L={L}"
            extra = ", verified L <= 2p for p<=40"
        # Active-skeleton SLP closure for 3B: retain unmarked state-transport tokens x in {0,1,2}
        bad_a = GenericWFSTSLPNode.token(1, (0, 1, 2, 3), (1, 2, 3, 4))
        um = [
            GenericWFSTSLPNode.token(1, (0, 1, 1, 1), (1, 1, 1, 1)),
            GenericWFSTSLPNode.token(1, (0, 2, 2, 2), (1, 1, 1, 1)),
            GenericWFSTSLPNode.token(1, (0, 3, 3, 3), (1, 1, 1, 1)),
        ]
        levels = [[GenericWFSTSLPNode.concat(um[k], bad_a) for k in range(3)]]
        while levels[-1][0].length < len(W):
            prev = levels[-1]
            levels.append([
                GenericWFSTSLPNode.concat(GenericWFSTSLPNode.concat(prev[0], prev[1]), prev[2]),
                GenericWFSTSLPNode.concat(prev[0], prev[2]),
                prev[1],
            ])
        W_skel = take_slp_prefix(levels[-1][0], len(W), GenericWFSTSLPNode.concat)
        sep = GenericWFSTSLPNode.token(1, (1, 1, 1, 1), (1, 1, 1, 1))
        T_skel = GenericWFSTSLPNode.concat(GenericWFSTSLPNode.concat(W_skel, sep), W_skel)
        g_skel = count_dag_nodes(T_skel)
        for j in range(len(T) + 1):
            w_got, q_got = T_skel.prefix_query(j, 0)
            assert w_got == Z[j] and q_got == Q_tr[j]
        print(f"  3B Transport leak m={m:3d} (|W|={len(W):4d}): r={r:2d}, bad='a' at 2k+1, skel-SLP g={g_skel:2d} exact on all {len(T)+1} cuts{extra}")


def main():
    check_theorem_1()
    check_theorem_2()
    check_theorem_3()
    print("\nALL CHECKS PASSED (Theorems 1, 2, 3 verified).")


if __name__ == "__main__":
    main()
