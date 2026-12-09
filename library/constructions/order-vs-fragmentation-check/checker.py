#!/usr/bin/env python3
"""Standalone verification checker for order-versus-fragmentation records.

Zero external dependencies (Python 3 standard library only).
Independently verifies:
  1. Prefix-trie boundary formula for G_phi against direct linear scan.
  2. Two-tag exponential fragmentation theorem:
     - General minimal DFA witness (last-letter binary DFA & 3-state fixed-endpoints DFA).
     - Abstract L-threshold run-length transducer T_{L,w} for L in {2, 3, 4}:
       exact Q = 2; G = 2^{k+1} under every depth-dependent alphabet order;
       exact tight range 2^k + 1 <= G <= 2^{k+1} over ALL per-trie-node child
       orders (exhaustive for k = 1, 2, 3; alternating witness for k = 1..6);
       and genuine cyclic-text BWT/LF floor realisation for k = 1..4.
  3. Universal convexity acyclicity criterion (D_phi):
     - Exhaustive agreement with direct 3-word lex-interleaving search over all
       5,832 complete binary 3-state 2-coloured DFAs (and all 64 2-state ones).
     - Separation from head-decidability (Boolean OR) and from equal-length
       floor convexity (length parity + exact 4|Q|^3 synchronous 3-tape test).
  4. L-threshold exit-selector update monoid U_2 ~= T_2:
     - Exhaustive verification of the 2-selector-bit law on all broken ternary
       words of length 2..9 for L in {2, 3, 4} (88,560 word checks).
     - Multiplication table and Green's relations of U_2.
     - 4-witness tightness for L = 4 (pinned 22-symbol witnesses) and L = 2, 3.
  5. The #abac#abba#abbc locality counterexample:
     - Exact BWT, LF mapping, 4th floor, 5-case T_{4,w} evaluations (both
       abstract weights (1,2,3) and ASCII weights), Q = 2, G = 3, Gamma = 1.5.
     - Depth-dependent alphabet permutation reducing G from 3 to 2 (convex).
     - Bucket-reordering boundary formula G(pi) = 1 + sum g_i + sum [l != f].
"""

from __future__ import annotations

import itertools
import random
from collections import deque
from dataclasses import dataclass
from typing import Callable, Dict, Hashable, Iterable, List, Optional, Sequence, Set, Tuple


# ---------------------------------------------------------------------------
# 1. Abstract L-threshold run-length transducer T_{L, w}
# ---------------------------------------------------------------------------

def run_threshold_transducer(
    word: Sequence[int],
    enter_case: int,
    L: int = 4,
    weight: Optional[Callable[[int], int]] = None,
) -> Tuple[int, Optional[int], int]:
    """Run T_{L, w} on `word` from entering boundary case `enter_case` in 0..L.

    State is (active_symbol, phase) where:
      - phase == 0: idle (active_symbol is None)
      - 1 <= phase < L: active run of `phase` copies of `active_symbol`
      - phase == L: count-expecting state (next symbol x emits weight(x) and resets to idle)

    Entering boundary cases for nonempty word with head symbol h = word[0]:
      - enter_case == 0: idle / different preceding symbol -> state (None, 0)
      - 1 <= enter_case < L: preceding run of enter_case copies of h -> state (h, enter_case)
      - enter_case == L: pending count -> state (None, L)

    Returns (output_length, exit_symbol, exit_phase).
    """
    if L < 2:
        raise ValueError("threshold L must be >= 2")
    if not (0 <= enter_case <= L):
        raise ValueError(f"enter_case must be in 0..{L}")
    if weight is None:
        weight = lambda x: x

    if not word:
        if enter_case == 0:
            return (0, None, 0)
        return (0, None, enter_case)

    h = word[0]
    if enter_case == 0:
        b, ph = None, 0
    elif enter_case == L:
        b, ph = None, L
    else:
        b, ph = h, enter_case

    out = 0
    for x in word:
        if ph == L:
            out += weight(x)
            b, ph = None, 0
        elif ph > 0 and x == b:
            ph += 1
            out += 1
        else:
            b, ph = x, 1
            out += 1
    return (out, b, ph)


def full_eval_threshold(
    word: Sequence[int],
    L: int = 4,
    weight: Optional[Callable[[int], int]] = None,
) -> Tuple[Tuple[int, Optional[int], int], ...]:
    """Full (L+1)-case state-and-length evaluation of `word` under T_{L, w}."""
    return tuple(run_threshold_transducer(word, j, L=L, weight=weight) for j in range(L + 1))


# ---------------------------------------------------------------------------
# 2. Ordered family fragmentation metrics and prefix-trie boundary formula
# ---------------------------------------------------------------------------

def count_runs_and_values(values: Sequence[Hashable]) -> Tuple[int, int]:
    """Return (Q, G) where Q = distinct values and G = maximal equal-value runs."""
    if not values:
        return (0, 0)
    q = len(set(values))
    g = 1 + sum(1 for i in range(len(values) - 1) if values[i] != values[i + 1])
    return (q, g)


@dataclass
class TrieNode:
    prefix: Tuple[Hashable, ...]
    terminal_value: Optional[Hashable] = None
    has_terminal: bool = False
    children: Dict[Hashable, "TrieNode"] = None  # type: ignore[assignment]

    def __post_init__(self) -> None:
        if self.children is None:
            self.children = {}


