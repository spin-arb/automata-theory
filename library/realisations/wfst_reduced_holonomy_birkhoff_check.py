"""Executable verification suite for reduced holonomy, spanning-tree Birkhoff
normal forms, general (q, k, v) RLE1 pair-SCC collapse, and run-record
(Beatty floor-sum & Rauzy-Veech SLP) evaluation for weighted FSTs.

Zero external dependencies (Python 3.10+ standard library only).
Run: python3 library/realisations/wfst_reduced_holonomy_birkhoff_check.py
"""

from collections import defaultdict, deque
from fractions import Fraction
from itertools import groupby, product
from math import gcd
from random import Random
import sys


# ---------------------------------------------------------------------------
# Generic graph & linear algebra helpers (exact rational arithmetic)
# ---------------------------------------------------------------------------

def tarjan_sccs(num_vertices, adj):
    """Return list of strongly connected components (each a list of vertex IDs)."""
    sys.setrecursionlimit(max(sys.getrecursionlimit(), num_vertices + 1000))
    index_counter = 0
    stack = []
    on_stack = [False] * num_vertices
    index = [-1] * num_vertices
    lowlink = [0] * num_vertices
    sccs = []

    def strongconnect(v):
        nonlocal index_counter
        index[v] = lowlink[v] = index_counter
        index_counter += 1
        stack.append(v)
        on_stack[v] = True
        for w in adj[v]:
            if index[w] == -1:
                strongconnect(w)
                if lowlink[w] < lowlink[v]:
                    lowlink[v] = lowlink[w]
            elif on_stack[w]:
                if index[w] < lowlink[v]:
                    lowlink[v] = index[w]
        if lowlink[v] == index[v]:
            comp = []
            while True:
                w = stack.pop()
                on_stack[w] = False
                comp.append(w)
                if w == v:
                    break
            sccs.append(comp)

    for v in range(num_vertices):
        if index[v] == -1:
            strongconnect(v)
    return sccs


def scc_period_and_spanning_tree(comp, edges):
    """Given an SCC vertex list and directed edge list [(u, v, ...)], return:
    (root, period d, bfs_dist, tree_edge_indices, parent_map).
    """
    root = comp[0]
    cadj = defaultdict(list)
    for idx_e, edge in enumerate(edges):
        cadj[edge[0]].append((edge[1], idx_e))

    dist = {root: 0}
    parent = {}
    tree_edges = set()
    dq = deque([root])
    while dq:
        u = dq.popleft()
        for v, idx_e in cadj[u]:
            if v not in dist:
                dist[v] = dist[u] + 1
                parent[v] = (u, idx_e)
                tree_edges.add(idx_e)
                dq.append(v)
    assert len(dist) == len(comp), "Component is not strongly connected from root"

    period = 0
    for edge in edges:
        u, v = edge[0], edge[1]
        period = gcd(period, abs(dist[u] + 1 - dist[v]))
    return root, period, dist, tree_edges, parent


def exact_rational_rank(rows):
    """Exact Gaussian elimination rank over Q."""
    if not rows:
        return 0
    ncols = len(rows[0])
    mat = [[Fraction(x) for x in r] for r in rows]
    rank = 0
    for col in range(ncols):
        pivot = None
        for r in range(rank, len(mat)):
            if mat[r][col] != 0:
                pivot = r
                break
        if pivot is None:
            continue
        mat[rank], mat[pivot] = mat[pivot], mat[rank]
        pv = mat[rank][col]
        mat[rank] = [x / pv for x in mat[rank]]
        for r in range(len(mat)):
            if r != rank and mat[r][col] != 0:
                factor = mat[r][col]
                mat[r] = [mat[r][j] - factor * mat[rank][j] for j in range(ncols)]
        rank += 1
    return rank


def cotree_birkhoff_gauge(comp, edges, weights, ref_cotree_idx=None):
    """Build exact spanning-tree Birkhoff-sum gauge on a strongly connected digraph.

    edges: list of (u, v, ...)
    weights: list of Fraction or int, one per edge.

    Returns dict with:
      root, period, tree_edges, cotree_edges, ref_edge, lambda0,
      h (dict v -> Fraction), kappa_prime (dict edge_idx -> Fraction),
      active_cotree_edges (list of edge_idx with kappa_prime != 0).
    """
    root, period, dist, tree_edges, parent = scc_period_and_spanning_tree(comp, edges)
    cotree_edges = [i for i in range(len(edges)) if i not in tree_edges]
    assert len(cotree_edges) == len(edges) - len(comp) + 1  # beta_1

    # Compute raw tree-integrated weight H0(v) = sum along F from root to v
    order = sorted(comp, key=lambda v: dist[v])
    H0 = {root: Fraction(0)}
    for v in order[1:]:
        pu, idx_e = parent[v]
        H0[v] = H0[pu] + Fraction(weights[idx_e])

    # Fundamental cycle length L(e) = dist[u] + 1 - dist[v] (may be 0 on cross-edges
    # if dist[u] + 1 == dist[v], so pick a co-tree edge with nonzero L(e)!
    # Wait: in a strongly connected digraph with >=1 edge, at least one co-tree edge
    # is a back-edge (dist[v] <= dist[u]) so L(e) = dist[u] + 1 - dist[v] >= 1!)
    def fund_len(idx_e):
        u, v = edges[idx_e][0], edges[idx_e][1]
        return dist[u] + 1 - dist[v]

    def fund_weight(idx_e):
        u, v = edges[idx_e][0], edges[idx_e][1]
        return Fraction(weights[idx_e]) + H0[u] - H0[v]

    if ref_cotree_idx is None:
        pos_cotree = [i for i in cotree_edges if fund_len(i) != 0]
        assert pos_cotree, "Every nontrivial SCC has a fundamental cycle of nonzero length"
        ref_edge = pos_cotree[0]
    else:
        ref_edge = ref_cotree_idx
        assert fund_len(ref_edge) != 0

    lambda0 = fund_weight(ref_edge) / Fraction(fund_len(ref_edge))
    h = {v: H0[v] - lambda0 * dist[v] for v in comp}
    kappa_prime = {}
    for i, edge in enumerate(edges):
        u, v = edge[0], edge[1]
        kp = Fraction(weights[i]) - lambda0 + h[u] - h[v]
        kappa_prime[i] = kp
        if i in tree_edges or i == ref_edge:
            assert kp == 0, f"Gauge failed to zero edge {i}: got {kp}"

    active = [i for i in cotree_edges if kappa_prime[i] != 0]
    assert len(active) <= len(cotree_edges) - 1
    return {
        "root": root,
        "period": period,
        "dist": dist,
        "tree_edges": tree_edges,
        "cotree_edges": cotree_edges,
        "ref_edge": ref_edge,
        "lambda0": lambda0,
        "h": h,
        "kappa_prime": kappa_prime,
        "active_cotree_edges": active,
    }


