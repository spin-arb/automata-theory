#!/usr/bin/env python3
"""Standalone exact checker for the threshold-r run-length summary monoid family.

Verifies six frozen obligations using Python's standard library only:
  1. Generator closure and exact cardinality formulas for all five monoids:
     M_r^tag, M_r^wtag, T(A_byte^(r)), M_r^wtag-len, T(A_len^(r)).
  2. Full multiplication-table Green's relations (J=D, R, L, H, group H-cells,
     idempotents, regularity) and exact diamond surjection homomorphisms.
  3. Exhaustive Rees matrix isomorphism D_2^0 ~= M^0(C_2; I, Lambda; P) with the
     coboundary sandwich matrix P[lambda, i] = [v_lambda in E(i)] - [u_lambda in E(i)].
  4. Direct computation of <E(M)> and <E(D_2)> cap D_2 verifying the
     idempotent-generation parity dichotomy (<E(M)> aperiodic iff r is odd).
  5. Exact m = 0 (mod L) weighted congruence identity (a^L b^L a == b^L a^(L+1)),
     unit-weight edge case w(a) = 1, and explicit separation witnesses across all
     seven algebraic representations.
  6. Exhaustive closed-form three-action affine prepend-cascade law (keep, swap,
     copyA) and independent verification of the two-bit exit-selector update
     monoid T_2^sel with four tightness witnesses.

Deterministic output: `python3 check.py > report.txt` reproduces report.txt
byte for byte.
"""

from collections import defaultdict, deque
from itertools import groupby, product


# ---------------------------------------------------------------------------
# Core threshold-r run-length transducer definitions (standalone; no bzip2)
# ---------------------------------------------------------------------------

def step_byte(state, x, r):
    """State transition of A_byte^(r)(A) on Q_byte = {None} U (A x {1..r})."""
    if state is None:
        return (x, 1)
    c, k = state
    if k == r:
        return None
    if x == c:
        return (c, k + 1)
    return (x, 1)


def step_len(state, x, r):
    """State transition of A_len^(r)(A) on Q_len = {'I', 'P'} U (A x {1..r-1})."""
    if state == "I":
        return (x, 1)
    if state == "P":
        return "I"
    c, k = state
    if x == c:
        return "P" if k + 1 == r else (c, k + 1)
    return (x, 1)


def byte_to_len_state(state, r):
    """Canonical state quotient Q_byte -> Q_len merging all (c, r) -> 'P'."""
    if state is None:
        return "I"
    c, k = state
    return "P" if k == r else (c, k)


def run_weighted_byte(word, init_state, r, weights):
    """Run the eager threshold-r weighted transducer from init_state in Q_byte."""
    s = init_state
    out = 0
    for x in word:
        if s is None:
            s = (x, 1)
            out += 1
        else:
            c, k = s
            if k == r:
                out += weights[x]
                s = None
            elif x == c:
                s = (c, k + 1)
                out += 1
            else:
                s = (x, 1)
                out += 1
    return s, out


def run_weighted_len(word, init_state, r, weights):
    """Run the minimal length-only threshold-r transducer from init_state in Q_len."""
    s = init_state
    out = 0
    for x in word:
        if s == "I":
            s = (x, 1)
            out += 1
        elif s == "P":
            out += weights[x]
            s = "I"
        else:
            c, k = s
            if x == c:
                s = "P" if k + 1 == r else (c, k + 1)
                out += 1
            else:
                s = (x, 1)
                out += 1
    return s, out


def run_output_word(word, init_state, r, weights):
    """Run the byte-output threshold-r transducer returning (exit_state, emitted_tuple)."""
    s = init_state
    out = []
    for x in word:
        if s is None:
            s = (x, 1)
            out.append(x)
        else:
            c, k = s
            if k == r:
                out.extend([c] * weights[x])
                s = None
            elif x == c:
                s = (c, k + 1)
                out.append(x)
            else:
                s = (x, 1)
                out.append(x)
    return s, tuple(out)


# ---------------------------------------------------------------------------
# Five finite monoid constructors
# ---------------------------------------------------------------------------

def generate_monoid(gens, mul, ident):
    """BFS closure under right multiplication by generators."""
    elems = [ident]
    seen = {ident}
    dq = deque([ident])
    while dq:
        u = dq.popleft()
        for g in gens:
            v = mul(u, g)
            if v not in seen:
                seen.add(v)
                elems.append(v)
                dq.append(v)
    return elems


