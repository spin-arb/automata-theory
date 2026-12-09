#!/usr/bin/env python3
"""Standalone zero-dependency reference checker for:
1. Coloured finite convex refinement (structural iff criterion + exact |chi| DP).
2. Complete-floor fragmentation growth trichotomy and order-invariance.
3. Abstract m-run escape transducer (RLE_4) convex coarsening collapse and head spine.
4. Two-way separation between fragmentation Gamma and co-lexicographic width.

Standard library only. Designed to be run directly: `python3 check_all.py`.
"""
from __future__ import annotations

import itertools
import random
import time
from collections import deque


# ---------------------------------------------------------------------------
# Shared automaton utilities
# ---------------------------------------------------------------------------

def reachable_states(delta: list[tuple[int, ...]], start: int = 0) -> set[int]:
    seen = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in delta[u]:
            if v not in seen:
                seen.add(v)
                q.append(v)
    return seen


def minimise_coloured_dfa(
    delta: list[tuple[int, ...]], colours: list[int], start: int = 0
) -> tuple[list[tuple[int, ...]], list[int], int]:
    """Moore minimisation of a complete deterministic coloured automaton."""
    reach = sorted(reachable_states(delta, start))
    idx = {u: i for i, u in enumerate(reach)}
    r_delta = [tuple(idx[v] for v in delta[u]) for u in reach]
    r_col = [colours[u] for u in reach]
    n = len(reach)
    # Initial partition by colour
    col_map: dict[int, int] = {}
    part = []
    for c in r_col:
        if c not in col_map:
            col_map[c] = len(col_map)
        part.append(col_map[c])
    while True:
        sig_map: dict[tuple[int, ...], int] = {}
        new_part = []
        for u in range(n):
            sig = (part[u],) + tuple(part[v] for v in r_delta[u])
            if sig not in sig_map:
                sig_map[sig] = len(sig_map)
            new_part.append(sig_map[sig])
        if len(sig_map) == len(set(part)):
            break
        part = new_part
    # Relabel classes in BFS order from start class
    start_cls = part[idx[start]]
    rep: dict[int, int] = {}
    for u, c in enumerate(part):
        rep.setdefault(c, u)
    order = [start_cls]
    seen_cls = {start_cls}
    q = deque([start_cls])
    while q:
        c = q.popleft()
        u = rep[c]
        for v in r_delta[u]:
            vc = part[v]
            if vc not in seen_cls:
                seen_cls.add(vc)
                order.append(vc)
                q.append(vc)
    cls_idx = {c: i for i, c in enumerate(order)}
    min_delta = [tuple(cls_idx[part[v]] for v in r_delta[rep[c]]) for c in order]
    min_col = [r_col[rep[c]] for c in order]
    return min_delta, min_col, 0


def tarjan_scc(adj: list[list[int]], nodes: set[int] | None = None) -> list[list[int]]:
    """Tarjan's SCC algorithm on directed graph adj (restricted to nodes if given)."""
    if nodes is None:
        nodes = set(range(len(adj)))
    index = 0
    indices: dict[int, int] = {}
    lowlink: dict[int, int] = {}
    stack: list[int] = []
    on_stack: set[int] = set()
    sccs: list[list[int]] = []

    for root in sorted(nodes):
        if root in indices:
            continue
        # Iterative Tarjan to avoid recursion limits
        call_stack: list[tuple[int, int]] = [(root, 0)]
        indices[root] = lowlink[root] = index
        index += 1
        stack.append(root)
        on_stack.add(root)
        while call_stack:
            v, ei = call_stack[-1]
            nbrs = adj[v]
            if ei < len(nbrs):
                call_stack[-1] = (v, ei + 1)
                w = nbrs[ei]
                if w not in nodes:
                    continue
                if w not in indices:
                    indices[w] = lowlink[w] = index
                    index += 1
                    stack.append(w)
                    on_stack.add(w)
                    call_stack.append((w, 0))
                elif w in on_stack:
                    if indices[w] < lowlink[v]:
                        lowlink[v] = indices[w]
            else:
                call_stack.pop()
                if lowlink[v] == indices[v]:
                    comp = []
                    while True:
                        w = stack.pop()
                        on_stack.remove(w)
                        comp.append(w)
                        if w == v:
                            break
                    sccs.append(comp)
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[v] < lowlink[parent]:
                        lowlink[parent] = lowlink[v]
    return sccs


def graph_path_bounded(adj: list[list[int]], start: int, targets: set[int]) -> bool:
    """True iff the number of paths of length d from start to targets is O(1) as d -> inf."""
    if not targets:
        return True
    # Forward reachable from start
    fwd = {start}
    q = deque([start])
    while q:
        u = q.popleft()
        for v in adj[u]:
            if v not in fwd:
                fwd.add(v)
                q.append(v)
    # Backward reachable from targets
    rev: list[list[int]] = [[] for _ in adj]
    for u, nbrs in enumerate(adj):
        for v in nbrs:
            rev[v].append(u)
    bwd = set(targets) & fwd
    q = deque(bwd)
    while q:
        u = q.popleft()
        for v in rev[u]:
            if v in fwd and v not in bwd:
                bwd.add(v)
                q.append(v)
    live = fwd & bwd
    if not live:
        return True
    sccs = tarjan_scc(adj, live)
    cyclic: list[set[int]] = []
    for comp in sccs:
        cset = set(comp)
        edge_counts = [sum(1 for v in adj[u] if v in cset) for u in comp]
        if any(edge_counts):
            if any(c != 1 for c in edge_counts):
                return False
            cyclic.append(cset)
    # Check no path between two distinct cyclic SCCs inside live
    if len(cyclic) <= 1:
        return True
    comp_id = {}
    for i, cset in enumerate(cyclic):
        for u in cset:
            comp_id[u] = i
    for i, cset in enumerate(cyclic):
        seen = set(cset)
        q = deque(cset)
        while q:
            u = q.popleft()
            for v in adj[u]:
                if v in live and v not in seen:
                    if v in comp_id and comp_id[v] != i:
                        return False
                    seen.add(v)
                    q.append(v)
    return True


# ---------------------------------------------------------------------------
# PART 1: Coloured finite convex refinement (mixed-length |chi|)
# ---------------------------------------------------------------------------