# ---------------------------------------------------------------------------
# Check C1: Imprimitivity-period integrality & cyclic-class potential cost
# ---------------------------------------------------------------------------

def check_c1_imprimitivity_integrality():
    """Verify Theorem 1: d*lambda in Z, d*h in Z, sharpness for d=1..8,
    cyclic-class vs within-class potential separation, and 500 random uniform-mean SCCs.
    """
    # 1. Explicit sharpness witness M_d and within-class variant M'_d for d = 1..8
    for d in range(1, 9):
        # States: 0 = bot, 1..2d = (r, c) for r in 0..d-1, c in {0, 1}
        # Pair SCC C_d = {(bot, (r, c))}, indexed 0..2d-1 by 2*r + c
        comp = list(range(2 * d))
        edges = []
        w_const_class = []
        w_within_class = []
        for r in range(d):
            for c in (0, 1):
                u = 2 * r + c
                for x in (0, 1):  # alphabet {a=0, b=1}
                    r2 = (r + 1) % d
                    c2 = x
                    v = 2 * r2 + c2
                    base_w = 1 if r == 0 else 0
                    tweak_w = base_w + (c2 - c)
                    edges.append((u, v, x))
                    w_const_class.append(base_w)
                    w_within_class.append(tweak_w)

        g1 = cotree_birkhoff_gauge(comp, edges, w_const_class)
        assert g1["period"] == d
        assert g1["lambda0"] == Fraction(1, d)
        assert len(g1["active_cotree_edges"]) == 0  # Uniform mean!
        assert (g1["lambda0"] * d).denominator == 1
        assert all((hv * d).denominator == 1 for hv in g1["h"].values())
        # Verify h takes all d distinct residues mod 1 (via d*h mod d)
        residues = {int(hv * d) % d for hv in g1["h"].values()}
        assert residues == set(range(d))
        # Verify h is constant on each cyclic class r
        for r in range(d):
            assert g1["h"][2 * r + 0] == g1["h"][2 * r + 1]

        # Within-class variant M'_d: still uniform mean 1/d, but h varies within cyclic class!
        g2 = cotree_birkhoff_gauge(comp, edges, w_within_class)
        assert g2["period"] == d
        assert g2["lambda0"] == Fraction(1, d)
        assert len(g2["active_cotree_edges"]) == 0
        for r in range(d):
            assert g2["h"][2 * r + 1] - g2["h"][2 * r + 0] == 1
        # Verify two equal-length walks (a^d vs a^{d-1} b) from state 0 have different D(d)
        # under M'_d (distinguished only by endpoint state) and identical D(d) under M_d
        def run_word(edge_weights, word):
            u = 0
            total = 0
            for ch in word:
                for idx_e, (eu, ev, x) in enumerate(edges):
                    if eu == u and x == ch:
                        total += edge_weights[idx_e]
                        u = ev
                        break
            return u, total

        u_a, tot_a1 = run_word(w_const_class, [0] * d)
        u_b, tot_b1 = run_word(w_const_class, [0] * (d - 1) + [1])
        assert tot_a1 == tot_b1 == 1
        _, tot_a2 = run_word(w_within_class, [0] * d)
        _, tot_b2 = run_word(w_within_class, [0] * (d - 1) + [1])
        assert tot_a2 == 1 and tot_b2 == 2  # endpoint-state dependent!

        # Verify C_d is an exact SCC of the full (2d+1)-state non-diagonal pair automaton M_d x M_d
        full_states = [("bot",)] + [(r, c) for r in range(d) for c in (0, 1)]
        fsidx = {st: i for i, st in enumerate(full_states)}
        nQ_md = len(full_states)
        pverts = [(u, v) for u in range(nQ_md) for v in range(nQ_md) if u != v]
        pvidx = {p: i for i, p in enumerate(pverts)}
        padj = [[] for _ in pverts]
        for i, (u, v) in enumerate(pverts):
            su, sv = full_states[u], full_states[v]
            for x in (0, 1):
                su2 = ("bot",) if su == ("bot",) else ((su[0] + 1) % d, x)
                sv2 = ("bot",) if sv == ("bot",) else ((sv[0] + 1) % d, x)
                u2, v2 = fsidx[su2], fsidx[sv2]
                if u2 != v2:
                    padj[i].append(pvidx[(u2, v2)])
        full_sccs = [set(c) for c in tarjan_sccs(len(pverts), padj)]
        cd_set = {pvidx[(0, fsidx[(r, c)])] for r in range(d) for c in (0, 1)}
        assert cd_set in full_sccs, f"C_{d} is not an SCC of full M_{d} x M_{d}"

    # 2. 500 random uniform-mean SCCs (constructed via random integer edge weights
    #    on d-partite strongly connected graphs with exact uniform mean p/d + potential dh)
    rng = Random(2026120901)
    checked_random = 0
    for _ in range(500):
        d = rng.randrange(1, 7)
        class_sizes = [rng.randrange(1, 4) for _ in range(d)]
        classes = []
        vid = 0
        for sz in class_sizes:
            classes.append(list(range(vid, vid + sz)))
            vid += sz
        nV = vid
        # Build strongly connected d-partite graph: first a spanning cycle across classes
        # visiting every vertex, plus random d-partite edges
        edge_set = set()
        # Ensure strong connectivity while preserving d-partiteness:
        # connect every u in class r to at least one v in class (r+1)%d and every v has in-edge
        for r in range(d):
            nxt = (r + 1) % d
            c_u, c_v = classes[r], classes[nxt]
            m_max = max(len(c_u), len(c_v))
            for k in range(m_max):
                edge_set.add((c_u[k % len(c_u)], c_v[k % len(c_v)]))
            # Add extra random edges between r and nxt
            for u in c_u:
                for v in c_v:
                    if rng.random() < 0.4:
                        edge_set.add((u, v))
        adj = [[] for _ in range(nV)]
        for u, v in sorted(edge_set):
            adj[u].append(v)
        sccs = [c for c in tarjan_sccs(nV, adj) if len(c) == nV]
        if not sccs:
            # Make strongly connected by adding full bipartite between class 0 and 1 if needed
            for r in range(d):
                for u in classes[r]:
                    for v in classes[(r + 1) % d]:
                        edge_set.add((u, v))
            adj = [[] for _ in range(nV)]
            for u, v in sorted(edge_set):
                adj[u].append(v)
            sccs = tarjan_sccs(nV, adj)
            assert len(sccs) == 1
        comp = list(range(nV))
        edges = sorted(edge_set)
        # Choose an exact uniform mean p/d and potential h(v) = (H_int[v] + r(v)*p)/d ...
        # Specifically: choose integer phi[v] and integer p, set
        # h_exact(v) = phi[v] - (r(v) * p) / d -> Wait: for Delta(u->v) = p/d + h(v) - h(u) to be INTEGER:
        # h(v) - h(u) + p/d must be in Z!
        # Let class_of[v] = r in 0..d-1. Set h(v) = phi[v] - Fraction(r * p, d).
        # Then for edge r -> r+1 (r < d-1): p/d + h(v) - h(u) = p/d + phi[v] - phi[u] - p/d = phi[v] - phi[u] in Z!
        # For edge d-1 -> 0: p/d + phi[v] - phi[u] + (d-1)*p/d = p + phi[v] - phi[u] in Z!
        class_of = {}
        for r, cls in enumerate(classes):
            for v in cls:
                class_of[v] = r
        p_num = rng.randrange(-7, 8)
        phi = [rng.randrange(-5, 6) for _ in range(nV)]
        h_exact = [Fraction(phi[v]) - Fraction(class_of[v] * p_num, d) for v in range(nV)]
        weights = []
        for u, v in edges:
            w = Fraction(p_num, d) + h_exact[v] - h_exact[u]
            assert w.denominator == 1
            weights.append(int(w))
        g = cotree_birkhoff_gauge(comp, edges, weights)
        actual_d = g["period"]
        assert actual_d % d == 0
        assert len(g["active_cotree_edges"]) == 0
        assert g["lambda0"] == Fraction(p_num, d)
        assert (g["lambda0"] * actual_d).denominator == 1
        assert all((hv * actual_d).denominator == 1 for hv in g["h"].values())
        checked_random += 1

    return f"C1 PASS: d=1..8 sharpness + within-class witness + {checked_random} random uniform-mean SCCs verified"