def build_trie(words: Iterable[Tuple[Hashable, ...]], eval_fn: Callable[[Tuple[Hashable, ...]], Hashable]) -> TrieNode:
    root = TrieNode(prefix=())
    for w in words:
        node = root
        for ch in w:
            if ch not in node.children:
                node.children[ch] = TrieNode(prefix=node.prefix + (ch,))
            node = node.children[ch]
        node.has_terminal = True
        node.terminal_value = eval_fn(w)
    return root


def trie_boundary_G(
    node: TrieNode,
    child_order: Callable[[Tuple[Hashable, ...], Sequence[Hashable]], Sequence[Hashable]],
) -> Tuple[Hashable, Hashable, int]:
    """Compute (first_val, last_val, boundary_changes) recursively on a prefix trie.

    Total G = 1 + boundary_changes.
    If `node.has_terminal` is True, the terminal word ending at `node` is treated
    as the first child (matching lexicographic order where prefixes precede extensions).
    """
    sub_endpoints: List[Tuple[Hashable, Hashable]] = []
    changes = 0
    if node.has_terminal:
        sub_endpoints.append((node.terminal_value, node.terminal_value))
    ordered_keys = child_order(node.prefix, list(node.children.keys()))
    for k in ordered_keys:
        f, l, c = trie_boundary_G(node.children[k], child_order)
        sub_endpoints.append((f, l))
        changes += c
    for i in range(len(sub_endpoints) - 1):
        if sub_endpoints[i][1] != sub_endpoints[i + 1][0]:
            changes += 1
    return (sub_endpoints[0][0], sub_endpoints[-1][1], changes)


def trie_leaf_values(
    node: TrieNode,
    child_order: Callable[[Tuple[Hashable, ...], Sequence[Hashable]], Sequence[Hashable]],
) -> List[Hashable]:
    out: List[Hashable] = []
    if node.has_terminal:
        out.append(node.terminal_value)
    for k in child_order(node.prefix, list(node.children.keys())):
        out.extend(trie_leaf_values(node.children[k], child_order))
    return out


def check_trie_formula() -> str:
    rng = random.Random(20261209)
    alphabet = (0, 1, 2, 3)
    checked = 0
    for trial in range(250):
        # Mix of equal-length and variable-length (non-prefix-free) families
        n = rng.randint(2, 40)
        if trial % 2 == 0:
            d = rng.randint(2, 6)
            fam = sorted({tuple(rng.choice(alphabet) for _ in range(d)) for _ in range(n)})
        else:
            fam = sorted({tuple(rng.choice(alphabet) for _ in range(rng.randint(0, 6))) for _ in range(n)})
        # Random evaluation map on words
        val_map = {w: rng.randint(0, 3) for w in fam}
        root = build_trie(fam, lambda w, vm=val_map: vm[w])

        # Test standard lex order and a random per-node trie order
        node_perms: Dict[Tuple[Hashable, ...], Dict[Hashable, int]] = {}

        def rand_order(prefix: Tuple[Hashable, ...], keys: Sequence[Hashable]) -> Sequence[Hashable]:
            if prefix not in node_perms:
                ks = list(keys)
                rng.shuffle(ks)
                node_perms[prefix] = {k: i for i, k in enumerate(ks)}
            return sorted(keys, key=lambda k: node_perms[prefix][k])

        for order_fn in (lambda _p, ks: sorted(ks), rand_order):
            vals = trie_leaf_values(root, order_fn)
            _, g_direct = count_runs_and_values(vals)
            _, _, changes = trie_boundary_G(root, order_fn)
            g_trie = 1 + changes
            assert g_direct == g_trie, f"trie formula mismatch: {g_direct} != {g_trie}"
            checked += 1
    return f"OK ({checked} families/orders verified, both equal-length and non-prefix-free)"


# ---------------------------------------------------------------------------
# 3. Two-tag exponential fragmentation theorem (general DFA + T_{L,w} + BWT/LF)
# ---------------------------------------------------------------------------

def build_z_family(k: int, t: int, L: int = 4) -> List[Tuple[int, ...]]:
    """Build F_k(L, t) = { a b c (x_1 c)...(x_k c) Z a^t } with a=1, b=2, c=3."""
    a, b, c = 1, 2, 3
    z0 = (b,) * L
    z1 = tuple(b if i % 2 == 0 else c for i in range(L))
    assert len(z0) == L and len(z1) == L and z0 != z1
    fam: List[Tuple[int, ...]] = []
    for xs in itertools.product((a, b), repeat=k):
        mid = tuple(sym for x in xs for sym in (x, c))
        for z in (z0, z1):
            fam.append((a, b, c) + mid + z + (a,) * t)
    return fam


def enumerate_all_per_node_G(root: TrieNode) -> Tuple[int, int, int]:
    """Exhaustively compute (min_G, max_G, num_orders) over ALL per-trie-node child orders."""
    # Collect branching nodes (nodes with >= 2 children)
    branch_nodes: List[Tuple[Tuple[Hashable, ...], List[Hashable]]] = []

    def walk(node: TrieNode) -> None:
        if len(node.children) >= 2:
            branch_nodes.append((node.prefix, sorted(node.children.keys())))
        for k in sorted(node.children.keys()):
            walk(node.children[k])

    walk(root)
    perm_lists = [list(itertools.permutations(ks)) for _, ks in branch_nodes]
    min_g = 10**9
    max_g = 0
    total = 0
    for choice in itertools.product(*perm_lists):
        order_map = {branch_nodes[i][0]: choice[i] for i in range(len(branch_nodes))}

        def order_fn(prefix: Tuple[Hashable, ...], keys: Sequence[Hashable]) -> Sequence[Hashable]:
            if prefix in order_map:
                return order_map[prefix]
            return sorted(keys)

        _, _, changes = trie_boundary_G(root, order_fn)
        g = 1 + changes
        if g < min_g:
            min_g = g
        if g > max_g:
            max_g = g
        total += 1
    return (min_g, max_g, total)


