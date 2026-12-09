#!/usr/bin/env python3
"""Self-contained checker for Wheeler prefix-class orbit-minimum copy discovery and RLE1 output certificates.

Verifies:
1. Exact encoded-byte earlier-source theorem (overlap & ordinary) and Boundary-Class Sufficiency
   for true activations (|C_L^partial| <= min(K_L, r)) exhaustively on all primitive binary words n=4..12.
2. Minimal run-end obstructions:
   - Obstruction 1 (interior class, zero run ends): T = 0001001 (n=7, r=2, L=2).
   - Obstruction 2 (true activation, all run-ends/primary >= p, k=1 fails, grammar-boundary mismatch):
     T = 0101101 (n=7, r=2, L=2, p=4, q*=1).
   - Honest scope boundary witnesses: copy landing in non-boundary class (0010001, L=2) and
     fixed-L q*(C) shorter than a later earlier source q' (0001001, L=2).
3. Parametric obstruction family defeating BOTH k-local neighbour sweep AND all run-end/primary
   marks simultaneously at a true activation for every (k, L) in {1,2,4,8} x {2,4,8}, while q*(C) succeeds.
4. Seam-rotated refined-IET top-down `first(e)` acquisition (zero sigma-factor blowup) against
   brute-force SA minima across all primitive binary words n=4..10 and random words over sigma in {2,3,4,8}.
5. RLE1 first-letter-conditioned entry-state congruence kappa_c:
   - Exhaustive sufficiency for (output + exit) on sigma=4, L=1..5.
   - Exact minimality: minimal for (output + exit) at all L>=1; minimal for output-only at L>=5,
     with exact quotient merges for L=1..4 (including COUNT(1) ~ FRESH at c=1, L<=4, separating at L=5 on 11110).
   - Canonical bzip2 witnesses refuting weaker summaries (equal decoded length, same BWT run + both literal
     overlap & non-overlapping, zero-offset decoded-overlap obstruction 1111000000 at L=5).
   - Exhaustive verification of strict decoded offset positivity (out_pos[q] < out_pos[p]) for matching kappa_c.
   - Exact LF-pullback identity for S1, S2, S3 and interval bounds a1 <= r, a2 <= 2r-1, a3 <= 3r-2,
     and total (F, kappa) rank-interval bound <= 13r + 8*zeta.
   - End-to-end RLE1 refined-IET top-down acquisition of (q*(C, kappa), out_pos(q*(C, kappa))).
6. Quantitative comparison vs k-local neighbour sweep on repetitive low-r streams (Fibonacci, JSON-like, mutated copies).

Run with Python 3 (standard library only):
    python3 library/constructions/wheeler-orbit-min-and-rle1-cert/check_wheeler_orbit_min_rle1.py
"""
from collections import defaultdict
from itertools import groupby, product
import random