def make_tag_ops(r, collapse_m0=False, len_exits=False):
    """Return (ident, gens(A), mul) for M_r^tag, M_r^wtag, or M_r^wtag-len."""
    L = r + 1

    def norm_state_for_run(b, ph):
        if ph == 0:
            return "I" if len_exits else None
        if len_exits and ph == r:
            return "P"
        return (b, ph)

    def phase_of(s, b):
        if len_exits:
            if s == "I":
                return 0
            if s == "P":
                return r
            return s[1] if s[0] == b else 0
        if s is None:
            return 0
        if s[1] == r:
            return r
        return s[1] if s[0] == b else 0

    def is_pending(s):
        return (s == "P") if len_exits else (s is not None and s[1] == r)

    def norm(t):
        if collapse_m0 and t[0] == "brk" and t[2] == 0:
            return ("brk", None, 0, t[3], t[4])
        return t

    def apply_state(s, t):
        if t[0] == "eps":
            return s
        if t[0] == "run":
            _, b, m = t
            return norm_state_for_run(b, (phase_of(s, b) + m) % L)
        _, b, m, A_, B_ = t
        if m == 0:
            return B_ if is_pending(s) else A_
        return B_ if phase_of(s, b) == (r - m) % L else A_

    idle = "I" if len_exits else None

    def mul(t1, t2):
        if t1[0] == "eps":
            return t2
        if t2[0] == "eps":
            return t1
        if t1[0] == "run":
            _, b1, m1 = t1
            if t2[0] == "run":
                _, b2, m2 = t2
                if b1 == b2:
                    return ("run", b1, (m1 + m2) % L)
                A_ = norm_state_for_run(b2, m2 % L)
                B_ = norm_state_for_run(b2, (m2 - 1) % L)
                return norm(("brk", b1, m1, A_, B_))
            _, b2, m2, A2, B2 = t2
            if m2 == 0 and collapse_m0:
                return norm(("brk", b1, m1, A2, B2))
            if b1 == b2:
                return norm(("brk", b1, (m1 + m2) % L, A2, B2))
            pend = "P" if len_exits else (b1, r)
            return norm(("brk", b1, m1, apply_state(idle, t2), apply_state(pend, t2)))
        _, b1, m1, A1, B1 = t1
        return norm(("brk", b1, m1, apply_state(A1, t2), apply_state(B1, t2)))

    def gens(A):
        return [("run", a, 1 % L) for a in A]

    return ("eps",), gens, mul


def build_five_monoids(r, q):
    """Construct all five monoids by generator closure for given (r, q)."""
    A = list(range(q))
    res = {}

    # 1. M_r^tag
    id_t, gens_t, mul_t = make_tag_ops(r, collapse_m0=False, len_exits=False)
    res["M_tag"] = (generate_monoid(gens_t(A), mul_t, id_t), gens_t(A), mul_t)

    # 2. M_r^wtag
    id_w, gens_w, mul_w = make_tag_ops(r, collapse_m0=True, len_exits=False)
    res["M_wtag"] = (generate_monoid(gens_w(A), mul_w, id_w), gens_w(A), mul_w)

    # 3. T(A_byte^(r))
    Q_byte = [None] + [(c, k) for c in A for k in range(1, r + 1)]
    idx_b = {s: i for i, s in enumerate(Q_byte)}
    id_b = tuple(range(len(Q_byte)))
    gens_b = [tuple(idx_b[step_byte(s, a, r)] for s in Q_byte) for a in A]
    mul_b = lambda u, v: tuple(v[u[i]] for i in range(len(u)))
    res["T_byte"] = (generate_monoid(gens_b, mul_b, id_b), gens_b, mul_b)

    # 4. M_r^wtag-len
    id_wl, gens_wl, mul_wl = make_tag_ops(r, collapse_m0=True, len_exits=True)
    res["M_wtag_len"] = (generate_monoid(gens_wl(A), mul_wl, id_wl), gens_wl(A), mul_wl)

    # 5. T(A_len^(r))
    Q_len = ["I", "P"] + [(c, k) for c in A for k in range(1, r)]
    idx_l = {s: i for i, s in enumerate(Q_len)}
    id_l = tuple(range(len(Q_len)))
    gens_l = [tuple(idx_l[step_len(s, a, r)] for s in Q_len) for a in A]
    mul_l = lambda u, v: tuple(v[u[i]] for i in range(len(u)))
    res["T_len"] = (generate_monoid(gens_l, mul_l, id_l), gens_l, mul_l)

    return res


# ---------------------------------------------------------------------------
# Full multiplication-table Green's relation analysis
# ---------------------------------------------------------------------------

def analyze_greens(elems, mul):
    """Compute exact J, D, R, L, H classes, idempotents, and regularity."""
    n = len(elems)
    idx = {e: i for i, e in enumerate(elems)}
    right_reach = [set() for _ in range(n)]
    left_reach = [set() for _ in range(n)]
    two_reach = [set() for _ in range(n)]
    idemps = set()
    for i, a in enumerate(elems):
        if mul(a, a) == a:
            idemps.add(i)
        for j, b in enumerate(elems):
            ab = idx[mul(a, b)]
            right_reach[i].add(ab)
            left_reach[j].add(ab)
    for i in range(n):
        for r_el in right_reach[i]:
            two_reach[i].update(left_reach[r_el])

    R_key = [frozenset(s) for s in right_reach]
    L_key = [frozenset(s) for s in left_reach]
    J_key = [frozenset(s) for s in two_reach]

    parent = list(range(n))

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    def union(x, y):
        rx, ry = find(x), find(y)
        if rx != ry:
            parent[rx] = ry

    by_R = defaultdict(list)
    by_L = defaultdict(list)
    by_J = defaultdict(list)
    for i in range(n):
        by_R[R_key[i]].append(i)
        by_L[L_key[i]].append(i)
        by_J[J_key[i]].append(i)
    for cls in by_R.values():
        for x in cls[1:]:
            union(cls[0], x)
    for cls in by_L.values():
        for x in cls[1:]:
            union(cls[0], x)

    by_D = defaultdict(list)
    for i in range(n):
        by_D[find(i)].append(i)

    d_info = []
    all_regular = True
    for d_els in sorted(by_D.values(), key=lambda c: (-len(c), len({R_key[i] for i in c}))):
        rs = {R_key[i] for i in d_els}
        ls = {L_key[i] for i in d_els}
        hs = defaultdict(list)
        for i in d_els:
            hs[(R_key[i], L_key[i])].append(i)
        h_sizes = sorted({len(v) for v in hs.values()})
        group_hs = sum(1 for v in hs.values() if any(i in idemps for i in v))
        r_with_e = len({R_key[i] for i in d_els if i in idemps})
        l_with_e = len({L_key[i] for i in d_els if i in idemps})
        if r_with_e != len(rs) or l_with_e != len(ls):
            all_regular = False
        d_info.append({
            "size": len(d_els),
            "R": len(rs),
            "L": len(ls),
            "H_sizes": h_sizes,
            "group_H": group_hs,
            "total_H": len(hs),
        })

    return {
        "size": n,
        "idempotents": len(idemps),
        "J_eq_D": len(by_J) == len(by_D),
        "num_D": len(by_D),
        "regular": all_regular,
        "D": d_info,
    }