def alternating_per_node_G(
    fam: Sequence[Tuple[int, ...]],
    eval_fn: Callable[[Tuple[int, ...]], Hashable],
    diverge_depth: int,
) -> int:
    """Explicit alternating per-node order at depth `diverge_depth` attaining G = 2^k + 1."""
    root = build_trie(fam, eval_fn)
    # Assign alternating parity to branching nodes at `diverge_depth` in lex order
    diverge_prefixes: List[Tuple[Hashable, ...]] = []

    def collect(node: TrieNode) -> None:
        if len(node.prefix) == diverge_depth and len(node.children) == 2:
            diverge_prefixes.append(node.prefix)
        for k in sorted(node.children.keys()):
            collect(node.children[k])

    collect(root)
    flip_set = {p for i, p in enumerate(diverge_prefixes) if i % 2 == 1}

    def order_fn(prefix: Tuple[Hashable, ...], keys: Sequence[Hashable]) -> Sequence[Hashable]:
        ks = sorted(keys)
        return list(reversed(ks)) if prefix in flip_set else ks

    vals = trie_leaf_values(root, order_fn)
    _, g = count_runs_and_values(vals)
    _, _, changes = trie_boundary_G(root, order_fn)
    assert g == 1 + changes
    return g


def bwt_and_lf_floor(words: Sequence[Tuple[int, ...]], delim: int = 0) -> List[Tuple[int, ...]]:
    """Embed equal-length words as cyclic text `delim w_1 delim w_2 ...`,
    compute BWT and LF mapping, and return the d-th floor from the `delim` bucket.
    """
    d = len(words[0])
    assert all(len(w) == d for w in words)
    text: List[int] = []
    for w in words:
        text.append(delim)
        text.extend(w)
    n = len(text)
    # All cyclic rotations sorted lexicographically
    rots = sorted(range(n), key=lambda i: tuple(text[(i + j) % n] for j in range(n)))
    bwt = [text[(i - 1) % n] for i in rots]
    # LF mapping: stable sort of bwt (i.e. rank among equal symbols + bucket start)
    counts: Dict[int, int] = {}
    for ch in bwt:
        counts[ch] = counts.get(ch, 0) + 1
    starts: Dict[int, int] = {}
    acc = 0
    for ch in sorted(counts):
        starts[ch] = acc
        acc += counts[ch]
    seen: Dict[int, int] = {}
    lf = [0] * n
    for row, ch in enumerate(bwt):
        r = seen.get(ch, 0)
        lf[row] = starts[ch] + r
        seen[ch] = r + 1

    # Start at the delimiter bucket (rows whose first character is delim)
    # Walk d steps backwards via LF, prepending the acquired BWT symbol at each step.
    rows = list(range(starts[delim], starts[delim] + counts[delim]))
    histories: List[Tuple[int, ...]] = [() for _ in rows]
    for _ in range(d):
        # Record symbol before moving, then map row -> lf[row] and sort by physical row order
        next_pairs = []
        for row, hist in zip(rows, histories):
            ch = bwt[row]
            next_pairs.append((lf[row], (ch,) + hist))
        next_pairs.sort(key=lambda pair: pair[0])
        rows = [p[0] for p in next_pairs]
        histories = [p[1] for p in next_pairs]
    return histories


