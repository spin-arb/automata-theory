#!/usr/bin/env python3
"""Independent verification suite for investigation:
composition-and-summaries--unknown-entry-interval-summary.

Standard library only; deterministic. Runs checks C1-C6 frozen in INVESTIGATION.md:
  C1: General (q, k, v) run-length escape transducer streaming minimisation
      (byte and length, valid-only / streaming-error / total, plus block-atomic obstruction).
  C2: Exact algebraic BFS closure of interval state-change monoids M_byte(q, k)
      and M_len(q, k), homomorphism M_byte -> M_len, exact closed-form counts,
      and mutual independence of state vs length summaries.
  C3: General (q, k, v) weighted output-length interval summary normal form,
      constant-time composition, associativity, rank-2 counter lower bound
      (including merged valid exit), and constant-v collapse to 1 counter.
  C4: General linear-time SCC-potential pair-cycle criterion & constructive
      witness/exact-bound checker applied to T_{q, k, v} across unrestricted,
      valid-exit, and same-exit regimes.
  C5: Necessity counterexamples (unreachable cycle, non-co-reachable cycle,
      zero-weight nontrivial cycle, unbounded difference with 1 non-uniform counter).
  C6: Cross-check fuzzing of 500 random Z-weighted automata against Bellman-Ford
      and bounded-length brute-force enumeration.
"""

from collections import deque
from itertools import product
from random import Random


# ---------------------------------------------------------------------------
# 1. General (q, k, v) run-length escape transducer T_{q, k, v}
# ---------------------------------------------------------------------------

def make_rle_byte_automaton(q, k, v):
    """Build eager byte-output transducer T_{q, k, v}.

    States: 0 = idle (bot), and (c, j) for c in 0..q-1, j in 1..k.
    Pending (counting-exit) states are (c, k).
    """
    states = [None] + [(c, j) for c in range(q) for j in range(1, k + 1)]
    idx = {s: i for i, s in enumerate(states)}
    delta = []
    out_bytes = []
    out_len = []
    for s in states:
        row_d = []
        row_b = []
        row_l = []
        for a in range(q):
            if s is None:
                ns = (a, 1)
                b_out = (a,)
                l_out = 1
            else:
                c, j = s
                if j == k:
                    ns = None
                    b_out = (c,) * v[a]
                    l_out = v[a]
                elif a == c:
                    ns = (c, j + 1)
                    b_out = (a,)
                    l_out = 1
                else:
                    ns = (a, 1)
                    b_out = (a,)
                    l_out = 1
            row_d.append(idx[ns])
            row_b.append(b_out)
            row_l.append(l_out)
        delta.append(row_d)
        out_bytes.append(row_b)
        out_len.append(row_l)
    valid = {i for i, s in enumerate(states) if not (s is not None and s[1] == k)}
    counting_exit = {i for i, s in enumerate(states) if s is not None and s[1] == k}
    return states, idx, delta, out_bytes, out_len, valid, counting_exit


def make_rle_len_automaton(q, k, v):
    """Build merged-pending length automaton Q_len of size (k-1)q + 2.

    States: 0 = idle (bot), 1 = P (pending), and (c, j) for c in 0..q-1, j in 1..k-1.
    """
    states = [None, "P"] + [(c, j) for c in range(q) for j in range(1, k)]
    idx = {s: i for i, s in enumerate(states)}
    delta = []
    weight = []
    for s in states:
        row_d = []
        row_w = []
        for a in range(q):
            if s == "P":
                ns = None
                w = v[a]
            elif s is None:
                ns = "P" if k == 1 else (a, 1)
                w = 1
            else:
                c, j = s
                if a == c:
                    ns = "P" if j + 1 == k else (c, j + 1)
                else:
                    ns = (a, 1)
                w = 1
            row_d.append(idx[ns])
            row_w.append(w)
        delta.append(row_d)
        weight.append(row_w)
    valid = {i for i, s in enumerate(states) if s != "P"}
    counting_exit = {idx["P"]}
    return states, idx, delta, weight, valid, counting_exit


# ---------------------------------------------------------------------------
# 2. Independent exact minimisation of subsequential transducers (C1)
# ---------------------------------------------------------------------------

def lcp_of_list(strings):
    """Longest common prefix of a nonempty list of tuples."""
    pref = strings[0]
    for s in strings[1:]:
        m = min(len(pref), len(s))
        i = 0
        while i < m and pref[i] == s[i]:
            i += 1
        pref = pref[:i]
        if not pref:
            return ()
    return pref


def minimal_subsequential_byte_states(q, k, v, mode="valid-only"):
    """Compute exact minimal subsequential transducer state count for T_{q, k, v} bytes.

    Uses Choffrut's canonical normalisation (pulling forward longest common prefixes
    of all accepted continuations from each state) followed by Moore partition refinement.
    """
    states, idx, delta, out_bytes, _, valid, _ = make_rle_byte_automaton(q, k, v)
    n = len(states)
    # Every state in T_{q, k, v} is reachable from 0 and co-reachable to valid (for q>=2).
    if mode == "valid-only":
        # Compute h(s) = LCP of all valid continuations from s by fixed-point iteration.
        # Since every valid state accepts epsilon with output (), h(s) = () for s in valid.
        # For s not in valid (pending (c, k)), every valid continuation begins with a in A,
        # emitting out_bytes[s][a] + h(delta[s][a]) = c^{v[a]} + ().
        # General exact fixed point:
        h = [() if s in valid else None for s in range(n)]
        while True:
            changed = False
            for s in range(n):
                cands = []
                if s in valid:
                    cands.append(())
                for a in range(q):
                    t = delta[s][a]
                    if h[t] is not None:
                        cands.append(out_bytes[s][a] + h[t])
                new_h = lcp_of_list(cands)
                if h[s] != new_h:
                    h[s] = new_h
                    changed = True
            if not changed:
                break
        # Normalised transition outputs: norm_out[s][a] = h[s]^{-1} (out_bytes[s][a] + h[delta[s][a]])
        norm_out = []
        for s in range(n):
            row = []
            for a in range(q):
                full = out_bytes[s][a] + h[delta[s][a]]
                assert full[:len(h[s])] == h[s]
                row.append(full[len(h[s]):])
            norm_out.append(row)
        final_tag = [() if s in valid else None for s in range(n)]
    elif mode == "streaming-error":
        # Every state accepts epsilon with terminal tag ("OK",) if valid else ("UNFINISHED",).
        # Because epsilon produces empty byte output in every state, h(s) = () for all s.
        norm_out = out_bytes
        final_tag = [("OK",) if s in valid else ("UNFINISHED",) for s in range(n)]
    else:
        raise ValueError(mode)

    # Moore partition refinement on (final_tag[s], norm_out[s], delta[s])
    part = {s: (final_tag[s], tuple(norm_out[s])) for s in range(n)}
    while True:
        new_part = {
            s: (part[s], tuple(part[delta[s][a]] for a in range(q)))
            for s in range(n)
        }
        classes = {sig: i for i, sig in enumerate(sorted(set(new_part.values()), key=str))}
        mapped = {s: classes[sig] for s, sig in new_part.items()}
        if len(set(mapped.values())) == len(set(part.values())):
            return len(set(mapped.values())), mapped
        part = mapped


def minimal_subsequential_len_states(q, k, v, mode="valid-only"):
    """Compute exact minimal subsequential transducer state count for T_{q, k, v} lengths.

    Additive Choffrut normalisation: pull forward h(s) = min_{valid u} L(s, u) onto
    incoming transitions, then run Moore partition refinement.
    """
    states, idx, delta, weight, valid, _ = make_rle_len_automaton(q, k, v)
    n = len(states)
    if mode == "valid-only":
        # h(s) = min length over valid continuations from s; 0 for s in valid.
        h = [0 if s in valid else None for s in range(n)]
        while True:
            changed = False
            for s in range(n):
                cands = []
                if s in valid:
                    cands.append(0)
                for a in range(q):
                    t = delta[s][a]
                    if h[t] is not None:
                        cands.append(weight[s][a] + h[t])
                new_h = min(cands)
                if h[s] != new_h:
                    h[s] = new_h
                    changed = True
            if not changed:
                break
        norm_w = [[weight[s][a] + h[delta[s][a]] - h[s] for a in range(q)] for s in range(n)]
        final_tag = [0 if s in valid else None for s in range(n)]
    elif mode == "streaming-error":
        # Epsilon accepted everywhere with tag OK / UNFINISHED; h(s) = 0.
        norm_w = weight
        final_tag = ["OK" if s in valid else "UNFINISHED" for s in range(n)]
    elif mode == "total":
        # Every state valid with final length 0; h(s) = 0 everywhere (since weights >= 0).
        norm_w = weight
        final_tag = [0 for _ in range(n)]
    else:
        raise ValueError(mode)

    part = {s: (final_tag[s], tuple(norm_w[s])) for s in range(n)}
    while True:
        new_part = {
            s: (part[s], tuple(part[delta[s][a]] for a in range(q)))
            for s in range(n)
        }
        classes = {sig: i for i, sig in enumerate(sorted(set(new_part.values()), key=str))}
        mapped = {s: classes[sig] for s, sig in new_part.items()}
        if len(set(mapped.values())) == len(set(part.values())):
            return len(set(mapped.values())), mapped
        part = mapped