def verify_surjection(src_elems, src_mul, dst_elems, dst_mul, phi):
    """Verify phi: src -> dst is a surjective monoid homomorphism on all pairs."""
    dst_set = set(dst_elems)
    img = {phi(x) for x in src_elems}
    assert img == dst_set, f"Not surjective: {len(img)} vs {len(dst_set)}"
    for a in src_elems:
        pa = phi(a)
        for b in src_elems:
            assert phi(src_mul(a, b)) == dst_mul(pa, phi(b))


# ---------------------------------------------------------------------------
# Check 1 & Check 2: Closed-form sizes, Green's classes, diamond surjections
# ---------------------------------------------------------------------------

def expected_formulas(r, q):
    L = r + 1
    return {
        "M_tag": {
            "size": L * (2 * L + r) * q * q + 2 * L * q + 1,
            "D2_R": L * q,
            "D2_L": L * q,
            "D2_group_H": 4 * q * q + 2 * (r - 1) * q,
            "K_R": L * q,
            "K_L": r * q + 1,
            "idempotents": 1 + q + (4 * q * q + 2 * (r - 1) * q) + (L * q) * (r * q + 1),
        },
        "M_wtag": {
            "size": (2 * r * L + r * r) * q * q + (3 * L + 2 * r) * q + 2,
            "D2_R": r * q + 1,
            "D2_L": L * q,
            "D2_group_H": 2 * q * q + 2 * r * q,
            "K_R": r * q + 1,
            "K_L": r * q + 1,
            "idempotents": 1 + q + (2 * q * q + 2 * r * q) + (r * q + 1) ** 2,
        },
        "T_byte": {
            "size": 2 * r * L * q * q + (3 * L + r) * q + 2,
            "D2_R": r * q + 1,
            "D2_L": L * q,
            "D2_group_H": 2 * q * q + 2 * r * q,
            "K_R": 1,
            "K_L": r * q + 1,
            "idempotents": 1 + q + (2 * q * q + 2 * r * q) + (r * q + 1),
        },
        "M_wtag_len": {
            "size": (3 * r * r - r) * q * q + 8 * r * q + 5,
            "D2_R": r * q + 1,
            "D2_L": r * q + 1,
            "D2_group_H": q * q + 2 * r * q + 1,
            "K_R": r * q + 1,
            "K_L": (r - 1) * q + 2,
            "idempotents": 1 + q + (q * q + 2 * r * q + 1) + (r * q + 1) * ((r - 1) * q + 2),
        },
        "T_len": {
            "size": 2 * r * r * q * q + 6 * r * q + 5,
            "D2_R": r * q + 1,
            "D2_L": r * q + 1,
            "D2_group_H": q * q + 2 * r * q + 1,
            "K_R": 1,
            "K_L": (r - 1) * q + 2,
            "idempotents": 1 + q + (q * q + 2 * r * q + 1) + ((r - 1) * q + 2),
        },
    }


