#!/usr/bin/env python3
"""Standalone verification of threshold-L run-length summary monoids,
Green's relations, and the congruence hierarchy.

Standard library only. No external data or bzip2 internals required.
Run with assertions enabled: `python3 check_rle1_monoid.py`.
"""
from collections import Counter, defaultdict, deque
from itertools import product


# ---------------------------------------------------------------------------
# 1. Abstract threshold-L run-length escape transducer R_{q,L}
# ---------------------------------------------------------------------------

def build_automaton(q, L, merge_pending=False):
    """Build the minimal state automaton of R_{q,L} over A = {0, ..., q-1}.

    States:
      - 'I' (idle / phase 0)
      - (c, k) for c in 0..q-1, k in 1..L-1 (in-progress run of k copies of c)
      - pending state(s): (c, L) for each c if merge_pending=False (Lq+1 states),
        or a single state 'P' if merge_pending=True ((L-1)q+2 states).
    """
    assert q >= 2 and L >= 2
    states = ["I"]
    for c in range(q):
        for k in range(1, L):
            states.append((c, k))
    if merge_pending:
        states.append("P")
    else:
        for c in range(q):
            states.append((c, L))
    idx = {s: i for i, s in enumerate(states)}

    trans = []
    out_word = []
    out_len = []
    for x in range(q):
        trow, wrow, lrow = [], [], []
        for s in states:
            if s == "I":
                nxt, ow, ol = (x, 1), (x,), 1
            elif s == "P":
                nxt, ow, ol = "I", None, x
            else:
                c, k = s
                if k == L:
                    nxt, ow, ol = "I", (c,) * x, x
                elif x == c:
                    nxt = "P" if (merge_pending and k + 1 == L) else (c, k + 1)
                    ow, ol = (c,), 1
                else:
                    nxt, ow, ol = (x, 1), (x,), 1
            trow.append(idx[nxt])
            wrow.append(ow)
            lrow.append(ol)
        trans.append(tuple(trow))
        out_word.append(tuple(wrow))
        out_len.append(tuple(lrow))
    return states, idx, trans, out_word, out_len


def compose_maps(t1, t2):
    """Left-to-right composition (t1 * t2)(s) = t2[t1[s]]."""
    return tuple(t2[x] for x in t1)


def bfs_transformation_monoid(n_states, gen_maps):
    """Generate the transition monoid by BFS, recording a shortest word per map."""
    ident = tuple(range(n_states))
    dist = {ident: ()}
    dq = deque([ident])
    while dq:
        m = dq.popleft()
        w = dist[m]
        for a, g in enumerate(gen_maps):
            m2 = compose_maps(m, g)
            if m2 not in dist:
                dist[m2] = w + (a,)
                dq.append(m2)
    return dist


# ---------------------------------------------------------------------------
# 2. Literal finite tag monoid T_{q,L} and weighted normal form M_hat_{q,L}
# ---------------------------------------------------------------------------

def phase_state(b, p):
    return "I" if p == 0 else (b, p)


def classify_state(s, b, L):
    if s == "I":
        return 0
    c, k = s
    if k == L:
        return L
    return k if c == b else 0


def eval_tag(t, s, L):
    if t == ("id",):
        return s
    if t[0] == "run":
        _, b, r = t
        return phase_state(b, (classify_state(s, b, L) + r) % (L + 1))
    _, b, r, A, B = t
    istar = (L - r) % (L + 1)
    return B if classify_state(s, b, L) == istar else A


def compose_tags(x, y, L):
    if x == ("id",):
        return y
    if y == ("id",):
        return x
    if x[0] == "run":
        _, b, rx = x
        if y[1] == b:
            if y[0] == "run":
                return ("run", b, (rx + y[2]) % (L + 1))
            return ("brk", b, (rx + y[2]) % (L + 1), y[3], y[4])
        # First break supplied by y (whose first letter differs from b):
        # entering cases 0..L-1 follow y from I, entering case L follows y from P(b).
        return ("brk", b, rx, eval_tag(y, "I", L), eval_tag(y, (b, L), L))
    _, b, rx, A, B = x
    return ("brk", b, rx, eval_tag(y, A, L), eval_tag(y, B, L))