# ---------------------------------------------------------------------------
# Check C2: Spanning-tree co-tree Birkhoff normal form & generic tightness
# ---------------------------------------------------------------------------

def check_c2_birkhoff_normal_form():
    """Verify Theorem 2 on 500 random multi-mean SCCs (walks up to length 200)
    and verify generic tightness achieving all beta_1 - 1 active co-tree terms.
    """
    rng = Random(2026120902)
    total_walks = 0
    total_steps = 0
    tight_hits = 0

    for trial in range(500):
        nV = rng.randrange(2, 9)
        # Strongly connected graph: base cycle 0->1->...->nV-1->0 plus random edges
        edges = [(i, (i + 1) % nV) for i in range(nV)]
        extra = rng.randrange(1, 2 * nV + 1)
        for _ in range(extra):
            edges.append((rng.randrange(nV), rng.randrange(nV)))
        # Assign random integer weights (on first 100 trials use generic large weights to check tightness)
        if trial < 100:
            weights = [rng.randrange(-1000, 1001) for _ in edges]
        else:
            weights = [rng.randrange(-5, 6) for _ in edges]

        comp = list(range(nV))
        g = cotree_birkhoff_gauge(comp, edges, weights)
        beta1 = len(edges) - nV + 1
        assert len(g["cotree_edges"]) == beta1
        assert len(g["active_cotree_edges"]) <= beta1 - 1
        if len(g["active_cotree_edges"]) == beta1 - 1 and beta1 >= 2:
            tight_hits += 1

        # Build outgoing adjacency list with edge indices
        out_adj = [[] for _ in range(nV)]
        for idx_e, (u, v) in enumerate(edges):
            out_adj[u].append((v, idx_e))

        # Test 5 random walks per SCC up to length 200
        for _ in range(5):
            v0 = rng.randrange(nV)
            cur = v0
            walk_len = rng.randrange(1, 201)
            raw_sum = 0
            counts = defaultdict(int)
            for _ in range(walk_len):
                nxt, idx_e = rng.choice(out_adj[cur])
                raw_sum += weights[idx_e]
                if idx_e in g["active_cotree_edges"]:
                    counts[idx_e] += 1
                cur = nxt
            pred = (
                g["lambda0"] * walk_len
                + g["h"][cur]
                - g["h"][v0]
                + sum(g["kappa_prime"][e] * cnt for e, cnt in counts.items())
            )
            assert pred == raw_sum, f"Birkhoff mismatch: {pred} vs {raw_sum}"
            total_walks += 1
            total_steps += walk_len

    assert tight_hits > 50, f"Expected many generic tight SCCs, got {tight_hits}"
    return (
        f"C2 PASS: 500 SCCs, {total_walks} walks ({total_steps} steps) exact; "
        f"{tight_hits} tight instances hitting all beta_1 - 1 active co-tree terms"
    )