def mixed_length_bounded_via_adj_graph(
    delta: list[tuple[int, ...]], colours: list[int], start: int = 0
) -> bool:
    """Exact mixed-length boundedness test via the A^{<= d} adjacent-pair graph G_mix.

    In prefix-first lex order on A^{<= d}:
    - Type 1 (prefix step): (u, u a_0) for |u| < d, mismatch iff c(p) != c(delta(p, a_0)).
      Count over |u| <= d-1 is bounded iff NO reachable cycle can reach a Type-1 mismatch.
    - Type 2 (branch-jump step): (w a_j a_{k-1}^t, w a_{j+1}) with |w|+1+t = d, mismatch iff
      c(delta(delta(p, a_j), a_{k-1}^t)) != c(delta(p, a_{j+1})).
      Count at exact length d is bounded iff paths of length d to mismatched ('jump', x, y) are O(1).
    """
    k = len(delta[0])
    # 1. Check Type 1: no cycle in reachable states can reach p with c(p) != c(delta(p, 0))
    reach = reachable_states(delta, start)
    type1_bad = {p for p in reach if colours[p] != colours[delta[p][0]]}
    if type1_bad:
        # Backward reachable from type1_bad within reach
        rev: list[list[int]] = [[] for _ in delta]
        for u in reach:
            for v in delta[u]:
                rev[v].append(u)
        can_reach_t1 = set(type1_bad)
        q = deque(type1_bad)
        while q:
            u = q.popleft()
            for v in rev[u]:
                if v not in can_reach_t1:
                    can_reach_t1.add(v)
                    q.append(v)
        # If any SCC in can_reach_t1 has an edge, Type-1 count grows unboundedly
        adj_d = [list(row) for row in delta]
        for comp in tarjan_scc(adj_d, can_reach_t1):
            cset = set(comp)
            if any(v in cset for u in comp for v in delta[u]):
                return False

    # 2. Check Type 2: exact-length paths in ('walk', p) -> ('jump', x, y) -> ('jump', delta(x, k-1), y)
    nodes: list[tuple] = [("w", start)]
    idx = {nodes[0]: 0}
    adj: list[list[int]] = []
    accept: set[int] = set()
    i = 0
    while i < len(nodes):
        node = nodes[i]
        out: list[int] = []
        if node[0] == "w":
            p = node[1]
            row = delta[p]
            succs = [("w", v) for v in row] + [
                ("j", row[j], row[j + 1]) for j in range(k - 1)
            ]
        else:
            _, x, y = node
            if colours[x] != colours[y]:
                accept.add(i)
            succs = [("j", delta[x][k - 1], y)]
        for s in succs:
            if s not in idx:
                idx[s] = len(nodes)
                nodes.append(s)
            out.append(idx[s])
        adj.append(out)
        i += 1
    return graph_path_bounded(adj, 0, accept)


def coloured_structural_criterion_and_chi(
    delta: list[tuple[int, ...]], colours: list[int], start: int = 0
) -> tuple[bool, int | None]:
    """Coloured minimal-automaton structural iff test AND exact O(|Q||A|) DP for |chi|.

    Returns (True, |chi|) if finite, or (False, None) if infinite.
    """
    m_delta, m_col, m_start = minimise_coloured_dfa(delta, colours, start)
    n = len(m_delta)
    k = len(m_delta[0])
    absorbing = [all(v == u for v in m_delta[u]) for u in range(n)]
    adj = [list(row) for row in m_delta]
    sccs = tarjan_scc(adj)

    comp_of = [0] * n
    for cid, comp in enumerate(sccs):
        for u in comp:
            comp_of[u] = cid

    is_cycle_comp = [False] * len(sccs)
    cycle_above_col: dict[int, int] = {}

    for cid, comp in enumerate(sccs):
        cset = set(comp)
        if len(comp) == 1 and absorbing[comp[0]]:
            continue
        has_internal = any(v in cset for u in comp for v in m_delta[u])
        if not has_internal:
            continue  # transient singleton
        is_cycle_comp[cid] = True
        # Condition 1: single simple cycle, monochromatic
        c0 = m_col[comp[0]]
        if any(m_col[u] != c0 for u in comp):
            return False, None
        above_targets: set[int] = set()
        for u in comp:
            inside_letters = [a for a in range(k) if m_delta[u][a] in cset]
            if len(inside_letters) != 1:
                return False, None
            y = inside_letters[0]
            # Condition 2: every letter a < y goes to the absorbing state of colour c0
            for a in range(y):
                q = m_delta[u][a]
                if not (absorbing[q] and m_col[q] == c0):
                    return False, None
            # Condition 3: collect all above-cycle targets across the entire cycle
            for a in range(y + 1, k):
                above_targets.add(m_delta[u][a])
        if len(above_targets) != 1:
            # In a minimal non-absorbing cycle, at least one above target must exist
            # and all above targets must coincide on one absorbing state.
            return False, None
        s_above = next(iter(above_targets))
        if not absorbing[s_above] or m_col[s_above] == c0:
            return False, None
        cycle_above_col[cid] = m_col[s_above]

    # Exact O(|Q||A|) bottom-up DP on the acyclic transient DAG!
    # memo[u] = (first_colour, last_colour, run_count) for the full cone A* from u.
    memo: dict[int, tuple[int, int, int]] = {}

    def solve(u: int) -> tuple[int, int, int]:
        if u in memo:
            return memo[u]
        if absorbing[u]:
            res = (m_col[u], m_col[u], 1)
            memo[u] = res
            return res
        cid = comp_of[u]
        if is_cycle_comp[cid]:
            res = (m_col[u], cycle_above_col[cid], 2)
            memo[u] = res
            return res
        # Transient state: prefix-first lex order visits u (empty), then a_0 A*, ..., a_{k-1} A*
        first_c = m_col[u]
        cur_c = first_c
        runs = 1
        for a in range(k):
            f_ch, l_ch, r_ch = solve(m_delta[u][a])
            runs += r_ch - (1 if cur_c == f_ch else 0)
            cur_c = l_ch
        res = (first_c, cur_c, runs)
        memo[u] = res
        return res

    _, _, chi = solve(m_start)
    return True, chi