def check_c1():
    lines = ["=== C1: Minimal streaming states of T_{q, k, v} ==="]
    # 1. Standard v(c) = c across (q, k)
    for q, k in [(2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3), (4, 4), (5, 4)]:
        v = tuple(range(q))
        b_val, _ = minimal_subsequential_byte_states(q, k, v, "valid-only")
        b_str, _ = minimal_subsequential_byte_states(q, k, v, "streaming-error")
        l_val, _ = minimal_subsequential_len_states(q, k, v, "valid-only")
        l_str, _ = minimal_subsequential_len_states(q, k, v, "streaming-error")
        l_tot, _ = minimal_subsequential_len_states(q, k, v, "total")
        assert b_val == k * q + 1, (q, k, b_val)
        assert b_str == k * q + 1, (q, k, b_str)
        assert l_val == (k - 1) * q + 2, (q, k, l_val)
        assert l_str == (k - 1) * q + 2, (q, k, l_str)
        assert l_tot == (k - 1) * q + 2, (q, k, l_tot)
        lines.append(
            f"  q={q} k={k} v={v}: byte(valid/stream)={b_val}/{b_str} (kq+1={k*q+1}), "
            f"len(valid/stream/total)={l_val}/{l_str}/{l_tot} ((k-1)q+2={(k-1)*q+2})"
        )

    # 2. Constant v boundary cases (reveals sharp hypotheses!)
    for q, k in [(2, 4), (3, 4), (3, 3)]:
        for m0 in (0, 1, 2):
            v = (m0,) * q
            b_val, _ = minimal_subsequential_byte_states(q, k, v, "valid-only")
            b_str, _ = minimal_subsequential_byte_states(q, k, v, "streaming-error")
            l_val, _ = minimal_subsequential_len_states(q, k, v, "valid-only")
            l_tot, _ = minimal_subsequential_len_states(q, k, v, "total")
            exp_b_val = (k - 1) * q + 2
            exp_b_str = (k - 1) * q + 2 if m0 == 0 else k * q + 1
            exp_l_val = (k - 1) * q + 2
            exp_l_tot = 1 if m0 == 1 else (k - 1) * q + 2
            assert b_val == exp_b_val, (q, k, m0, b_val, exp_b_val)
            assert b_str == exp_b_str, (q, k, m0, b_str, exp_b_str)
            assert l_val == exp_l_val, (q, k, m0, l_val, exp_l_val)
            assert l_tot == exp_l_tot, (q, k, m0, l_tot, exp_l_tot)
            lines.append(
                f"  const v={m0} (q={q}, k={k}): byte(valid/stream)={b_val}/{b_str}, "
                f"len(valid/total)={l_val}/{l_tot}"
            )

    # 3. Verify explicit separating words from the general proof on Q_len for q=4, k=4
    q, k, v = 4, 4, (0, 1, 2, 3)
    states, idx, delta, weight, valid, _ = make_rle_len_automaton(q, k, v)
    def run_len_state(s, w):
        tot = 0
        for a in w:
            tot += weight[s][a]
            s = delta[s][a]
        return s, tot

    # Separate every pair of distinct states in Q_len by domain (valid-only) and by total length (x=0, v[0]=0!=1)
    pairs_checked = 0
    for i in range(len(states)):
        for j in range(i + 1, len(states)):
            si, sj = states[i], states[j]
            # Constructive witness word from proof
            if si == "P" or sj == "P":
                w_dom = ()
                w_tot = (0,)
            elif si is None:
                c, m = sj
                w_dom = (c,) * (k - m)
                w_tot = w_dom + (0,)
            elif sj is None:
                c, m = si
                w_dom = (c,) * (k - m)
                w_tot = w_dom + (0,)
            else:
                c1, m1 = si
                c2, m2 = sj
                if m1 >= m2:
                    w_dom = (c1,) * (k - m1)
                else:
                    w_dom = (c2,) * (k - m2)
                w_tot = w_dom + (0,)
            ei, _ = run_len_state(i, w_dom)
            ej, _ = run_len_state(j, w_dom)
            assert (ei in valid) != (ej in valid), (si, sj, w_dom, ei, ej)
            _, li = run_len_state(i, w_tot)
            _, lj = run_len_state(j, w_tot)
            assert li != lj, (si, sj, w_tot, li, lj)
            pairs_checked += 1
    lines.append(f"  General proof separating words verified on all {pairs_checked} pairs for (q=4, k=4)")

    # 4. Block-atomic refusal obstruction witness: prefixes (0, 1)^n
    states_b, _, delta_b, out_b, _, valid_b, _ = make_rle_byte_automaton(2, 4, (0, 1))
    def run_byte(w):
        s = 0
        out = []
        for a in w:
            out.extend(out_b[s][a])
            s = delta_b[s][a]
        return s in valid_b, tuple(out)
    # For each prefix p_n = (0, 1)^n, continuation () is valid with output p_n, while (0, 0, 0, 0) is invalid
    # (refused as a whole -> empty/refusal output), so prefixes share no guaranteed common prefix across
    # valid vs invalid continuations and have pairwise distinct residuals.
    seen_res = set()
    for n_rep in range(1, 9):
        pref = (0, 1) * n_rep
        ok_eps, out_eps = run_byte(pref)
        ok_bad, _ = run_byte(pref + (0, 0, 0, 0))
        assert ok_eps and out_eps == pref and not ok_bad
        seen_res.add(out_eps)
    assert len(seen_res) == 8
    lines.append("  Block-atomic refusal obstruction verified on (01)^n for n=1..8 (8 distinct residuals)")
    return lines


# ---------------------------------------------------------------------------
# 3. Exact algebraic BFS closure of interval state-change monoids (C2)
# ---------------------------------------------------------------------------

def closure_transition_monoid(delta):
    """Exact BFS closure of the transformation monoid generated by delta columns."""
    n = len(delta)
    q = len(delta[0])
    gens = [tuple(delta[s][a] for s in range(n)) for a in range(q)]
    ident = tuple(range(n))
    # Map transformation -> shortest generating word
    monoid = {ident: ()}
    queue = deque([ident])
    while queue:
        f = queue.popleft()
        w = monoid[f]
        for a, g in enumerate(gens):
            fg = tuple(g[f[s]] for s in range(n))
            if fg not in monoid:
                monoid[fg] = w + (a,)
                queue.append(fg)
    return monoid


