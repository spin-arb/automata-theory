#!/usr/bin/env python3
r"""Reference checker for shared-prefix output-core factorization and
co-synchronization dichotomy of deterministic sequential transducers.

Standard-library only. Verifies:
  1. Exact output-copy multiplicity kappa_S(U) vs exit-state rank r_S(U)
     and full (r, kappa) independence on minimal binary-alphabet transducers
     for all 1 <= r, kappa <= n (n = 2..5).
  2. Exact pairwise identity H_S(U) = max_{q1, q2 in S} H_{q1, q2}(U)
     and optimal longest-common-suffix head-core factorization omega_U(q) = h_U(q) * c_U.
  3. Exact polynomial-time pair-cycle co-synchronization decision algorithm
     (Type I SCC free-group potential + Type II cyclic-phase BFS) cross-checked
     against brute-force enumeration over 1,500 random and adversarial transducers,
     including explicit witness verification, the exact cycle-deletion identity
     H(P C Z) = H(P Z), and the |R_2 \ Delta_Q| ordered-pair length bound.
  4. Adversarial witnesses: rotated-cycle Type I, non-trivial cyclic-potential
     bounded transducer, periodic-tail aligned vs misaligned Type II, swap-commuting
     ordered-pair sharpness witness, output-sync without state-sync, interior-core
     nesting collapse, prepend survival of c_U vs strict growth of H_Q(P*U), and
     restricted-S prepend collapse of c_{U, S}.
  5. Worked instantiation on the pinned q-symbol RLE1(q) transducer (q = 2, 3, 4).
"""

from __future__ import annotations

from collections import deque
from dataclasses import dataclass
import random
from typing import Dict, Iterable, List, Optional, Sequence, Set, Tuple

# ---------------------------------------------------------------------------
# Core transducer data structure
# ---------------------------------------------------------------------------

Word = Tuple[int, ...]
OutStr = str


@dataclass(frozen=True)
class Transducer:
    """Complete deterministic sequential transducer T = (Q, Sigma, Gamma, delta, omega).

    States are 0..n_states-1; input alphabet is 0..n_in-1; outputs are strings over Gamma.
    """

    n_states: int
    n_in: int
    delta: Tuple[Tuple[int, ...], ...]  # delta[q][a] -> q'
    omega: Tuple[Tuple[OutStr, ...], ...]  # omega[q][a] -> output string

    def run(self, q: int, word: Sequence[int]) -> Tuple[int, OutStr]:
        out: List[str] = []
        cur = q
        d = self.delta
        o = self.omega
        for a in word:
            out.append(o[cur][a])
            cur = d[cur][a]
        return cur, "".join(out)

    def exit_rank(self, word: Sequence[int], states: Optional[Iterable[int]] = None) -> int:
        s = range(self.n_states) if states is None else states
        return len({self.run(q, word)[0] for q in s})

    def output_multiplicity(
        self, word: Sequence[int], states: Optional[Iterable[int]] = None
    ) -> int:
        s = range(self.n_states) if states is None else states
        return len({self.run(q, word)[1] for q in s})

    def head_core(
        self, word: Sequence[int], states: Optional[Iterable[int]] = None
    ) -> Tuple[Dict[int, OutStr], OutStr, int]:
        """Return (heads_by_state, lcs_core, H_S(word))."""
        s = list(range(self.n_states)) if states is None else list(states)
        outs = {q: self.run(q, word)[1] for q in s}
        core = longest_common_suffix(list(outs.values()))
        clen = len(core)
        heads = {q: (w[:-clen] if clen else w) for q, w in outs.items()}
        h_width = max(len(h) for h in heads.values()) if heads else 0
        return heads, core, h_width

    def state_equivalence_witnesses(self) -> Dict[Tuple[int, int], Optional[Word]]:
        """For every pair (p < q), find shortest word separating omega(p, W) != omega(q, W),
        or None if p and q are transducer-equivalent (same output function on Sigma*)."""
        witnesses: Dict[Tuple[int, int], Optional[Word]] = {}
        for p in range(self.n_states):
            for q in range(p + 1, self.n_states):
                witnesses[(p, q)] = shortest_distinguishing_word(self, p, q)
        return witnesses

    def is_minimal(self) -> bool:
        return all(w is not None for w in self.state_equivalence_witnesses().values())


def shortest_distinguishing_word(T: Transducer, p: int, q: int) -> Optional[Word]:
    if p == q:
        return None
    visited: Set[Tuple[int, int]] = {(p, q)}
    queue: deque[Tuple[int, int, Word]] = deque([(p, q, ())])
    while queue:
        u, v, path = queue.popleft()
        for a in range(T.n_in):
            if T.omega[u][a] != T.omega[v][a]:
                return path + (a,)
            nu, nv = T.delta[u][a], T.delta[v][a]
            if nu != nv and (nu, nv) not in visited:
                visited.add((nu, nv))
                queue.append((nu, nv, path + (a,)))
    return None


# ---------------------------------------------------------------------------
# String and free-group utilities
# ---------------------------------------------------------------------------