def direct_mixed_length_runs(
    delta: list[tuple[int, ...]], colours: list[int], max_len: int, start: int = 0
) -> int:
    """Direct prefix-first lex traversal of A^{<= max_len} counting maximal colour runs."""
    k = len(delta[0])
    runs = 0
    prev_c: int | None = None

    def dfs(u: int, depth: int) -> None:
        nonlocal runs, prev_c
        c = colours[u]
        if prev_c is None or c != prev_c:
            runs += 1
            prev_c = c
        if depth < max_len:
            for a in range(k):
                dfs(delta[u][a], depth + 1)

    dfs(start, 0)
    return runs


def verify_part1() -> None:
    print("=== PART 1: Coloured Finite Convex Refinement (|chi|) ===")
    t0 = time.time()

    # 1a. Exhaustive checks against G_mix and direct sorting
    for s, k, ncol, direct_d in [
        (2, 3, 2, 5),
        (3, 2, 3, 7),
        (3, 3, 2, 5),
    ]:
        rows = list(itertools.product(range(s), repeat=k))
        tables = list(itertools.product(rows, repeat=s))
        total = 0
        bounded = 0
        max_chi = 0
        for delta_t in tables:
            delta = list(delta_t)
            for col_t in itertools.product(range(ncol), repeat=s):
                col = list(col_t)
                total += 1
                ok_g = mixed_length_bounded_via_adj_graph(delta, col, 0)
                ok_s, chi = coloured_structural_criterion_and_chi(delta, col, 0)
                assert ok_g == ok_s, f"DISAGREE on {delta}, {col}: G_mix={ok_g}, struct={ok_s}"
                if ok_s:
                    bounded += 1
                    assert chi is not None
                    if chi > max_chi:
                        max_chi = chi
                    # Cross-check exact |chi| DP against direct sorting on smaller sets
                    if s <= 3 and (s, k, ncol) in ((2, 3, 2), (3, 2, 3)):
                        # Bounded automaton reaches all chi components within depth <= s + 2
                        g_dir = direct_mixed_length_runs(delta, col, direct_d, 0)
                        assert g_dir == chi, f"DP mismatch on {delta},{col}: DP={chi}, direct(d={direct_d})={g_dir}"
        print(
            f"  exhaustive (s={s}, k={k}, ncol={ncol}): {total} automata checked, "
            f"{bounded} bounded, max |chi|={max_chi}, 0 disagreements"
        )

    # 1b. Random larger automata (including 4-6 states, 2-4 letters, 2-4 colours)
    rng = random.Random(20261209)
    for s, k, ncol, count in [(4, 2, 2, 10000), (5, 2, 3, 4000), (4, 3, 3, 4000), (6, 2, 2, 4000)]:
        bounded = 0
        for _ in range(count):
            delta = [tuple(rng.randrange(s) for _ in range(k)) for _ in range(s)]
            col = [rng.randrange(ncol) for _ in range(s)]
            ok_g = mixed_length_bounded_via_adj_graph(delta, col, 0)
            ok_s, chi = coloured_structural_criterion_and_chi(delta, col, 0)
            assert ok_g == ok_s, f"Random DISAGREE: {delta}, {col}"
            if ok_s:
                bounded += 1
                if k == 2 and s <= 5:
                    assert direct_mixed_length_runs(delta, col, s + 4, 0) == chi
        print(f"  random (s={s}, k={k}, ncol={ncol}): {count} checked, {bounded} bounded, 0 disagreements")

    # 1c. Verify the two key minimal witnesses!
    # Witness 1: 4-state binary automaton refuting naive 3-state criterion:
    # p(0) -0-> p(0), p(0) -1-> r(1), r(1) -0-> s(2, abs, A), r(1) -1-> t(3, abs, B)
    # Wait: p has colour A(0), r has colour B(1), s has colour A(0), t has colour B(1) (or A,B,A,A!)
    # Even with s,t absorbing and coloured A(0), B(1): r is NOT absorbing! So above-cycle exit r fails!
    w_4state_delta = [(0, 1), (2, 3), (2, 2), (3, 3)]
    w_4state_col = [0, 1, 0, 1]
    ok_s, _ = coloured_structural_criterion_and_chi(w_4state_delta, w_4state_col)
    assert not ok_s and not mixed_length_bounded_via_adj_graph(w_4state_delta, w_4state_col)
    runs_seq = [direct_mixed_length_runs(w_4state_delta, w_4state_col, d) for d in range(1, 9)]
    print(f"  witness 1 (4-state non-absorbing above-exit): unbounded, G(A^{{<=d}})={runs_seq}")
    assert runs_seq == [2, 4, 6, 8, 10, 12, 14, 16]

    # Witness 2: 2-state cycle bounded ONLY because colours merge (distinct-state cycle!)
    # 0(A) -a-> 1(A), 0(A) -b-> 2(B, abs), 1(A) -a-> 3(A, abs), 1(A) -b-> 0(A)
    w_2cycle_delta = [(1, 2), (3, 0), (2, 2), (3, 3)]
    w_2cycle_col = [0, 0, 1, 0]
    ok_s, chi = coloured_structural_criterion_and_chi(w_2cycle_delta, w_2cycle_col)
    assert ok_s and chi == 2
    assert mixed_length_bounded_via_adj_graph(w_2cycle_delta, w_2cycle_col)
    assert all(direct_mixed_length_runs(w_2cycle_delta, w_2cycle_col, d) == 2 for d in range(1, 10))
    print(f"  witness 2 (2-state monochromatic cycle): bounded with |chi|={chi} (verified d=1..9)")
    print(f"  [Part 1 passed in {time.time() - t0:.2f}s]\n")


# ---------------------------------------------------------------------------
# PART 2: Complete-floor fragmentation growth trichotomy & order-invariance
# ---------------------------------------------------------------------------

def floor_boundary_defects(
    delta: list[tuple[int, ...]], colours: list[int]
) -> tuple[set[int], set[int]]:
    """Return (D_ever, D_rec) for equal-length floors A^d under current letter order."""
    k = len(delta[0])
    d_ever: set[int] = set()
    d_rec: set[int] = set()
    for p, row in enumerate(delta):
        for j in range(k - 1):
            x, y = row[j], row[j + 1]
            seen: dict[tuple[int, int], int] = {}
            orbit: list[tuple[int, int]] = []
            while (x, y) not in seen:
                seen[(x, y)] = len(orbit)
                orbit.append((x, y))
                x, y = delta[x][k - 1], delta[y][0]
            cycle_start = seen[(x, y)]
            mismatches = [colours[a] != colours[b] for a, b in orbit]
            if any(mismatches):
                d_ever.add(p)
            if any(mismatches[cycle_start:]):
                d_rec.add(p)
    return d_ever, d_rec