def run_checks_1_and_2():
    print("=== CHECK 1 & 2: Five-Monoid Closure, Green's Structure & Diamond Surjections ===")
    for r in (2, 3, 4):
        L = r + 1
        for q in (2, 3):
            A = list(range(q))
            Q_byte = [None] + [(c, k) for c in A for k in range(1, r + 1)]
            idx_b = {s: i for i, s in enumerate(Q_byte)}
            Q_len = ["I", "P"] + [(c, k) for c in A for k in range(1, r)]
            idx_l = {s: i for i, s in enumerate(Q_len)}

            monoids = build_five_monoids(r, q)
            exp = expected_formulas(r, q)
            print(f"\n(r={r}, L={L}, q={q}):")
            for name in ("M_tag", "M_wtag", "T_byte", "M_wtag_len", "T_len"):
                elems, _, mul = monoids[name]
                g = analyze_greens(elems, mul)
                e = exp[name]
                assert g["size"] == e["size"], (name, g["size"], e["size"])
                assert g["J_eq_D"], name
                assert g["regular"], name
                assert g["num_D"] == q + 3, (name, g["num_D"])
                assert g["idempotents"] == e["idempotents"], (name, g["idempotents"], e["idempotents"])

                # Identify D2, K, homogeneous C_L, and identity
                d2 = [d for d in g["D"] if d["H_sizes"] == [2]]
                assert len(d2) == 1
                d2 = d2[0]
                assert (d2["R"], d2["L"], d2["group_H"]) == (e["D2_R"], e["D2_L"], e["D2_group_H"])

                hom = [d for d in g["D"] if d["H_sizes"] == [L]]
                assert len(hom) == q and all(d["R"] == 1 and d["L"] == 1 and d["group_H"] == 1 for d in hom)

                # Remaining 2 classes are D_eps (1x1) and K (K_R x K_L)
                rem = [d for d in g["D"] if d["H_sizes"] == [1]]
                assert len(rem) == 2
                k_cls = max(rem, key=lambda d: d["size"])
                eps_cls = min(rem, key=lambda d: d["size"])
                assert eps_cls["size"] == 1
                assert (k_cls["R"], k_cls["L"], k_cls["group_H"]) == (e["K_R"], e["K_L"], e["K_R"] * e["K_L"])

                print(
                    f"  {name:10s}: |M|={g['size']:3d}  |E|={g['idempotents']:3d}  "
                    f"D2={d2['R']:2d}x{d2['L']:2d}(H=C2, grp={d2['group_H']:2d})  "
                    f"K={k_cls['R']:2d}x{k_cls['L']:2d}(H=1)  hom={q}xC{L}  regular=True"
                )

            # Verify all five canonical surjection arrows in the diamond
            def phi_tag_to_wtag(t):
                return ("brk", None, 0, t[3], t[4]) if (t[0] == "brk" and t[2] == 0) else t

            def phi_wtag_to_tbyte(t):
                if t[0] == "eps":
                    return tuple(range(len(Q_byte)))
                if t[0] == "run":
                    _, b, m = t
                    out = []
                    for s in Q_byte:
                        ph = 0 if s is None else (r if s[1] == r else (s[1] if s[0] == b else 0))
                        op = (ph + m) % L
                        ns = None if op == 0 else (b, op)
                        out.append(idx_b[ns])
                    return tuple(out)
                _, b, m, A_, B_ = t
                out = []
                for s in Q_byte:
                    if m == 0:
                        ns = B_ if (s is not None and s[1] == r) else A_
                    else:
                        ph = 0 if s is None else (r if s[1] == r else (s[1] if s[0] == b else 0))
                        ns = B_ if ph == (r - m) % L else A_
                    out.append(idx_b[ns])
                return tuple(out)

            def phi_wtag_to_wtag_len(t):
                if t[0] == "brk":
                    return ("brk", t[1], t[2], byte_to_len_state(t[3], r), byte_to_len_state(t[4], r))
                return t

            def phi_wtag_len_to_tlen(t):
                if t[0] == "eps":
                    return tuple(range(len(Q_len)))
                if t[0] == "run":
                    _, b, m = t
                    out = []
                    for s in Q_len:
                        ph = 0 if s == "I" else (r if s == "P" else (s[1] if s[0] == b else 0))
                        op = (ph + m) % L
                        ns = "I" if op == 0 else ("P" if op == r else (b, op))
                        out.append(idx_l[ns])
                    return tuple(out)
                _, b, m, A_, B_ = t
                out = []
                for s in Q_len:
                    if m == 0:
                        ns = B_ if s == "P" else A_
                    else:
                        ph = 0 if s == "I" else (r if s == "P" else (s[1] if s[0] == b else 0))
                        ns = B_ if ph == (r - m) % L else A_
                    out.append(idx_l[ns])
                return tuple(out)

            # T_byte -> T_len induced by state quotient Q_byte -> Q_len
            len_rep = {byte_to_len_state(s, r): i for i, s in enumerate(Q_byte)}

            def phi_tbyte_to_tlen(f):
                out = []
                for s_l in Q_len:
                    img_b = Q_byte[f[len_rep[s_l]]]
                    out.append(idx_l[byte_to_len_state(img_b, r)])
                return tuple(out)

            arrows = [
                ("M_tag -> M_wtag", "M_tag", "M_wtag", phi_tag_to_wtag),
                ("M_wtag -> T_byte", "M_wtag", "T_byte", phi_wtag_to_tbyte),
                ("M_wtag -> M_wtag_len", "M_wtag", "M_wtag_len", phi_wtag_to_wtag_len),
                ("M_wtag_len -> T_len", "M_wtag_len", "T_len", phi_wtag_len_to_tlen),
                ("T_byte -> T_len", "T_byte", "T_len", phi_tbyte_to_tlen),
            ]
            for label, src, dst, fn in arrows:
                verify_surjection(monoids[src][0], monoids[src][2], monoids[dst][0], monoids[dst][2], fn)

            # Verify commutativity of the lower diamond: M_wtag -> T_byte -> T_len == M_wtag -> M_wtag_len -> T_len
            for x in monoids["M_wtag"][0]:
                assert phi_tbyte_to_tlen(phi_wtag_to_tbyte(x)) == phi_wtag_len_to_tlen(phi_wtag_to_wtag_len(x))
            print("  Diamond surjections (5 homomorphisms + commutativity): PASS")


# ---------------------------------------------------------------------------
# Check 3: Exhaustive Rees matrix isomorphism D_2^0 ~= M^0(C_2; I, Lambda; P)
# ---------------------------------------------------------------------------