def is_primitive(word):
    n = len(word)
    for d in range(1, n):
        if n % d == 0 and word == word[:d] * (n // d):
            return False
    return True


def cyclic_bwt_data(text):
    n = len(text)
    rots = [text[i:] + text[:i] for i in range(n)]
    sa = sorted(range(n), key=rots.__getitem__)
    isa = [0] * n
    for x, p in enumerate(sa):
        isa[p] = x
    bwt = [text[(sa[x] - 1) % n] for x in range(n)]
    f_col = [text[sa[x]] for x in range(n)]
    fl = [isa[(sa[x] + 1) % n] for x in range(n)]
    lf = [0] * n
    for x, y in enumerate(fl):
        lf[y] = x
    h = [0] * n
    for x in range(1, n):
        r1, r2 = rots[sa[x - 1]], rots[sa[x]]
        lcp = 0
        while lcp < n and r1[lcp] == r2[lcp]:
            lcp += 1
        h[x] = lcp
    run_heads = {0}
    run_tails = {n - 1}
    for x in range(1, n):
        if bwt[x] != bwt[x - 1]:
            run_heads.add(x)
            run_tails.add(x - 1)
    run_ends = run_heads | run_tails
    return {
        "n": n, "sa": sa, "isa": isa, "bwt": bwt, "f": f_col,
        "fl": fl, "lf": lf, "h": h,
        "run_heads": run_heads, "run_tails": run_tails, "run_ends": run_ends,
        "x0": isa[0], "r": len(run_heads),
    }


def prefix_classes(data, L):
    n, h = data["n"], data["h"]
    classes = []
    cid = [0] * n
    start = 0
    for x in range(1, n):
        if h[x] < L:
            classes.append((start, x - 1))
            start = x
        cid[x] = len(classes)
    classes.append((start, n - 1))
    return classes, cid


# --- Accelerated Rauzy Induction on FL + Seam-Rotated Top-Down Acquisition ---

def build_fl_iet(data, extra_cuts=()):
    n, fl = data["n"], data["fl"]
    cuts = {0, n}
    for x in range(1, n):
        if fl[x] != fl[x - 1] + 1:
            cuts.add(x)
    for c in extra_cuts:
        if 0 <= c <= n:
            cuts.add(c)
    cuts = sorted(cuts)
    pieces = []
    nodes = []
    for idx in range(len(cuts) - 1):
        a, b = cuts[idx], cuts[idx + 1]
        w = b - a
        im_a = fl[a]
        for j in range(w):
            assert fl[a + j] == im_a + j
        nid = len(nodes)
        nodes.append(("leaf", idx, a, w, 1))
        pieces.append({"dom": a, "im": im_a, "w": w, "node": nid})
    return pieces, nodes


def rauzy_contract_fl(data, extra_cuts=()):
    pieces, nodes = build_fl_iet(data, extra_cuts=extra_cuts)
    n_init = len(pieces)

    def node_len(nid):
        t = nodes[nid]
        return 1 if t[0] == "leaf" else t[-1]

    def make_cat(a, b):
        nid = len(nodes)
        nodes.append(("cat", a, b, node_len(a) + node_len(b)))
        return nid

    def make_pow(a, exp):
        if exp == 1:
            return a
        nid = len(nodes)
        nodes.append(("pow", a, exp, node_len(a) * exp))
        return nid

    N = data["n"]
    while N > 1:
        alpha_i = max(range(len(pieces)), key=lambda i: pieces[i]["dom"])
        beta_i = max(range(len(pieces)), key=lambda i: pieces[i]["im"])
        alpha, beta = pieces[alpha_i], pieces[beta_i]
        assert alpha_i != beta_i, "FL must be a single cycle (primitive word)"
        wa, wb = alpha["w"], beta["w"]
        if wa == wb:
            beta["im"] = alpha["im"]
            beta["node"] = make_cat(beta["node"], alpha["node"])
            pieces.pop(alpha_i)
            N -= wa
        elif wa > wb:
            if alpha["im"] + wa == beta["im"]:
                q = (wa - 1) // wb
                beta["node"] = make_cat(beta["node"], make_pow(alpha["node"], q))
                beta["im"] = alpha["im"] + wa - q * wb
                alpha["w"] -= q * wb
                N -= q * wb
            else:
                beta["im"] = alpha["im"] + wa - wb
                beta["node"] = make_cat(beta["node"], alpha["node"])
                alpha["w"] -= wb
                N -= wb
        else:
            if beta["dom"] + wb == alpha["dom"]:
                q = (wb - 1) // wa
                alpha["node"] = make_cat(make_pow(beta["node"], q), alpha["node"])
                alpha["dom"] = beta["dom"] + wb - q * wa
                beta["w"] -= q * wa
                N -= q * wa
            else:
                alpha["dom"] = beta["dom"] + wb - wa
                alpha["node"] = make_cat(beta["node"], alpha["node"])
                beta["w"] -= wa
                N -= wa

    assert len(pieces) == 1 and pieces[0]["w"] == 1
    root = pieces[0]["node"]
    assert node_len(root) == data["n"]
    return root, nodes, n_init


def compute_first_offsets(root, nodes, x0_leaf_idx, leaf_out_len=None):
    """Seam-rotated O(g + H) top-down pass computing exact (first_enc, first_out) for every leaf."""
    n_nodes = len(nodes)
    has_x0 = [False] * n_nodes
    enc_len = [0] * n_nodes
    out_len = [0] * n_nodes
    for nid, t in enumerate(nodes):
        if t[0] == "leaf":
            enc_len[nid] = 1
            out_len[nid] = 1 if leaf_out_len is None else leaf_out_len[t[1]]
            if t[1] == x0_leaf_idx:
                has_x0[nid] = True
        elif t[0] == "cat":
            _, a, b, ln = t
            enc_len[nid] = ln
            out_len[nid] = out_len[a] + out_len[b]
            if has_x0[a] or has_x0[b]:
                assert not (has_x0[a] and has_x0[b])
                has_x0[nid] = True
        elif t[0] == "pow":
            _, a, exp, ln = t
            enc_len[nid] = ln
            out_len[nid] = out_len[a] * exp
            if has_x0[a]:
                assert exp == 1
                has_x0[nid] = True
    assert has_x0[root]

    def split_at_x0(nid):
        t = nodes[nid]
        if t[0] == "leaf":
            assert t[1] == x0_leaf_idx
            return [nid], []
        if t[0] == "cat":
            _, a, b, _ = t
            if has_x0[a]:
                va, ua = split_at_x0(a)
                return va + [b], ua
            vb, ub = split_at_x0(b)
            return vb, [a] + ub
        _, a, exp, _ = t
        assert exp == 1
        return split_at_x0(a)

    V_list, U_list = split_at_x0(root)
    physical_chunks = V_list + U_list
    assert sum(enc_len[nid] for nid in physical_chunks) == enc_len[root]

    INF = 10**18
    first_enc = [INF] * n_nodes
    first_out = [INF] * n_nodes
    cur_enc, cur_out = 0, 0
    for nid in physical_chunks:
        if cur_enc < first_enc[nid]:
            first_enc[nid] = cur_enc
            first_out[nid] = cur_out
        cur_enc += enc_len[nid]
        cur_out += out_len[nid]

    for nid in range(n_nodes - 1, -1, -1):
        fe = first_enc[nid]
        if fe == INF:
            continue
        fo = first_out[nid]
        t = nodes[nid]
        if t[0] == "cat":
            _, a, b, _ = t
            if fe < first_enc[a]:
                first_enc[a] = fe
                first_out[a] = fo
            feb = fe + enc_len[a]
            if feb < first_enc[b]:
                first_enc[b] = feb
                first_out[b] = fo + out_len[a]
        elif t[0] == "pow":
            _, a, _, _ = t
            if fe < first_enc[a]:
                first_enc[a] = fe
                first_out[a] = fo

    return {
        t[1]: (t[2], t[2] + t[3] - 1, first_enc[nid], first_out[nid])
        for nid, t in enumerate(nodes)
        if t[0] == "leaf"
    }


# --- RLE1 Transducer Utilities ---

def rle1_step(state, byte_val):
    last, run = state
    if run == 4:
        return (None, 0), (last,) * byte_val
    if last == byte_val:
        return (byte_val, run + 1), (byte_val,)
    return (byte_val, 1), (byte_val,)


def rle1_run(state, word):
    out = []
    st = state
    for b in word:
        st, em = rle1_step(st, b)
        out.extend(em)
    return st, tuple(out)


def canonical_rle1_encode(raw):
    out = []
    for val, grp in groupby(raw):
        w = len(list(grp))
        while w > 0:
            chunk = min(w, 259)
            if chunk >= 4:
                out.extend([val] * 4)
                out.append(chunk - 4)
            else:
                out.extend([val] * chunk)
            w -= chunk
    return tuple(out)


def rle1_trace(encoded):
    states, out_pos, outputs = [], [], []
    st, pos = (None, 0), 0
    for b in encoded:
        states.append(st)
        out_pos.append(pos)
        st, em = rle1_step(st, b)
        outputs.append(em)
        pos += len(em)
    assert st[1] != 4
    return states, out_pos, outputs


def kappa_tag(state, c):
    last, run = state
    if run == 4:
        return ("COUNT", "*" if c == 0 else last)
    if last == c:
        return ("SAME", run)
    return ("FRESH", None)


def intervals_from_set(S):
    if not S:
        return []
    xs = sorted(S)
    res = []
    a = b = xs[0]
    for x in xs[1:]:
        if x == b + 1:
            b = x
        else:
            res.append((a, b))
            a = b = x
    res.append((a, b))
    return res


# --- Verification Suites ---

def check_encoded_theorems_and_witnesses():
    # 1. Exhaustive verification of Theorem 1 (exactness of q*(C)) and Theorem 2 (boundary-class sufficiency)
    #    on all primitive binary words n=4..12 and L=2..4.
    words_checked = 0
    activations_checked = 0
    for n in range(4, 13):
        for rest in product((0, 1), repeat=n - 1):
            text = (0,) + rest
            if not is_primitive(text):
                continue
            words_checked += 1
            data = cyclic_bwt_data(text)
            sa, isa, bwt, x0 = data["sa"], data["isa"], data["bwt"], data["x0"]
            for L in range(2, min(n, 5)):
                classes, cid = prefix_classes(data, L)
                qstar = [min(sa[y] for y in range(l, r + 1)) for l, r in classes]
                b_classes = [
                    ci for ci, (l, r) in enumerate(classes)
                    if (l <= x0 <= r) or (len(set(bwt[l:r + 1])) >= 2)
                ]
                assert len(b_classes) <= min(len(classes), data["r"])
                b_set = set(b_classes)

                for mode in ("overlap", "ordinary"):
                    elig = []
                    for p in range(n):
                        # Direct brute-force check
                        if p > n - L:
                            bf_ok = False
                        else:
                            hi_q = p if mode == "overlap" else (p - L + 1)
                            bf_ok = any(text[q:q + L] == text[p:p + L] for q in range(max(0, hi_q)))
                        c = cid[isa[p]]
                        q_ok = (p <= n - L) and (qstar[c] < p if mode == "overlap" else qstar[c] <= p - L)
                        assert bf_ok == q_ok
                        if q_ok:
                            assert text[qstar[c]:qstar[c] + L] == text[p:p + L]
                        elig.append(q_ok)
                    for p in range(1, n - L + 1):
                        if elig[p] and not elig[p - 1]:
                            activations_checked += 1
                            assert cid[isa[p]] in b_set

    # 2. Verify Obstruction 1: T = 0001001 (n=7, r=2, L=2)
    T1 = (0, 0, 0, 1, 0, 0, 1)
    d1 = cyclic_bwt_data(T1)
    c1, cid1 = prefix_classes(d1, 2)
    assert d1["r"] == 2 and c1[1] == (3, 4)
    assert {3, 4}.isdisjoint(d1["run_ends"]) and d1["x0"] not in {3, 4}
    assert sorted(d1["sa"][y] for y in (3, 4)) == [2, 5]
    assert T1[2:4] == T1[5:7] == (0, 1) and 2 <= 5 - 2

    # 3. Verify Obstruction 2: T = 0101101 (n=7, r=2, L=2, true activation p=4, q*=1)
    T2 = (0, 1, 0, 1, 1, 0, 1)
    d2 = cyclic_bwt_data(T2)
    c2, cid2 = prefix_classes(d2, 2)
    assert d2["r"] == 2 and c2[1] == (3, 5)
    assert d2["isa"][4] == 3 and d2["isa"][1] == 5 and cid2[3] == cid2[5] == 1
    # p=4 is true activation: p-1=3 has singleton class '11'
    assert c2[cid2[d2["isa"][3]]] == (6, 6)
    # Run-ends + primary in C=[3,5] all have SA >= 4
    re_in_c = [d2["sa"][y] for y in range(3, 6) if y in d2["run_ends"] or y == d2["x0"]]
    assert sorted(re_in_c) == [4, 6] and min(re_in_c) == 4
    # k=1 neighbour sweep around rank 3 fails: rank 2 outside C, rank 4 has SA=6 > 4
    assert cid2[2] != 1 and d2["sa"][4] == 6 > 4
    # Grammar-boundary mismatch on unrefined seam-rotated Rauzy grammar of T2:
    # neither [1, 3) nor [4, 6) is a single nonterminal!
    root2, nodes2, _ = rauzy_contract_fl(d2, extra_cuts=(d2["x0"], d2["x0"] + 1))
    x0_l2 = [t[1] for t in nodes2 if t[0] == "leaf" and t[2] == d2["x0"] and t[3] == 1][0]
    has_x0 = [False] * len(nodes2)
    lens = [0] * len(nodes2)
    for nid, t in enumerate(nodes2):
        if t[0] == "leaf":
            lens[nid] = 1
            has_x0[nid] = (t[1] == x0_l2)
        else:
            lens[nid] = t[-1]
            has_x0[nid] = has_x0[t[1]] or (t[0] == "cat" and has_x0[t[2]])

    def split2(nid):
        t = nodes2[nid]
        if t[0] == "leaf":
            return [nid], []
        if t[0] == "cat":
            if has_x0[t[1]]:
                v, u = split2(t[1])
                return v + [t[2]], u
            v, u = split2(t[2])
            return v, [t[1]] + u
        return split2(t[1])

    V2, U2 = split2(root2)
    spans2 = set()

    def collect2(nid, off):
        spans2.add((off, off + lens[nid]))
        t = nodes2[nid]
        if t[0] == "cat":
            collect2(t[1], off)
            collect2(t[2], off + lens[t[1]])
        elif t[0] == "pow":
            for j in range(t[2]):
                collect2(t[1], off + j * lens[t[1]])

    cur = 0
    for nid in V2 + U2:
        collect2(nid, cur)
        cur += lens[nid]
    assert (1, 3) not in spans2 and (4, 6) not in spans2

    # 4. Honest scope boundary witnesses:
    # (a) Fixed-L q*(C) shorter than later earlier source q' on T1 = 0001001, L=2:
    #     at p=4 ('001'), q*(C)=0 matches length 2 ('00'), while q'=1 matches length 3 ('001')!
    assert T1[0:3] != T1[4:7] and T1[0:2] == T1[4:6] == (0, 0) and T1[1:4] == T1[4:7] == (0, 0, 1)
    # (b) Copy landing in monochromatic non-boundary class on T3 = 0010001, L=2:
    T3 = (0, 0, 1, 0, 0, 0, 1)
    d3 = cyclic_bwt_data(T3)
    c3, cid3 = prefix_classes(d3, 2)
    # Copy [3,5) = '00' from [0,2) lands at p=5 ('01'), class [3,4] monochromatic in BWT ('0') and no x0, yet q*=1 < 5!
    l3, r3 = c3[cid3[d3["isa"][5]]]
    assert (l3, r3) == (3, 4) and len(set(d3["bwt"][l3:r3 + 1])) == 1 and d3["x0"] not in range(l3, r3 + 1)
    assert min(d3["sa"][y] for y in range(l3, r3 + 1)) == 1 < 5

    print(f"[PASS] Encoded theorems & witnesses: {words_checked} primitive binary words (n=4..12), "
          f"{activations_checked} true activations, Obstructions 1 & 2, grammar mismatch, and scope witnesses.")


def check_parametric_k_local_and_runend_obstruction():
    """Family defeating BOTH k-local neighbour sweep AND all run-end/primary marks for every k>=1, L>=2."""
    cases = 0
    for k in (1, 2, 4, 8):
        for L in (2, 4, 8):
            W = tuple(1 + (i % 2) for i in range(L))
            # Part 1: earliest occurrence at pos 1, preceded by 0, followed by 0^{k+1}
            p_earliest = (0,) + W + (0,) * (k + 1)
            # Part 2: true activation target at p_pos, preceded by 3, followed by 3^{k+1}
            p_pos = len(p_earliest) + 1
            p_target = (3,) + W + (3,) * (k + 1)
            # Part 3: k intervening later occurrences, preceded by 0, followed by 0^{k+1-j} 3
            p_inter = [((0,) + W + (0,) * (k + 1 - j) + (3,)) for j in range(1, k + 1)]
            # Part 4: one extra later occurrence preceded by 0, followed by 0^{k+2} (sits to LEFT of earliest!)
            p_left_guard = (0,) + W + (0,) * (k + 2)
            T = p_earliest + p_target + tuple(x for part in p_inter for x in part) + p_left_guard
            assert is_primitive(T)
            d = cyclic_bwt_data(T)
            classes, cid = prefix_classes(d, L)
            xp = d["isa"][p_pos]
            xq = d["isa"][1]
            c = cid[xp]
            l, r = classes[c]
            assert cid[xq] == c
            assert min(d["sa"][y] for y in range(l, r + 1)) == 1
            assert 1 <= p_pos - L and p_pos <= len(T) - L
            # True activation: p_pos - 1 starts with 3 + W[:L-1], which occurs only once!
            c_prev = cid[d["isa"][p_pos - 1]]
            assert classes[c_prev][0] == classes[c_prev][1]
            # k-local sweep around xp finds ZERO earlier sources
            k_earlier = [d["sa"][y] for y in range(max(l, xp - k), min(r, xp + k) + 1) if d["sa"][y] < p_pos]
            assert not k_earlier
            # ALL run-end + primary marks in C have SA >= p_pos (ZERO earlier run-end sources!)
            re_earlier = [d["sa"][y] for y in range(l, r + 1)
                          if (y in d["run_ends"] or y == d["x0"]) and d["sa"][y] < p_pos]
            assert not re_earlier
            cases += 1
    print(f"[PASS] Parametric obstruction family: {cases} (k, L) cases in {{1,2,4,8}}x{{2,4,8}} defeat BOTH "
          f"k-local sweep and run-end marks simultaneously while q*(C)=1 succeeds.")


def check_seam_rotated_encoded_acquisition():
    tested = 0
    classes_checked = 0
    test_words = []
    for n in range(4, 11):
        for rest in product((0, 1), repeat=n - 1):
            w = (0,) + rest
            if is_primitive(w):
                test_words.append(w)
    rng = random.Random(42)
    for sigma in (2, 3, 4, 8):
        for _ in range(40):
            n = rng.randint(12, 40)
            w = tuple(rng.randrange(sigma) for _ in range(n))
            if is_primitive(w):
                test_words.append(w)

    for text in test_words:
        d = cyclic_bwt_data(text)
        n, sa, bwt, x0 = d["n"], d["sa"], d["bwt"], d["x0"]
        for L in (2, 3, 4):
            if L >= n:
                continue
            classes, cid = prefix_classes(d, L)
            b_classes = [
                (ci, l, r) for ci, (l, r) in enumerate(classes)
                if (l <= x0 <= r) or (len(set(bwt[l:r + 1])) >= 2)
            ]
            extra_cuts = {x0, x0 + 1}
            for _, l, r in b_classes:
                extra_cuts.add(l)
                extra_cuts.add(r + 1)
            root, nodes, _ = rauzy_contract_fl(d, extra_cuts=extra_cuts)
            x0_leaf = [t[1] for t in nodes if t[0] == "leaf" and t[2] == x0 and t[3] == 1][0]
            lf = compute_first_offsets(root, nodes, x0_leaf)
            class_min = {}
            for _, (a, b, fe, _) in lf.items():
                assert fe == min(sa[y] for y in range(a, b + 1))
                ci = cid[a]
                l_c, r_c = classes[ci]
                if l_c <= a and b <= r_c:
                    if ci not in class_min or fe < class_min[ci]:
                        class_min[ci] = fe
            for ci, l, r in b_classes:
                assert class_min[ci] == min(sa[y] for y in range(l, r + 1))
                classes_checked += 1
            tested += 1
    print(f"[PASS] Seam-rotated refined-IET top-down acquisition: {tested} (word, L) instances, "
          f"{classes_checked} boundary classes matched brute-force SA minima exactly.")


def check_rle1_theorems_and_acquisition():
    sigma = 4
    all_states = [(None, 0)] + [(a, m) for a in range(sigma) for m in (1, 2, 3, 4)]
    assert len(all_states) == 4 * sigma + 1

    # 1. Sufficiency & exact minimality of kappa_c for L=1..5
    for L in (1, 2, 3, 4, 5):
        for w in product(range(sigma), repeat=L):
            c = w[0]
            by_tag = {}
            for st in all_states:
                tag = kappa_tag(st, c)
                val = rle1_run(st, w)
                if tag in by_tag:
                    assert by_tag[tag] == val
                else:
                    by_tag[tag] = val

        for c in (0, 1, 2):
            reps = {}
            for st in all_states:
                reps.setdefault(kappa_tag(st, c), st)
            tags = sorted(reps.keys())
            out_prof = {tag: [] for tag in tags}
            oe_prof = {tag: [] for tag in tags}
            for rest in product(range(sigma), repeat=L - 1):
                w = (c,) + rest
                for tag in tags:
                    ex, out = rle1_run(reps[tag], w)
                    out_prof[tag].append(out)
                    oe_prof[tag].append((out, ex))
            # (output + exit) is ALWAYS minimal for every L >= 1!
            assert len(set(tuple(v) for v in oe_prof.values())) == len(tags)
            # output-only expected merge set:
            expected_merged = {("FRESH", None)}
            for m in (1, 2, 3):
                if m <= 4 - L:
                    expected_merged.add(("SAME", m))
            if c == 1 and L <= 4:
                expected_merged.add(("COUNT", 1))
            out_groups = defaultdict(set)
            for tag in tags:
                out_groups[tuple(out_prof[tag])].add(tag)
            non_single = [g for g in out_groups.values() if len(g) > 1]
            if len(expected_merged) == 1:
                assert non_single == []
            else:
                assert non_single == [expected_merged]

    # Separating witness for COUNT(1) vs FRESH at c=1, L=5: w = 11110
    assert rle1_run((1, 4), (1, 1, 1, 1, 0))[1] == (1, 1, 1, 1, 0)
    assert rle1_run((None, 0), (1, 1, 1, 1, 0))[1] == (1, 1, 1, 1)

    # 2. Canonical bzip2 witnesses refuting weaker RLE1 summaries:
    # (a) Equal decoded length fails: 1112222112 (canonical encoding of 1112222212), L=3
    enc_a = canonical_rle1_encode((1, 1, 1, 2, 2, 2, 2, 2, 1, 2))
    assert enc_a == (1, 1, 1, 2, 2, 2, 2, 1, 1, 2)
    st_a, _, out_a = rle1_trace(enc_a)
    oq_a = tuple(b for s in out_a[1:4] for b in s)
    op_a = tuple(b for s in out_a[7:10] for b in s)
    assert enc_a[1:4] == enc_a[7:10] == (1, 1, 2) and len(oq_a) == len(op_a) == 3 and oq_a != op_a

    # (b) Same BWT run + both literal (is_count=0) fails, NON-OVERLAPPING: enc = 1122222 (raw = 11222222), L=2
    enc_b = canonical_rle1_encode((1, 1, 2, 2, 2, 2, 2, 2))
    assert enc_b == (1, 1, 2, 2, 2, 2, 2)
    db = cyclic_bwt_data(enc_b)
    st_b, _, out_b = rle1_trace(enc_b)
    y_q, y_p = db["isa"][3], db["isa"][5]
    assert enc_b[3:5] == enc_b[5:7] == (2, 2)
    assert st_b[3] == (2, 1) and st_b[5] == (2, 3)  # both literal!
    assert len(set(db["bwt"][min(y_q, y_p):max(y_q, y_p) + 1])) == 1  # same BWT run!
    assert tuple(b for s in out_b[3:5] for b in s) == (2, 2)
    assert tuple(b for s in out_b[5:7] for b in s) == (2, 2, 2)

    # (c) Zero-offset decoded-overlap obstruction: enc = 1111000000 (raw = 11110000), L=5, q=4, p=5
    enc_c = canonical_rle1_encode((1, 1, 1, 1, 0, 0, 0, 0))
    assert enc_c == (1, 1, 1, 1, 0, 0, 0, 0, 0, 0)
    st_c, opos_c, out_c = rle1_trace(enc_c)
    assert enc_c[4:9] == enc_c[5:10] == (0, 0, 0, 0, 0)
    assert tuple(b for s in out_c[4:9] for b in s) == (0, 0, 0, 0)
    assert tuple(b for s in out_c[5:10] for b in s) == (0, 0, 0, 0)
    assert opos_c[4] == opos_c[5] == 4
    assert kappa_tag(st_c[4], 0) != kappa_tag(st_c[5], 0)

    # 3. Exhaustive check of strict decoded offset positivity for matching kappa_c on ternary streams n=2..10
    pos_pairs = 0
    for n in range(2, 11):
        for w in product((0, 1, 2), repeat=n):
            sts, opos = [], []
            st, pos = (None, 0), 0
            for b in w:
                sts.append(st)
                opos.append(pos)
                st, em = rle1_step(st, b)
                pos += len(em)
            for q in range(n):
                for p in range(q + 1, n):
                    if w[q] == w[p] and kappa_tag(sts[q], w[q]) == kappa_tag(sts[p], w[p]):
                        assert opos[q] < opos[p]
                        pos_pairs += 1

    # 4. Exact LF-pullback identity for S1, S2, S3 and interval bounds on all primitive binary words n=3..11
    lf_words = 0
    for n in range(3, 12):
        for rest in product((0, 1), repeat=n - 1):
            T = (0,) + rest
            if not is_primitive(T):
                continue
            d = cyclic_bwt_data(T)
            sa, bwt, f, fl, lf = d["sa"], d["bwt"], d["f"], d["fl"], d["lf"]
            rho = []
            for x in range(n):
                p = sa[x]
                m = 0
                while m < 3 and T[(p - m - 1) % n] == T[p]:
                    m += 1
                rho.append(m)
            S1 = {x for x in range(n) if bwt[x] == f[x]}
            lf_S1 = {lf[x] for x in S1}
            S2 = {fl[y] for y in (lf_S1 & S1)}
            S3 = {fl[y] for y in (lf_S1 & S2)}
            assert S1 == {x for x in range(n) if rho[x] >= 1}
            assert S2 == {x for x in range(n) if rho[x] >= 2}
            assert S3 == {x for x in range(n) if rho[x] >= 3}
            r = d["r"]
            assert len(intervals_from_set(S1)) <= r
            assert len(intervals_from_set(S2)) <= max(0, 2 * r - 1)
            assert len(intervals_from_set(S3)) <= max(0, 3 * r - 2)
            lf_words += 1

    # 5. End-to-end RLE1 refined-IET top-down acquisition of (q*(C, kappa), out_pos) + 13r+8zeta bound
    rng = random.Random(2026)
    rle_blocks = 0
    rle_aggregates = 0
    for _ in range(120):
        sig = rng.choice([2, 3, 4])
        raw = []
        while len(raw) < rng.randint(14, 42):
            sym = rng.randrange(sig)
            rlen = rng.choices([1, 2, 3, 4, 5, 6], weights=[35, 20, 15, 12, 10, 8])[0]
            raw.extend([sym] * rlen)
        enc = canonical_rle1_encode(raw)
        if not is_primitive(enc) or len(enc) < 8:
            continue
        d = cyclic_bwt_data(enc)
        n, sa, bwt, x0 = d["n"], d["sa"], d["bwt"], d["x0"]
        states, opos, outs = rle1_trace(enc)
        zeta = sum(1 for st in states if st[1] == 4)
        kappas_rank = [kappa_tag(states[sa[x]], enc[sa[x]]) for x in range(n)]
        runs_fk = 1 + sum(
            1 for x in range(1, n)
            if (d["f"][x], kappas_rank[x]) != (d["f"][x - 1], kappas_rank[x - 1])
        )
        assert runs_fk <= 13 * d["r"] + 8 * zeta

        count_ranks = {x for x in range(n) if states[sa[x]][1] == 4}
        for L in (2, 4):
            if L >= n:
                continue
            classes, cid = prefix_classes(d, L)
            extra_cuts = {x0, x0 + 1}
            b_classes = []
            for ci, (l, r) in enumerate(classes):
                if (l <= x0 <= r) or (len(set(bwt[l:r + 1])) >= 2) or any(x in count_ranks for x in range(l, r + 1)):
                    b_classes.append((ci, l, r))
                    extra_cuts.add(l)
                    extra_cuts.add(r + 1)
            for x in range(1, n):
                if kappas_rank[x] != kappas_rank[x - 1]:
                    extra_cuts.add(x)
            for x in count_ranks:
                extra_cuts.add(x)
                extra_cuts.add(x + 1)

            root, nodes, _ = rauzy_contract_fl(d, extra_cuts=extra_cuts)
            leaf_out_len = {}
            x0_leaf = None
            for _, t in enumerate(nodes):
                if t[0] == "leaf":
                    idx, a, w = t[1], t[2], t[3]
                    if a == x0 and w == 1:
                        x0_leaf = idx
                    ol0 = len(outs[sa[a]])
                    for y in range(a, a + w):
                        assert kappas_rank[y] == kappas_rank[a] and len(outs[sa[y]]) == ol0
                    leaf_out_len[idx] = ol0
            assert x0_leaf is not None

            lf_res = compute_first_offsets(root, nodes, x0_leaf, leaf_out_len=leaf_out_len)
            best = {}
            for _, (lo, hi, fe, fo) in lf_res.items():
                exp_enc = min(sa[y] for y in range(lo, hi + 1))
                assert fe == exp_enc and fo == opos[exp_enc]
                ci = cid[lo]
                l_c, r_c = classes[ci]
                if l_c <= lo and hi <= r_c:
                    key = (ci, kappas_rank[lo])
                    if key not in best or fe < best[key][0]:
                        best[key] = (fe, fo)
            for ci, l, r in b_classes:
                oracle = {}
                for y in range(l, r + 1):
                    k = kappas_rank[y]
                    p = sa[y]
                    if k not in oracle or p < oracle[k]:
                        oracle[k] = p
                for k, exp_p in oracle.items():
                    got_p, got_out = best[(ci, k)]
                    assert got_p == exp_p and got_out == opos[exp_p]
                    rle_aggregates += 1
        rle_blocks += 1

    print(f"[PASS] RLE1 certificate theorems & acquisition: kappa_c minimality (L=1..5), all 3 canonical obstructions, "
          f"{pos_pairs} positive-offset pairs, {lf_words} LF-pullback words, {rle_blocks} RLE1 blocks "
          f"({rle_aggregates} (C, kappa) aggregates exact).")


def check_repetitive_comparison():
    f1, f2 = (0,), (0, 1)
    for _ in range(10):
        f1, f2 = f2, f2 + f1
    keys = [b'{"id":', b',"type":"item","val":', b',"tag":"', b'"}']
    tags = [b"alpha", b"beta", b"gamma", b"delta"]
    json_like = tuple(b"".join(
        keys[0] + str(100 + (i % 7)).encode() + keys[1] + str(i % 5).encode() + keys[2] + tags[i % 4] + keys[3]
        for i in range(40)
    ))
    rng = random.Random(7)
    base = [rng.randrange(8) for _ in range(60)]
    mut = []
    for i in range(12):
        block = list(base)
        block[(i * 7) % 60] = (block[(i * 7) % 60] + 1) % 8
        block[(i * 13 + 3) % 60] = (block[(i * 13 + 3) % 60] + 2) % 8
        mut.extend(block)
    mut_stream = tuple(mut)

    rows = []
    for name, text, L in [
        ("Fib-233", f2, 8),
        ("JSON-like", json_like, 8),
        ("JSON-like", json_like, 16),
        ("Mutated-copies", mut_stream, 8),
        ("Mutated-copies", mut_stream, 16),
    ]:
        if not is_primitive(text):
            text = text + (255,)
        d = cyclic_bwt_data(text)
        n, sa, bwt, x0 = d["n"], d["sa"], d["bwt"], d["x0"]
        classes, cid = prefix_classes(d, L)
        b_classes = [
            (ci, l, r) for ci, (l, r) in enumerate(classes)
            if (l <= x0 <= r) or (len(set(bwt[l:r + 1])) >= 2)
        ]
        extra_cuts = {x0, x0 + 1}
        for _, l, r in b_classes:
            extra_cuts.add(l)
            extra_cuts.add(r + 1)
        _, nodes0, p0 = rauzy_contract_fl(d, extra_cuts=(x0, x0 + 1))
        root1, nodes1, p1 = rauzy_contract_fl(d, extra_cuts=extra_cuts)
        x0_leaf = [t[1] for t in nodes1 if t[0] == "leaf" and t[2] == x0 and t[3] == 1][0]
        lf = compute_first_offsets(root1, nodes1, x0_leaf)
        for _, (lo, hi, fe, _) in lf.items():
            assert fe == min(sa[y] for y in range(lo, hi + 1))

        qstar = [min(sa[y] for y in range(l, r + 1)) for l, r in classes]
        acts = [
            p for p in range(1, n - L + 1)
            if qstar[cid[d["isa"][p]]] < p and not (qstar[cid[d["isa"][p - 1]]] < p - 1)
        ]
        miss_re = 0
        miss_k = {1: 0, 2: 0, 4: 0}
        for p in acts:
            x = d["isa"][p]
            l, r = classes[cid[x]]
            if min((sa[y] for y in range(l, r + 1) if y in d["run_ends"] or y == x0), default=n) >= p:
                miss_re += 1
            for k in (1, 2, 4):
                if min(sa[y] for y in range(max(l, x - k), min(r, x + k) + 1)) >= p:
                    miss_k[k] += 1
        rows.append((name, n, d["r"], L, len(b_classes), p0, p1, len(nodes0), len(nodes1), len(acts), miss_re, miss_k))
    print("[PASS] Repetitive benchmark acquisition comparison (0 misses for q*(C) across all rows):")
    for name, n, r, L, bc, p0, p1, g0, g1, na, mre, mk in rows:
        print(f"  {name:14s} n={n:4d} r={r:3d} L={L:2d} |C_L^d|={bc:2d} pieces {p0}->{p1} ({p1/p0:.2f}x) "
              f"g {g0}->{g1} ({g1/g0:.2f}x) acts={na:2d} miss_RE={mre} miss_k1={mk[1]} miss_k2={mk[2]} miss_k4={mk[4]}")


if __name__ == "__main__":
    check_encoded_theorems_and_witnesses()
    check_parametric_k_local_and_runend_obstruction()
    check_seam_rotated_encoded_acquisition()
    check_rle1_theorems_and_acquisition()
    check_repetitive_comparison()
    print("\nALL CHECKS PASSED.")