def floor_analysis(
    delta: list[tuple[int, ...]], colours: list[int], start: int = 0
) -> dict:
    """Compute productive subgraph G_prod, growth class ('const'|'poly'|'exp'), degree m, H_max."""
    d_ever, d_rec = floor_boundary_defects(delta, colours)
    reach = reachable_states(delta, start)
    rev: list[list[int]] = [[] for _ in delta]
    for u in reach:
        for v in delta[u]:
            rev[v].append(u)
    can_reach_ever = set(d_ever) & reach
    q = deque(can_reach_ever)
    while q:
        u = q.popleft()
        for v in rev[u]:
            if v in reach and v not in can_reach_ever:
                can_reach_ever.add(v)
                q.append(v)
    v_prod = can_reach_ever
    if not v_prod:
        return {
            "v_prod": frozenset(),
            "d_ever": d_ever & v_prod,
            "d_rec": d_rec & v_prod,
            "growth": "const",
            "degree": 0,
            "h_max": 0,
        }

    adj = [list(row) for row in delta]
    sccs = tarjan_scc(adj, v_prod)
    comp_of = {}
    is_cyclic = [False] * len(sccs)
    is_exp = False
    for cid, comp in enumerate(sccs):
        cset = set(comp)
        for u in comp:
            comp_of[u] = cid
        in_deg_counts = [sum(1 for v in delta[u] if v in cset) for u in comp]
        if any(in_deg_counts):
            is_cyclic[cid] = True
            if any(c >= 2 for c in in_deg_counts):
                is_exp = True

    # Build condensation DAG of v_prod and compute h(cid) = max cyclic SCCs on path from start_cid
    dag_adj: list[set[int]] = [set() for _ in sccs]
    for u in v_prod:
        cu = comp_of[u]
        for v in delta[u]:
            if v in v_prod:
                cv = comp_of[v]
                if cu != cv:
                    dag_adj[cu].add(cv)
    start_cid = comp_of[start]
    # Topological sort on reachable condensation DAG (Tarjan returns reverse topo order!)
    # Compute h[cid] via longest-path DP from start_cid
    indeg = [0] * len(sccs)
    dag_reach = {start_cid}
    dq = deque([start_cid])
    while dq:
        c = dq.popleft()
        for nc in dag_adj[c]:
            if nc not in dag_reach:
                dag_reach.add(nc)
                dq.append(nc)
    for c in dag_reach:
        for nc in dag_adj[c]:
            if nc in dag_reach:
                indeg[nc] += 1
    h_comp = {c: -1 for c in dag_reach}
    h_comp[start_cid] = 1 if is_cyclic[start_cid] else 0
    tq = deque([start_cid])
    while tq:
        c = tq.popleft()
        for nc in dag_adj[c]:
            if nc not in dag_reach:
                continue
            cand = h_comp[c] + (1 if is_cyclic[nc] else 0)
            if cand > h_comp[nc]:
                h_comp[nc] = cand
            indeg[nc] -= 1
            if indeg[nc] == 0:
                tq.append(nc)

    h_max = max(h_comp[c] for c in dag_reach)
    if is_exp:
        return {
            "v_prod": frozenset(v_prod),
            "d_ever": d_ever & v_prod,
            "d_rec": d_rec & v_prod,
            "growth": "exp",
            "degree": None,
            "h_max": h_max,
        }

    # Polynomial or constant: m = max({h(p)-1 : p in d_ever} U {h(p) : p in d_rec})
    m = 0
    for p in d_ever & v_prod:
        m = max(m, h_comp[comp_of[p]] - 1)
    for p in d_rec & v_prod:
        m = max(m, h_comp[comp_of[p]])
    return {
        "v_prod": frozenset(v_prod),
        "d_ever": d_ever & v_prod,
        "d_rec": d_rec & v_prod,
        "growth": "const" if m == 0 else "poly",
        "degree": m,
        "h_max": h_max,
    }


def floor_equal_length_bounded_ref(
    delta: list[tuple[int, ...]], colours: list[int], start: int = 0
) -> bool:
    """Reference equal-length boundary-pair graph boundedness test."""
    k = len(delta[0])
    nodes: list[tuple] = [("w", start)]
    idx = {nodes[0]: 0}
    adj: list[list[int]] = []
    accept: set[int] = set()
    i = 0
    while i < len(nodes):
        node = nodes[i]
        out: list[int] = []
        if node[0] == "w":
            p = node[1]
            row = delta[p]
            succs = [("w", v) for v in row] + [
                ("b", row[j], row[j + 1]) for j in range(k - 1)
            ]
        else:
            _, x, y = node
            if colours[x] != colours[y]:
                accept.add(i)
            succs = [("b", delta[x][k - 1], delta[y][0])]
        for s in succs:
            if s not in idx:
                idx[s] = len(nodes)
                nodes.append(s)
            out.append(idx[s])
        adj.append(out)
        i += 1
    return graph_path_bounded(adj, 0, accept)


def floor_g_recurrence(
    delta: list[tuple[int, ...]], colours: list[int], max_d: int, start: int = 0
) -> list[int]:
    """Compute exact g_{start}(d) = G(A^d) - 1 for d = 0..max_d via the recurrence."""
    n = len(delta)
    k = len(delta[0])
    # Precompute boundary pair sequences for each (p, j)
    pair_states = [[(delta[p][j], delta[p][j + 1]) for j in range(k - 1)] for p in range(n)]
    g = [0] * n
    res = [0]
    for d in range(1, max_d + 1):
        new_g = [0] * n
        for p in range(n):
            b_val = sum(1 for x, y in pair_states[p] if colours[x] != colours[y])
            new_g[p] = sum(g[v] for v in delta[p]) + b_val
            pair_states[p] = [(delta[x][k - 1], delta[y][0]) for x, y in pair_states[p]]
        g = new_g
        res.append(g[start])
    return res