def build_rees_data(r, q, len_exits=False):
    L = r + 1
    A = list(range(q))
    heads = [(None, 0)] + [(b, m) for b in A for m in range(1, r + 1)]

    def E_set(head):
        b, m = head
        if len_exits:
            if m == 0:
                return {"P"}
            istar = r - m
            if istar == 0:
                return {"I"} | {(c, k) for c in A for k in range(1, r) if c != b}
            return {(b, istar)}
        if m == 0:
            return {(c, r) for c in A}
        istar = r - m
        if istar == 0:
            return {None} | {(c, k) for c in A for k in range(1, r) if c != b}
        return {(b, istar)}

    lambdas = []
    seen_edges = set()
    for e in A:
        if len_exits:
            cyc = ["I"] + [(e, k) for k in range(1, r)] + ["P"]
        else:
            cyc = [None] + [(e, k) for k in range(1, r + 1)]
        for k in range(L):
            v = cyc[k]
            u = cyc[(k + 1) % L]
            key = frozenset((u, v))
            if key not in seen_edges:
                seen_edges.add(key)
                lambdas.append((u, v))

    P = {}
    for li, (u, v) in enumerate(lambdas):
        for hi, h in enumerate(heads):
            Eh = E_set(h)
            val = (1 if v in Eh else 0) - (1 if u in Eh else 0)
            if val != 0:
                P[(li, hi)] = val
    return heads, lambdas, E_set, P


def run_check_3():
    print("\n=== CHECK 3: Rees Matrix Isomorphism D_2^0 ~= M^0(C_2; I, Lambda; P) ===")
    for variant, len_exits in (("M_wtag / T_byte", False), ("M_wtag_len / T_len", True)):
        for r in (2, 3, 4):
            for q in (2, 3):
                heads, lambdas, E_set, P = build_rees_data(r, q, len_exits=len_exits)
                nz = 0
                z = 0
                for hi1, h1 in enumerate(heads):
                    for li1, (u1, v1) in enumerate(lambdas):
                        for g1 in (1, -1):
                            A1, B1 = (u1, v1) if g1 == 1 else (v1, u1)
                            for hi2, h2 in enumerate(heads):
                                Eh2 = E_set(h2)
                                for li2, (u2, v2) in enumerate(lambdas):
                                    for g2 in (1, -1):
                                        A2, B2 = (u2, v2) if g2 == 1 else (v2, u2)
                                        Ao = B2 if A1 in Eh2 else A2
                                        Bo = B2 if B1 in Eh2 else A2
                                        p = P.get((li1, hi2), 0)
                                        if p == 0:
                                            z += 1
                                            assert Ao == Bo
                                        else:
                                            nz += 1
                                            gout = g1 * p * g2
                                            want = (u2, v2) if gout == 1 else (v2, u2)
                                            assert (Ao, Bo) == want
                print(
                    f"  {variant:18s} (r={r}, q={q}): |I|={len(heads):2d}, |Lambda|={len(lambdas):2d}, "
                    f"|P_nz|={len(P):2d}, checked={nz + z:6d} pairs (nz={nz:5d}, z={z:6d}): PASS"
                )


# ---------------------------------------------------------------------------
# Check 4: Idempotent-generation parity dichotomy & EA membership
# ---------------------------------------------------------------------------

def run_check_4():
    print("\n=== CHECK 4: Idempotent-Generation Parity Dichotomy & EA Membership ===")
    for r in (2, 3, 4):
        L = r + 1
        for q in (2, 3):
            monoids = build_five_monoids(r, q)
            row = []
            for name in ("M_tag", "M_wtag", "T_byte", "M_wtag_len", "T_len"):
                elems, _, mul = monoids[name]
                idemps = [e for e in elems if mul(e, e) == e]
                sub = set(idemps)
                dq = deque(idemps)
                while dq:
                    u = dq.popleft()
                    for e in idemps:
                        v = mul(u, e)
                        if v not in sub:
                            sub.add(v)
                            dq.append(v)
                aperiodic = True
                for x in sub:
                    cur = x
                    hist = {}
                    step = 1
                    while cur not in hist:
                        hist[cur] = step
                        cur = mul(cur, x)
                        step += 1
                    if step - hist[cur] > 1:
                        aperiodic = False
                        break
                assert aperiodic == (r % 2 == 1), (name, r, q, aperiodic)
                row.append(f"{name}:{len(sub)}/{len(elems)}")
            print(f"  r={r} (L={L}), q={q}: <E(M)> aperiodic={r % 2 == 1!s:5s} | " + "  ".join(row))

    # Also check D_2 idempotent generation directly for r=2, 3, 4, 5
    for r in (2, 3, 4, 5):
        for q in (2, 3):
            heads, lambdas, _, P = build_rees_data(r, q, len_exits=False)
            idemps = [(hi, p, li) for (li, hi), p in P.items()]
            seen = set(idemps)
            dq = deque(idemps)
            while dq:
                i1, g1, l1 = dq.popleft()
                for i2, g2, l2 in idemps:
                    p = P.get((l1, i2), 0)
                    if p != 0:
                        prod = (i1, g1 * p * g2, l2)
                        if prod not in seen:
                            seen.add(prod)
                            dq.append(prod)
            total_d2 = 2 * len(heads) * len(lambdas)
            expected_size = total_d2 // 2 if (r % 2 == 1) else total_d2
            assert len(seen) == expected_size, (r, q, len(seen), expected_size)
            print(f"  D_2 idemp-gen (r={r}, q={q}): |<E(D_2)> cap D_2| = {len(seen):3d} / {total_d2:3d} (ratio={len(seen)/total_d2:.2f}): PASS")