def check_two_tag_theorem() -> str:
    # (a) General minimal 2-state binary DFA: last letter on {0,1}^{k+1}
    for k in (1, 2, 3):
        fam_bin = list(itertools.product((0, 1), repeat=k + 1))
        eval_last = lambda w: w[-1]
        root = build_trie(fam_bin, eval_last)
        # All 2^{k+1} depth-dependent binary alphabet orders
        for flips in itertools.product((False, True), repeat=k + 1):
            order_fn = lambda p, ks, fl=flips: sorted(ks, reverse=fl[len(p)]) if ks else []
            vals = trie_leaf_values(root, order_fn)
            q, g = count_runs_and_values(vals)
            assert q == 2 and g == 2 ** (k + 1)
        min_g, max_g, n_ord = enumerate_all_per_node_G(root)
        assert min_g == 2**k + 1 and max_g == 2 ** (k + 1) and n_ord == 2 ** (2 ** (k + 1) - 1)

    # (b) T_{L, w} Z-family for L in {2, 3, 4}
    exhaust_total = 0
    bwt_checked = 0
    for L in (2, 3, 4):
        M = L + 1
        for k in (1, 2, 3, 4):
            for t in (1, M, M + 1):
                fam = build_z_family(k, t, L=L)
                assert len(fam) == 2 ** (k + 1)
                eval_fn = lambda w, L=L: full_eval_threshold(w, L=L)
                vals_lex = [eval_fn(w) for w in sorted(fam)]
                q, g_lex = count_runs_and_values(vals_lex)
                assert q == 2, f"expected Q=2, got {q} for L={L},k={k},t={t}"
                assert g_lex == 2 ** (k + 1), f"expected G={2**(k+1)}, got {g_lex}"

                # Verify that ALL L+1 decoded output lengths are IDENTICAL across both tags!
                len_vectors = {tuple(item[0] for item in v) for v in vals_lex}
                assert len(len_vectors) == 1, f"expected identical lengths across tags, got {len_vectors}"

                # Depth-dependent alphabet orders on the k+1 active branching depths
                # Active depths: 3, 5, ..., 3+2(k-1) for x_i, and 3+2k+1 for Z's 2nd symbol
                root = build_trie(fam, eval_fn)
                active_depths = [3 + 2 * i for i in range(k)] + [3 + 2 * k + 1]
                for flips in itertools.product((False, True), repeat=len(active_depths)):
                    flip_at = {active_depths[i]: flips[i] for i in range(len(active_depths))}
                    order_fn = lambda p, ks, fa=flip_at: sorted(ks, reverse=fa.get(len(p), False))
                    _, _, changes = trie_boundary_G(root, order_fn)
                    assert 1 + changes == 2 ** (k + 1)

                # Exhaustive over ALL per-trie-node child orders for k <= 3 (t == 1 to keep fast)
                if k <= 3 and t == 1:
                    min_g, max_g, n_ord = enumerate_all_per_node_G(root)
                    assert min_g == 2**k + 1, f"min_g={min_g} != {2**k + 1}"
                    assert max_g == 2 ** (k + 1), f"max_g={max_g} != {2**(k+1)}"
                    assert n_ord == 2 ** (2 ** (k + 1) - 1)
                    exhaust_total += n_ord

                # Alternating witness attains 2^k + 1
                g_alt = alternating_per_node_G(fam, eval_fn, diverge_depth=3 + 2 * k + 1)
                assert g_alt == 2**k + 1

        # Explicit alternating witness up to k = 6 for t = 1
        for k in (5, 6):
            fam = build_z_family(k, t=1, L=L)
            eval_fn = lambda w, L=L: full_eval_threshold(w, L=L)
            vals_lex = [eval_fn(w) for w in sorted(fam)]
            assert count_runs_and_values(vals_lex) == (2, 2 ** (k + 1))
            assert alternating_per_node_G(fam, eval_fn, diverge_depth=3 + 2 * k + 1) == 2**k + 1

    # (c) Cyclic-text BWT/LF floor realisation for L = 4, k = 1..4, t in {1, 5, 6}
    for k in (1, 2, 3, 4):
        for t in (1, 5, 6):
            fam = build_z_family(k, t, L=4)
            floor = bwt_and_lf_floor(fam, delim=0)
            assert floor == sorted(fam), f"LF floor mismatch for k={k},t={t}"
            vals = [full_eval_threshold(w, L=4) for w in floor]
            assert count_runs_and_values(vals) == (2, 2 ** (k + 1))
            bwt_checked += 1

    return (
        f"OK (L in {{2,3,4}}, k=1..6; {exhaust_total} exhaustive per-node trie orders checked; "
        f"{bwt_checked} cyclic-text BWT/LF floors verified)"
    )


# ---------------------------------------------------------------------------
# 4. Universal convexity acyclicity criterion (D_phi) & equal-length 3-tape test
# ---------------------------------------------------------------------------

def dfa_reachable_cones(
    n_states: int,
    trans: Sequence[Sequence[int]],
    q0: int = 0,
) -> Tuple[Set[int], List[Set[int]], List[Set[int]]]:
    """Compute Q_reach, R(q) = {delta(q, w) : w in A*}, R^+(q) = {delta(q, w) : w in A+}."""
    k = len(trans[0])
    r_plus: List[Set[int]] = []
    r_star: List[Set[int]] = []
    for s in range(n_states):
        seen_plus: Set[int] = set()
        q: deque[int] = deque()
        for a in range(k):
            nxt = trans[s][a]
            if nxt not in seen_plus:
                seen_plus.add(nxt)
                q.append(nxt)
        while q:
            u = q.popleft()
            for a in range(k):
                nxt = trans[u][a]
                if nxt not in seen_plus:
                    seen_plus.add(nxt)
                    q.append(nxt)
        r_plus.append(seen_plus)
        r_star.append(seen_plus | {s})
    return (r_star[q0], r_star, r_plus)


def precedence_digraph_dfa(
    n_states: int,
    trans: Sequence[Sequence[int]],
    colours: Sequence[int],
    q0: int = 0,
) -> Tuple[Set[int], Set[Tuple[int, int]]]:
    """Build D_phi = (im phi, E_phi) for a complete coloured DFA (Q, A, delta, q0, lambda)."""
    k = len(trans[0])
    q_reach, r_star, r_plus = dfa_reachable_cones(n_states, trans, q0)
    nodes = {colours[q] for q in q_reach}
    edges: Set[Tuple[int, int]] = set()
    for q in q_reach:
        c_q = colours[q]
        # Prefix edges: q -> q' in R^+(q)
        for q2 in r_plus[q]:
            c2 = colours[q2]
            if c_q != c2:
                edges.add((c_q, c2))
        # Branch edges: a < b, q1 in R(delta(q, a)), q2 in R(delta(q, b))
        for a in range(k):
            c1s = {colours[u] for u in r_star[trans[q][a]]}
            for b in range(a + 1, k):
                c2s = {colours[v] for v in r_star[trans[q][b]]}
                for c1 in c1s:
                    for c2 in c2s:
                        if c1 != c2:
                            edges.add((c1, c2))
    return (nodes, edges)