def check_c2():
    lines = ["=== C2: Exact closed interval state-change monoids M_byte(q, k) and M_len(q, k) ==="]
    for q, k in [(2, 2), (2, 3), (2, 4), (3, 2), (3, 3), (3, 4), (4, 2), (4, 3), (4, 4), (5, 2)]:
        v = tuple(range(q))
        states_b, idx_b, delta_b, _, _, _, _ = make_rle_byte_automaton(q, k, v)
        states_l, idx_l, delta_l, _, _, _ = make_rle_len_automaton(q, k, v)
        M_b = closure_transition_monoid(delta_b)
        M_l = closure_transition_monoid(delta_l)

        # Check projection homomorphism pi: Q_byte -> Q_len induces surjective monoid hom M_byte -> M_len
        proj = [idx_l["P"] if (s is not None and s[1] == k) else idx_l[s] for s in states_b]
        # Verify every f in M_byte descends well-definedly to Q_len on nonempty words (and on id)
        projected = set()
        for f in M_b:
            img_map = {}
            for sb, tb in enumerate(f):
                sl = proj[sb]
                tl = proj[tb]
                if sl in img_map:
                    assert img_map[sl] == tl, "projection not congruence"
                img_map[sl] = tl
            f_l = tuple(img_map[sl] for sl in range(len(states_l)))
            assert f_l in M_l
            projected.add(f_l)
        assert projected == set(M_l.keys()), "projection not surjective"

        # Classify elements of M_len and M_byte by image size
        def image_hist(M):
            hist = {}
            for f in M:
                sz = len(set(f))
                hist[sz] = hist.get(sz, 0) + 1
            return dict(sorted(hist.items()))

        # Check closed-form formulas!
        # Let's count exact elements of M_byte(q, k) and M_len(q, k) for q >= 2, k >= 2:
        # In M_byte:
        #   - 1 identity (image size kq+1)
        #   - (k+1)q single-run maps b^m (m=1..k+1), each has image size k+1 (phases 0..k of b)
        #   - kq+1 constant maps (synchronised break words -> every state in Q_byte)
        #   - rank-2 (non-synchronised break) maps: determined by (exceptional input class e*, ordered adjacent distinct pair (A, B))
        #     How many distinct exceptional input classes e* exist?
        #       * r = 0 (m = 0 mod k+1): e* = {all P(c)} (1 class, independent of b!)
        #       * 1 <= r <= k-1: e* = {(b, k-r)} ((k-1)q classes!)
        #       * r = k: e* = {bot} U {(c, j) : c != b, 1 <= j < k} (q classes!)
        #       Total distinct e* classes = k*q + 1!
        #     How many ordered distinct adjacent pairs (A, B) exist in Q_byte?
        #       For each letter e in A, its (k+1)-cycle has k+1 unordered adjacent pairs -> 2(k+1) ordered pairs,
        #       total 2(k+1)q ordered pairs!
        #     WAIT: are ALL (kq+1) * 2(k+1)q combinations reachable? Let's compare against exact BFS!
        n_e_classes = k * q + 1
        adj_pairs_byte = 2 * (k + 1) * q
        # In M_len:
        #   - 1 identity
        #   - (k+1)q single-run maps
        #   - (k-1)q + 2 constant maps
        #   - ordered adjacent pairs in Q_len: for each letter e, (bot, (e,1)), ((e,1),(e,2)), ..., ((e,k-1), P)
        #     gives k unordered pairs per letter -> 2kq ordered pairs, PLUS the single shared pair (P, bot) and (bot, P) -> 2kq + 2!
        #     WAIT: for e != e', (P(e), bot) and (P(e'), bot) COLLAPSE to (P, bot) in Q_len!
        adj_pairs_len = 2 * k * q + 2

        formula_b = 1 + (k + 1) * q + (k * q + 1) + n_e_classes * adj_pairs_byte
        formula_l = 1 + (k + 1) * q + ((k - 1) * q + 2) + n_e_classes * adj_pairs_len

        hb = image_hist(M_b)
        hl = image_hist(M_l)
        max_len_b = max(len(w) for w in M_b.values())
        max_len_l = max(len(w) for w in M_l.values())

        assert len(M_b) == formula_b, (q, k, len(M_b), formula_b, hb)
        assert len(M_l) == formula_l, (q, k, len(M_l), formula_l, hl)

        # Count idempotents and verify exact Green's-relation decomposition on M_byte and M_len
        def green_summary(M):
            elems = list(M.keys())
            id_of = {f: i for i, f in enumerate(elems)}
            N = len(elems)
            # Build left/right principal ideals via multiplication table for small monoids (N <= 800)
            def mul(f, g):
                return tuple(g[f[s]] for s in range(len(f)))
            # Since M is finite, D = J. Compute R-classes (right ideals), L-classes (left ideals), J-classes (two-sided ideals)
            # Efficiently: for finite transformation monoids, compute reachable sets under right-generators (R) and left-generators (L)!
            gens = [f for f, w in M.items() if len(w) == 1]
            # R-graph: edge f -> f*g for g in gens; R-classes are SCCs of R-graph!
            adj_R = {i: [(a, id_of[mul(elems[i], g)]) for a, g in enumerate(gens)] for i in range(N)}
            adj_L = {i: [(a, id_of[mul(g, elems[i])]) for a, g in enumerate(gens)] for i in range(N)}
            adj_J = {i: adj_R[i] + adj_L[i] for i in range(N)}
            R_sccs = tarjan_scc(range(N), adj_R)
            L_sccs = tarjan_scc(range(N), adj_L)
            J_sccs = tarjan_scc(range(N), adj_J)
            idems = {i for i, f in enumerate(elems) if mul(f, f) == f}
            # Classify J-classes by (rank, size, num_R, num_L, num_idems, regular)
            R_id = {x: cid for cid, c in enumerate(R_sccs) for x in c}
            L_id = {x: cid for cid, c in enumerate(L_sccs) for x in c}
            j_info = []
            for comp in J_sccs:
                ranks = {len(set(elems[x])) for x in comp}
                assert len(ranks) == 1
                rk = next(iter(ranks))
                nR = len({R_id[x] for x in comp})
                nL = len({L_id[x] for x in comp})
                nI = sum(1 for x in comp if x in idems)
                # Regular iff every R-class and L-class in comp has an idempotent (in finite semigroups, iff comp has at least one idempotent)
                is_reg = nI > 0
                assert is_reg, "expected all J-classes regular"
                j_info.append((rk, len(comp), nR, nL, nI))
            j_info.sort(reverse=True)
            return len(idems), j_info

        idems_b, j_b = green_summary(M_b)
        idems_l, j_l = green_summary(M_l)
        # Verify exact Green's-class structure theorem for q >= 2, k >= 2:
        # An H-class (e*, {A, B}) in the rank-2 J-class has an idempotent iff |{A, B} \cap e*| == 1:
        #   - M_byte: 2q + 2(k-1)q + 2q^2 = 2q(q + k) rank-2 idempotents; total 2q^2 + (3k + 1)q + 2.
        #   - M_len:  (q + 1) + 2(k-1)q + q(q + 1) = q^2 + 2kq + 1 rank-2 idempotents; total q^2 + 3kq + 4.
        r2_idems_b = 2 * q * (q + k)
        r2_idems_l = q * q + 2 * k * q + 1
        assert idems_b == 2 * q * q + (3 * k + 1) * q + 2
        assert idems_l == q * q + 3 * k * q + 4
        exp_j_b = (
            [(k * q + 1, 1, 1, 1, 1)]
            + [(k + 1, k + 1, 1, 1, 1)] * q
            + [(2, (k * q + 1) * 2 * (k + 1) * q, k * q + 1, (k + 1) * q, r2_idems_b)]
            + [(1, k * q + 1, 1, k * q + 1, k * q + 1)]
        )
        exp_j_l = (
            [((k - 1) * q + 2, 1, 1, 1, 1)]
            + [(k + 1, k + 1, 1, 1, 1)] * q
            + [(2, (k * q + 1) * (2 * k * q + 2), k * q + 1, k * q + 1, r2_idems_l)]
            + [(1, (k - 1) * q + 2, 1, (k - 1) * q + 2, (k - 1) * q + 2)]
        )
        assert j_b == exp_j_b, (q, k, j_b, exp_j_b)
        assert j_l == exp_j_l, (q, k, j_l, exp_j_l)

        lines.append(
            f"  q={q} k={k}: |M_byte|={len(M_b)} (formula={formula_b}, max_w={max_len_b}, idems={idems_b}, r2_idems={r2_idems_b}); "
            f"|M_len|={len(M_l)} (formula={formula_l}, max_w={max_len_l}, idems={idems_l}, r2_idems={r2_idems_l})"
        )

    # Verify mutual independence of state map and output-length map on q=2, k=4, v=(0,1):
    # 1. Same state map, different non-constant length difference: w1 = (0, 1, 0), w2 = (0, 0, 1, 0)
    states_b, _, delta_b, _, out_l_b, _, _ = make_rle_byte_automaton(2, 4, (0, 1))
    def eval_all(w):
        exits, lens = [], []
        for s0 in range(len(states_b)):
            s, tot = s0, 0
            for a in w:
                tot += out_l_b[s][a]
                s = delta_b[s][a]
            exits.append(s)
            lens.append(tot)
        return tuple(exits), tuple(lens)
    e1, l1 = eval_all((0, 1, 0))
    e2, l2 = eval_all((0, 0, 1, 0))
    assert e1 == e2 and len(set(e1)) == 1  # both constant -> (0, 1)
    diffs = tuple(b - a for a, b in zip(l1, l2))
    assert len(set(diffs)) > 1  # not a global constant!
    # 2. Constant length across all entering states, non-synchronising state map: w = (1,)^n
    for n_rep in (1, 2, 5, 11):
        ec, lc = eval_all((1,) * n_rep)
        assert len(set(ec)) == 5 and len(set(lc)) == 1
    lines.append(
        f"  Mutual independence verified (q=2,k=4): 010 vs 0010 share constant exit {states_b[e1[0]]} "
        f"with non-constant length diffs {diffs}; 1^n has constant length n yet 5 distinct exits."
    )
    # Regression for q=256, k=4 table specialization (second-reader check):
    q256, k4 = 256, 4
    m_byte_256 = 2 * k4 * (k4 + 1) * q256 * q256 + (4 * k4 + 3) * q256 + 2
    m_len_256 = 2 * k4 * k4 * q256 * q256 + 6 * k4 * q256 + 5
    assert m_byte_256 == 2_626_306 and m_len_256 == 2_103_301
    lines.append(f"  Table specialization (q=256, k=4): |M_byte|={m_byte_256}, |M_len|={m_len_256}")
    return lines