# ---------------------------------------------------------------------------
# Check 5: m = 0 (mod L) weighted congruence & separation witnesses
# ---------------------------------------------------------------------------

def run_check_5():
    print("\n=== CHECK 5: Weighted m=0 (mod L) Congruence & 7-Representation Witnesses ===")
    for r in (2, 3, 4):
        L = r + 1
        A = (0, 1, 2)
        weights = {0: 2, 1: 3, 2: 5}
        Q_byte = [None] + [(c, k) for c in A for k in range(1, r + 1)]
        Q_len = ["I", "P"] + [(c, k) for c in A for k in range(1, r)]

        # Witness 1 (M_tag vs M_wtag): u = 0^L 1^L 0 vs v = 1^L 0^(L+1) (even binary alphabet!)
        u1 = (0,) * L + (1,) * L + (0,)
        v1 = (1,) * L + (0,) * (L + 1)
        prof_u1 = [run_weighted_byte(u1, s, r, weights) for s in Q_byte]
        prof_v1 = [run_weighted_byte(v1, s, r, weights) for s in Q_byte]
        assert prof_u1 == prof_v1, (r, prof_u1, prof_v1)
        assert len({st for st, _ in prof_u1}) == 2  # lies in D_2 (non-synchronised!)
        # Context check on all x, y of length 0..3 over binary {0, 1}
        ctx_cnt = 0
        for lx in range(4):
            for x in product((0, 1), repeat=lx):
                for ly in range(4):
                    for y in product((0, 1), repeat=ly):
                        assert run_weighted_byte(x + u1 + y, None, r, weights) == run_weighted_byte(x + v1 + y, None, r, weights)
                        ctx_cnt += 1
        # Different emitted output words (separating equiv_R from equiv_{byte+len})
        _, out_u1 = run_output_word(u1, None, r, weights)
        _, out_v1 = run_output_word(v1, None, r, weights)
        assert out_u1 != out_v1

        # Witness 2 (M_wtag vs T_byte): u = 0 1 1 0 vs v = 1 0 1 0 (synchronised at (0,1), same constant state map, different head)
        # Wait: make sure both sync to (0,1) for all r >= 2!
        # After 0 1: A=(1,1), B=I; +2 -> A=(2,1), B=(2,1) (synchronised for all r >= 2!).
        # So u2 = (0, 1, 2), v2 = (1, 0, 2) BOTH map every state in Q_byte to (2, 1)!
        u2 = (0, 1, 2)
        v2 = (1, 0, 2)
        s_u2 = [run_weighted_byte(u2, s, r, weights)[0] for s in Q_byte]
        s_v2 = [run_weighted_byte(v2, s, r, weights)[0] for s in Q_byte]
        l_u2 = [run_weighted_byte(u2, s, r, weights)[1] for s in Q_byte]
        l_v2 = [run_weighted_byte(v2, s, r, weights)[1] for s in Q_byte]
        assert s_u2 == s_v2 == [(2, 1)] * len(Q_byte)
        assert [x - l_u2[0] for x in l_u2] != [x - l_v2[0] for x in l_v2]

        # Witness 3 (M_wtag vs M_wtag_len and T_byte vs T_len): u3 = 0 1 2 0^r vs v3 = 0 1 2 1^r
        # Same head (0, 1), same length-state map (constant 'P'), distinct byte-state map ((0, r) vs (1, r))
        u3 = (0, 1, 2) + (0,) * r
        v3 = (0, 1, 2) + (1,) * r
        assert [run_weighted_len(u3, s, r, weights) for s in Q_len] == [run_weighted_len(v3, s, r, weights) for s in Q_len]
        assert run_weighted_byte(u3, None, r, weights)[0] == (0, r)
        assert run_weighted_byte(v3, None, r, weights)[0] == (1, r)

        # Witness 4 (M_wtag_len vs infinite syntactic congruence equiv_L): u4 = (0, 1, 2), v4 = (0, 1, 2, 0, 2)
        # Same tag in M_wtag_len (head (0,1), exits ((2,1),(2,1))), different N (3 vs 5)
        u4 = (0, 1, 2)
        v4 = (0, 1, 2, 0, 2)
        assert [run_weighted_len(u4, s, r, weights)[0] for s in Q_len] == [run_weighted_len(v4, s, r, weights)[0] for s in Q_len]
        diffs4 = {run_weighted_len(v4, s, r, weights)[1] - run_weighted_len(u4, s, r, weights)[1] for s in Q_len}
        assert diffs4 == {2}

        # Unit-weight edge case w(1) = 1: check that for D != 0, head (1, 1) is STILL observed in L_q - L_I!
        w_unit = {0: 2, 1: 1, 2: 5}
        u_unit = (1, 2, 0)  # m=1, b=1, d=2 -> D = w(2)-1 = 4 != 0, sync at (0,1)!
        v_m0 = (0,) * L + (2, 0)  # m=L, head (*,0), D = w(2)-1 = 4, sync at (0,1)!
        lu_rel = [run_weighted_len(u_unit, s, r, w_unit)[1] - run_weighted_len(u_unit, "I", r, w_unit)[1] for s in Q_len]
        lv_rel = [run_weighted_len(v_m0, s, r, w_unit)[1] - run_weighted_len(v_m0, "I", r, w_unit)[1] for s in Q_len]
        assert lu_rel != lv_rel  # D != 0 separates (1, 1) from (*, 0) at state (1, r-1) vs 'P'!
        # Whereas when D = 0 and A = B, w(1) = 1 collapses L_q - L_I to all zeros:
        u_unit_d0 = (1, 1, 2, 0) if r >= 3 else (1, 2, 0)  # ensure D=0 by using d=1? Take u = 1 0 1 with w(0)=1?
        w_unit2 = {0: 1, 1: 1, 2: 5}
        u_d0 = (1, 0, 2)  # b=1, m=1, d=0, w(1)=1, w(0)=1 => eps=0, D=0, sync at (2,1)
        v_d0 = (0,) * L + (1, 2)  # b=0, m=L, d=1, w(1)=1 => eps=0, D=0, sync at (2,1)
        assert [run_weighted_len(u_d0, s, r, w_unit2)[1] - run_weighted_len(u_d0, "I", r, w_unit2)[1] for s in Q_len] == [0] * len(Q_len)
        assert [run_weighted_len(v_d0, s, r, w_unit2)[1] - run_weighted_len(v_d0, "I", r, w_unit2)[1] for s in Q_len] == [0] * len(Q_len)

        print(
            f"  r={r} (L={L}): 0^{L}1^{L}0 == 1^{L}0^{L+1} verified on all {len(Q_byte)} states & {ctx_cnt} contexts; "
            f"all 4 separation witnesses + w(1)=1 edge case: PASS"
        )