def is_dag(nodes: Set[int], edges: Set[Tuple[int, int]]) -> bool:
    indeg = {u: 0 for u in nodes}
    adj: Dict[int, List[int]] = {u: [] for u in nodes}
    for u, v in edges:
        adj[u].append(v)
        indeg[v] += 1
    q = deque(u for u, d in indeg.items() if d == 0)
    visited = 0
    while q:
        u = q.popleft()
        visited += 1
        for v in adj[u]:
            indeg[v] -= 1
            if indeg[v] == 0:
                q.append(v)
    return visited == len(nodes)


def find_3word_interleaving_dfa(
    n_states: int,
    trans: Sequence[Sequence[int]],
    colours: Sequence[int],
    q0: int = 0,
    equal_length_only: bool = False,
) -> Optional[Tuple[Tuple[int, ...], Tuple[int, ...], Tuple[int, ...]]]:
    """Exact synchronous 3-tape BFS finding u <_{lex} v <_{lex} w with phi(u) = phi(w) != phi(v).

    For equal_length_only=True: state is (q1, q2, q3, cmp12, cmp23) with at most 4|Q|^3 states
    (cmp in {0: equal-so-far, 1: strictly-less-already}).
    For equal_length_only=False: allow a word to end early via padding symbol PAD = -1 < 0 < ... < k-1;
    once a tape emits PAD it can only emit PAD thereafter (end_i in {0, 1}), still finite-state.
    """
    k = len(trans[0])
    PAD = -1
    if equal_length_only:
        start = (q0, q0, q0, 0, 0)
        parent: Dict[Tuple[int, int, int, int, int], Optional[Tuple[Tuple[int, int, int, int, int], Tuple[int, int, int]]]] = {start: None}
        bfs = deque([start])
        while bfs:
            st = bfs.popleft()
            q1, q2, q3, c12, c23 = st
            if c12 == 1 and c23 == 1 and colours[q1] == colours[q3] and colours[q1] != colours[q2]:
                # Reconstruct words
                w1, w2, w3 = [], [], []
                cur: Optional[Tuple[int, int, int, int, int]] = st
                while parent[cur] is not None:  # type: ignore[index]
                    prev, (a1, a2, a3) = parent[cur]  # type: ignore[index, misc]
                    w1.append(a1)
                    w2.append(a2)
                    w3.append(a3)
                    cur = prev
                w1.reverse()
                w2.reverse()
                w3.reverse()
                return (tuple(w1), tuple(w2), tuple(w3))
            for a1 in range(k):
                for a2 in range(k):
                    if c12 == 0 and a1 > a2:
                        continue
                    nc12 = 1 if (c12 == 1 or a1 < a2) else 0
                    for a3 in range(k):
                        if c23 == 0 and a2 > a3:
                            continue
                        nc23 = 1 if (c23 == 1 or a2 < a3) else 0
                        nst = (trans[q1][a1], trans[q2][a2], trans[q3][a3], nc12, nc23)
                        if nst not in parent:
                            parent[nst] = (st, (a1, a2, a3))
                            bfs.append(nst)
        return None
    else:
        # State: (q1, q2, q3, e1, e2, e3, c12, c23) where e_i=1 means tape i has ended
        start8 = (q0, q0, q0, 0, 0, 0, 0, 0)
        parent8: Dict[Tuple[int, ...], Optional[Tuple[Tuple[int, ...], Tuple[int, int, int]]]] = {start8: None}
        bfs8 = deque([start8])
        syms_active = (PAD,) + tuple(range(k))
        syms_ended = (PAD,)
        while bfs8:
            st = bfs8.popleft()
            q1, q2, q3, e1, e2, e3, c12, c23 = st
            if c12 == 1 and c23 == 1 and colours[q1] == colours[q3] and colours[q1] != colours[q2]:
                w1, w2, w3 = [], [], []
                cur8: Optional[Tuple[int, ...]] = st
                while parent8[cur8] is not None:  # type: ignore[index]
                    prev, (a1, a2, a3) = parent8[cur8]  # type: ignore[index, misc]
                    if a1 != PAD:
                        w1.append(a1)
                    if a2 != PAD:
                        w2.append(a2)
                    if a3 != PAD:
                        w3.append(a3)
                    cur8 = prev
                w1.reverse()
                w2.reverse()
                w3.reverse()
                return (tuple(w1), tuple(w2), tuple(w3))
            s1_opts = syms_ended if e1 else syms_active
            s2_opts = syms_ended if e2 else syms_active
            s3_opts = syms_ended if e3 else syms_active
            for a1 in s1_opts:
                for a2 in s2_opts:
                    if c12 == 0 and a1 > a2:
                        continue
                    nc12 = 1 if (c12 == 1 or a1 < a2) else 0
                    for a3 in s3_opts:
                        if a1 == PAD and a2 == PAD and a3 == PAD:
                            continue
                        if c23 == 0 and a2 > a3:
                            continue
                        nc23 = 1 if (c23 == 1 or a2 < a3) else 0
                        nq1 = q1 if a1 == PAD else trans[q1][a1]
                        nq2 = q2 if a2 == PAD else trans[q2][a2]
                        nq3 = q3 if a3 == PAD else trans[q3][a3]
                        nst = (nq1, nq2, nq3, 1 if a1 == PAD else 0, 1 if a2 == PAD else 0, 1 if a3 == PAD else 0, nc12, nc23)
                        if nst not in parent8:
                            parent8[nst] = (st, (a1, a2, a3))
                            bfs8.append(nst)
        return None