# ---------------------------------------------------------------------------
# Check C3: General (q, k, v) RLE1 pair-SCC topology & quadratic collapse
# ---------------------------------------------------------------------------

def rle_minimal_len_transducer(q, k):
    """Minimal length transducer T_len(q, k) with (k-1)q + 2 states."""
    states = [("fresh", 0)]
    for x in range(q):
        for s in range(1, k):
            states.append((x, s))
    states.append(("pending", k))
    sidx = {st: i for i, st in enumerate(states)}
    nQ = len(states)
    trans = [[0] * q for _ in range(nQ)]
    is_count = [[False] * q for _ in range(nQ)]
    for i, st in enumerate(states):
        for a in range(q):
            if st == ("pending", k):
                trans[i][a] = sidx[("fresh", 0)]
                is_count[i][a] = True
            elif st == ("fresh", 0):
                trans[i][a] = sidx[(a, 1)]
            else:
                x, s = st
                if a == x:
                    trans[i][a] = sidx[("pending", k)] if s + 1 == k else sidx[(x, s + 1)]
                else:
                    trans[i][a] = sidx[(a, 1)]
    return states, trans, is_count


def check_c3_rle1_topology_and_collapse():
    """Verify Theorem 3 for all (q, k) in {2..5} x {2..6}:
    - Exactly 1 + (k-2)q nontrivial non-diagonal SCCs
    - Coupled SCC C_1(q, k): |V| = 2kq + 2, |E| = 2q^2 + 2kq, beta_1 = 2q^2 - 1,
      per = 1 (even k) or 2 (odd k)
    - (k-2)q isolated unary (k+1)-cycles U_{x,delta}: |V| = |E| = k+1, beta_1 = 1,
      per = k+1, Tier-0 (zero holonomy)
    - Exact coboundary identity I_1(e) - I_0(e) = Phi(tgt(e)) - Phi(src(e)) on every edge of C_1
    - Exact reduced-holonomy rank q - 1 (collapsing quadratically from 2q^2 - 1)
    - Exact signed letter-count reconstruction on random walks in C_1(q, k)
    """
    cases_checked = 0
    rng = Random(2026120903)

    for k in range(2, 7):
        for q in range(2, 6):
            states, trans, is_count = rle_minimal_len_transducer(q, k)
            nQ = len(states)
            assert nQ == (k - 1) * q + 2
            verts = [(u, v) for u in range(nQ) for v in range(nQ) if u != v]
            vidx = {p: i for i, p in enumerate(verts)}
            adj_simple = [[] for _ in verts]
            adj_full = [[] for _ in verts]
            for i, (u, v) in enumerate(verts):
                for a in range(q):
                    u2, v2 = trans[u][a], trans[v][a]
                    if u2 != v2:
                        j = vidx[(u2, v2)]
                        adj_simple[i].append(j)
                        adj_full[i].append((j, a, is_count[u][a], is_count[v][a]))

            sccs = tarjan_sccs(len(verts), adj_simple)
            nontrivial = []
            for comp in sccs:
                cset = set(comp)
                edges = [
                    (u, w, a, cu, cv)
                    for u in comp
                    for (w, a, cu, cv) in adj_full[u]
                    if w in cset
                ]
                if edges:
                    nontrivial.append((comp, edges))

            assert len(nontrivial) == 1 + (k - 2) * q, (
                f"q={q}, k={k}: expected {1 + (k - 2) * q} SCCs, got {len(nontrivial)}"
            )
            nontrivial.sort(key=lambda item: len(item[0]), reverse=True)

            # 1. Main coupled SCC C_1(q, k)
            comp1, edges1 = nontrivial[0]
            assert len(comp1) == 2 * k * q + 2
            assert len(edges1) == 2 * q * q + 2 * k * q
            beta1 = len(edges1) - len(comp1) + 1
            assert beta1 == 2 * q * q - 1

            root, per, dist, tree_edges, parent = scc_period_and_spanning_tree(comp1, edges1)
            expected_per = 1 if k % 2 == 0 else 2
            assert per == expected_per, f"q={q}, k={k}: per={per} != {expected_per}"

            # Verify exact coboundary potential Phi on every single edge of C_1(q, k)!
            # Phi(u, v) = 0 on (fresh, (x,1)), ((x,s),(x,s+1)), ((x,k-1), pending), and (fresh, pending)
            # Phi(u, v) = 1 on (pending, fresh), ((x,1), fresh), ((x,s+1),(x,s)), (pending, (x,k-1))
            def phi_potential(pair_vid):
                u_st = states[verts[pair_vid][0]]
                v_st = states[verts[pair_vid][1]]
                if u_st == ("pending", k):
                    return 1
                if v_st == ("pending", k):
                    return 0
                if u_st == ("fresh", 0):
                    return 0
                if v_st == ("fresh", 0):
                    return 1
                # Both are (x, s1) and (x, s2) with |s1 - s2| == 1
                return 0 if v_st[1] > u_st[1] else 1

            for (u, w, a, cu, cv) in edges1:
                lhs = int(cv) - int(cu)
                rhs = phi_potential(w) - phi_potential(u)
                assert lhs == rhs, f"Coboundary failed at q={q}, k={k}: {lhs} != {rhs}"

            # Verify exact cohomological rank = q - 1 (and L not in span)
            cotree = [i for i in range(len(edges1)) if i not in tree_edges]
            order = sorted(comp1, key=lambda x: dist[x])

            def cycle_vector(edge_weights):
                H = {root: Fraction(0)}
                for node in order[1:]:
                    pu, idx_e = parent[node]
                    H[node] = H[pu] + edge_weights[idx_e]
                return [
                    edge_weights[i] + H[edges1[i][0]] - H[edges1[i][1]]
                    for i in cotree
                ]

            L_vec = cycle_vector([Fraction(1)] * len(edges1))
            basis_vecs = []
            for b in range(q):
                ew = [
                    Fraction((1 if a == b else 0) * (int(cv) - int(cu)))
                    for (_, _, a, cu, cv) in edges1
                ]
                basis_vecs.append(cycle_vector(ew))

            assert exact_rational_rank(basis_vecs) == q - 1
            assert exact_rational_rank([L_vec] + basis_vecs) == q  # rank mod <L> is q - 1

            # Verify exact signed letter-count formula on random walks with random v : A -> Z
            v_vals = [rng.randrange(0, 256) for _ in range(q)]
            out_e = defaultdict(list)
            for idx_e, edge in enumerate(edges1):
                out_e[edge[0]].append(edge)
            cur = comp1[0]
            v0 = cur
            raw_diff = 0
            signed_cnt = [0] * q
            for _ in range(150):
                _, nxt, a, cu, cv = rng.choice(out_e[cur])
                raw_diff += (v_vals[a] - 1) * (int(cv) - int(cu))
                signed_cnt[a] += int(cv) - int(cu)
                cur = nxt
            a0 = 0
            collapsed = (v_vals[a0] - 1) * (phi_potential(cur) - phi_potential(v0)) + sum(
                (v_vals[a] - v_vals[a0]) * signed_cnt[a] for a in range(1, q)
            )
            assert collapsed == raw_diff

            # Verify Theorem 3 explicit rank-witness cycles gamma_0 and gamma_b
            sidx_rle = {st: i for i, st in enumerate(states)}

            def trace_pair(start_pair, word):
                u_s, v_s = sidx_rle[start_pair[0]], sidx_rle[start_pair[1]]
                eta = [0] * q
                for ch in word:
                    eta[ch] += int(is_count[v_s][ch]) - int(is_count[u_s][ch])
                    u_s, v_s = trans[u_s][ch], trans[v_s][ch]
                return (states[u_s], states[v_s]), eta

            end0, eta0 = trace_pair((("pending", k), ("fresh", 0)), [a0] * (k + 1))
            assert end0 == (("pending", k), ("fresh", 0))
            assert all(x == 0 for x in eta0)
            for b in range(1, q):
                # gamma_b = a0^(k-1) b^k a0 from (fresh, (a0, 1))
                end_b, eta_b = trace_pair((("fresh", 0), (a0, 1)), [a0] * (k - 1) + [b] * k + [a0])
                assert end_b == (("fresh", 0), (a0, 1))
                assert all(eta_b[a] == (1 if a == b else 0) for a in range(1, q))
                assert eta_b[a0] == -1
                # Equivalent cyclic shift a0^k b^k from (pending, (b, k-1))
                end_b2, eta_b2 = trace_pair((("pending", k), (b, k - 1)), [a0] * k + [b] * k)
                assert end_b2 == (("pending", k), (b, k - 1))
                assert eta_b2 == eta_b

            # 2. Check all (k-2)q isolated unary (k+1)-cycles are Tier 0
            for comp_u, edges_u in nontrivial[1:]:
                assert len(comp_u) == k + 1
                assert len(edges_u) == k + 1
                _, per_u, _, _, _ = scc_period_and_spanning_tree(comp_u, edges_u)
                assert per_u == k + 1
                w_u = [(v_vals[a] - 1) * (int(cv) - int(cu)) for (_, _, a, cu, cv) in edges_u]
                assert sum(w_u) == 0  # Tier 0!

            cases_checked += 1

    return (
        f"C3 PASS: all {cases_checked} (q,k) pairs in {{2..5}}x{{2..6}} match exact "
        f"|V|=2kq+2, |E|=2q^2+2kq, beta_1=2q^2-1, per in {{1,2}}, coboundary Phi, "
        f"rank=q-1, and (k-2)q isolated Tier-0 unary cycles"
    )