def bfs_tag_monoid(q, L):
    """Generate the literal finite tag monoid T_{q,L} by BFS from single letters."""
    gens = [("run", a, 1) for a in range(q)]
    ident = ("id",)
    dist = {ident: ()}
    dq = deque([ident])
    while dq:
        m = dq.popleft()
        w = dist[m]
        for a, g in enumerate(gens):
            m2 = compose_tags(m, g, L)
            if m2 not in dist:
                dist[m2] = w + (a,)
                dq.append(m2)
    return dist


def run_state_len(s, word, idx, states, trans, out_len):
    cur = idx[s]
    tot = 0
    for a in word:
        tot += out_len[a][cur]
        cur = trans[a][cur]
    return states[cur], tot


def run_state_word(s, word, idx, states, trans, out_word):
    cur = idx[s]
    out = []
    for a in word:
        out.extend(out_word[a][cur])
        cur = trans[a][cur]
    return states[cur], tuple(out)


def nf_of_word(word, q, L, states, idx, trans, out_len):
    """Exact cut-cocycle normal form in M_hat_{q,L} for general (q, L)."""
    if not word:
        return ("id",)
    b = word[0]
    m = 1
    while m < len(word) and word[m] == b:
        m += 1
    if m == len(word):
        return ("run", b, m)
    d = word[m]
    A, LA = run_state_len((d, 1), word[m + 1:], idx, states, trans, out_len)
    B, LB = run_state_len("I", word[m + 1:], idx, states, trans, out_len)
    N = m + (b - 1) * (m // (L + 1)) + 1 + LA
    D = (d - 1) + LB - LA
    return ("brk", b, m % (L + 1), A, B, N, D)


def canonical_E_from_nf(nf, L):
    """Canonical form of the full (Lq+1)-state-and-length semantic map E(w)."""
    if nf == ("id",) or nf[0] == "run":
        return nf
    _, b, r, A, B, N, D = nf
    # Step-shift identity when A == B and D == b - 1:
    if A == B and D == b - 1:
        if r == L:
            return ("pend_only", A, A, N + b - 1, 0)
        r = r + 1
        D = 0
    # Head-forgetting when r == 0:
    if r == 0:
        return ("pend_only", A, B, N, D)
    # Pending-only / constant collapse when A == B, D == 0, and (b == 1 or r == 1):
    if A == B and D == 0 and (b == 1 or r == 1):
        return ("pend_only", A, A, N, 0 if b == 1 else b - 1)
    return ("brk", b, r, A, B, N, D)


# ---------------------------------------------------------------------------
# 3. Exact Green's relations from multiplication tables
# ---------------------------------------------------------------------------

def compute_greens(elements, mult):
    """Compute R, L, H, D, J, idempotents, maximal subgroup orders, and J-poset."""
    els = list(elements)
    idx = {e: i for i, e in enumerate(els)}
    n = len(els)

    R_ideals = [set() for _ in range(n)]
    L_ideals = [set() for _ in range(n)]
    idems = set()
    table = [[0] * n for _ in range(n)]
    for i, x in enumerate(els):
        for j, y in enumerate(els):
            p = idx[mult(x, y)]
            table[i][j] = p
            R_ideals[i].add(p)
            L_ideals[j].add(p)
        if table[i][i] == i:
            idems.add(i)

    # Group R- and L-classes by principal ideal equality
    R_groups = defaultdict(list)
    L_groups = defaultdict(list)
    for i in range(n):
        R_groups[frozenset(R_ideals[i])].append(i)
        L_groups[frozenset(L_ideals[i])].append(i)

    R_id = {}
    for k, cls in enumerate(R_groups.values()):
        for i in cls:
            R_id[i] = k
    L_id = {}
    for k, cls in enumerate(L_groups.values()):
        for i in cls:
            L_id[i] = k

    H_classes = defaultdict(list)
    for i in range(n):
        H_classes[(R_id[i], L_id[i])].append(i)

    # D = join of R and L (equals J for every finite monoid; verify J = D below)
    parent = list(range(n))

    def find(a):
        while parent[a] != a:
            parent[a] = parent[parent[a]]
            a = parent[a]
        return a

    def union(a, b):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[ra] = rb

    for cls in R_groups.values():
        for i in cls[1:]:
            union(cls[0], i)
    for cls in L_groups.values():
        for i in cls[1:]:
            union(cls[0], i)

    D_groups = defaultdict(list)
    for i in range(n):
        D_groups[find(i)].append(i)

    # Compute J-ideals J(x) = union_{u in R(x)} L(u) and confirm J == D
    J_ideals = []
    for i in range(n):
        ji = set()
        for u in R_ideals[i]:
            ji.update(L_ideals[u])
        J_ideals.append(frozenset(ji))

    J_groups = defaultdict(list)
    for i, ji in enumerate(J_ideals):
        J_groups[ji].append(i)
    assert {frozenset(c) for c in D_groups.values()} == {frozenset(c) for c in J_groups.values()}, \
        "J != D in finite monoid"

    # Check group H-cells (each contains a unique idempotent and is closed under mult)
    d_records = []
    d_rep_j = {}
    for d_key, d_els in D_groups.items():
        r_set = {R_id[i] for i in d_els}
        l_set = {L_id[i] for i in d_els}
        h_sizes = {len(H_classes[(R_id[i], L_id[i])]) for i in d_els}
        assert len(h_sizes) == 1
        h_sz = next(iter(h_sizes))
        d_idems = [i for i in d_els if i in idems]
        # Verify every idempotent H-cell is a cyclic group of order h_sz
        group_orders = set()
        for e in d_idems:
            h_els = set(H_classes[(R_id[e], L_id[e])])
            # verify closure and cyclic generation
            assert all(table[a][b] in h_els for a in h_els for b in h_els)
            max_ord = 0
            for g in h_els:
                cur, ord_g = g, 1
                while cur != e:
                    cur = table[cur][g]
                    ord_g += 1
                max_ord = max(max_ord, ord_g)
            assert max_ord == h_sz, "Maximal subgroup not cyclic!"
            group_orders.add(h_sz)
        d_rep_j[d_key] = J_ideals[d_els[0]]
        d_records.append({
            "key": d_key,
            "size": len(d_els),
            "R": len(r_set),
            "L": len(l_set),
            "H": h_sz,
            "idems": len(d_idems),
            "regular": len(d_idems) > 0,
            "cyclic_order": next(iter(group_orders)) if group_orders else None,
        })

    # Verify J-poset edges: D1 < D2 iff J(D1) subsetneq J(D2)
    j_order = defaultdict(set)
    for a in d_records:
        for b in d_records:
            if a["key"] != b["key"] and d_rep_j[a["key"]] < d_rep_j[b["key"]]:
                j_order[b["key"]].add(a["key"])

    return {
        "size": n,
        "idems": len(idems),
        "D_records": d_records,
        "J_order": j_order,
    }


def verify_greens_formulas(q, L, run_full_greens=True):
    """Verify every closed-form Green's-relation theorem for T_{q,L}, M_state, M_len."""
    st_w, _, tr_w, _, _ = build_automaton(q, L, merge_pending=False)
    st_l, _, tr_l, _, _ = build_automaton(q, L, merge_pending=True)
    Mw = bfs_transformation_monoid(len(st_w), tr_w)
    Ml = bfs_transformation_monoid(len(st_l), tr_l)
    T = bfs_tag_monoid(q, L)

    # Closed-form cardinalities
    exp_T = (3 * L + 2) * (L + 1) * q * q + 2 * (L + 1) * q + 1
    exp_Mw = 2 * L * (L + 1) * q * q + (4 * L + 3) * q + 2
    exp_Ml = 2 * L * L * q * q + 6 * L * q + 5
    assert len(T) == exp_T, (q, L, len(T), exp_T)
    assert len(Mw) == exp_Mw, (q, L, len(Mw), exp_Mw)
    assert len(Ml) == exp_Ml, (q, L, len(Ml), exp_Ml)

    # Closed-form Cayley diameters
    diam_T = max(len(w) for w in T.values())
    diam_Mw = max(len(w) for w in Mw.values())
    diam_Ml = max(len(w) for w in Ml.values())
    assert diam_T == (4 * L + 3 if q == 2 else 3 * L + 3), (q, L, diam_T)
    assert diam_Mw == (4 * L + 2 if q == 2 else 3 * L + 2), (q, L, diam_Mw)
    assert diam_Ml == (4 * L + 1 if q == 2 else 3 * L + 2), (q, L, diam_Ml)

    # Closed-form idempotent counts
    id_T = sum(1 for x in T if compose_tags(x, x, L) == x)
    id_Mw = sum(1 for x in Mw if compose_maps(x, x) == x)
    id_Ml = sum(1 for x in Ml if compose_maps(x, x) == x)
    assert id_T == (L * L + L + 4) * q * q + 3 * L * q + 1
    assert id_Mw == 2 * q * q + (3 * L + 1) * q + 2
    assert id_Ml == q * q + 3 * L * q + 4

    # Verify Rees sandwich-matrix idempotent criterion on D_2(T_{q,L}) directly
    d2_group_cells = 0
    for b in range(q):
        for r in range(L + 1):
            istar = (L - r) % (L + 1)
            for e in range(q):
                cycle = ["I"] + [(e, k) for k in range(1, L + 1)]
                for idx_c in range(L + 1):
                    u, v = cycle[idx_c], cycle[(idx_c + 1) % (L + 1)]
                    in_u = (classify_state(u, b, L) == istar)
                    in_v = (classify_state(v, b, L) == istar)
                    if in_u != in_v:
                        d2_group_cells += 1
    assert d2_group_cells == 4 * q * q + 2 * (L - 1) * q

    if run_full_greens:
        def expect_profile(name):
            if name == "T":
                return sorted([
                    (1, 1, 1, 1, 1),
                    *[(L + 1, 1, 1, L + 1, 1) for _ in range(q)],
                    (2 * q * q * (L + 1) ** 2, q * (L + 1), q * (L + 1), 2, 4 * q * q + 2 * (L - 1) * q),
                    (q * (L + 1) * (L * q + 1), q * (L + 1), L * q + 1, 1, q * (L + 1) * (L * q + 1)),
                ])
            if name == "Mw":
                return sorted([
                    (1, 1, 1, 1, 1),
                    *[(L + 1, 1, 1, L + 1, 1) for _ in range(q)],
                    (2 * (q * L + 1) * q * (L + 1), q * L + 1, q * (L + 1), 2, 2 * q * q + 2 * L * q),
                    (L * q + 1, 1, L * q + 1, 1, L * q + 1),
                ])
            return sorted([
                (1, 1, 1, 1, 1),
                *[(L + 1, 1, 1, L + 1, 1) for _ in range(q)],
                (2 * (q * L + 1) ** 2, q * L + 1, q * L + 1, 2, q * q + 2 * L * q + 1),
                ((L - 1) * q + 2, 1, (L - 1) * q + 2, 1, (L - 1) * q + 2),
            ])

        for name, elems, fn in [
            ("T", T.keys(), lambda x, y: compose_tags(x, y, L)),
            ("Mw", Mw.keys(), compose_maps),
            ("Ml", Ml.keys(), compose_maps),
        ]:
            g = compute_greens(elems, fn)
            got = sorted((d["size"], d["R"], d["L"], d["H"], d["idems"]) for d in g["D_records"])
            assert got == expect_profile(name), (q, L, name, got, expect_profile(name))
            assert all(d["regular"] for d in g["D_records"]), "Every D-class must be regular"
            # Verify J-order: top > each C_{L+1} > D_2 > K (height 4 poset, q+3 classes)
            assert len(g["D_records"]) == q + 3
            # Count strict descendants per D-class:
            # top has q+2; each C_{L+1} has 2 (D_2, K); D_2 has 1 (K); K has 0.
            desc_counts = sorted(len(g["J_order"][d["key"]]) for d in g["D_records"])
            assert desc_counts == sorted([0, 1] + [2] * q + [q + 2]), (q, L, name, desc_counts)

    # Verify explicit quotient homomorphisms T_{q,L} ->> M_state_{q,L} ->> M_len_{q,L}
    st_w_idx = {s: i for i, s in enumerate(st_w)}
    st_l_idx = {s: i for i, s in enumerate(st_l)}

    def tag_to_state_map(t):
        return tuple(st_w_idx[eval_tag(t, s, L)] for s in st_w)

    def state_map_to_len_map(m):
        # Project pending states (c, L) -> 'P'; check well-definedness across all c
        p_outs = {m[st_w_idx[(c, L)]] for c in range(q)}
        # Project each output state to st_l
        proj_p = {"P" if (st_w[o] != "I" and st_w[o][1] == L) else st_w[o] for o in p_outs}
        assert len(proj_p) == 1, "Pending merge not a congruence!"
        out = []
        for s in st_l:
            src = (0, L) if s == "P" else s
            dst = st_w[m[st_w_idx[src]]]
            dst_l = "P" if (dst != "I" and dst[1] == L) else dst
            out.append(st_l_idx[dst_l])
        return tuple(out)

    im_Mw = {tag_to_state_map(t) for t in T}
    assert im_Mw == set(Mw.keys()), "T -> M_state not surjective/matching"
    im_Ml = {state_map_to_len_map(m) for m in Mw}
    assert im_Ml == set(Ml.keys()), "M_state -> M_len not surjective/matching"

    return len(T), len(Mw), len(Ml), diam_T, diam_Mw, diam_Ml


# ---------------------------------------------------------------------------
# 4. Verify the 4-element exit-selector monoid T_2 = Z_2 union {c_0, c_1}
# ---------------------------------------------------------------------------

def verify_selector_monoid(q, L):
    """Verify that single-letter prepends on broken words generate T_2 of order 4."""
    # Action on ordered pair of tracks (A, B) when prepending c != b to head (b, r):
    #   r == 0       -> keep: (A, B) -> (A, B)  [index map (0, 1)]
    #   r == L       -> swap: (A, B) -> (B, A)  [index map (1, 0)]
    #   1 <= r < L   -> copy0: (A, B) -> (A, A) [index map (0, 0)]
    gens = set()
    for r in range(L + 1):
        istar = (L - r) % (L + 1)
        # evaluate ('brk', b, r, A, B) at I (class 0) and P(c) (class L)
        f0 = 1 if 0 == istar else 0
        f1 = 1 if L == istar else 0
        gens.add((f0, f1))
    assert gens == {(0, 1), (1, 0), (0, 0)}, (q, L, gens)
    # Close under composition (f o g)(j) = g[f[j]]
    closure = set(gens)
    changed = True
    while changed:
        changed = False
        for f in list(closure):
            for g in list(closure):
                h = (g[f[0]], g[f[1]])
                if h not in closure:
                    closure.add(h)
                    changed = True
    assert closure == {(0, 1), (1, 0), (0, 0), (1, 1)}
    return closure


# ---------------------------------------------------------------------------
# 5. Verify validity-DFA minimality and full congruence-lattice separations
# ---------------------------------------------------------------------------

def verify_validity_dfa_minimal(q, L):
    """Verify Q^len_{q,L} is the minimal DFA of V_{q,L}, with separating words <= L-1."""
    states, idx, trans, _, _ = build_automaton(q, L, merge_pending=True)
    p_idx = idx["P"]

    def accepts(s_i, word):
        cur = s_i
        for a in word:
            cur = trans[a][cur]
        return cur != p_idx

    # Reachability from I
    seen = {idx["I"]}
    dq = deque([idx["I"]])
    while dq:
        u = dq.popleft()
        for a in range(q):
            v = trans[a][u]
            if v not in seen:
                seen.add(v)
                dq.append(v)
    assert len(seen) == (L - 1) * q + 2

    # Pairwise separation by words of length <= L-1 (specifically eps or c^{L-k})
    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            si, sj = states[i], states[j]
            if si == "P" or sj == "P":
                sep = ()
            elif si == "I":
                c, k = sj
                sep = (c,) * (L - k)
            elif sj == "I":
                c, k = si
                sep = (c,) * (L - k)
            else:
                # Pick the state with the larger run length k so c^{L-k} rejects it first
                (c1, k1), (c2, k2) = si, sj
                if k1 >= k2:
                    sep = (c1,) * (L - k1)
                else:
                    sep = (c2,) * (L - k2)
            assert len(sep) <= L - 1
            assert accepts(i, sep) != accepts(j, sep), (q, L, si, sj, sep)


def verify_congruence_separations(q, L):
    """Check every strict refinement and incomparability witness for general (q, L)."""
    st_w, idx_w, tr_w, ow_w, ol_w = build_automaton(q, L, merge_pending=False)
    st_l, idx_l, tr_l, _, ol_l = build_automaton(q, L, merge_pending=True)

    def sig_word(w):
        return tuple(run_state_word(s, w, idx_w, st_w, tr_w, ow_w) for s in st_w)

    def sig_E(w):
        return tuple(run_state_len(s, w, idx_w, st_w, tr_w, ol_w) for s in st_w)

    def sig_len(w):
        return tuple(run_state_len(s, w, idx_l, st_l, tr_l, ol_l) for s in st_l)

    def sig_Mstate(w):
        return tuple(run_state_len(s, w, idx_w, st_w, tr_w, ol_w)[0] for s in st_w)

    def sig_Mlen(w):
        return tuple(run_state_len(s, w, idx_l, st_l, tr_l, ol_l)[0] for s in st_l)

    def sig_nf(w):
        return nf_of_word(w, q, L, st_w, idx_w, tr_w, ol_w)

    def sig_tag(w):
        nf = sig_nf(w)
        if nf == ("id",):
            return nf
        if nf[0] == "run":
            return ("run", nf[1], nf[2] % (L + 1))
        return nf[:5]

    p_sync_p0 = (0, 1) + (0,) * L
    p_sync_I = p_sync_p0 + (0,)

    # 1. (=_{A*}) strict subset of (~_{f^word}): u != v yet same word transduction from all states
    u1 = p_sync_p0 + (1, 1)
    v1 = p_sync_p0 + (0, 0, 1)
    assert u1 != v1 and sig_word(u1) == sig_word(v1) and sig_nf(u1) == sig_nf(v1)

    # 2. (~_{f^word}) strict subset of ker(nf): same NF, different byte outputs
    u2 = p_sync_I + (0,) * L + (1,)
    v2 = p_sync_I + (1,) * L + (1,)
    assert sig_nf(u2) == sig_nf(v2) and sig_word(u2) != sig_word(v2)

    # 3. ker(nf) strict subset of ker(E), AND ker(E) not subset of ker(tag)
    u3 = (1,) * (L + 1) + (0, 1)
    v3 = (0, 1) + (0,) * (L + 1) + (1,)
    assert sig_E(u3) == sig_E(v3) and sig_nf(u3) != sig_nf(v3) and sig_tag(u3) != sig_tag(v3)
    assert canonical_E_from_nf(sig_nf(u3), L) == canonical_E_from_nf(sig_nf(v3), L)

    # 4. ker(E) strict subset of (~_{f^len}), AND (~_{f^len}) not subset of ker(M_state)
    u4 = p_sync_I + (0,) * L
    v4 = p_sync_I + (1,) * L
    assert sig_len(u4) == sig_len(v4) and sig_E(u4) != sig_E(v4) and sig_Mstate(u4) != sig_Mstate(v4)

    # 5. ker(tag) strict subset of ker(M_state) (both in D_2 and in K)
    u5_d2 = (0,) * (L + 1) + (1,)
    v5_d2 = (1,) * (L + 1) + (0,) * (L + 1) + (1,)
    assert sig_Mstate(u5_d2) == sig_Mstate(v5_d2) and sig_tag(u5_d2) != sig_tag(v5_d2)
    assert len(set(sig_Mstate(u5_d2))) == 2  # genuinely in rank-2 layer D_2

    u5_k = (0, 1, 0)
    v5_k = (1, 0, 1, 0)
    assert sig_Mstate(u5_k) == sig_Mstate(v5_k) and sig_tag(u5_k) != sig_tag(v5_k)
    assert len(set(sig_Mstate(u5_k))) == 1  # in minimal ideal K

    # 6. ker(M_state) strict subset of ker(M_len)
    u6 = (0, 1) + (0,) * L
    v6 = (1, 0) + (1,) * L
    assert sig_Mlen(u6) == sig_Mlen(v6) and sig_Mstate(u6) != sig_Mstate(v6)

    # 7. (~_{f^len}) strict subset of ker(M_len), AND ker(M_state) not subset of (~_{f^len})
    u7 = (0, 1, 0)
    v7 = (0, 1, 0, 1, 0)
    assert sig_Mstate(u7) == sig_Mstate(v7) and sig_Mlen(u7) == sig_Mlen(v7)
    assert sig_len(u7) != sig_len(v7)

    # 8. ker(tag) not subset of ker(E)
    u8 = (0,)
    v8 = (0,) * (L + 2)
    assert sig_tag(u8) == sig_tag(v8) and sig_E(u8) != sig_E(v8)

    # 9. Right residual equivalence is not left-compatible (not two-sided)
    # 1 and 01 both land in (1, 1) from I, yet 1^{L-1} * 1 is invalid (P(1)) while 1^{L-1} * 01 is valid
    s_1, _ = run_state_len("I", (1,), idx_w, st_w, tr_w, ol_w)
    s_01, _ = run_state_len("I", (0, 1), idx_w, st_w, tr_w, ol_w)
    assert s_1 == s_01 == (1, 1)
    p_left = (1,) * (L - 1)
    sp_1, _ = run_state_len("I", p_left + (1,), idx_w, st_w, tr_w, ol_w)
    sp_01, _ = run_state_len("I", p_left + (0, 1), idx_w, st_w, tr_w, ol_w)
    assert sp_1 == (1, L) and sp_01 == (1, 1)


def verify_canonical_E_exhaustive(q, L, max_len):
    """Exhaustively check that canonical_E_from_nf is an exact invariant of E(w)."""
    st, idx, tr, _, ol = build_automaton(q, L, merge_pending=False)
    sig_to_can = {}
    can_to_sig = {}
    checked = 0
    for length in range(1, max_len + 1):
        for w in product(range(q), repeat=length):
            checked += 1
            sig = tuple(run_state_len(s, w, idx, st, tr, ol) for s in st)
            can = canonical_E_from_nf(nf_of_word(w, q, L, st, idx, tr, ol), L)
            if sig in sig_to_can:
                assert sig_to_can[sig] == can, (q, L, w, sig_to_can[sig], can)
            else:
                sig_to_can[sig] = can
            if can in can_to_sig:
                assert can_to_sig[can] == sig, (q, L, w, can)
            else:
                can_to_sig[can] = sig
    return checked, len(sig_to_can)


def verify_seed_horizons():
    """Reproduce exact bounded-length counts from mibz2-rle1-pilot and mibz2-cut-cocycle."""
    expected = [
        (2, 4, 12, 154, 200, 228, 290),
        (3, 4, 8, 215, 419, 354, 645),
    ]
    for q, L, horizon, exp_m_h, exp_m_all, exp_t_h, exp_t_all in expected:
        st, _, tr, _, _ = build_automaton(q, L, merge_pending=False)
        M = bfs_transformation_monoid(len(st), tr)
        T = bfs_tag_monoid(q, L)
        m_h = sum(1 for w in M.values() if len(w) <= horizon)
        t_h = sum(1 for t, w in T.items() if t[0] == "brk" and len(w) <= horizon)
        t_all = sum(1 for t in T if t[0] == "brk")
        assert (m_h, len(M), t_h, t_all) == (exp_m_h, exp_m_all, exp_t_h, exp_t_all), (
            q, L, horizon, (m_h, len(M), t_h, t_all)
        )
        print(
            f"seed horizon q={q}, L={L}, len<={horizon}: "
            f"M_state={m_h}/{len(M)}, T_tag_brk={t_h}/{t_all}  OK"
        )


def main():
    print("== 1. Monoid cardinalities, Cayley diameters, idempotents, and full Green's relations ==")
    for q, L in [(2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3), (4, 4)]:
        sz_T, sz_Mw, sz_Ml, d_T, d_Mw, d_Ml = verify_greens_formulas(q, L, run_full_greens=True)
        verify_selector_monoid(q, L)
        verify_validity_dfa_minimal(q, L)
        verify_congruence_separations(q, L)
        print(
            f"  (q={q}, L={L}): |T|={sz_T} (diam {d_T}), |M_state|={sz_Mw} (diam {d_Mw}), "
            f"|M_len|={sz_Ml} (diam {d_Ml}) [full-Greens+quotients+witnesses] OK"
        )

    print("\n== 2. Seed horizon reconciliation (mibz2-rle1-pilot & mibz2-cut-cocycle) ==")
    verify_seed_horizons()

    print("\n== 3. Exhaustive kernel check: cut-cocycle NF -> full (Lq+1)-state-and-length E ==")
    for q, L, max_len in [(2, 2, 10), (2, 3, 10), (2, 4, 10), (3, 2, 7), (3, 3, 7)]:
        checked, distinct = verify_canonical_E_exhaustive(q, L, max_len)
        print(f"  (q={q}, L={L}, len<= {max_len}): checked {checked} words, {distinct} distinct E, 0 mismatches OK")

    print("\nALL CHECKS PASSED (0 failures).")


if __name__ == "__main__":
    main()