def eval_dfa(trans: Sequence[Sequence[int]], colours: Sequence[int], w: Sequence[int], q0: int = 0) -> int:
    q = q0
    for a in w:
        q = trans[q][a]
    return colours[q]


def check_acyclicity_criterion() -> str:
    # 1. Exhaustive check over all 2-state and 3-state binary 2-coloured DFAs
    total = 0
    univ_convex = 0
    floor_convex = 0
    strictly_floor_only = 0
    for n_states in (2, 3):
        for flat_trans in itertools.product(range(n_states), repeat=2 * n_states):
            trans = [list(flat_trans[2 * i : 2 * i + 2]) for i in range(n_states)]
            for colours in itertools.product((0, 1), repeat=n_states):
                total += 1
                nodes, edges = precedence_digraph_dfa(n_states, trans, colours, q0=0)
                dag = is_dag(nodes, edges)
                witness = find_3word_interleaving_dfa(n_states, trans, colours, q0=0, equal_length_only=False)
                assert dag == (witness is None), (
                    f"disagreement on trans={trans}, colours={colours}: dag={dag}, witness={witness}"
                )
                if witness is not None:
                    u, v, w = witness
                    assert u < v < w
                    cu = eval_dfa(trans, colours, u)
                    cv = eval_dfa(trans, colours, v)
                    cw = eval_dfa(trans, colours, w)
                    assert cu == cw and cu != cv
                else:
                    univ_convex += 1

                eq_witness = find_3word_interleaving_dfa(n_states, trans, colours, q0=0, equal_length_only=True)
                if eq_witness is not None:
                    u, v, w = eq_witness
                    assert len(u) == len(v) == len(w) and u < v < w
                    cu = eval_dfa(trans, colours, u)
                    cv = eval_dfa(trans, colours, v)
                    cw = eval_dfa(trans, colours, w)
                    assert cu == cw and cu != cv
                    # If equal-length fails, universal must also fail
                    assert not dag
                else:
                    floor_convex += 1
                    if not dag:
                        strictly_floor_only += 1

    # 2. Monoid homomorphism checks: Boolean OR (a < b) and length parity (Z_2)
    # Boolean OR: S = {0, 1}, h_a = 0, h_b = 1, op = max
    trans_or = [[0, 1], [1, 1]]
    col_or = [0, 1]
    nodes_or, edges_or = precedence_digraph_dfa(2, trans_or, col_or)
    assert nodes_or == {0, 1} and edges_or == {(0, 1)} and is_dag(nodes_or, edges_or)
    assert find_3word_interleaving_dfa(2, trans_or, col_or, equal_length_only=False) is None

    # Length parity: S = {0, 1}, h_a = h_b = 1, op = xor
    trans_par = [[1, 1], [0, 0]]
    col_par = [0, 1]
    nodes_par, edges_par = precedence_digraph_dfa(2, trans_par, col_par)
    assert edges_par == {(0, 1), (1, 0)} and not is_dag(nodes_par, edges_par)
    w_par = find_3word_interleaving_dfa(2, trans_par, col_par, equal_length_only=False)
    assert w_par is not None
    assert find_3word_interleaving_dfa(2, trans_par, col_par, equal_length_only=True) is None

    # Also check monoid edge formula directly on Boolean OR and Z_2
    def monoid_digraph(S: Sequence[int], mul: Callable[[int, int], int], gens: Sequence[int]) -> Set[Tuple[int, int]]:
        E: Set[Tuple[int, int]] = set()
        for p in S:
            for s in S:
                ps = mul(p, s)
                if p != ps:
                    E.add((p, ps))
        for p in S:
            for i in range(len(gens)):
                for j in range(i + 1, len(gens)):
                    for s in S:
                        for t in S:
                            x = mul(mul(p, gens[i]), s)
                            y = mul(mul(p, gens[j]), t)
                            if x != y:
                                E.add((x, y))
        return E

    assert monoid_digraph((0, 1), max, (0, 1)) == {(0, 1)}
    assert monoid_digraph((0, 1), lambda x, y: (x + y) % 2, (1, 1)) == {(0, 1), (1, 0)}

    return (
        f"OK ({total} complete binary DFAs checked exhaustively with 0 disagreements: "
        f"{univ_convex} universally convex, {floor_convex} equal-length convex, "
        f"{strictly_floor_only} equal-length-only; Boolean OR & parity verified)"
    )


# ---------------------------------------------------------------------------
# 5. L-threshold exit-selector update monoid U_2 ~= T_2 and tightness witnesses
# ---------------------------------------------------------------------------

def exit_selector_pair(word: Sequence[int], L: int = 4) -> Tuple[int, int, int]:
    """Compute (P, Q, head_run_len) for a word containing at least one break.

    P = exit phase of ordinary cases (all j != j*),
    Q = exit phase of the unique exceptional entering case j* = (L - head_run_len) mod (L+1).
    """
    M = L + 1
    t = 1
    while t < len(word) and word[-1 - t] == word[-1]:
        t += 1
    if t == len(word):
        raise ValueError("word has no break")
    u = t % M
    v = (t - 1) % M
    P, Q = u, v
    runs = [len(list(g)) for _, g in itertools.groupby(word[: len(word) - t])]
    for m in reversed(runs[1:]):
        r = m % M
        if r == 0:
            pass
        elif r == L:
            P, Q = Q, P
        else:
            Q = P
    return (P, Q, runs[0])