# ---------------------------------------------------------------------------
# Check C4: Four-BWT-run Tier-2 Fibonacci Beatty floor-sum O(1)-space collapse
# ---------------------------------------------------------------------------

def floor_sum(n, m, a, b):
    """Exact sum_{t=0}^{n-1} floor((a*t + b) / m) in O(log m) time, O(1) space.
    Requires n >= 0, m > 0, a >= 0, b >= 0.
    """
    ans = 0
    while True:
        if a >= m:
            ans += (n - 1) * n // 2 * (a // m)
            a %= m
        if b >= m:
            ans += n * (b // m)
            b %= m
        y_max = a * n + b
        if y_max < m:
            break
        n, b = divmod(y_max, m)
        m, a = a, m
    return ans


def fibonacci_bwt_word(u, v):
    """Invert the cyclic BWT b^u $ a^{v-1} ($ < a < b, m = u + v, gcd(u, v) = 1).
    Returns V over {1='a', 2='b'} of length m - 1.
    """
    m = u + v
    L = [2] * u + [-1] + [1] * (v - 1)
    chars = []
    row = 0
    for _ in range(m - 1):
        chars.append(L[row])
        row = (row + v) % m
    return list(reversed(chars))


def has_fourth_power(word):
    """Exact check whether word contains any nonempty factor x^4."""
    n = len(word)
    for p in range(1, n // 4 + 1):
        run = 0
        for i in range(n - p):
            if word[i] == word[i + p]:
                run += 1
                if run >= 3 * p:
                    return True
            else:
                run = 0
    return False


def check_c4_fibonacci_beatty_collapse():
    """Verify Theorem 4 on T_m = V_m # V_m $ for 1-indexed Fibonacci orders m = F_5 .. F_16 (m = 5 .. 987):
    - r(T_m) = 4 at every scale (BWT = b^{2u} # $ a^{2(v-1)})
    - V_m is a factor of the infinite Fibonacci word and 4th-power-free (checked through m = 610)
    - O(1)-space modular-inverse Model B (BWT row i -> text position p) exact at every row
    - O(1)-space, O(log m)-time Beatty floor-sum exact for N_b(j), Z_p, and D(i) at every cut/row
    """
    # 1-indexed Fibonacci sequence: fibs[1] = 1, fibs[2] = 1, ..., fibs[5] = 5, ..., fibs[16] = 987
    fibs = [0, 1, 1]
    while len(fibs) <= 17:
        fibs.append(fibs[-1] + fibs[-2])

    # Prefix of infinite Fibonacci word (1='a', 2='b') via a -> ab, b -> a (length > 2500)
    w_inf = [1]
    while len(w_inf) < 2500:
        nxt = []
        for ch in w_inf:
            if ch == 1:
                nxt.extend((1, 2))
            else:
                nxt.append(1)
        w_inf = nxt
    w_inf_str = "".join(str(ch) for ch in w_inf)

    c_a, c_b = 3, 11  # injective Tier-2 weights: w(0, x) = 1, w(1, x) = 1 + c(x)
    total_rows_checked = 0
    max_m_fourth_power_checked = 0

    for k in range(5, 17):  # m = F_5=5 through F_16=987
        u, v = fibs[k - 2], fibs[k - 1]
        m = u + v
        assert m == fibs[k]
        V = fibonacci_bwt_word(u, v)
        assert len(V) == m - 1
        assert "".join(str(ch) for ch in V) in w_inf_str, f"V_{m} not a Fibonacci factor"
        if m <= 610:
            assert not has_fourth_power(V), f"Unexpected 4th power in V_{m}"
            max_m_fourth_power_checked = m

        # Doubled text T_m = V # V $ (alphabet: $ = -1 < # = 0 < a = 1 < b = 2)
        T = V + [0] + V + [-1]
        N = len(T)
        assert N == 2 * m

        # Brute-force suffix array & BWT
        sa = sorted(range(N), key=lambda p: T[p:])
        bwt = [T[(p - 1) % N] for p in sa]
        runs = sum(1 for _ in groupby(bwt))
        assert runs == 4, f"Expected r=4, got {runs}"
        assert bwt == [2] * (2 * u) + [0, -1] + [1] * (2 * (v - 1))

        # Brute-force decoded offsets Z[0..N-1] under 2-state marker transducer M_c
        Z_true = [0] * (N + 1)
        state = 0
        for p, ch in enumerate(T):
            if state == 0:
                wt = 1
                if ch == 0:
                    state = 1
            else:
                wt = 1 + (c_a if ch == 1 else (c_b if ch == 2 else 0))
            Z_true[p + 1] = Z_true[p] + wt

        # O(1)-space Beatty evaluator storing ONLY (m, u, inv_u, c_a, c_b)
        inv_u = pow(u, -1, m)
        r0 = (2 * u) % m

        def eval_Nb(j):
            return j + floor_sum(j, m, u, r0) - floor_sum(j, m, u, r0 + m - u)

        def eval_Z_from_pos(p):
            if p <= m:
                return p
            j = p - m
            nb = eval_Nb(j)
            return m + j + c_a * j + (c_b - c_a) * nb

        def eval_pos_from_bwt_row(i):
            r = i >> 1
            p_base = (r * inv_u - 1) % m
            return p_base if (i & 1) else (m + p_base)

        # Verify Model A at every text cut p in 0..2m-1
        for p in range(N):
            assert eval_Z_from_pos(p) == Z_true[p], f"Model A mismatch at m={m}, p={p}"

        # Verify Model B at every BWT row i in 0..2m-1 and relative offset D(i) at 0..2m-2
        for i in range(N):
            p_pred = eval_pos_from_bwt_row(i)
            assert p_pred == sa[i], f"Model B SA mismatch at m={m}, row={i}"
            assert eval_Z_from_pos(p_pred) == Z_true[sa[i]]
            if i + 1 < N:
                p_next = eval_pos_from_bwt_row(i + 1)
                D_pred = eval_Z_from_pos(p_next) - eval_Z_from_pos(p_pred)
                D_true = Z_true[sa[i + 1]] - Z_true[sa[i]]
                assert D_pred == D_true
            total_rows_checked += 1

    return (
        f"C4 PASS: Fibonacci T_m for m=F_5..F_16 (5..987), r=4 at every scale, "
        f"Fibonacci-factor & 4th-power-free checked through m={max_m_fourth_power_checked}, "
        f"{total_rows_checked} BWT rows & Model A/B Beatty floor-sum queries exact"
    )


# ---------------------------------------------------------------------------
# Check C5: Right-end Rauzy-Veech induction SLP + single-state WFST annotation
# ---------------------------------------------------------------------------

def build_rauzy_veech_slp(text):
    """Build exact right-end Rauzy-Veech induction binary SLP for [-1] + text.
    text: list of non-negative integers; -1 is unique least endmarker $.
    Returns (rules, root_id, r, steps).
    """
    T = list(text) + [-1]
    N = len(T)
    sa = sorted(range(N), key=lambda p: T[p:] + T[:p])
    L = [T[(p - 1) % N] for p in sa]

    runs = []
    for ch, grp in groupby(L):
        runs.append((ch, sum(1 for _ in grp)))
    r = len(runs)

    rules = []
    band_rule = []
    for ch, _ in runs:
        band_rule.append(len(rules))
        rules.append(("term", ch, 1))
    widths = [length for _, length in runs]
    bot_order = list(range(r))
    top_order = sorted(range(r), key=lambda i: runs[i][0])

    steps = 0
    while len(top_order) > 1:
        a = top_order[-1]
        b = bot_order[-1]
        assert a != b
        ra, rb = band_rule[a], band_rule[b]
        new_id = len(rules)
        rules.append(("cat", rb, ra, rules[rb][-1] + rules[ra][-1]))
        steps += 1
        if widths[a] > widths[b]:
            widths[a] -= widths[b]
            band_rule[b] = new_id
            bot_order.pop()
            ia = bot_order.index(a)
            bot_order.insert(ia + 1, b)
        elif widths[a] < widths[b]:
            widths[b] -= widths[a]
            band_rule[a] = new_id
            top_order.pop()
            ib = top_order.index(b)
            top_order.insert(ib + 1, a)
        else:
            band_rule[b] = new_id
            top_order.pop()
            bot_order.pop()
            ia = bot_order.index(a)
            bot_order[ia] = b

    root = band_rule[top_order[0]]
    assert widths[top_order[0]] == 1
    assert rules[root][-1] == N
    return rules, root, r, steps


def annotate_slp_with_wfst(rules, nQ, step_fn):
    """Annotate each SLP rule U with single-state action (f_U, g_U):
    f_U[s] = delta(s, U), g_U[s] = w(s, U).
    The sentinel -1 acts as identity (s, 0).
    """
    actions = []
    for node in rules:
        if node[0] == "term":
            ch = node[1]
            if ch == -1:
                actions.append((list(range(nQ)), [0] * nQ))
            else:
                f = [0] * nQ
                g = [0] * nQ
                for s in range(nQ):
                    f[s], g[s] = step_fn(s, ch)
                actions.append((f, g))
        else:
            _, left, right, _ = node
            fL, gL = actions[left]
            fR, gR = actions[right]
            f = [fR[fL[s]] for s in range(nQ)]
            g = [gL[s] + gR[fL[s]] for s in range(nQ)]
            actions.append((f, g))
    return actions


def query_slp_prefix(rules, actions, root, q0, length_with_sentinel):
    """Evaluate exact (state, offset) after reading prefix of length `length_with_sentinel`
    of ($ + text), i.e. cut p = length_with_sentinel - 1 in text, in O(height(G_R)) time.
    """
    state = q0
    offset = 0
    rem = length_with_sentinel
    rid = root
    while rem > 0:
        node = rules[rid]
        if rem == node[-1]:
            f, g = actions[rid]
            offset += g[state]
            state = f[state]
            return state, offset
        assert node[0] == "cat"
        left, right = node[1], node[2]
        len_left = rules[left][-1]
        if rem <= len_left:
            rid = left
        else:
            fL, gL = actions[left]
            offset += gL[state]
            state = fL[state]
            rem -= len_left
            rid = right
    return state, offset


def check_c5_rauzy_slp_cocycle_evaluation():
    """Verify Theorem 5: right-end Rauzy-Veech SLP + O(|Q|*S_Rauzy) single-state
    annotation recovers exact (q_p, Z_p) at EVERY text cut across:
    1. Fibonacci Tier-2 c(V) family (m = 34, 55, 89, 144)
    2. RLE1 on Thue-bridge repeated-crossing texts and run-heavy texts
    3. Random texts with random deterministic WFSTs
    """
    # Helper: brute-force decode
    def brute_decode(text, q0, step_fn):
        states = [q0]
        offsets = [0]
        s = q0
        z = 0
        for ch in text:
            s, w = step_fn(s, ch)
            z += w
            states.append(s)
            offsets.append(z)
        return states, offsets

    # 1. Fibonacci Tier-2 c(V)
    fibs = [1, 1]
    while len(fibs) < 13:
        fibs.append(fibs[-1] + fibs[-2])

    def marker_step(s, ch):
        if s == 0:
            return (1 if ch == 0 else 0), 1
        return 1, 1 + (3 if ch == 1 else (11 if ch == 2 else 0))

    fib_stats = []
    for n in (8, 9, 10, 11):  # m = 34, 55, 89, 144
        u, v = fibs[n - 2], fibs[n - 1]
        V = fibonacci_bwt_word(u, v)
        T = V + [0] + V
        rules, root, r, steps = build_rauzy_veech_slp(T)
        actions = annotate_slp_with_wfst(rules, 2, marker_step)
        st_true, z_true = brute_decode(T, 0, marker_step)
        for p in range(len(T) + 1):
            sp, zp = query_slp_prefix(rules, actions, root, 0, p + 1)
            assert (sp, zp) == (st_true[p], z_true[p])
        fib_stats.append((u + v, len(T), r, len(rules)))

    # 2. RLE1 minimal length transducer (q=6, k=4) on run-heavy and bridge texts
    q_rle, k_rle = 6, 4
    v_rle = [0, 2, 5, 7, 9, 13]
    rle_states, rle_trans, rle_is_count = rle_minimal_len_transducer(q_rle, k_rle)
    nQ_rle = len(rle_states)

    def rle_step(s, ch):
        wt = v_rle[ch] if rle_is_count[s][ch] else 1
        return rle_trans[s][ch], wt

    # Build a RLE1 drifting + bridge text: u = 1^4 2^4, bridges 3^4 (swap), 4^5 (keep), 5 (merge)
    u_word = [1] * 4 + [2] * 4
    bridge_text = (
        [4] * 4
        + u_word * 4 + [3] * 4 + u_word * 4 + [4] * 5 + u_word * 4 + [5] + u_word * 3
        + [0]
        + u_word * 4 + [3] * 4 + u_word * 4 + [4] * 5 + u_word * 4 + [5] + u_word * 3
    )
    rules, root, r_br, _ = build_rauzy_veech_slp(bridge_text)
    actions = annotate_slp_with_wfst(rules, nQ_rle, rle_step)
    st_true, z_true = brute_decode(bridge_text, 0, rle_step)
    for p in range(len(bridge_text) + 1):
        sp, zp = query_slp_prefix(rules, actions, root, 0, p + 1)
        assert (sp, zp) == (st_true[p], z_true[p])

    # 3. 25 random texts x random WFSTs
    rng = Random(2026120905)
    total_cuts = 0
    for _ in range(25):
        nQ = rng.randrange(2, 6)
        nA = rng.randrange(2, 5)
        tr = [[rng.randrange(nQ) for _ in range(nA)] for _ in range(nQ)]
        wt = [[rng.randrange(-4, 9) for _ in range(nA)] for _ in range(nQ)]
        text = [rng.randrange(nA) for _ in range(rng.randrange(15, 70))]
        rules_r, root_r, _, _ = build_rauzy_veech_slp(text)

        def rand_step(s, ch, tr=tr, wt=wt):
            return tr[s][ch], wt[s][ch]

        acts_r = annotate_slp_with_wfst(rules_r, nQ, rand_step)
        st_r, z_r = brute_decode(text, 0, rand_step)
        for p in range(len(text) + 1):
            sp, zp = query_slp_prefix(rules_r, acts_r, root_r, 0, p + 1)
            assert (sp, zp) == (st_r[p], z_r[p])
            total_cuts += 1

    # 4. Exhaustive short-word SLP expansion check (all binary n=0..8 and unary n=1..16)
    def expand_slp(slp_rules, rid):
        memo = {}

        def rec(i):
            if i in memo:
                return memo[i]
            node = slp_rules[i]
            res = [node[1]] if node[0] == "term" else rec(node[1]) + rec(node[2])
            memo[i] = res
            return res

        return rec(rid)

    short_words_checked = 0
    for n_len in range(0, 9):
        for bits in product((0, 1), repeat=n_len):
            text_b = list(bits)
            rules_b, root_b, _, _ = build_rauzy_veech_slp(text_b)
            assert expand_slp(rules_b, root_b) == [-1] + text_b
            short_words_checked += 1
    for n_len in range(1, 17):
        text_u = [0] * n_len
        rules_u, root_u, _, _ = build_rauzy_veech_slp(text_u)
        assert expand_slp(rules_u, root_u) == [-1] + text_u
        short_words_checked += 1

    return (
        f"C5 PASS: Rauzy-Veech SLP + single-state WFST annotation exact on "
        f"Fibonacci {fib_stats} (m, len, r, S_Rauzy), RLE1 bridge text "
        f"(len={len(bridge_text)}, r={r_br}, S_Rauzy={len(rules)}), "
        f"25 random WFSTs ({total_cuts} cuts), and {short_words_checked} exhaustive short words"
    )


def main():
    checks = [
        check_c1_imprimitivity_integrality,
        check_c2_birkhoff_normal_form,
        check_c3_rle1_topology_and_collapse,
        check_c4_fibonacci_beatty_collapse,
        check_c5_rauzy_slp_cocycle_evaluation,
    ]
    for fn in checks:
        print(fn())
    print("ALL 5 CHECKS PASSED.")


if __name__ == "__main__":
    main()