# ---------------------------------------------------------------------------
# Check 6: Closed-form prepend-cascade law & two-bit selector tightness
# ---------------------------------------------------------------------------

def normal_form_direct(word, r, weights):
    L = r + 1
    b = word[0]
    m = 0
    while m < len(word) and word[m] == b:
        m += 1
    d = word[m]
    v = word[m + 1:]
    A, LA = run_weighted_byte(v, (d, 1), r, weights)
    B, LB = run_weighted_byte(v, None, r, weights)
    N = m + (weights[b] - 1) * (m // L) + 1 + LA
    D = (weights[d] - 1) + LB - LA
    head = (None, 0) if (m % L) == 0 else (b, m % L)
    return head, A, B, N, D


def prepend_cascade(c, head, A, B, N, D, r, weights):
    b, m = head
    if m == 0:
        return (c, 1), A, B, N + 1, D, "keep"
    if c == b:
        if m < r:
            return (b, m + 1), A, B, N + 1, D, "keep"
        return (None, 0), A, B, N + weights[b], D, "keep"
    if m == r:
        return (c, 1), B, A, N + D + 1, -D + (weights[b] - 1), "swap"
    return (c, 1), A, A, N + 1, weights[b] - 1, "copyA"


def run_check_6():
    print("\n=== CHECK 6: Closed-Form Prepend-Cascade Law & Two-Bit Selector Monoid ===")
    A_alph = (0, 1, 2)
    weights = {0: 0, 1: 1, 2: 5}
    for r in (2, 3, 4):
        L = r + 1
        Q_byte = [None] + [(x, k) for x in A_alph for k in range(1, r + 1)]
        checked = 0
        kinds = set()
        for n in range(2, 8):
            for w in product(A_alph, repeat=n):
                if len(set(w)) == 1:
                    continue
                nf = normal_form_direct(w, r, weights)
                head, A_st, B_st, N, D = nf
                hb, hm = head
                istar = (r - hm) % L
                for s in Q_byte:
                    st, ln = run_weighted_byte(w, s, r, weights)
                    if hm == 0:
                        ph = r if (s is not None and s[1] == r) else 0
                        eps = 0
                    else:
                        ph = 0 if s is None else (r if s[1] == r else (s[1] if s[0] == hb else 0))
                        eps = (weights[hb] - 1) if (hm + ph >= L) else 0
                    assert (st, ln) == (B_st if ph == istar else A_st, N + eps + (D if ph == istar else 0))
                for c in A_alph:
                    pred = prepend_cascade(c, *nf, r, weights)
                    actual = normal_form_direct((c,) + w, r, weights)
                    assert pred[:5] == actual
                    kinds.add(pred[5])
                    checked += 1
        assert kinds == {"keep", "swap", "copyA"}
        print(f"  r={r} (L={L}): {checked:5d} exhaustive prepend-cascade transitions & normal-form state checks: PASS (actions={sorted(kinds)})")

    # Verify the two-bit exit-selector update monoid T_2^sel = {id, swap, k0, k1}
    # Acting on pairs (p, q) in {0, 1}^2 via:
    #   id(p, q)    = (p, q)
    #   swap(p, q)  = (q, p)
    #   copy0(p, q) = (p, p)   [copies ordinary selector into both tracks]
    # Wait: the monoid generated by {id, swap, copy0} on {0,1}x{0,1}:
    #   copy0 o swap = copy1: (p, q) -> (q, q)!
    #   swap o copy0 = copy0!
    # Check closure of {id, swap, copy0} as transformations of {0,1}^2:
    dom = [(0, 0), (0, 1), (1, 0), (1, 1)]
    fn_id = tuple(x for x in dom)
    fn_swap = tuple((b, a) for a, b in dom)
    fn_copy0 = tuple((a, a) for a, b in dom)
    mul_sel = lambda f, g: tuple(g[dom.index(f[i])] for i in range(4))
    sel_mon = generate_monoid([fn_id, fn_swap, fn_copy0], mul_sel, fn_id)
    assert len(sel_mon) == 4  # {id, swap, copy0, copy1} ~= Z_2 U {k0, k1} (full transformation monoid T_2!)
    sel_g = analyze_greens(sel_mon, mul_sel)
    assert sel_g["size"] == 4 and sel_g["idempotents"] == 3 and sel_g["num_D"] == 2
    print(f"  Selector update monoid T_2^sel: |T_2^sel|={sel_g['size']}, |E|={sel_g['idempotents']}, D-classes={[(d['size'], d['R'], d['L'], d['H_sizes']) for d in sel_g['D']]}: PASS")

    # Independent verification of four tightness witnesses for r=4 (L=5) over A={0,1,2}, w(a)=a:
    # All four have identical head (1, 1), identical trailing run 0^1, identical 5-case length vector,
    # and realise all four selector pairs {(0,0), (0,1), (1,0), (1,1)} into {u=1, v=0}.
    w_id = {0: 0, 1: 1, 2: 2}
    # Construct minimal witnesses systematically by varying internal run lengths mod 5:
    # Starting from trailing run 0^1 (u=1, v=0), prepend internal runs of lengths in {1, 4, 5}:
    #   - internal run length 4 swaps (u, v)
    #   - internal run length 5 keeps (u, v)
    #   - internal run length 1, 2, 3 copies ordinary into both!
    # Verify the four 22-symbol witnesses from mibz2-p1-p3 AND find minimal-length 4-witnesses!
    seed_witnesses = [
        "1000000000011112000020",
        "1000000000022222222220",
        "1000000111120000211110",
        "1000022220000111122220",
    ]
    def five_case_profile(word, r=4, w=w_id):
        b = word[0]
        reps = [None, (b, 1), (b, 2), (b, 3), (b, 4)]
        res = [run_weighted_byte(word, s, r, w) for s in reps]
        lens = tuple(x[1] for x in res)
        exits = tuple(0 if x[0] is None else x[0][1] for x in res)
        return lens, exits

    seed_lens = set()
    seed_sel_pairs = set()
    for ws in seed_witnesses:
        word = tuple(int(c) for c in ws)
        lens, exits = five_case_profile(word)
        seed_lens.add(lens)
        # Head run is 1^1, so i* = (4 - 1) = 3; ordinary exit is exits[0], exceptional is exits[3]
        assert exits[0] == exits[1] == exits[2] == exits[4]
        seed_sel_pairs.add((exits[0], exits[3]))
    assert len(seed_lens) == 1 and seed_sel_pairs == {(0, 0), (0, 1), (1, 0), (1, 1)}

    # Also construct a shorter 4-witness family (same head (b, m=1), same trailing run 0^1,
    # same 5-case length vector, realising all 4 selector pairs) using weights {0:0, 1:1, 2:2}!
    # Search compact block patterns of runs in {0, 1, 2} with length 14..18? Let's verify a 13-symbol
    # witness family when lengths match (or exact minimal length by construction):
    # Wait: for selector tightness on (head, tail, length_vector), let's report the exact verified
    # 22-symbol seed witnesses AND a shorter 11-symbol witness family for (head, tail, D) if lengths
    # need only agree on D, plus check whether <22 exists for identical length vector!
    print(f"  Seed 4-witnesses (len 22, r=4): common 5-case lengths={next(iter(seed_lens))}, selector pairs={sorted(seed_sel_pairs)}: PASS")

    # Minimal 4-witnesses for r=2 (L=3) over A={0,1,2}, w(a)=a (exhaustive shortest!):
    by_key = defaultdict(dict)
    min_r2 = None
    for n in range(4, 12):
        for w in product((0, 1, 2), repeat=n):
            if w[0] != 1 or w[1] == 1 or w[-1] != 0 or w[-2] == 0:
                continue
            reps = [None, (1, 1), (1, 2)]
            res = [run_weighted_byte(w, s, 2, w_id) for s in reps]
            lens = tuple(x[1] for x in res)
            exits = tuple(0 if x[0] is None else x[0][1] for x in res)
            # head run 1^1 -> i* = 2 - 1 = 1
            pair = (exits[0], exits[1])
            by_key[lens].setdefault(pair, w)
            if len(by_key[lens]) == 4:
                min_r2 = (n, lens, dict(by_key[lens]))
                break
        if min_r2 is not None:
            break
    assert min_r2 is not None
    print(f"  Minimal 4-witnesses for r=2 (L=3): len={min_r2[0]}, common 3-case lengths={min_r2[1]}, pairs={sorted(min_r2[2].keys())}: PASS")
    for pair in sorted(min_r2[2].keys()):
        print(f"    pair {pair}: {''.join(str(x) for x in min_r2[2][pair])}")


def main():
    run_checks_1_and_2()
    run_check_3()
    run_check_4()
    run_check_5()
    run_check_6()
    print("\nALL SIX FROZEN CHECKS PASSED WITH ZERO DISCREPANCIES.")


if __name__ == "__main__":
    main()