def check_exit_selectors() -> str:
    total_words = 0
    for L in (2, 3, 4):
        M = L + 1
        for length in range(2, 10):
            for w in itertools.product((0, 1, 2), repeat=length):
                if len(set(w)) == 1:
                    continue
                total_words += 1
                P, Q, h_len = exit_selector_pair(w, L=L)
                j_exc = (L - h_len) % M
                # Check EVERY single entering case j in 0..L!
                for j in range(M):
                    _, _, exit_ph = run_threshold_transducer(w, j, L=L)
                    expected = Q if j == j_exc else P
                    assert exit_ph == expected, (
                        f"selector mismatch L={L}, w={w}, j={j}: got {exit_ph}, expected {expected}"
                    )
                # Also verify the prepend-closure update (exit_0, exit_L)
                r = h_len % M
                P2, Q2 = (P, Q) if r == 0 else ((Q, P) if r == L else (P, P))
                e0 = run_threshold_transducer(w, 0, L=L)[2]
                eL = run_threshold_transducer(w, L, L=L)[2]
                assert (e0, eL) == (P2, Q2)

    # Verify multiplication table and Green's relations of U_2 = {id, tau, k0, k1}
    # Actions on ordered pairs (P, Q):
    #   id(P, Q)  = (P, Q)
    #   tau(P, Q) = (Q, P)
    #   k0(P, Q)  = (P, P)
    #   k1(P, Q)  = (Q, Q)
    ops = {
        "id": lambda p, q: (p, q),
        "tau": lambda p, q: (q, p),
        "k0": lambda p, q: (p, p),
        "k1": lambda p, q: (q, q),
    }

    def compose(f_name: str, g_name: str) -> str:
        # (f o g)(P, Q) = f(g(P, Q))
        f, g = ops[f_name], ops[g_name]
        res = f(*g(0, 1))
        for name, fn in ops.items():
            if fn(0, 1) == res:
                return name
        raise AssertionError("not closed")

    # Verify closure under composition and check k1 = k0 o tau
    assert compose("k0", "tau") == "k1"
    assert compose("tau", "k0") == "k0"
    assert compose("k0", "k1") == "k1"  # wait: k0(k1(P, Q)) = k0(Q, Q) = (Q, Q) = k1!
    assert compose("k1", "k0") == "k0"  # k1(k0(P, Q)) = k1(P, P) = (P, P) = k0!
    # Therefore {k0, k1} is a RIGHT-ZERO semigroup under function composition (f o g = g for f, g in {k0, k1})!
    for f in ("k0", "k1"):
        for g in ("k0", "k1"):
            assert compose(f, g) == g
    # And {id, tau} ~= Z_2
    assert compose("tau", "tau") == "id"

    # Verify 4-witness tightness for L = 2 (len 14), L = 4 (len 22, pinned mibz2-p1-p3),
    # and L = 3 (identical 4-case output lengths (18,18,17,18) with input lens 18,18,18,19,
    # reflecting the proved parity obstruction for even M = L+1 at fixed input length).
    witness_sets = [
        (
            2,
            (14, 13, 14),
            {
                (1, 1): "10000001120020",
                (1, 0): "10000002222220",
                (0, 0): "10000112002110",
                (0, 1): "10022110002220",
            },
        ),
        (
            3,
            (18, 18, 17, 18),
            {
                (1, 1): "100000000111200020",
                (1, 0): "100000000222222220",
                (0, 0): "100000111200021110",
                (0, 1): "1000222111000011110",
            },
        ),
        (
            4,
            (22, 22, 22, 21, 22),
            {
                (1, 1): "1000000000011112000020",
                (1, 0): "1000000000022222222220",
                (0, 0): "1000000111120000211110",
                (0, 1): "1000022220000111122220",
            },
        ),
    ]
    for L_chk, ref_lens, wmap in witness_sets:
        M_chk = L_chk + 1
        j_exc = (L_chk - 1) % M_chk
        for expected_pq, s in wmap.items():
            w = tuple(int(ch) for ch in s)
            ev = full_eval_threshold(w, L=L_chk)
            assert tuple(x[0] for x in ev) == ref_lens, f"L={L_chk} {s}: {ev}"
            P, Q, h_len = exit_selector_pair(w, L=L_chk)
            assert h_len == 1 and (P, Q) == expected_pq
            expected_phases = tuple(Q if j == j_exc else P for j in range(M_chk))
            assert tuple(x[2] for x in ev) == expected_phases

    # Exhaustively verify the odd-L (even M) fixed-input-length parity obstruction for L = 3 (M = 4):
    # Among all broken ternary words of length 2..9, fixed (|w|, h_len, t_len) NEVER yields both (u,v) and (v,u).
    parity_groups: Dict[Tuple[int, int, int], Set[str]] = {}
    for length in range(2, 10):
        for w in itertools.product((0, 1, 2), repeat=length):
            if len(set(w)) == 1:
                continue
            P, Q, h_len = exit_selector_pair(w, L=3)
            if P == Q:
                continue
            t = 1
            while t < len(w) and w[-1 - t] == w[-1]:
                t += 1
            u, v = t % 4, (t - 1) % 4
            tag = "keep" if (P, Q) == (u, v) else "swap"
            assert (P, Q) in ((u, v), (v, u))
            # Check exact parity law: (|w| - h_len - t) mod 2 == (0 for keep, 1 for swap)
            assert (len(w) - h_len - t) % 2 == (0 if tag == "keep" else 1)
            parity_groups.setdefault((len(w), h_len, t), set()).add(tag)
    assert all(len(tags) == 1 for tags in parity_groups.values())

    return (
        f"OK ({total_words} broken ternary words checked across L in {{2,3,4}}; "
        f"U_2 ~= T_2 verified; 4-witnesses verified for L=2,3,4; "
        f"odd-L parity obstruction verified across {len(parity_groups)} (|w|,h,t) classes)"
    )