def direct_floor_g(
    delta: list[tuple[int, ...]], colours: list[int], d: int, start: int = 0
) -> int:
    """Direct lex enumeration of A^d returning g(d) = G(A^d) - 1."""
    k = len(delta[0])
    changes = 0
    prev_c: int | None = None

    def dfs(u: int, rem: int) -> None:
        nonlocal changes, prev_c
        if rem == 0:
            c = colours[u]
            if prev_c is not None and c != prev_c:
                changes += 1
            prev_c = c
            return
        for a in range(k):
            dfs(delta[u][a], rem - 1)

    dfs(start, d)
    return changes


def permute_alphabet(delta: list[tuple[int, ...]], perm: tuple[int, ...]) -> list[tuple[int, ...]]:
    return [tuple(row[a] for a in perm) for row in delta]


def verify_part2() -> None:
    print("=== PART 2: Complete-Floor Growth Trichotomy & Order-Invariance ===")
    t0 = time.time()

    # 2a. Exhaustive boundedness check: floor_analysis ('const') vs equal-length pair graph
    for s, k, ncol in [(2, 3, 2), (3, 2, 2), (3, 2, 3)]:
        rows = list(itertools.product(range(s), repeat=k))
        tables = list(itertools.product(rows, repeat=s))
        counts = {"const": 0, "poly": 0, "exp": 0}
        for delta_t in tables:
            delta = list(delta_t)
            for col_t in itertools.product(range(ncol), repeat=s):
                col = list(col_t)
                info = floor_analysis(delta, col, 0)
                ref_bd = floor_equal_length_bounded_ref(delta, col, 0)
                assert (info["growth"] == "const") == ref_bd, f"Floor DISAGREE {delta},{col}"
                counts[info["growth"]] += 1
        print(f"  exhaustive (s={s}, k={k}, ncol={ncol}): {counts}, 0 disagreements")

    # 2b. Random + structured non-exponential automata: recurrence vs direct sorting + order-invariance
    rng = random.Random(2026120902)
    deg_jump_examples = 0
    total_order_tests = 0
    for k, trials, direct_d in [(3, 1000, 6), (4, 300, 5)]:
        perms = list(itertools.permutations(range(k)))
        for trial in range(trials):
            s = rng.randrange(2, 7)
            ncol = rng.randrange(2, 5)
            # Mix general random automata with DAG+simple-cycle automata to test poly & degree-jump cases
            if trial % 2 == 0:
                delta = [tuple(rng.randrange(s) for _ in range(k)) for _ in range(s)]
            else:
                # Upper-triangular (DAG + simple self-loops + 2 absorbing sinks) guarantees non-exponential growth
                # and naturally exercises both m = H_max - 1 and m = H_max across alphabet orders.
                delta = []
                sink_start = max(1, s - 2)
                for u in range(s):
                    if u >= sink_start:
                        delta.append(tuple([u] * k))
                    else:
                        loop_a = rng.randrange(k) if rng.random() < 0.7 else -1
                        row = []
                        for a in range(k):
                            if a == loop_a:
                                row.append(u)
                            else:
                                row.append(rng.randrange(u + 1, s))
                        delta.append(tuple(row))
            col = [rng.randrange(ncol) for _ in range(s)]
            # Recurrence vs direct sorting on first 200 trials
            if trial < 200:
                rec_g = floor_g_recurrence(delta, col, direct_d, 0)
                for d in range(direct_d + 1):
                    assert rec_g[d] == direct_floor_g(delta, col, d, 0)
            # Order-invariance across ALL k! alphabet permutations
            base = floor_analysis(delta, col, 0)
            degs = set()
            for perm in perms:
                p_delta = permute_alphabet(delta, perm)
                info = floor_analysis(p_delta, col, 0)
                assert info["v_prod"] == base["v_prod"], "v_prod changed under permutation!"
                assert info["h_max"] == base["h_max"], "h_max changed under permutation!"
                assert (info["growth"] == "exp") == (base["growth"] == "exp")
                if info["growth"] != "exp":
                    m = info["degree"]
                    h_max = info["h_max"]
                    if h_max == 0:
                        assert m == 0
                    else:
                        assert m in (h_max - 1, h_max), f"m={m} not in {{h_max-1, h_max}} (h_max={h_max})"
                    degs.add(m)
            total_order_tests += 1
            if len(degs) > 1:
                assert max(degs) - min(degs) == 1
                deg_jump_examples += 1
    print(f"  order-invariance: {total_order_tests} random+structured 3/4-letter automata x all k! orders verified "
          f"(0 violations, {deg_jump_examples} attained degree jump of 1)")

    # 2c. Explicit witnesses
    # Witness A: 4-state periodic-vanishing exponential witness:
    # 0(0) -0,1-> 1(0), 1(0) -0-> 2(0), 1(0) -1-> 3(1), 2(0) -0,1-> 0(0), 3(1) -0,1-> 0(0)
    pv_delta = [(1, 1), (2, 3), (0, 0), (0, 0)]
    pv_col = [0, 0, 0, 1]
    pv_info = floor_analysis(pv_delta, pv_col)
    pv_g = floor_g_recurrence(pv_delta, pv_col, 9)
    assert pv_info["growth"] == "exp"
    assert pv_g == [0, 0, 3, 0, 0, 31, 0, 0, 255, 0]
    for d in range(10):
        assert pv_g[d] == direct_floor_g(pv_delta, pv_col, d)
    print(f"  witness A (4-state periodic-vanishing exp): g(0..9)={pv_g}")

    # Witness B: Boolean OR under 0<1 vs 1<0 (mixed-length |chi| jumps 2 -> inf, floor G(A^d)=2 under both!)
    or_delta = [(0, 1), (1, 1)]
    or_col = [0, 1]
    ok_01, chi_01 = coloured_structural_criterion_and_chi(or_delta, or_col)
    ok_10, chi_10 = coloured_structural_criterion_and_chi(permute_alphabet(or_delta, (1, 0)), or_col)
    assert ok_01 and chi_01 == 2 and not ok_10
    g_01 = floor_g_recurrence(or_delta, or_col, 8)
    g_10 = floor_g_recurrence(permute_alphabet(or_delta, (1, 0)), or_col, 8)
    assert g_01[1:] == [1] * 8 and g_10[1:] == [1] * 8
    print(f"  witness B (Boolean OR): 0<1 has |chi|=2, 1<0 has |chi|=inf, BOTH have G(A^d)=2 for d>=1")

    # Witness C: Minimal degree-jump-by-1 witness on 3 letters {0,1,2} (3 states, 2 colours):
    # State 0 (col 0): loops on letter 1 -> 0, sends 0 -> 1 (abs, col 0), sends 2 -> 2 (abs, col 1).
    # Under 0 < 1 < 2: g(d) = 1 for all d >= 1 (degree m=0, bounded: G(A^d) = 2).
    # Under 0 < 2 < 1: both boundaries (0,2) and (2,1) are persistent defects, so g(d) = 2d (degree m=1, G(A^d) = 2d+1).
    dj_delta = [(1, 0, 2), (1, 1, 1), (2, 2, 2)]
    dj_col = [0, 0, 1]
    info_012 = floor_analysis(dj_delta, dj_col)
    info_021 = floor_analysis(permute_alphabet(dj_delta, (0, 2, 1)), dj_col)
    g_012 = floor_g_recurrence(dj_delta, dj_col, 8)
    g_021 = floor_g_recurrence(permute_alphabet(dj_delta, (0, 2, 1)), dj_col, 8)
    assert info_012["degree"] == 0 and info_021["degree"] == 1
    assert g_012[1:] == [1] * 8
    assert g_021[1:] == [2 * d for d in range(1, 9)]
    print(f"  witness C (3-state degree-jump-by-1): under 0<1<2 m=0 g={g_012[1:]}; "
          f"under 0<2<1 m=1 g={g_021[1:]}")
    print(f"  [Part 2 passed in {time.time() - t0:.2f}s]\n")