def longest_common_suffix(strings: Sequence[OutStr]) -> OutStr:
    if not strings:
        return ""
    ref = strings[0]
    k = len(ref)
    for s in strings[1:]:
        limit = min(k, len(s))
        j = 0
        while j < limit and ref[-1 - j] == s[-1 - j]:
            j += 1
        k = j
        if k == 0:
            return ""
    return ref[-k:] if k else ""


def primitive_root(w: OutStr) -> OutStr:
    """Return the unique primitive root rho of a non-empty word w."""
    assert len(w) > 0
    n = len(w)
    for d in range(1, n + 1):
        if n % d == 0 and w[:d] * (n // d) == w:
            return w[:d]
    return w


FG = Tuple[Tuple[str, int], ...]  # freely reduced tuple of (char, +1/-1)


def fg_from_word(w: OutStr) -> FG:
    return tuple((ch, 1) for ch in w)


def fg_inv(g: FG) -> FG:
    return tuple((ch, -sgn) for ch, sgn in reversed(g))


def fg_mul(a: FG, b: FG) -> FG:
    res = list(a)
    for ch, sgn in b:
        if res and res[-1][0] == ch and res[-1][1] == -sgn:
            res.pop()
        else:
            res.append((ch, sgn))
    return tuple(res)


def fg_commutes(a: FG, b: FG) -> bool:
    return fg_mul(a, b) == fg_mul(b, a)


def differs_by_left_power(x1: OutStr, x2: OutStr, rho: OutStr) -> bool:
    """True iff x1 * x2^{-1} in <rho> in F(Gamma), i.e. x1 = rho^k x2 or x2 = rho^k x1."""
    if x1 == x2:
        return True
    L = len(rho)
    if len(x1) >= len(x2):
        diff = len(x1) - len(x2)
        if diff % L != 0:
            return False
        if not x1.endswith(x2):
            return False
        return x1[:diff] == rho * (diff // L)
    else:
        diff = len(x2) - len(x1)
        if diff % L != 0:
            return False
        if not x2.endswith(x1):
            return False
        return x2[:diff] == rho * (diff // L)


def is_prefix_of_periodic(w: OutStr, rho: OutStr) -> bool:
    L = len(rho)
    return all(w[i] == rho[i % L] for i in range(len(w)))


# ---------------------------------------------------------------------------
# Exact polynomial-time co-synchronization dichotomy decision algorithm
# ---------------------------------------------------------------------------

@dataclass(frozen=True)
class DichotomyResult:
    bounded: bool
    obstruction_type: Optional[str]  # None, "Type I", or "Type II"
    witness_prefix: Optional[Word]
    witness_cycle: Optional[Word]
    witness_tail: Optional[Word]
    witness_pair: Optional[Tuple[int, int]]
    max_simple_length_bound: int


def _tarjan_sccs(
    nodes: List[Tuple[int, int]],
    adj: Dict[Tuple[int, int], List[Tuple[int, Tuple[int, int]]]],
) -> List[List[Tuple[int, int]]]:
    index_counter = [0]
    stack: List[Tuple[int, int]] = []
    on_stack: Set[Tuple[int, int]] = set()
    indices: Dict[Tuple[int, int], int] = {}
    lowlink: Dict[Tuple[int, int], int] = {}
    sccs: List[List[Tuple[int, int]]] = []

    def strongconnect(v: Tuple[int, int]) -> None:
        call_stack: List[Tuple[Tuple[int, int], int]] = [(v, 0)]
        indices[v] = lowlink[v] = index_counter[0]
        index_counter[0] += 1
        stack.append(v)
        on_stack.add(v)
        while call_stack:
            u, ei = call_stack[-1]
            edges = adj[u]
            if ei < len(edges):
                call_stack[-1] = (u, ei + 1)
                _, w = edges[ei]
                if w not in indices:
                    indices[w] = lowlink[w] = index_counter[0]
                    index_counter[0] += 1
                    stack.append(w)
                    on_stack.add(w)
                    call_stack.append((w, 0))
                elif w in on_stack:
                    if indices[w] < lowlink[u]:
                        lowlink[u] = indices[w]
            else:
                call_stack.pop()
                if lowlink[u] == indices[u]:
                    comp: List[Tuple[int, int]] = []
                    while True:
                        w = stack.pop()
                        on_stack.remove(w)
                        comp.append(w)
                        if w == u:
                            break
                    sccs.append(comp)
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]

    for v in nodes:
        if v not in indices:
            strongconnect(v)
    return sccs


def _bfs_path_in_set(
    src: Tuple[int, int],
    dst: Tuple[int, int],
    allowed: Set[Tuple[int, int]],
    adj: Dict[Tuple[int, int], List[Tuple[int, Tuple[int, int]]]],
) -> Word:
    if src == dst:
        return ()
    seen = {src}
    q: deque[Tuple[Tuple[int, int], Word]] = deque([(src, ())])
    while q:
        u, path = q.popleft()
        for a, v in adj[u]:
            if v in allowed and v not in seen:
                if v == dst:
                    return path + (a,)
                seen.add(v)
                q.append((v, path + (a,)))
    raise RuntimeError("No path inside SCC")


def decide_bounded_unshared_head(
    T: Transducer, S: Optional[Sequence[int]] = None
) -> DichotomyResult:
    """Exact polynomial-time decision procedure for sup_{U in Sigma*} H_S(U) < infinity."""
    S_list = list(range(T.n_states)) if S is None else list(S)

    # 1. Reachable pairs R_2 from S x S with shortest prefix word from some (q1, q2) in S x S
    prefix_of: Dict[Tuple[int, int], Tuple[Tuple[int, int], Word]] = {}
    q_bfs: deque[Tuple[int, int]] = deque()
    for q1 in S_list:
        for q2 in S_list:
            p = (q1, q2)
            if p not in prefix_of:
                prefix_of[p] = (p, ())
                q_bfs.append(p)

    adj: Dict[Tuple[int, int], List[Tuple[int, Tuple[int, int]]]] = {}
    while q_bfs:
        u = q_bfs.popleft()
        u1, u2 = u
        edges: List[Tuple[int, Tuple[int, int]]] = []
        for a in range(T.n_in):
            v = (T.delta[u1][a], T.delta[u2][a])
            edges.append((a, v))
            if v not in prefix_of:
                start_pair, pref = prefix_of[u]
                prefix_of[v] = (start_pair, pref + (a,))
                q_bfs.append(v)
        adj[u] = edges

    reachable = list(prefix_of.keys())
    off_diag_count = sum(1 for (u1, u2) in reachable if u1 != u2)

    # 2. Tarjan SCCs of R_2
    sccs = _tarjan_sccs(reachable, adj)

    for comp in sccs:
        comp_set = set(comp)
        if len(comp) == 1:
            u = comp[0]
            if not any(v == u for _, v in adj[u]):
                continue
        if all(u1 == u2 for (u1, u2) in comp):
            continue

        p0 = comp[0]
        tree_word: Dict[Tuple[int, int], Word] = {p0: ()}
        w1_fg: Dict[Tuple[int, int], FG] = {p0: ()}
        w2_fg: Dict[Tuple[int, int], FG] = {p0: ()}
        delta_fg: Dict[Tuple[int, int], FG] = {p0: ()}
        tq: deque[Tuple[int, int]] = deque([p0])
        while tq:
            u = tq.popleft()
            u1, u2 = u
            for a, v in adj[u]:
                if v in comp_set and v not in tree_word:
                    tree_word[v] = tree_word[u] + (a,)
                    w1_fg[v] = fg_mul(w1_fg[u], fg_from_word(T.omega[u1][a]))
                    w2_fg[v] = fg_mul(w2_fg[u], fg_from_word(T.omega[u2][a]))
                    delta_fg[v] = fg_mul(fg_inv(w1_fg[v]), w2_fg[v])
                    tq.append(v)

        # Step 1: Check potential consistency on every edge in K
        for u in comp:
            u1, u2 = u
            for a, v in adj[u]:
                if v not in comp_set:
                    continue
                x1 = fg_from_word(T.omega[u1][a])
                x2 = fg_from_word(T.omega[u2][a])
                if fg_mul(delta_fg[u], x2) != fg_mul(x1, delta_fg[v]):
                    ret = _bfs_path_in_set(v, p0, comp_set, adj)
                    c1 = tree_word[u] + (a,) + ret
                    c2 = tree_word[v] + ret
                    start_pair, pref = prefix_of[p0]
                    for cyc in (c1, c2):
                        if cyc and T.run(p0[0], cyc)[1] != T.run(p0[1], cyc)[1]:
                            return DichotomyResult(
                                bounded=False,
                                obstruction_type="Type I",
                                witness_prefix=pref,
                                witness_cycle=cyc,
                                witness_tail=(),
                                witness_pair=start_pair,
                                max_simple_length_bound=off_diag_count,
                            )
                    raise RuntimeError("Potential failed without producing Type I cycle")

        # Step 2: Check whether K is silent; find a positive cycle at p0 and fundamental cycle gens
        pos_cycle: Optional[Word] = None
        for u in comp:
            u1, u2 = u
            for a, v in adj[u]:
                if v in comp_set and T.omega[u1][a] != "":
                    ret = _bfs_path_in_set(v, p0, comp_set, adj)
                    pos_cycle = tree_word[u] + (a,) + ret
                    break
            if pos_cycle is not None:
                break

        if pos_cycle is None:
            continue

        u_pos = T.run(p0[0], pos_cycle)[1]
        assert u_pos != "" and u_pos == T.run(p0[1], pos_cycle)[1]
        rho = primitive_root(u_pos)
        rho_fg = fg_from_word(rho)

        non_commuting_cycle: Optional[Word] = None
        for u in comp:
            u1, u2 = u
            for a, v in adj[u]:
                if v not in comp_set:
                    continue
                x1 = fg_from_word(T.omega[u1][a])
                f_e = fg_mul(fg_mul(w1_fg[u], x1), fg_inv(w1_fg[v]))
                if f_e and not fg_commutes(f_e, rho_fg):
                    ret = _bfs_path_in_set(v, p0, comp_set, adj)
                    for cand in (tree_word[u] + (a,) + ret, tree_word[v] + ret):
                        if cand:
                            w_c = T.run(p0[0], cand)[1]
                            if w_c and not fg_commutes(fg_from_word(w_c), rho_fg):
                                non_commuting_cycle = cand
                                break
                    if non_commuting_cycle is not None:
                        break
            if non_commuting_cycle is not None:
                break

        is_cyclic = non_commuting_cycle is None

        # Step 3: Check commutation of conjugated potential tilde_Delta(p) = w2(p) * w1(p)^{-1}
        for p in comp:
            tilde_d = fg_mul(w2_fg[p], fg_inv(w1_fg[p]))
            bad = (tilde_d != ()) if not is_cyclic else (not fg_commutes(tilde_d, rho_fg))
            if bad:
                ret = _bfs_path_in_set(p, p0, comp_set, adj)
                candidates = [ret + tree_word[p], ret + pos_cycle + tree_word[p]]
                if non_commuting_cycle is not None:
                    candidates.append(ret + non_commuting_cycle + tree_word[p])
                start_pair, pref = prefix_of[p]
                for cyc in candidates:
                    if cyc and T.run(p[0], cyc)[1] != T.run(p[1], cyc)[1]:
                        return DichotomyResult(
                            bounded=False,
                            obstruction_type="Type I",
                            witness_prefix=pref,
                            witness_cycle=cyc,
                            witness_tail=(),
                            witness_pair=start_pair,
                            max_simple_length_bound=off_diag_count,
                        )
                raise RuntimeError("Conjugated potential failed without producing Type I cycle")

        # Step 4: Check Type II from representative p0
        start_pair, pref = prefix_of[p0]
        if not is_cyclic:
            assert non_commuting_cycle is not None
            dist_z = shortest_distinguishing_word(T, p0[0], p0[1])
            if dist_z is not None:
                z1 = T.run(p0[0], dist_z)[1]
                z2 = T.run(p0[1], dist_z)[1]
                for cyc in (pos_cycle, non_commuting_cycle):
                    r_c = primitive_root(T.run(p0[0], cyc)[1])
                    if not differs_by_left_power(z1, z2, r_c):
                        return DichotomyResult(
                            bounded=False,
                            obstruction_type="Type II",
                            witness_prefix=pref,
                            witness_cycle=cyc,
                            witness_tail=dist_z,
                            witness_pair=start_pair,
                            max_simple_length_bound=off_diag_count,
                        )
                raise RuntimeError("Non-cyclic Type II failed to find violating cycle")
        else:
            L = len(rho)
            rotations = [rho[phi:] + rho[:phi] for phi in range(L)]
            init_state: Tuple[Tuple[int, int], Optional[int]] = (p0, 0)
            visited_t2: Set[Tuple[Tuple[int, int], Optional[int]]] = {init_state}
            q_t2: deque[Tuple[Tuple[int, int], Optional[int], Word]] = deque([(p0, 0, ())])
            while q_t2:
                (s1, s2), mode, z_path = q_t2.popleft()
                for a in range(T.n_in):
                    x1 = T.omega[s1][a]
                    x2 = T.omega[s2][a]
                    ns = (T.delta[s1][a], T.delta[s2][a])
                    if mode is None:
                        if x1 != x2:
                            return DichotomyResult(
                                bounded=False,
                                obstruction_type="Type II",
                                witness_prefix=pref,
                                witness_cycle=pos_cycle,
                                witness_tail=z_path + (a,),
                                witness_pair=start_pair,
                                max_simple_length_bound=off_diag_count,
                            )
                        nxt = (ns, None)
                    else:
                        r_phi = rotations[mode]
                        if not differs_by_left_power(x1, x2, r_phi):
                            return DichotomyResult(
                                bounded=False,
                                obstruction_type="Type II",
                                witness_prefix=pref,
                                witness_cycle=pos_cycle,
                                witness_tail=z_path + (a,),
                                witness_pair=start_pair,
                                max_simple_length_bound=off_diag_count,
                            )
                        if is_prefix_of_periodic(x2, r_phi):
                            nxt_mode: Optional[int] = (mode + len(x2)) % L
                        else:
                            nxt_mode = None
                        nxt = (ns, nxt_mode)
                    if nxt not in visited_t2:
                        visited_t2.add(nxt)
                        q_t2.append((nxt[0], nxt[1], z_path + (a,)))

    return DichotomyResult(
        bounded=True,
        obstruction_type=None,
        witness_prefix=None,
        witness_cycle=None,
        witness_tail=None,
        witness_pair=None,
        max_simple_length_bound=off_diag_count,
    )


def verify_unbounded_witness(
    T: Transducer, res: DichotomyResult, S: Optional[Sequence[int]] = None
) -> List[int]:
    """Evaluate H_S(P * C^m * Z) for m = 1..8 and verify strictly linear unbounded growth."""
    assert not res.bounded
    assert res.witness_prefix is not None and res.witness_cycle is not None and res.witness_tail is not None
    P = res.witness_prefix
    C = res.witness_cycle
    Z = res.witness_tail
    vals: List[int] = []
    for m in range(1, 9):
        word = P + C * m + Z
        _, _, h = T.head_core(word, S)
        vals.append(h)
    assert vals[-1] > vals[1] and vals[-1] > vals[0], f"Witness did not grow: {vals}"
    return vals


# ---------------------------------------------------------------------------
# Construction 1: Minimal binary-alphabet transducer realizing any (r, kappa)
# ---------------------------------------------------------------------------

def build_rk_transducer(n: int, r: int, kappa: int) -> Tuple[Transducer, Word]:
    """Construct a minimal complete deterministic sequential transducer on n states
    over binary input {0, 1} and binary output {'0', '1'} such that U = (0,) achieves
    r_Q(U) = r and kappa_Q(U) = kappa, for any n >= 2 and 1 <= r, kappa <= n.
    """
    assert n >= 2 and 1 <= r <= n and 1 <= kappa <= n
    delta = tuple((min(q, r - 1), 0) for q in range(n))
    omega = tuple(("0" * min(q, kappa - 1), "1" * (q + 1)) for q in range(n))
    return Transducer(n_states=n, n_in=2, delta=delta, omega=omega), (0,)


# ---------------------------------------------------------------------------
# Construction 2: Pinned RLE1(q) byte-output transducer (4q + 1 states)
# Source: mibz2-rle1-pilot @ a14a5a66ff0bf1009ee2f9df44e13ee4d1beb781
# ---------------------------------------------------------------------------

def build_rle1_transducer(q: int) -> Tuple[Transducer, List[str]]:
    """Build the 4q + 1 state byte-output sequential transducer RLE1(q) over {0..q-1}."""
    assert 2 <= q <= 10
    n_states = 4 * q + 1
    names: List[str] = ["S"]
    for c in range(q):
        for k in (1, 2, 3):
            names.append(f"({c},{k})")
    for c in range(q):
        names.append(f"P({c})")

    def idx_run(c: int, k: int) -> int:
        return 1 + 3 * c + (k - 1)

    def idx_p(c: int) -> int:
        return 1 + 3 * q + c

    delta: List[Tuple[int, ...]] = []
    omega: List[Tuple[OutStr, ...]] = []

    delta.append(tuple(idx_run(x, 1) for x in range(q)))
    omega.append(tuple(str(x) for x in range(q)))

    for c in range(q):
        for k in (1, 2, 3):
            d_row: List[int] = []
            o_row: List[OutStr] = []
            for x in range(q):
                o_row.append(str(x))
                if x == c:
                    d_row.append(idx_p(c) if k == 3 else idx_run(c, k + 1))
                else:
                    d_row.append(idx_run(x, 1))
            delta.append(tuple(d_row))
            omega.append(tuple(o_row))

    for c in range(q):
        d_row = [0 for _ in range(q)]
        o_row = [str(c) * v for v in range(q)]
        delta.append(tuple(d_row))
        omega.append(tuple(o_row))

    return Transducer(n_states=n_states, n_in=q, delta=tuple(delta), omega=tuple(omega)), names


def shortest_synchronizing_word(T: Transducer, S: Optional[Sequence[int]] = None) -> Optional[Word]:
    init = frozenset(range(T.n_states) if S is None else S)
    if len(init) <= 1:
        return ()
    seen = {init}
    q: deque[Tuple[frozenset[int], Word]] = deque([(init, ())])
    while q:
        cur, path = q.popleft()
        for a in range(T.n_in):
            nxt = frozenset(T.delta[s][a] for s in cur)
            if len(nxt) == 1:
                return path + (a,)
            if nxt not in seen:
                seen.add(nxt)
                q.append((nxt, path + (a,)))
    return None


def brute_force_max_H(T: Transducer, max_len: int, S: Optional[Sequence[int]] = None) -> Tuple[int, Word]:
    best_h = -1
    best_w: Word = ()
    S_list = list(range(T.n_states)) if S is None else list(S)
    frontier: List[Tuple[Word, Tuple[int, ...], Tuple[OutStr, ...]]] = [
        ((), tuple(S_list), tuple("" for _ in S_list))
    ]
    for length in range(max_len + 1):
        next_frontier: List[Tuple[Word, Tuple[int, ...], Tuple[OutStr, ...]]] = []
        for w, states, outs in frontier:
            core = longest_common_suffix(outs)
            h = max(len(x) for x in outs) - len(core)
            if h > best_h:
                best_h = h
                best_w = w
            if length < max_len:
                for a in range(T.n_in):
                    ns = tuple(T.delta[q][a] for q in states)
                    no = tuple(o + T.omega[q][a] for q, o in zip(states, outs))
                    next_frontier.append((w + (a,), ns, no))
        frontier = next_frontier
    return best_h, best_w


def verify_cycle_deletion_on_bounded(T: Transducer, rng: random.Random, samples: int = 10) -> int:
    """For a bounded transducer T, verify H_{q1, q2}(P C Z) == H_{q1, q2}(P Z) on sampled cyclic runs."""
    checked = 0
    for _ in range(samples):
        q1 = rng.randrange(T.n_states)
        q2 = rng.randrange(T.n_states)
        w = tuple(rng.randrange(T.n_in) for _ in range(12))
        # Trace pair states along w and strip any repeated pair cycle
        cur = (q1, q2)
        seen_idx: Dict[Tuple[int, int], int] = {cur: 0}
        for i, a in enumerate(w):
            cur = (T.delta[cur[0]][a], T.delta[cur[1]][a])
            if cur in seen_idx:
                start = seen_idx[cur]
                w_stripped = w[:start] + w[i + 1 :]
                _, _, h_orig = T.head_core(w, (q1, q2))
                _, _, h_strip = T.head_core(w_stripped, (q1, q2))
                assert h_orig == h_strip, (
                    f"Cycle deletion failed: H({w})={h_orig} != H({w_stripped})={h_strip}"
                )
                checked += 1
                break
            seen_idx[cur] = i + 1
    return checked


def run_all_checks() -> None:
    print("=== 1. Verifying H1: Full (r, kappa) independence on minimal binary transducers ===")
    count_rk = 0
    for n in range(2, 6):
        for r in range(1, n + 1):
            for kappa in range(1, n + 1):
                T, U = build_rk_transducer(n, r, kappa)
                assert T.exit_rank(U) == r
                assert T.output_multiplicity(U) == kappa
                assert T.is_minimal(), f"Not minimal at n={n}, r={r}, kappa={kappa}"
                count_rk += 1
    print(f"  PASS: Verified all {count_rk} pairs (r, kappa) for n=2..5 (all minimal, binary in/out).")

    print("=== 2. Verifying H2: Exact pairwise identity H_S(U) = max_{{q1,q2 in S}} H_{{q1,q2}}(U) ===")
    rng = random.Random(20261209)
    alphabet_out = ["", "0", "1", "01", "10", "00"]
    checked_pairs_eq = 0
    for _ in range(200):
        n = rng.randint(2, 5)
        d = tuple(tuple(rng.randrange(n) for _ in range(2)) for _ in range(n))
        o = tuple(tuple(rng.choice(alphabet_out) for _ in range(2)) for _ in range(n))
        T = Transducer(n, 2, d, o)
        for length in range(1, 6):
            w = tuple(rng.randrange(2) for _ in range(length))
            _, _, h_all = T.head_core(w)
            h_pair_max = max(
                T.head_core(w, (q1, q2))[2]
                for q1 in range(n)
                for q2 in range(q1, n)
            )
            assert h_all == h_pair_max
            checked_pairs_eq += 1
    print(f"  PASS: Verified exact pairwise equality on {checked_pairs_eq} random (T, U) instances.")

    print("=== 3. Verifying adversarial witnesses and obstructions ===")

    # 3a. Rotated-cycle Type I witness (ab agrees at p0, ba disagrees at rotated pair)
    T_rot = Transducer(
        n_states=4,
        n_in=2,
        delta=((2, 0), (3, 1), (2, 0), (3, 1)),
        omega=(("0", ""), ("01", ""), ("", "10"), ("", "0")),
    )
    assert T_rot.run(0, (0, 1))[1] == "010" == T_rot.run(1, (0, 1))[1]
    assert T_rot.run(2, (1, 0))[1] == "100" != "001" == T_rot.run(3, (1, 0))[1]
    res_rot = decide_bounded_unshared_head(T_rot, S=[0, 1])
    assert not res_rot.bounded and res_rot.obstruction_type == "Type I"
    vals_rot = verify_unbounded_witness(T_rot, res_rot, S=[0, 1])
    print(f"  PASS [3a] Rotated-cycle Type I caught: cycle={res_rot.witness_cycle}, H={vals_rot[:5]}")

    # 3b. Non-trivial cyclic-potential bounded transducer (Delta != 1, tilde_Delta in <01>)
    T_cyc_ok = Transducer(
        n_states=4,
        n_in=2,
        delta=((2, 0), (3, 0), (0, 0), (0, 1)),
        omega=(("0", ""), ("010", ""), ("", "101"), ("", "1")),
    )
    res_cyc_ok = decide_bounded_unshared_head(T_cyc_ok, S=[0, 1])
    assert res_cyc_ok.bounded
    h_short, _ = brute_force_max_H(T_cyc_ok, 6, S=[0, 1])
    h_long, _ = brute_force_max_H(T_cyc_ok, 11, S=[0, 1])
    assert h_short == h_long == 2
    print(f"  PASS [3b] Non-trivial cyclic-potential bounded transducer verified: sup H = {h_long}")

    # 3c. Periodic-tail aligned bounded vs misaligned Type II
    T_t2_ok = Transducer(
        n_states=2,
        n_in=2,
        delta=((0, 0), (1, 0)),
        omega=(("01", "01c"), ("01", "c")),
    )
    assert decide_bounded_unshared_head(T_t2_ok).bounded
    assert brute_force_max_H(T_t2_ok, 5)[0] == brute_force_max_H(T_t2_ok, 10)[0] == 2

    T_t2_bad = Transducer(
        n_states=2,
        n_in=2,
        delta=((0, 0), (1, 0)),
        omega=(("01", "1c"), ("01", "c")),
    )
    res_t2_bad = decide_bounded_unshared_head(T_t2_bad)
    assert not res_t2_bad.bounded and res_t2_bad.obstruction_type == "Type II"
    vals_t2_bad = verify_unbounded_witness(T_t2_bad, res_t2_bad)
    print(f"  PASS [3c/3d] Periodic-tail aligned (sup H=2) vs misaligned Type II (H={vals_t2_bad[:5]}) verified.")

    # 3e. Swap-commuting ordered-pair sharpness witness:
    # Q={0,1}, a swaps 0<->1 with omega(0,a)="00", omega(1,a)="0"; b resets to 0 with omega="1".
    # Ordered off-diag pairs = 2, unordered = 1. Max H = 1 is achieved at length 1 (not length 0).
    T_swap = Transducer(
        n_states=2,
        n_in=2,
        delta=((1, 0), (0, 0)),
        omega=(("00", "1"), ("0", "1")),
    )
    res_swap = decide_bounded_unshared_head(T_swap)
    assert res_swap.bounded and res_swap.max_simple_length_bound == 2
    assert brute_force_max_H(T_swap, 0)[0] == 0
    assert brute_force_max_H(T_swap, 1)[0] == 1
    assert brute_force_max_H(T_swap, 10)[0] == 1
    print("  PASS [3e] Swap-commuting ordered-pair sharpness witness verified (max H=1 at len 1, bounded).")

    # 3f. Output-sync without state-sync & interior-core collapse on nesting
    T_out_sync = Transducer(
        n_states=2,
        n_in=2,
        delta=((0, 0), (1, 0)),
        omega=(("0", "0"), ("0", "1")),
    )
    assert T_out_sync.is_minimal()
    for m in (1, 5, 20):
        U = (0,) * m
        assert T_out_sync.exit_rank(U) == 2
        assert T_out_sync.output_multiplicity(U) == 1
        _, core_u, h_u = T_out_sync.head_core(U)
        assert core_u == "0" * m and h_u == 0
        _, core_uv, h_uv = T_out_sync.head_core(U + (1,))
        assert core_uv == "" and h_uv == m + 1
    print("  PASS [3f] Output-sync without state-sync & interior-core nesting collapse verified.")

    # 3g. Prepend survival of c_U with strict head growth H_Q(P*U) > H_Q(U)
    T_prep = Transducer(
        n_states=2,
        n_in=2,
        delta=((0, 0), (1, 0)),
        omega=(("0", "a"), ("1", "ba")),
    )
    _, c_u, h_u = T_prep.head_core((1,))
    _, c_pu, h_pu = T_prep.head_core((0, 1))
    assert c_u == "a" and h_u == 1 and c_pu == "a" and h_pu == 2
    assert c_pu.endswith(c_u) and h_pu > h_u
    print("  PASS [3g] Prepend survival of c_U with strict growth H_Q(P*U) = 2 > 1 = H_Q(U) verified.")

    print("=== 4. Stress-testing H3 dichotomy across 1,500 random transducers + cycle deletion ===")
    n_bounded = 0
    n_type1 = 0
    n_type2 = 0
    max_H_seen_bounded = 0
    cycle_deletions_verified = 0
    alphabet_choices = ["", "0", "1", "01", "10", "00"]
    for trial in range(1500):
        n = 2 if trial < 600 else 3
        pool = alphabet_choices[:3] if trial % 3 == 0 else alphabet_choices
        d = tuple(tuple(rng.randrange(n) for _ in range(2)) for _ in range(n))
        o_rows = []
        for q in range(n):
            if trial % 4 == 0 and q > 0:
                o_rows.append((o_rows[0][0], rng.choice(pool)))
            else:
                o_rows.append((rng.choice(pool), rng.choice(pool)))
        T = Transducer(n, 2, d, tuple(o_rows))
        res = decide_bounded_unshared_head(T)
        if res.bounded:
            n_bounded += 1
            bound_len = res.max_simple_length_bound
            check_short = min(bound_len, 8)
            check_long = min(bound_len + 3, 10)
            h_short, _ = brute_force_max_H(T, check_short)
            h_long, _ = brute_force_max_H(T, check_long)
            assert h_short == h_long, (
                f"Bounded claim violated at trial {trial}: h({check_short})={h_short} < h({check_long})={h_long}"
            )
            for _ in range(30):
                lw = tuple(rng.randrange(2) for _ in range(25))
                _, _, h_lw = T.head_core(lw)
                assert h_lw <= h_short
            cycle_deletions_verified += verify_cycle_deletion_on_bounded(T, rng, samples=5)
            if h_short > max_H_seen_bounded:
                max_H_seen_bounded = h_short
        else:
            if res.obstruction_type == "Type I":
                n_type1 += 1
            else:
                n_type2 += 1
            verify_unbounded_witness(T, res)
    print(
        f"  PASS: 1,500 random transducers verified with 0 discrepancies "
        f"(bounded={n_bounded}, Type I={n_type1}, Type II={n_type2}, "
        f"max bounded H={max_H_seen_bounded}, cycle deletions verified={cycle_deletions_verified})."
    )

    print("=== 5. Verifying H5: Worked instantiation on pinned RLE1(q) for q = 2, 3, 4 ===")
    for q in (2, 3, 4):
        T_rle, names = build_rle1_transducer(q)
        assert T_rle.n_states == 4 * q + 1
        assert T_rle.is_minimal()
        s_lit = [i for i, nm in enumerate(names) if not nm.startswith("P(")]

        # Exact minimum synchronizing length = 3
        sync_w = shortest_synchronizing_word(T_rle)
        assert sync_w is not None and len(sync_w) == 3
        assert T_rle.exit_rank((0, 1, 0)) == 1
        assert T_rle.output_multiplicity((0, 1, 0)) == 3
        _, c010, h010 = T_rle.head_core((0, 1, 0))
        assert c010 == "0" and h010 == 2

        # Extending (0, 1, 0) by arbitrary W keeps H <= 2
        for ext_len in (1, 5, 20):
            ext = tuple(rng.randrange(q) for _ in range(ext_len))
            _, core_ext, h_ext = T_rle.head_core((0, 1, 0) + ext)
            assert h_ext <= 2
            assert len(core_ext) >= 1 + len(T_rle.run(T_rle.run(0, (0, 1, 0))[0], ext)[1])

        # For q >= 3: U = (2, 0, 0, 1) has r_Q(U) = 1, kappa_Q(U) = q + 2, core = "01", H_Q(U) = 3
        if q >= 3:
            u_sep = (2, 0, 0, 1)
            assert T_rle.exit_rank(u_sep) == 1
            assert T_rle.output_multiplicity(u_sep) == q + 2
            _, c_sep, h_sep = T_rle.head_core(u_sep)
            assert c_sep == "01" and h_sep == 3

        # Dichotomy: both Type I and Type II exist on RLE1(q)
        res_rle = decide_bounded_unshared_head(T_rle)
        assert not res_rle.bounded
        verify_unbounded_witness(T_rle, res_rle)

        # Explicit Type I equal-length witness on (S, P(1)): C = (0,0,0,0,1,1,1,1,1)^2
        idx_S = names.index("S")
        idx_P1 = names.index("P(1)")
        c_t1 = (0, 0, 0, 0, 1, 1, 1, 1, 1) * 2
        e1, o1 = T_rle.run(idx_S, c_t1)
        e2, o2 = T_rle.run(idx_P1, c_t1)
        assert e1 == idx_S and e2 == idx_P1 and len(o1) == len(o2) == 17 and o1 != o2

        # Explicit Type II witness on (S, P(0)): C = 0^5 (equal output "0000"), tail Z = (1,)
        idx_P0 = names.index("P(0)")
        c_t2 = (0,) * 5
        assert T_rle.run(idx_S, c_t2) == (idx_S, "0000")
        assert T_rle.run(idx_P0, c_t2) == (idx_P0, "0000")
        assert T_rle.run(idx_S, (1,))[1] == "1" and T_rle.run(idx_P0, (1,))[1] == "0"
        for m in (1, 2, 4, 8):
            w_t2 = (0,) * (5 * m) + (1,)
            _, c_all, h_all = T_rle.head_core(w_t2)
            assert c_all == "" and h_all == 4 * m + 1
            # Restricted-S prepend collapse on S_lit:
            # H_{S_lit}(0^{5m} 1) = 0 (core length 4m+1), yet prepending a single 0 gives H_{S_lit}(0^{5m+1} 1) = 4m+2 (core "")!
            _, c_lit0, h_lit0 = T_rle.head_core(w_t2, s_lit)
            _, c_lit1, h_lit1 = T_rle.head_core((0,) + w_t2, s_lit)
            assert c_lit0 == "0" * (4 * m) + "1" and h_lit0 == 0
            assert c_lit1 == "" and h_lit1 == 4 * m + 2

        print(
            f"  PASS [RLE1(q={q})]: |Q|={T_rle.n_states} minimal, min sync len=3 (010: r=1, kappa=3, H=2)"
            + (f", (2,0,0,1): r=1, kappa={q+2}, H=3" if q >= 3 else "")
            + ", Type I equal-len cycle (17 vs 17), Type II 0^{5m}1, and S_lit prepend collapse verified."
        )

    print("\nALL CHECKS PASSED.")


if __name__ == "__main__":
    run_all_checks()