# ---------------------------------------------------------------------------
# 6. Locality counterexample (#abac#abba#abbc) and reachable orders
# ---------------------------------------------------------------------------

def check_locality_counterexample() -> str:
    # Encode '#'=0, 'a'=1, 'b'=2, 'c'=3
    sym_to_int = {"#": 0, "a": 1, "b": 2, "c": 3}
    int_to_sym = {v: k for k, v in sym_to_int.items()}
    text_str = "#abac#abba#abbc"
    text = [sym_to_int[ch] for ch in text_str]
    n = len(text)
    rots = sorted(range(n), key=lambda i: tuple(text[(i + j) % n] for j in range(n)))
    bwt_str = "".join(int_to_sym[text[(i - 1) % n]] for i in rots)
    assert bwt_str == "ccab###bbaaabba", f"unexpected BWT: {bwt_str}"

    words_in = [tuple(sym_to_int[ch] for ch in s) for s in ("abac", "abba", "abbc")]
    floor = bwt_and_lf_floor(words_in, delim=0)
    floor_strs = ["".join(int_to_sym[x] for x in w) for w in floor]
    assert floor_strs == ["abac", "abba", "abbc"], f"unexpected 4th floor: {floor_strs}"

    # Check 5-case T_{4,w} evaluation under both ASCII weights and abstract weights (1,2,3)
    ascii_w = lambda x: ord(int_to_sym[x])
    abs_w = lambda x: x  # a=1, b=2, c=3
    for w_fn, expected_lens in ((ascii_w, (4, 4, 4, 101, 100)), (abs_w, (4, 4, 4, 5, 4))):
        evals = [full_eval_threshold(w, L=4, weight=w_fn) for w in floor]
        for ev in evals:
            assert tuple(x[0] for x in ev) == expected_lens
        assert evals[0] == evals[2] and evals[0] != evals[1]
        q, g = count_runs_and_values(evals)
        assert (q, g) == (2, 3)

    # Check depth-dependent alphabet orders sigma = (sigma_1, sigma_2, sigma_3, sigma_4)
    # Swapping a and c at depth 4 (0-indexed depth 3) orders abac, abbc, abba -> (A, A, B), G = 2!
    ev_map = {w: full_eval_threshold(w, L=4, weight=abs_w) for w in floor}
    perms = list(itertools.permutations((1, 2, 3)))
    g_values_depth_dep = set()
    convex_witness = None
    for s3 in perms:  # depth 3 (index 2)
        for s4 in perms:  # depth 4 (index 3)
            r3 = {sym: i for i, sym in enumerate(s3)}
            r4 = {sym: i for i, sym in enumerate(s4)}
            ordered = sorted(floor, key=lambda w: (w[0], w[1], r3[w[2]], r4[w[3]]))
            _, g = count_runs_and_values([ev_map[w] for w in ordered])
            g_values_depth_dep.add(g)
            if g == 2 and convex_witness is None:
                convex_witness = (
                    tuple(int_to_sym[x] for x in s3),
                    tuple(int_to_sym[x] for x in s4),
                    ["".join(int_to_sym[x] for x in w) for w in ordered],
                )
    assert g_values_depth_dep == {2, 3}
    assert convex_witness is not None

    # Check exact bucket-reordering boundary formula G(pi) = 1 + sum g_i + sum [last != first]
    rng = random.Random(42)
    for _ in range(50):
        m = rng.randint(2, 6)
        buckets = [[rng.randint(0, 3) for _ in range(rng.randint(1, 5))] for _ in range(m)]
        g_internal = [count_runs_and_values(b)[1] - 1 for b in buckets]
        for pi in itertools.permutations(range(m)):
            flat = [x for idx in pi for x in buckets[idx]]
            _, g_direct = count_runs_and_values(flat)
            g_formula = (
                1
                + sum(g_internal)
                + sum(1 for k in range(m - 1) if buckets[pi[k]][-1] != buckets[pi[k + 1]][0])
            )
            assert g_direct == g_formula

    return (
        f"OK (BWT={bwt_str}, 4th floor={floor_strs}, Q=2, G=3, Gamma=1.5; "
        f"depth-dependent witness {convex_witness[2]} achieves G=2; bucket formula verified)"
    )


def main() -> None:
    checks = [
        ("1. Prefix-trie boundary formula", check_trie_formula),
        ("2. Two-tag exponential fragmentation theorem", check_two_tag_theorem),
        ("3. Universal convexity acyclicity criterion & 3-tape test", check_acyclicity_criterion),
        ("4. L-threshold exit-selector monoid U_2 & 4-witness tightness", check_exit_selectors),
        ("5. Locality counterexample (#abac#abba#abbc) & bucket orders", check_locality_counterexample),
    ]
    for label, fn in checks:
        result = fn()
        print(f"[PASS] {label}: {result}")


if __name__ == "__main__":
    main()