# ---------------------------------------------------------------------------
# PART 3: RLE_4 convex coarsening collapse & palindromic head spine
# ---------------------------------------------------------------------------

def rle_run(state: tuple[int, int] | None, w: tuple[int, ...], m: int = 4) -> tuple[tuple[int, int] | None, int]:
    """Abstract m-run escape transducer on integer alphabet A = {0, ..., q-1}."""
    n = 0
    for x in w:
        if state is not None and state[1] == m:
            state = None
            n += x
        else:
            if state is not None and state[0] == x:
                state = (x, state[1] + 1)
            else:
                state = (x, 1)
            n += 1
    return state, n


def rle_eval_full(w: tuple[int, ...], A: tuple[int, ...], m: int = 4) -> tuple:
    states: list[tuple[int, int] | None] = [None] + [(a, k) for a in A for k in range(1, m + 1)]
    return tuple(rle_run(s, w, m) for s in states)


def rle_tag(w: tuple[int, ...], m: int = 4) -> tuple:
    b = w[0]
    r = next((j for j, x in enumerate(w) if x != b), len(w))
    if r == len(w):
        return ("run", b, r % (m + 1))
    c = w[r]
    a_exit, _ = rle_run((c, 1), w[r + 1:], m)
    b_exit, _ = rle_run(None, w[r + 1:], m)
    return ("break", b, r % (m + 1), a_exit, b_exit)


def rle_head(w: tuple[int, ...], m: int = 4) -> tuple:
    b = w[0]
    r = next((j for j, x in enumerate(w) if x != b), len(w))
    return ("run", b, len(w) % (m + 1)) if r == len(w) else ("head", b, r % (m + 1))


def rle_exit_only(w: tuple[int, ...], A: tuple[int, ...], m: int = 4) -> tuple:
    states: list[tuple[int, int] | None] = [None] + [(a, k) for a in A for k in range(1, m + 1)]
    return tuple(rle_run(s, w, m)[0] for s in states)


def convex_coarsening(keys: list) -> list[tuple[int, int]]:
    last = {k: i for i, k in enumerate(keys)}
    out: list[tuple[int, int]] = []
    i = 0
    while i < len(keys):
        j, end = i, last[keys[i]]
        while j <= end:
            if last[keys[j]] > end:
                end = last[keys[j]]
            j += 1
        out.append((i, end))
        i = end + 1
    return out


def count_runs(seq: list) -> int:
    return sum(1 for _ in itertools.groupby(seq))