# ---------------------------------------------------------------------------
# 4. General (q, k, v) weighted output-length interval summary normal form (C3)
# ---------------------------------------------------------------------------

def step_len_byte(s, a, k, v):
    """Direct step on canonical (byte, phase) state (None for idle, (c, 1..k))."""
    if s is not None and s[1] == k:
        return None, v[a]
    if s is not None and s[0] == a:
        return (a, s[1] + 1), 1
    return (a, 1), 1


def eval_case(w, case_i, k, v):
    """Evaluate word w from entering case i in 0..k relative to b = w[0]."""
    b = w[0]
    s = None if case_i == 0 else (b, case_i)
    tot = 0
    for a in w:
        s, dw = step_len_byte(s, a, k, v)
        tot += dw
    return s, tot


def nf_of_word(w, k, v):
    """Closed-form interval normal form for nonempty word w under T_{q, k, v}.

    Returns:
      ("run", b, m_mod, m) if w = b^m
      ("break", b, m_mod, A, B, N, D) if w = b^m d tail (d != b)
    where for case i in 0..k:
      if run:
        exit_i = None if (i + m) % (k+1) == 0 else (b, (i + m) % (k+1))
        L_i    = m + (v[b] - 1) * ((m + i) // (k + 1))
      if break:
        i_star = (k - m) % (k + 1)
        exit_i = B if i == i_star else A
        eps_i  = (v[b] - 1) if (m_mod + i >= k + 1) else 0
        L_i    = N + eps_i + (D if i == i_star else 0)
    """
    b = w[0]
    m = 0
    while m < len(w) and w[m] == b:
        m += 1
    p = k + 1
    r = m % p
    if m == len(w):
        return ("run", b, r, m)
    d = w[m]
    tail = w[m + 1:]
    # Track A starts at (d, 1), track B starts at None
    sA, lA = (d, 1), 0
    sB, lB = None, 0
    for a in tail:
        sA, dwA = step_len_byte(sA, a, k, v)
        lA += dwA
        sB, dwB = step_len_byte(sB, a, k, v)
        lB += dwB
    N = m + (v[b] - 1) * (m // p) + 1 + lA
    D = (v[d] - 1) + lB - lA
    return ("break", b, r, sA, sB, N, D)


def nf_eval_at_state(nf, s, k, v):
    """Evaluate a normal form at an arbitrary entering state s (None or (c, 1..k))."""
    p = k + 1
    if nf[0] == "run":
        _, b, _, m = nf
        if s is not None and s[1] == k:
            i = k
        elif s is not None and s[0] == b:
            i = s[1]
        else:
            i = 0
        ph = (i + m) % p
        ex = None if ph == 0 else (b, ph)
        ln = m + (v[b] - 1) * ((m + i) // p)
        return ex, ln
    else:
        _, b, r, A, B, N, D = nf
        if s is not None and s[1] == k:
            i = k
        elif s is not None and s[0] == b:
            i = s[1]
        else:
            i = 0
        i_star = (k - r) % p
        ex = B if i == i_star else A
        eps = (v[b] - 1) if (r + i >= p) else 0
        ln = N + eps + (D if i == i_star else 0)
        return ex, ln


def nf_compose(nf1, nf2, k, v):
    """Constant-time associative composition of two interval normal forms."""
    p = k + 1
    if nf1[0] == "run":
        _, b1, r1, m1 = nf1
        if nf2[0] == "run":
            _, b2, r2, m2 = nf2
            if b1 == b2:
                m = m1 + m2
                return ("run", b1, m % p, m)
            else:
                # Break occurs at first letter b2 of nf2!
                # Track A enters nf2 at case 0 (state None); Track B enters nf2 at case k (state (b1, k))
                A, lA = nf_eval_at_state(nf2, None, k, v)
                B, lB = nf_eval_at_state(nf2, (b1, k), k, v)
                # For i != i*, entering b2 at phase != k gives case 0 of nf2.
                # Base length for i=0 on b1^m1 is m1 + (v[b1]-1)*(m1//p).
                N = m1 + (v[b1] - 1) * (m1 // p) + lA
                D = lB - lA
                return ("break", b1, r1, A, B, N, D)
        else:
            _, b2, r2, A2, B2, N2, D2 = nf2
            if b1 == b2:
                # Extending the head run of b1 by m1 before the break in nf2!
                # Evaluate case 0 of nf1 -> phase r1 of b1, then nf2
                q1 = m1 // p
                r_tot = (r1 + r2) % p
                # Wait: compute exact N and D via case 0 and i_star!
                # Actually even simpler: on b1^m1 followed by nf2 = b1^m2 d tail:
                # m_tot = m1 + m2. For case 0:
                # L_0(b1^{m1+m2} d tail) = (m1 + (v[b1]-1)*q1) + L_{r1}(nf2)!
                #Wait: if r1 == i_star_2 = (k - r2) % p, then case 0 hits B2, NOT A2!
                # So check directly via nf_eval_at_state on case 0 and case i_star_tot!
                # For any i != i_star_tot = (k - r_tot) % p, phase after b1^{m1} is (i + r1) % p != i_star_2,
                # so it lands in A2; for i == i_star_tot it lands in B2!
                # Base N_tot is defined by L_0 = N_tot + 0 + D_tot * [0 == i_star_tot].
                # Let's compute L_0 directly:
                i_star_tot = (k - r_tot) % p
                # Pick any i0 != i_star_tot to recover N_tot cleanly:
                # Wait: N_tot = m_tot + (v[b1]-1)*(m_tot // p) + 1 + lA_2
                # Notice m_tot // p = (m1 // p) + (m2 // p) + (1 if r1 + r2 >= p else 0)
                # And N2 = m2 + (v[b1]-1)*(m2 // p) + 1 + lA_2!
                # Therefore:
                N_tot = N2 + m1 + (v[b1] - 1) * (q1 + (1 if r1 + r2 >= p else 0))
                return ("break", b1, r_tot, A2, B2, N_tot, D2)
            else:
                # b1 != b2: break happens at boundary between nf1 and nf2
                A, lA = nf_eval_at_state(nf2, None, k, v)
                B, lB = nf_eval_at_state(nf2, (b1, k), k, v)
                N = m1 + (v[b1] - 1) * (m1 // p) + lA
                D = lB - lA
                return ("break", b1, r1, A, B, N, D)
    else:
        _, b1, r1, A1, B1, N1, D1 = nf1
        A_new, lA = nf_eval_at_state(nf2, A1, k, v)
        B_new, lB = nf_eval_at_state(nf2, B1, k, v)
        return ("break", b1, r1, A_new, B_new, N1 + lA, D1 + lB - lA)


def check_c3():
    lines = ["=== C3: Weighted output-length interval summary & counter-rank dichotomy ==="]
    # 1. Exhaustive normal form + composition check on (q=2,k=4,L<=9), (q=3,k=4,L<=6), (q=2,k=3,L<=9)
    for q, k, max_L, v in [
        (2, 4, 9, (0, 1)),
        (3, 4, 6, (0, 1, 2)),
        (2, 3, 9, (0, 3)),
        (3, 3, 6, (2, 2, 2)),
    ]:
        words_checked = 0
        splits_checked = 0
        for L in range(1, max_L + 1):
            for w in product(range(q), repeat=L):
                nf = nf_of_word(w, k, v)
                # Compare against direct simulation for all k+1 cases
                for i in range(k + 1):
                    ex_dir, ln_dir = eval_case(w, i, k, v)
                    s0 = None if i == 0 else (w[0], i)
                    ex_nf, ln_nf = nf_eval_at_state(nf, s0, k, v)
                    assert (ex_dir, ln_dir) == (ex_nf, ln_nf), (w, i, nf, ex_dir, ln_dir, ex_nf, ln_nf)
                words_checked += 1
                # Check all splits for L <= min(max_L, 7)
                if L <= 7:
                    for cut in range(1, L):
                        comp = nf_compose(nf_of_word(w[:cut], k, v), nf_of_word(w[cut:], k, v), k, v)
                        assert comp == nf, (w, cut, comp, nf)
                        splits_checked += 1
        lines.append(
            f"  q={q} k={k} v={v}: {words_checked} words & {splits_checked} splits match closed-form nf & composition"
        )

    # 2. Random associativity & arbitrary non-negative v check (including byte-range values)
    rng = Random(20261209)
    v_rand = tuple(rng.randint(0, 255) for _ in range(8))
    assoc_checked = 0
    for _ in range(10000):
        u = tuple(rng.randrange(8) for _ in range(rng.randint(1, 10)))
        w = tuple(rng.randrange(8) for _ in range(rng.randint(1, 10)))
        z = tuple(rng.randrange(8) for _ in range(rng.randint(1, 10)))
        nfu, nfw, nfz = nf_of_word(u, 4, v_rand), nf_of_word(w, 4, v_rand), nf_of_word(z, 4, v_rand)
        lhs = nf_compose(nf_compose(nfu, nfw, 4, v_rand), nfz, 4, v_rand)
        rhs = nf_compose(nfu, nf_compose(nfw, nfz, 4, v_rand), 4, v_rand)
        direct = nf_of_word(u + w + z, 4, v_rand)
        assert lhs == rhs == direct
        assoc_checked += 1
    lines.append(f"  Random associativity (q=8, k=4, random v in 0..255): {assoc_checked} triples exact")

    # 3. Rank-2 witness family for |im v| >= 2, INCLUDING merged valid exit (appending b)
    for k in (2, 3, 4, 5):
        v = (0, 2, 7)
        b, d = 0, 2  # v[b]=0 != v[d]=7
        # w(x, y) = b d (d^{k-1} b^k d)^x (d^{k+1})^y
        # Base and merged-exit w_merged(x, y) = w(x, y) + (b,)
        for suffix_name, suf in [("unmerged", ()), ("merged-valid-exit", (b,))]:
            exits_ref = None
            vecs = {}
            for x in range(5):
                for y in range(5):
                    w = (b, d) + ((d,) * (k - 1) + (b,) * k + (d,)) * x + ((d,) * (k + 1)) * y + suf
                    res = [eval_case(w, i, k, v) for i in range(k + 1)]
                    ex = tuple(r[0] for r in res)
                    lv = tuple(r[1] for r in res)
                    if exits_ref is None:
                        exits_ref = ex
                    assert ex == exits_ref, (k, suffix_name, x, y, ex, exits_ref)
                    if suffix_name == "merged-valid-exit":
                        assert len(set(ex)) == 1 and ex[0] == (b, 1)
                    vecs[(x, y)] = lv
            L0 = vecs[(0, 0)]
            W1 = tuple(a - c for a, c in zip(vecs[(1, 0)], L0))
            W2 = tuple(a - c for a, c in zip(vecs[(0, 1)], L0))
            # Check exact linearity L(x, y) = L0 + x*W1 + y*W2
            for x in range(5):
                for y in range(5):
                    exp = tuple(L0[i] + x * W1[i] + y * W2[i] for i in range(k + 1))
                    assert vecs[(x, y)] == exp
            # Check W1, W2 are linearly independent (not proportional)
            # Specifically W2 is constant (k + v[d]) across all entries, while W1 differs on i* = k-1
            i_star = k - 1
            assert len(set(W2)) == 1 and W2[0] == k + v[d]
            assert W1[i_star] - W1[0] == v[d] - v[b] != 0
            assert W1[0] == (2 * k - 1) + v[b]
        lines.append(
            f"  Rank-2 witness verified for k={k} (v[b]={v[b]}, v[d]={v[d]}): "
            f"W1 base={(2*k-1)+v[b]} + ({v[d]-v[b]})*e_{k-1}, W2={k+v[d]}*1 (both unmerged and merged exit (b,1))"
        )
    return lines


# ---------------------------------------------------------------------------
# 5. General linear-time SCC-potential pair-cycle criterion & checker (C4-C6)
# ---------------------------------------------------------------------------

def tarjan_scc(nodes, adj):
    """Iterative Tarjan's SCC algorithm returning list of SCCs in reverse topological order."""
    index = {}
    lowlink = {}
    on_stack = set()
    stack = []
    sccs = []
    next_idx = 0

    for root in nodes:
        if root in index:
            continue
        call_stack = [(root, 0)]
        index[root] = lowlink[root] = next_idx
        next_idx += 1
        stack.append(root)
        on_stack.add(root)
        while call_stack:
            u, ei = call_stack[-1]
            edges = adj[u]
            if ei < len(edges):
                call_stack[-1] = (u, ei + 1)
                v = edges[ei][1]
                if v not in index:
                    index[v] = lowlink[v] = next_idx
                    next_idx += 1
                    stack.append(v)
                    on_stack.add(v)
                    call_stack.append((v, 0))
                elif v in on_stack:
                    if index[v] < lowlink[u]:
                        lowlink[u] = index[v]
            else:
                call_stack.pop()
                if call_stack:
                    parent = call_stack[-1][0]
                    if lowlink[u] < lowlink[parent]:
                        lowlink[parent] = lowlink[u]
                if lowlink[u] == index[u]:
                    comp = []
                    while True:
                        w = stack.pop()
                        on_stack.remove(w)
                        comp.append(w)
                        if w == u:
                            break
                    sccs.append(comp)
    return sccs


def decompose_nonzero_simple_cycle(start, path_edges):
    """Given a closed walk (list of (a, dw, next_node)) from start to start with nonzero total weight,
    extract a simple directed cycle with nonzero total weight."""
    # Vertices visited: v_0 = start, v_1, ..., v_m = start
    nodes = [start] + [e[2] for e in path_edges]
    assert nodes[0] == nodes[-1]
    edges = list(path_edges)
    while True:
        pos = {}
        found_inner = False
        for i, v in enumerate(nodes[:-1]):
            if v in pos:
                j = pos[v]
                # Inner cycle from j to i
                inner = edges[j:i]
                w_in = sum(e[1] for e in inner)
                if w_in != 0:
                    return nodes[j], inner
                # Remove zero-weight inner cycle and continue
                nodes = nodes[:j] + nodes[i:]
                edges = edges[:j] + edges[i:]
                found_inner = True
                break
            pos[v] = i
        if not found_inner:
            assert sum(e[1] for e in edges) != 0
            return nodes[0], edges


def analyse_hypothetical_differences(delta, weight, R, F_pairs, counting_exit_states=None):
    """Exact linear-time SCC-potential criterion for hypothetical output-length differences.

    Parameters
    ----------
    delta : list[list[int]]
        Transition table delta[q][a] for deterministic finite automaton.
    weight : list[list[int]]
        Integer transition weight table weight[q][a] in Z.
    R : iterable[int]
        Admissible entering states (e.g., reachable states from q0).
    F_pairs : set[tuple[int, int]]
        Admissible exit state pairs (e.g., QxQ, FxF, or diagonal {(q, q) : q in F}).
    counting_exit_states : set[int] | None
        Optional subset of states flagged as counting-exit states for witness annotation.

    Returns
    -------
    dict with:
      - status: "empty" | "unbounded" | "bounded"
      - If "unbounded":
          entry_pair (p, p'), prefix alpha, cycle_pair (s, t), cycle_word u,
          cycle_delta_weight dW != 0, suffix beta, asymmetric_steps (list of indices in u),
          counting_exit_steps (list of indices in u where one side is in counting_exit_states).
      - If "bounded":
          exact_bound B*, achieving_entry (p, p'), achieving_word u*, potentials (SCC count).
    """
    n = len(delta)
    k_alpha = len(delta[0])
    R_set = sorted(set(R))
    start_pairs = [(p, q) for p in R_set for q in R_set]

    # 1. Forward BFS from R x R to get reachable pairs and shortest reaching prefixes
    reach_prev = {x: None for x in start_pairs}  # x -> (prev_x, letter) or None
    q_fwd = deque(start_pairs)
    while q_fwd:
        s, t = q_fwd.popleft()
        for a in range(k_alpha):
            nxt = (delta[s][a], delta[t][a])
            if nxt not in reach_prev:
                reach_prev[nxt] = ((s, t), a)
                q_fwd.append(nxt)

    # 2. Backward BFS from F_pairs restricted to reach_prev to get co-reachable pairs and exit suffixes
    rev_adj = {x: [] for x in reach_prev}
    for s, t in reach_prev:
        for a in range(k_alpha):
            nxt = (delta[s][a], delta[t][a])
            rev_adj[nxt].append(((s, t), a))

    exit_next = {}  # x -> (letter, next_x) or None if x in F_pairs
    q_bwd = deque()
    for x in reach_prev:
        if x in F_pairs:
            exit_next[x] = None
            q_bwd.append(x)
    while q_bwd:
        y = q_bwd.popleft()
        for x, a in rev_adj[y]:
            if x not in exit_next:
                exit_next[x] = (a, y)
                q_bwd.append(x)

    P = sorted(exit_next.keys())
    if not P:
        return {"status": "empty", "P_size": 0}
    P_set = set(P)

    # Build induced directed weighted graph G_{R, F} on P
    adj = {x: [] for x in P}
    for s, t in P:
        for a in range(k_alpha):
            nxt = (delta[s][a], delta[t][a])
            if nxt in P_set:
                dw = weight[s][a] - weight[t][a]
                adj[(s, t)].append((a, nxt, dw))

    # 3. Tarjan SCCs (returned in reverse topological order)
    sccs = tarjan_scc(P, adj)
    scc_id = {}
    for cid, comp in enumerate(sccs):
        for x in comp:
            scc_id[x] = cid

    # 4. Within each SCC, compute spanning-tree potential pi and check conservativity
    pi = {}
    for cid, comp in enumerate(sccs):
        comp_set = set(comp)
        root = comp[0]
        pi[root] = 0
        tree_parent = {root: None}  # x -> (parent, a, dw)
        q_scc = deque([root])
        while q_scc:
            u = q_scc.popleft()
            for a, v, dw in adj[u]:
                if v in comp_set and v not in pi:
                    pi[v] = pi[u] + dw
                    tree_parent[v] = (u, a, dw)
                    q_scc.append(v)

        # Check every intra-SCC edge (u, v) for pi[v] - pi[u] == dw
        for u in comp:
            for a, v, dw in adj[u]:
                if v in comp_set and pi[v] - pi[u] != dw:
                    # Constructive nonzero cycle!
                    # Find a path from v back to root inside comp_set via BFS
                    b_prev = {v: None}
                    qb = deque([v])
                    while qb and root not in b_prev:
                        cur = qb.popleft()
                        for ea, enxt, edw in adj[cur]:
                            if enxt in comp_set and enxt not in b_prev:
                                b_prev[enxt] = (cur, ea, edw)
                                qb.append(enxt)
                    assert root in b_prev
                    # Reconstruct tree path root -> x
                    def tree_path(x):
                        seq = []
                        cur = x
                        while tree_parent[cur] is not None:
                            par, ea, edw = tree_parent[cur]
                            seq.append((ea, edw, cur))
                            cur = par
                        seq.reverse()
                        return seq
                    # Reconstruct path v -> root
                    back_path = []
                    cur = root
                    while b_prev[cur] is not None:
                        par, ea, edw = b_prev[cur]
                        back_path.append((ea, edw, cur))
                        cur = par
                    back_path.reverse()

                    walk1 = tree_path(v) + back_path
                    walk2 = tree_path(u) + [(a, dw, v)] + back_path
                    w1 = sum(e[1] for e in walk1)
                    w2 = sum(e[1] for e in walk2)
                    assert w2 - w1 == pi[u] + dw - pi[v] != 0
                    chosen = walk2 if w2 != 0 else walk1
                    cyc_start, cyc_edges = decompose_nonzero_simple_cycle(root, chosen)
                    cyc_word = tuple(e[0] for e in cyc_edges)
                    cyc_dw = sum(e[1] for e in cyc_edges)

                    # Reconstruct reaching prefix alpha from R x R to cyc_start
                    alpha_rev = []
                    cur = cyc_start
                    while reach_prev[cur] is not None:
                        par, ea = reach_prev[cur]
                        alpha_rev.append(ea)
                        cur = par
                    entry_pair = cur
                    alpha = tuple(reversed(alpha_rev))

                    # Reconstruct exit suffix beta from cyc_start to F_pairs
                    beta = []
                    cur = cyc_start
                    while exit_next[cur] is not None:
                        ea, nxt = exit_next[cur]
                        beta.append(ea)
                        cur = nxt
                    beta = tuple(beta)

                    # Annotate asymmetric weight steps and counting-exit steps along cycle
                    asym_steps = []
                    ce_steps = []
                    cur_s, cur_t = cyc_start
                    for idx_step, ea in enumerate(cyc_word):
                        if weight[cur_s][ea] != weight[cur_t][ea]:
                            asym_steps.append(idx_step)
                        if counting_exit_states is not None:
                            if (cur_s in counting_exit_states) != (cur_t in counting_exit_states):
                                ce_steps.append(idx_step)
                        cur_s, cur_t = delta[cur_s][ea], delta[cur_t][ea]

                    return {
                        "status": "unbounded",
                        "P_size": len(P),
                        "entry_pair": entry_pair,
                        "prefix": alpha,
                        "cycle_pair": cyc_start,
                        "cycle_word": cyc_word,
                        "cycle_delta_weight": cyc_dw,
                        "suffix": beta,
                        "asymmetric_steps": asym_steps,
                        "counting_exit_steps": ce_steps,
                    }

    # 5. All SCCs are conservative! Compute exact supremum B* via condensation DAG DP
    # sccs are in reverse topological order, so iterate reversed(sccs) for topological order.
    D_scc = {}       # cid -> max (-pi[x0] + sum reduced cross-SCC weights)
    D_choice = {}    # cid -> ("start", x0) or ("cross", prev_cid, u_in_prev, a, v_in_cid)
    start_in_P = [x for x in start_pairs if x in P_set]
    for x0 in start_in_P:
        cid = scc_id[x0]
        val = -pi[x0]
        if cid not in D_scc or val > D_scc[cid]:
            D_scc[cid] = val
            D_choice[cid] = ("start", x0)

    for cid in reversed(range(len(sccs))):
        if cid not in D_scc:
            continue
        for u in sccs[cid]:
            for a, v, dw in adj[u]:
                vcid = scc_id[v]
                if vcid != cid:
                    cand = D_scc[cid] + dw + pi[u] - pi[v]
                    if vcid not in D_scc or cand > D_scc[vcid]:
                        D_scc[vcid] = cand
                        D_choice[vcid] = ("cross", cid, u, a, v)

    # Exact maximum over y in P \cap F_pairs
    best_val = None
    best_y = None
    for y in P:
        if y in F_pairs:
            cid = scc_id[y]
            if cid in D_scc:
                val = D_scc[cid] + pi[y]
                if best_val is None or val > best_val:
                    best_val = val
                    best_y = y

    # Reconstruct an achieving word u* from best_y
    def intra_scc_path(src, dst, cid):
        if src == dst:
            return ()
        comp_set = set(sccs[cid])
        prev = {src: None}
        q_p = deque([src])
        while q_p and dst not in prev:
            cur = q_p.popleft()
            for a, nxt, _ in adj[cur]:
                if nxt in comp_set and nxt not in prev:
                    prev[nxt] = (cur, a)
                    q_p.append(nxt)
        seq = []
        cur = dst
        while prev[cur] is not None:
            par, a = prev[cur]
            seq.append(a)
            cur = par
        seq.reverse()
        return tuple(seq)

    word_chunks = []
    cur_y = best_y
    cur_cid = scc_id[cur_y]
    while True:
        ch = D_choice[cur_cid]
        if ch[0] == "start":
            x0 = ch[1]
            word_chunks.append(intra_scc_path(x0, cur_y, cur_cid))
            entry_star = x0
            break
        else:
            _, prev_cid, u_prev, a_edge, v_in_cur = ch
            word_chunks.append(intra_scc_path(v_in_cur, cur_y, cur_cid))
            word_chunks.append((a_edge,))
            cur_y = u_prev
            cur_cid = prev_cid
    word_chunks.reverse()
    u_star = sum(word_chunks, ())

    return {
        "status": "bounded",
        "P_size": len(P),
        "scc_count": len(sccs),
        "exact_bound": best_val,
        "achieving_entry": entry_star,
        "achieving_word": u_star,
    }


def run_automaton(delta, weight, s, w):
    tot = 0
    for a in w:
        tot += weight[s][a]
        s = delta[s][a]
    return s, tot


def verify_analysis_result(delta, weight, R, F_pairs, res):
    """Independently verify any witness or achieving word returned by analyse_hypothetical_differences."""
    if res["status"] == "unbounded":
        p, q = res["entry_pair"]
        assert p in R and q in R
        alpha, u, beta = res["prefix"], res["cycle_word"], res["suffix"]
        dW = res["cycle_delta_weight"]
        assert dW != 0
        # Verify cycle endpoints
        s0, _ = run_automaton(delta, weight, p, alpha)
        t0, _ = run_automaton(delta, weight, q, alpha)
        assert (s0, t0) == res["cycle_pair"]
        s1, wu_s = run_automaton(delta, weight, s0, u)
        t1, wu_t = run_automaton(delta, weight, t0, u)
        assert (s1, t1) == (s0, t0) and wu_s - wu_t == dW
        # Verify linear drift on alpha + u^n + beta for n = 0..5
        base_diff = None
        for n_rep in range(6):
            w_n = alpha + u * n_rep + beta
            es, ls = run_automaton(delta, weight, p, w_n)
            et, lt = run_automaton(delta, weight, q, w_n)
            assert (es, et) in F_pairs
            diff = ls - lt
            if base_diff is None:
                base_diff = diff
            assert diff == base_diff + n_rep * dW
    elif res["status"] == "bounded":
        p, q = res["achieving_entry"]
        assert p in R and q in R
        u_star = res["achieving_word"]
        es, ls = run_automaton(delta, weight, p, u_star)
        et, lt = run_automaton(delta, weight, q, u_star)
        assert (es, et) in F_pairs
        assert ls - lt == res["exact_bound"]


def bellman_ford_has_positive_cycle(delta, weight, R, F_pairs):
    """Independent Bellman-Ford check on the (R x R)-reachable, F_pairs-co-reachable pair graph."""
    k_alpha = len(delta[0])
    start_pairs = [(p, q) for p in R for q in R]
    reach = set(start_pairs)
    qd = deque(start_pairs)
    while qd:
        s, t = qd.popleft()
        for a in range(k_alpha):
            nxt = (delta[s][a], delta[t][a])
            if nxt not in reach:
                reach.add(nxt)
                qd.append(nxt)
    rev = {x: [] for x in reach}
    for s, t in reach:
        for a in range(k_alpha):
            rev[(delta[s][a], delta[t][a])].append((s, t))
    P = {x for x in reach if x in F_pairs}
    qb = deque(P)
    while qb:
        y = qb.popleft()
        for x in rev[y]:
            if x not in P:
                P.add(x)
                qb.append(x)
    if not P:
        return "empty", None
    edges = []
    for s, t in P:
        for a in range(k_alpha):
            nxt = (delta[s][a], delta[t][a])
            if nxt in P:
                edges.append(((s, t), nxt, weight[s][a] - weight[t][a]))
    # Bellman-Ford for positive cycles (detects any nonzero cycle when graph is swap-symmetric;
    # run BOTH +dw and -dw to handle asymmetric F_pairs as well!)
    for sign in (1, -1):
        dist = {x: 0 for x in P}
        for _ in range(len(P) - 1):
            changed = False
            for u, v, dw in edges:
                if dist[u] + sign * dw > dist[v]:
                    dist[v] = dist[u] + sign * dw
                    changed = True
            if not changed:
                break
        for u, v, dw in edges:
            if dist[u] + sign * dw > dist[v]:
                return "unbounded", None
    # Exact max from R x R to F_pairs by relaxation (no positive cycles exist)
    NEG_INF = -10**18
    dist = {x: (0 if x in start_pairs else NEG_INF) for x in P}
    for _ in range(len(P) - 1):
        changed = False
        for u, v, dw in edges:
            if dist[u] != NEG_INF and dist[u] + dw > dist[v]:
                dist[v] = dist[u] + dw
                changed = True
        if not changed:
            break
    best = max(dist[y] for y in P if y in F_pairs)
    return "bounded", best


def check_c4():
    lines = ["=== C4: Pair-cycle criterion on T_{q, k, v} (unrestricted, valid-exit, same-exit) ==="]
    # 1. Non-constant v (|im v| >= 2): unbounded in ALL three exit regimes
    for q, k, v in [(2, 4, (0, 1)), (3, 4, (0, 1, 2)), (4, 4, (0, 1, 2, 3)), (2, 3, (0, 2)), (2, 2, (1, 5))]:
        states, _, delta, weight, valid, ce = make_rle_len_automaton(q, k, v)
        n = len(states)
        R = list(range(n))  # all states reachable from idle
        regimes = [
            ("unrestricted", {(i, j) for i in range(n) for j in range(n)}),
            ("valid-exit", {(i, j) for i in valid for j in valid}),
            ("same-valid-exit", {(i, i) for i in valid}),
        ]
        summary_parts = []
        for name, Fp in regimes:
            res = analyse_hypothetical_differences(delta, weight, R, Fp, counting_exit_states=ce)
            verify_analysis_result(delta, weight, R, Fp, res)
            assert res["status"] == "unbounded", (q, k, v, name, res)
            # Every asymmetric step in T_{q, k, v} must be a counting-exit step!
            assert set(res["asymmetric_steps"]).issubset(set(res["counting_exit_steps"]))
            bf_status, _ = bellman_ford_has_positive_cycle(delta, weight, R, Fp)
            assert bf_status == "unbounded"
            summary_parts.append(
                f"{name}:u={''.join(map(str,res['cycle_word']))}(dW={res['cycle_delta_weight']},ce={res['counting_exit_steps']})"
            )
        lines.append(f"  non-const q={q} k={k} v={v}: " + "; ".join(summary_parts))

    # 2. Constant v (|im v| == 1): BOUNDED in ALL three exit regimes! Discover & verify exact B*!
    for q, k, m0 in [(2, 4, 0), (2, 4, 1), (2, 4, 2), (2, 4, 5), (3, 4, 0), (3, 4, 3), (3, 3, 4), (2, 2, 7)]:
        v = (m0,) * q
        states, _, delta, weight, valid, ce = make_rle_len_automaton(q, k, v)
        n = len(states)
        R = list(range(n))
        regimes = [
            ("unrestricted", {(i, j) for i in range(n) for j in range(n)}),
            ("valid-exit", {(i, j) for i in valid for j in valid}),
            ("same-valid-exit", {(i, i) for i in valid}),
        ]
        bounds = {}
        for name, Fp in regimes:
            res = analyse_hypothetical_differences(delta, weight, R, Fp, counting_exit_states=ce)
            verify_analysis_result(delta, weight, R, Fp, res)
            assert res["status"] == "bounded", (q, k, m0, name, res)
            bf_status, bf_best = bellman_ford_has_positive_cycle(delta, weight, R, Fp)
            assert bf_status == "bounded" and bf_best == res["exact_bound"]
            bounds[name] = (res["exact_bound"], res["achieving_word"])
        # Expected exact bound for constant v = m0:
        # Check analytically: |m0 - 1|! Let's assert and print exact values!
        exp_unr = abs(m0 - 1)
        assert bounds["unrestricted"][0] == exp_unr, (q, k, m0, bounds)
        assert bounds["valid-exit"][0] == exp_unr, (q, k, m0, bounds)
        assert bounds["same-valid-exit"][0] == exp_unr, (q, k, m0, bounds)
        lines.append(
            f"  const q={q} k={k} v={m0}: BOUNDED exact B*={exp_unr} in all 3 regimes "
            f"(same-exit witness={''.join(map(str, bounds['same-valid-exit'][1]))})"
        )
    return lines


def check_c5():
    lines = ["=== C5: Necessity counterexamples (reachability, co-reachability, zero-weight cycle, 1-counter drift) ==="]

    # (i) Unreachable nonzero pair-cycle:
    # States {0, 1} reachable from R={0, 1} with weight 1 everywhere;
    # States {2, 3} unreachable from R with weights 2 and 1 on self-loops.
    delta_i = [[0, 1], [1, 0], [2, 2], [3, 3]]
    weight_i = [[1, 1], [1, 1], [2, 2], [1, 1]]
    Fp_all = {(a, b) for a in range(4) for b in range(4)}
    res_all = analyse_hypothetical_differences(delta_i, weight_i, [0, 1, 2, 3], Fp_all)
    res_R = analyse_hypothetical_differences(delta_i, weight_i, [0, 1], Fp_all)
    verify_analysis_result(delta_i, weight_i, [0, 1, 2, 3], Fp_all, res_all)
    verify_analysis_result(delta_i, weight_i, [0, 1], Fp_all, res_R)
    assert res_all["status"] == "unbounded" and res_R["status"] == "bounded" and res_R["exact_bound"] == 0
    lines.append("  (i) Unreachable nonzero cycle: all-states=unbounded, reachable R={0,1}=bounded (B*=0)")

    # (ii) Reachable but non-co-reachable (trapped) nonzero pair-cycle:
    # From R={0, 1}: on letter 0 both enter valid sink 2 (weight 1 each);
    # on letter 1 they stay in {0, 1} with weights 2 vs 1 (drifting cycle),
    # EXCEPT once they take letter 1? Wait: make a trapped pair {2, 3} entered on letter 1!
    # State 0 --1--> 2 (trap, weight 2 loop), State 1 --1--> 3 (trap, weight 1 loop),
    # State 0,1 --0--> 4 (valid exit sink, weight 1). Valid exits F={0, 1, 4}.
    delta_ii = [
        [4, 2],  # 0
        [4, 3],  # 1
        [2, 2],  # 2 (trap, invalid)
        [3, 3],  # 3 (trap, invalid)
        [4, 4],  # 4 (valid sink)
    ]
    weight_ii = [
        [1, 1],
        [1, 1],
        [2, 2],
        [1, 1],
        [1, 1],
    ]
    Fp_unr = {(a, b) for a in range(5) for b in range(5)}
    Fp_val = {(a, b) for a in (0, 1, 4) for b in (0, 1, 4)}
    res_unr = analyse_hypothetical_differences(delta_ii, weight_ii, [0, 1], Fp_unr)
    res_val = analyse_hypothetical_differences(delta_ii, weight_ii, [0, 1], Fp_val)
    verify_analysis_result(delta_ii, weight_ii, [0, 1], Fp_unr, res_unr)
    verify_analysis_result(delta_ii, weight_ii, [0, 1], Fp_val, res_val)
    assert res_unr["status"] == "unbounded" and res_val["status"] == "bounded" and res_val["exact_bound"] == 0
    lines.append("  (ii) Trapped nonzero cycle: unrestricted=unbounded, valid-exit F={0,1,4}=bounded (B*=0)")

    # (iii) Zero-weight nontrivial cycle with exact positive bound B* = 3:
    # 2-state swap automaton: 0 --a(w=4)--> 1, 1 --a(w=1)--> 0.
    # Pair (0, 1) cycles (0, 1) --(+3)--> (1, 0) --(-3)--> (0, 1), total weight 0, exact B* = 3!
    delta_iii = [[1], [0]]
    weight_iii = [[4], [1]]
    Fp_iii = {(a, b) for a in range(2) for b in range(2)}
    res_iii = analyse_hypothetical_differences(delta_iii, weight_iii, [0, 1], Fp_iii)
    verify_analysis_result(delta_iii, weight_iii, [0, 1], Fp_iii, res_iii)
    assert res_iii["status"] == "bounded" and res_iii["exact_bound"] == 3 and res_iii["achieving_word"] == (0,)
    lines.append(f"  (iii) Zero-weight nontrivial cycle: bounded, exact B*={res_iii['exact_bound']} achieved on u*={res_iii['achieving_word']}")

    # (iv) Unbounded hypothetical difference yet 1 non-uniform counter suffices (rank = 1):
    # State 0 loops with weight 2 on all letters; state 1 loops with weight 1 on all letters.
    # For every word u, (W(0, u), W(1, u)) = |u| * (2, 1): 1 integer counter |u| suffices,
    # even though |W(0, u) - W(1, u)| = |u| is unbounded!
    delta_iv = [[0, 0], [1, 1]]
    weight_iv = [[2, 2], [1, 1]]
    Fp_iv = {(a, b) for a in range(2) for b in range(2)}
    res_iv = analyse_hypothetical_differences(delta_iv, weight_iv, [0, 1], Fp_iv)
    verify_analysis_result(delta_iv, weight_iv, [0, 1], Fp_iv, res_iv)
    assert res_iv["status"] == "unbounded" and res_iv["cycle_delta_weight"] == 1
    # Check 1-counter rank-1 linear formula on all words up to length 6
    for L in range(7):
        for w in product((0, 1), repeat=L):
            _, l0 = run_automaton(delta_iv, weight_iv, 0, w)
            _, l1 = run_automaton(delta_iv, weight_iv, 1, w)
            assert (l0, l1) == (2 * L, L)
    lines.append("  (iv) Unbounded spread with rank-1 counter: pair-cycle dW=1 (unbounded spread), yet L(u)=|u|*(2,1) (1 counter)")

    # (v) Swap-symmetry necessity for signed B* vs unsigned sup |W(p, u) - W(p', u)| (second-reader regression):
    # State 0 loops with weight 1, state 1 loops with weight 2, asymmetric F_pairs = {(0, 1)}.
    # Only pair (0, 1) is co-reachable with self-loop dW = -1 < 0: unsigned spread is unbounded,
    # while signed B*(R, {(0, 1)}) = sup_{n>=0} (-n) = 0 < infinity.
    delta_v = [[0], [1]]
    weight_v = [[1], [2]]
    Fp_asym = {(0, 1)}
    res_v = analyse_hypothetical_differences(delta_v, weight_v, [0, 1], Fp_asym)
    verify_analysis_result(delta_v, weight_v, [0, 1], Fp_asym, res_v)
    assert res_v["status"] == "unbounded" and res_v["cycle_delta_weight"] == -1
    signed_vals = [run_automaton(delta_v, weight_v, 0, (0,) * n)[1] - run_automaton(delta_v, weight_v, 1, (0,) * n)[1] for n in range(10)]
    assert max(signed_vals) == 0 and signed_vals[-1] == -9
    lines.append("  (v) Asymmetric F_pairs={(0,1)} negative-only cycle: dW=-1 (unsigned spread unbounded, signed B*=0)")
    return lines


def check_c6():
    lines = ["=== C6: Cross-check fuzzing on 500 seeded random Z-weighted automata ==="]
    rng = Random(2026120906)
    counts = {"empty": 0, "unbounded": 0, "bounded": 0}
    brute_checked = 0
    for trial in range(500):
        n = rng.randint(2, 6)
        k_alpha = rng.randint(2, 3)
        delta = [[rng.randrange(n) for _ in range(k_alpha)] for _ in range(n)]
        weight = [[rng.randint(-3, 5) for _ in range(k_alpha)] for _ in range(n)]
        # Pick reachable R from state 0
        R_set = {0}
        q_r = deque([0])
        while q_r:
            u = q_r.popleft()
            for a in range(k_alpha):
                if delta[u][a] not in R_set:
                    R_set.add(delta[u][a])
                    q_r.append(delta[u][a])
        R = sorted(R_set)
        # Rotate across unrestricted, random valid-exit subset, and same-exit diagonal
        mode = trial % 3
        if mode == 0:
            Fp = {(i, j) for i in range(n) for j in range(n)}
        elif mode == 1:
            F_sub = {s for s in range(n) if rng.random() < 0.7} or {0}
            Fp = {(i, j) for i in F_sub for j in F_sub}
        else:
            Fp = {(i, i) for i in range(n)}

        res = analyse_hypothetical_differences(delta, weight, R, Fp)
        verify_analysis_result(delta, weight, R, Fp, res)
        bf_status, bf_best = bellman_ford_has_positive_cycle(delta, weight, R, Fp)
        assert res["status"] == bf_status, (trial, res, bf_status)
        if res["status"] == "bounded":
            assert res["exact_bound"] == bf_best, (trial, res["exact_bound"], bf_best)
        counts[res["status"]] += 1

        # Also brute-force check all words up to length 5 on first 100 bounded small instances
        if res["status"] == "bounded" and k_alpha == 2 and brute_checked < 100:
            max_seen = -10**18
            for L in range(6):
                for w in product(range(k_alpha), repeat=L):
                    vals = [run_automaton(delta, weight, p, w) for p in R]
                    for (es, ls) in vals:
                        for (et, lt) in vals:
                            if (es, et) in Fp:
                                if ls - lt > max_seen:
                                    max_seen = ls - lt
            assert max_seen <= res["exact_bound"], (trial, max_seen, res["exact_bound"])
            brute_checked += 1

    lines.append(
        f"  500 random automata: 100% agreement between linear-time SCC algorithm and Bellman-Ford "
        f"(unbounded={counts['unbounded']}, bounded={counts['bounded']}, empty={counts['empty']}); "
        f"{brute_checked} bounded instances brute-force checked up to length 5."
    )
    return lines


def main():
    all_lines = []
    for fn in (check_c1, check_c2, check_c3, check_c4, check_c5, check_c6):
        all_lines.extend(fn())
    print("\n".join(all_lines))


if __name__ == "__main__":
    main()