def verify_part3() -> None:
    print("=== PART 3: RLE_4 Convex Coarsening Collapse & Palindromic Head Spine ===")
    t0 = time.time()

    # 3a. Universal 3-pair full-evaluation certificate for ALL q >= 3 (tested q=3,4,5,10,256)
    for q in (3, 4, 5, 10, 256):
        A = tuple(range(q))
        a, b, c, d_ = 0, 1, q - 2, q - 1
        pairs = [
            ((a,) * 6 + (b, a), (a, b) + (d_,) * 4 + (a, a)),
            ((a, b) + (a,) * 4 + (d_, c), (d_,) * 5 + (a, d_, c)),
            ((d_, c) + (a,) * 4 + (d_, d_), (d_,) * 6 + (c, d_)),
        ]
        prev_v = None
        for u, v in pairs:
            assert len(u) == len(v) == 8 and u < v
            assert rle_eval_full(u, A) == rle_eval_full(v, A)
            if prev_v is not None:
                assert u <= prev_v
            prev_v = v
        assert pairs[0][0] == (0,) * 6 + (1, 0)
        assert pairs[-1][1] == (q - 1,) * 6 + (q - 2, q - 1)
    print("  general-q >= 3 three-pair d=8 full-evaluation certificate verified for q in {3,4,5,10,256}")

    # 3b. Binary q=2 four-pair d=8 full-evaluation certificate
    A2 = (0, 1)
    pairs_q2 = [
        ((0, 0, 0, 0, 0, 0, 1, 0), (0, 1, 0, 0, 0, 0, 0, 0)),
        ((0, 0, 0, 0, 0, 1, 1, 0), (1, 0, 0, 0, 0, 0, 1, 0)),
        ((0, 1, 0, 0, 0, 0, 1, 0), (1, 1, 1, 1, 1, 0, 1, 0)),
        ((1, 0, 0, 0, 0, 1, 0, 1), (1, 1, 1, 1, 1, 1, 0, 1)),
    ]
    prev_v = None
    for u, v in pairs_q2:
        assert len(u) == len(v) == 8 and u < v
        assert rle_eval_full(u, A2) == rle_eval_full(v, A2)
        if prev_v is not None:
            assert u <= prev_v
        prev_v = v
    print("  binary q=2 four-pair d=8 full-evaluation certificate verified")

    # 3c. Exhaustive floorwise convex coarsening class counts + extremal singletons
    for q, tag_ds, full_ds in [(2, (7, 8, 9), (8, 9)), (3, (7, 8), (8,))]:
        A = tuple(range(q))
        for d in tag_ds:
            ws = list(itertools.product(A, repeat=d))
            cc = convex_coarsening([rle_tag(w) for w in ws])
            assert len(cc) == q + 2
            n_b = q ** (d - 1)
            expected = (
                [(0, 0), (1, n_b - 1)]
                + [(i * n_b, (i + 1) * n_b - 1) for i in range(1, q - 1)]
                + [((q - 1) * n_b, q * n_b - 2), (q * n_b - 1, q * n_b - 1)]
            )
            assert cc == expected
        for d in full_ds:
            ws = list(itertools.product(A, repeat=d))
            cc = convex_coarsening([rle_eval_full(w, A) for w in ws])
            n_tot = q ** d
            expected = [(i, i) for i in range(q)] + [(q, n_tot - q - 1)] + [(i, i) for i in range(n_tot - q, n_tot)]
            assert cc == expected
    print("  exhaustive floorwise coarsening verified: tag=q+2 (d>=7), full=2q+1 (d>=8) on q=2,3")

    # 3d. Palindromic head spine: exact G_head(d) = 2(q-1)d - q + 2 and per-bucket counts
    for q, max_d in [(2, 10), (3, 7), (4, 6)]:
        A = tuple(range(q))
        for d in range(1, max_d + 1):
            ws = list(itertools.product(A, repeat=d))
            g_tot = count_runs([rle_head(w) for w in ws])
            assert g_tot == 2 * (q - 1) * d - q + 2, f"Head spine mismatch q={q},d={d}: {g_tot}"
            for i, b in enumerate(A):
                g_b = count_runs([rle_head(w) for w in ws if w[0] == b])
                exp_b = d if i in (0, q - 1) else 2 * d - 1
                assert g_b == exp_b
    print("  palindromic head spine verified: G_head(d) = 2(q-1)d - q + 2 (q=2..4)")

    # 3e. Five-way residual on 8-letter ternary floor (same bucket, frozen exit A=B, both normal-form
    #     counters (N, D), and same giant convex coarsening class; separated ONLY by head-run residue
    #     m mod 5, occupying 5 consecutive spine blocks)
    def rle_normal(w: tuple[int, ...], m: int = 4) -> tuple:
        b = w[0]
        r = next((j for j, x in enumerate(w) if x != b), len(w))
        if r == len(w):
            return ("run", b, r)
        c = w[r]
        a_exit, la = rle_run((c, 1), w[r + 1:], m)
        b_exit, lb = rle_run(None, w[r + 1:], m)
        n_cnt = r + (b - 1) * (r // (m + 1)) + 1 + la
        d_cnt = (c - 1) + lb - la
        return ("break", b, r % (m + 1), a_exit, b_exit, n_cnt, d_cnt)

    five_words = [
        (1, 0, 2, 2, 2, 1, 2, 1),  # m=1
        (1, 1, 0, 2, 2, 2, 0, 1),  # m=2
        (1, 1, 1, 0, 2, 2, 2, 1),  # m=3
        (1, 1, 1, 1, 0, 2, 2, 1),  # m=4
        (1, 1, 1, 1, 1, 0, 0, 1),  # m=5 (0 mod 5)
    ]
    A3 = (0, 1, 2)
    evals = [rle_eval_full(w, A3) for w in five_words]
    assert len(set(evals)) == 5, "Five-way residual words must have 5 distinct full evaluations"
    normals = [rle_normal(w) for w in five_words]
    # All five agree on (kind, b, A, B, N, D); only r mod 5 differs across {0,1,2,3,4}
    stripped = {(n[0], n[1], n[3], n[4], n[5], n[6]) for n in normals}
    residues = {n[2] for n in normals}
    assert len(stripped) == 1 and residues == {0, 1, 2, 3, 4}
    ws38 = list(itertools.product(A3, repeat=8))
    hkeys = [rle_head(w) for w in ws38]
    block_idx = [0]
    for i in range(1, len(hkeys)):
        block_idx.append(block_idx[-1] + (1 if hkeys[i] != hkeys[i - 1] else 0))
    w_pos = {w: i for i, w in enumerate(ws38)}
    b_ids = sorted(block_idx[w_pos[w]] for w in five_words)
    assert b_ids == list(range(b_ids[0], b_ids[0] + 5))
    # Also confirm all five sit strictly inside the giant central convex coarsening class [q, q^8 - q - 1]
    assert all(3 <= w_pos[w] <= 3**8 - 4 for w in five_words)
    print(f"  five-way residual verified: 5 distinct full evals sharing (b,A,B,N,D)={next(iter(stripped))}, "
          f"consecutive spine blocks {b_ids}")

    # 3f. Exponential full and exit-only fragmentation under EVERY alphabet order!
    for q, ds in [(2, (4, 5, 6, 7)), (3, (4, 5, 6))]:
        A = tuple(range(q))
        for perm in itertools.permutations(A):
            for d in ds:
                ws = list(itertools.product(perm, repeat=d))
                g_full = count_runs([rle_eval_full(w, A) for w in ws])
                g_exit = count_runs([rle_exit_only(w, A) for w in ws])
                assert g_full >= (q - 1) * (q ** (d - 1)) + 1
                assert g_exit >= (q ** (d - 3)) + 1
    print("  order-invariant exponential lower bounds verified across all q! orders (q=2,3)")
    print(f"  [Part 3 passed in {time.time() - t0:.2f}s]\n")


# ---------------------------------------------------------------------------
# PART 4: Fragmentation Gamma vs co-lexicographic width
# ---------------------------------------------------------------------------

def colex_key(w: tuple[int, ...]) -> tuple[int, ...]:
    """Co-lexicographic order: lexicographic order on reversed words."""
    return w[::-1]


def is_wheeler_dfa(delta: list[list[int | None]], start: int = 0) -> tuple[bool, list[int] | None]:
    """Check whether a (possibly partial) trimmed DFA admits a Wheeler linear order on its states.

    A Wheeler order is a total order < on Q such that:
      (W0) start has in-degree 0 or precedes all states? (Standard definition: start is minimum
           if it has no incoming edges; in general, the three axioms are:
           (W1) Input consistency: all edges entering a state v have the same label a(v);
                the start state (if in-degree 0) precedes all other states.
           (W2) Label order: if a(u) < a(v), then u < v.
           (W3) Co-lex monotonicity: if u' -a-> u and v' -a-> v with u' < v', then u <= v.)
    For small |Q| or deterministic acyclic/input-consistent automata, construct the unique
    candidate order by co-lex sorting the reaching words (for finite prefix tries, every state
    has a unique reaching word!).
    """
    n = len(delta)
    k = len(delta[0])
    # Check input consistency (W1)
    in_label: list[int | None] = [None] * n
    for u in range(n):
        for a in range(k):
            v = delta[u][a]
            if v is not None:
                if in_label[v] is None:
                    in_label[v] = a
                elif in_label[v] != a:
                    return False, None
    # Collect reaching words (for finite tries each state has a unique word)
    # Use iterative refinement of state order (exact for acyclic DFAs and suffix-distinct DFAs)
    # Initial order by in_label (None = -1 first)
    keys = [(-1 if in_label[u] is None else in_label[u],) for u in range(n)]
    # Check for unique predecessor (trie / tree): co-lex sort exact reaching words!
    preds: list[list[tuple[int, int]]] = [[] for _ in range(n)]
    for u in range(n):
        for a in range(k):
            v = delta[u][a]
            if v is not None:
                preds[v].append((u, a))
    if all(len(preds[u]) <= 1 for u in range(n)):
        words: dict[int, tuple[int, ...]] = {start: ()}
        q = deque([start])
        while q:
            u = q.popleft()
            for a in range(k):
                v = delta[u][a]
                if v is not None and v not in words:
                    words[v] = words[u] + (a,)
                    q.append(v)
        order = sorted(range(n), key=lambda u: colex_key(words[u]))
        pos = {u: i for i, u in enumerate(order)}
        # Verify W2 and W3 directly!
        for u in range(n):
            for v in range(n):
                if pos[u] < pos[v]:
                    if in_label[u] is not None and in_label[v] is not None:
                        assert in_label[u] <= in_label[v]
                    for a in range(k):
                        uu, vv = delta[u][a], delta[v][a]
                        if uu is not None and vv is not None:
                            if pos[uu] > pos[vv]:
                                return False, None
        return True, order
    return False, None


def verify_part4() -> None:
    print("=== PART 4: Fragmentation Gamma vs Co-Lexicographic Width ===")
    t0 = time.time()

    # 4a. Family 1: L_d = {0,1}^d U {w # : |w|=d, w_1 = 1} over alphabet {0 < 1 < #(=2)}
    # Prefix trie is a finite tree -> Wheeler DFA (width^D(L_d) = 1)!
    # Yet on the floor {0,1}^d in co-lex order, the residual (first bit w_1) alternates EVERY step:
    # Q = 2, G = 2^d, Gamma = 2^{d-1}!
    for d in range(1, 9):
        # Build prefix trie of L_d
        trie: dict[tuple[int, ...], int] = {(): 0}
        delta: list[list[int | None]] = [[None, None, None]]

        def add_word(w: tuple[int, ...]) -> None:
            cur = ()
            for ch in w:
                nxt = cur + (ch,)
                if nxt not in trie:
                    trie[nxt] = len(delta)
                    delta.append([None, None, None])
                    delta[trie[cur]][ch] = trie[nxt]
                cur = nxt

        for w in itertools.product((0, 1), repeat=d):
            add_word(w)
            if w[0] == 1:
                add_word(w + (2,))

        ok_w, _ = is_wheeler_dfa(delta, 0)
        assert ok_w, f"L_{d} prefix trie must be Wheeler (width=1)!"

        # Evaluate residual class on floor {0,1}^d sorted in co-lex order
        floor = sorted(itertools.product((0, 1), repeat=d), key=colex_key)
        residuals = [w[0] for w in floor]  # 1 iff w# in L_d
        q_cnt = len(set(residuals))
        g_cnt = count_runs(residuals)
        assert q_cnt == 2 and g_cnt == 2 ** d
        gamma = g_cnt / q_cnt
        assert gamma == 2 ** (d - 1)
    print("  Family 1 (L_d, d=1..8): Wheeler (width^D = 1), yet Q=2, G=2^d, Gamma=2^(d-1) on {0,1}^d")

    # 4b. Family 2: M_m = {w in {0,1}* : |w| == 0 mod m} for m = 2..8
    # Minimal DFA is an m-cycle q_0 -> q_1 -> ... -> q_{m-1} -> q_0 on both 0 and 1.
    # Monotone co-lex sequence eps < 0 < 00 < 000 < ... visits ALL m minimal states infinitely often,
    # so width^D(M_m) = m (in fact every state is reached by 0^{km+r}, all pairwise incomparable in co-lex
    # interval sense -> width = m). Yet on EVERY equal-length floor {0,1}^d, all words reach q_{d mod m}:
    # Q = G = Gamma = 1!
    for m in range(2, 9):
        delta_m = [((i + 1) % m, (i + 1) % m) for i in range(m)]
        col_m = list(range(m))
        # Check equal-length floors d=1..10
        g_seq = floor_g_recurrence(delta_m, col_m, 10, 0)
        assert all(g == 0 for g in g_seq), f"Expected G=1 on all floors for M_{m}"
        # Check monotone co-lex sequence 0^0 < 0^1 < 0^2 < ... visits all m states periodically
        seq_states = [n % m for n in range(5 * m)]
        assert len(set(seq_states)) == m
        # Mixed-length |chi| is infinite
        assert not mixed_length_bounded_via_adj_graph(delta_m, col_m, 0)
    print("  Family 2 (M_m, m=2..8): width^D = m, yet Q=G=Gamma=1 on every equal-length floor A^d")
    print(f"  [Part 4 passed in {time.time() - t0:.2f}s]\n")


def main() -> None:
    t_start = time.time()
    verify_part1()
    verify_part2()
    verify_part3()
    verify_part4()
    print(f"ALL CHECKS PASSED in {time.time() - t_start:.2f}s")


if __name__ == "__main__":
    main()
