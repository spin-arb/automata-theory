"""Exhaustive and constructive verification suite for:
  transducers-and-sequential-functions--fl-rauzy-first-visit-rle1-cert

Verifies:
  C1. Wheeler backward search + FL (psi) endpoint-refined accelerated Rauzy
      first-visit (min,+) cocycle (both primary-shifted and unshifted primary-split
      variants), exact encoded-byte copy-discovery equivalence (overlap & ordinary)
      with explicit primary seam p <= n - L, and minimal wrapping false-positive witness.
  C2. Minimal obstructions: mono-run and left-maximal run-end (+ primary) insufficiencies,
      unrefined r-piece FL Rauzy false-positive obstruction, and grammar-boundary
      independence witnesses.
  C3. RLE1 output-byte certificate partial order (E_all_cuts < E_step&trans < {E_step, E_trans} < E_total
      with E_step || E_trans), closed-form minimal entry-state quotient characterization, interior-cut
      offset & state characterizations, decoded-coordinate safety laws (disjointness preservation,
      exact 5|L zero-count overlap separation under E_total vs unconditional strictness under
      E_step/E_trans), and non-wrapping canonical RLE1 non-convexity inside one forward prefix class.
  C4. RLE1 power-orbit bound <= 6 and exhaustive verification of the RLE1-state-annotated
      FL orbit-grammar product cocycle delivering (min_encoded_pos, exact_decoded_offset)
      and exact E_total / E_step / E_trans / E_step&trans / E_all_cuts copy queries on canonical blocks.
  C5. Head-to-head coverage and acquisition comparison against the k-local run-boundary
      neighbour sweep (22:25 rank-obstruction witness + exhaustive small primitive words).

Standard library only (Python 3.11+). Deterministic output.
"""
from collections import defaultdict
from itertools import groupby, product


# ---------------------------------------------------------------------------
# Core cyclic BWT, Wheeler backward search, and prefix-class primitives
# ---------------------------------------------------------------------------

def is_primitive(text: bytes) -> bool:
    n = len(text)
    return n > 0 and (text + text).find(text, 1) == n


def cyclic_sa(text: bytes):
    n = len(text)
    rots = [text[i:] + text[:i] for i in range(n)]
    sa = sorted(range(n), key=rots.__getitem__)
    isa = [0] * n
    for x, p in enumerate(sa):
        isa[p] = x
    sorted_rots = [rots[p] for p in sa]
    return sa, isa, sorted_rots


def bwt_and_psi(text: bytes, sa, isa):
    n = len(text)
    bwt = [text[(sa[x] - 1) % n] for x in range(n)]
    psi = [isa[(sa[x] + 1) % n] for x in range(n)]
    first = [text[sa[x]] for x in range(n)]
    return bwt, psi, first


def run_ends(bwt, primary_rank: int):
    n = len(bwt)
    ends = {0, n - 1, primary_rank}
    for x in range(1, n):
        if bwt[x] != bwt[x - 1]:
            ends.add(x - 1)
            ends.add(x)
    return ends


def prefix_classes(sorted_rots, L: int):
    n = len(sorted_rots)
    classes = []
    lo = 0
    for x in range(1, n):
        if sorted_rots[x][:L] != sorted_rots[x - 1][:L]:
            classes.append((lo, x - 1))
            lo = x
    classes.append((lo, n - 1))
    rank_to_cid = [0] * n
    for cid, (a, b) in enumerate(classes):
        for x in range(a, b + 1):
            rank_to_cid[x] = cid
    return classes, rank_to_cid


def backward_search_rlbwt(bwt, pattern: bytes):
    """Exact Wheeler backward search using ONLY the BWT column (no SA/LCP)."""
    n = len(bwt)
    counts = defaultdict(int)
    for c in bwt:
        counts[c] += 1
    c_start = {}
    acc = 0
    for c in sorted(counts):
        c_start[c] = acc
        acc += counts[c]
    lo, hi = 0, n - 1
    for c in reversed(pattern):
        if c not in c_start:
            return (1, 0)
        lo_r = sum(1 for i in range(lo) if bwt[i] == c)
        hi_r = sum(1 for i in range(hi + 1) if bwt[i] == c)
        if lo_r == hi_r:
            return (1, 0)
        lo = c_start[c] + lo_r
        hi = c_start[c] + hi_r - 1
    return (lo, hi)


# ---------------------------------------------------------------------------
# Accelerated Rauzy induction on FL (psi) -> Power-SLP & First-Visit Cocycle
# ---------------------------------------------------------------------------

def _run_accelerated_rauzy(shifted_psi, sorted_cuts):
    """Core right-to-left accelerated Rauzy induction on a single-cycle IET.

    Terminates at singleton {0} (coordinate 0 in shifted_psi).
    Returns (nodes, root_id, steps) where nodes are:
      ('leaf', piece_id, 1)
      ('cat', left_id, right_id, length)
      ('pow', child_id, exp, length)
    """
    n = len(shifted_psi)
    nodes = []

    class Piece:
        __slots__ = ("w", "node", "img")

        def __init__(self, w, node, img):
            self.w = w
            self.node = node
            self.img = img

    top = []
    for pid, u_start in enumerate(sorted_cuts):
        u_end = sorted_cuts[pid + 1] if pid + 1 < len(sorted_cuts) else n
        nid = len(nodes)
        nodes.append(("leaf", pid, 1))
        top.append(Piece(u_end - u_start, nid, shifted_psi[u_start]))

    bot = sorted(top, key=lambda p: p.img)
    domain_size = n

    def make_cat(a, b):
        nid = len(nodes)
        nodes.append(("cat", a, b, nodes[a][-1] + nodes[b][-1]))
        return nid

    def make_pow(a, exp):
        if exp == 1:
            return a
        nid = len(nodes)
        nodes.append(("pow", a, exp, nodes[a][-1] * exp))
        return nid

    steps = 0
    while domain_size > 1:
        a = top[-1]
        b = bot[-1]
        if a is b:
            raise RuntimeError("Self-loop: permutation is not a single cycle")
        if a.w > b.w:
            idx_a = bot.index(a)
            losers = bot[idx_a + 1:]
            sum_l = sum(p.w for p in losers)
            q = (a.w - 1) // sum_l
            if q >= 1:
                a_pow = make_pow(a.node, q)
                for p in losers:
                    p.node = make_cat(p.node, a_pow)
                a.w -= q * sum_l
                domain_size -= q * sum_l
            else:
                b.node = make_cat(b.node, a.node)
                a.w -= b.w
                domain_size -= b.w
                bot.pop()
                bot.insert(idx_a + 1, b)
            steps += 1
        elif b.w > a.w:
            idx_b = top.index(b)
            losers = top[idx_b + 1:]
            sum_l = sum(p.w for p in losers)
            q = (b.w - 1) // sum_l
            if q >= 1:
                b_pow = make_pow(b.node, q)
                for p in losers:
                    p.node = make_cat(b_pow, p.node)
                b.w -= q * sum_l
                domain_size -= q * sum_l
            else:
                a.node = make_cat(b.node, a.node)
                b.w -= a.w
                domain_size -= a.w
                top.pop()
                top.insert(idx_b + 1, a)
            steps += 1
        else:
            b.node = make_cat(b.node, a.node)
            domain_size -= a.w
            top.pop()
            bot.pop()
            bot[bot.index(a)] = b
            steps += 1

    assert len(top) == 1 and top[0].w == 1
    root_id = top[0].node
    assert nodes[root_id][-1] == n
    return nodes, root_id, steps


def fl_rauzy_primary_shifted(psi, primary_rank: int, extra_cuts=()):
    """Variant A (Primary-pinned): cyclically shift rank coordinates by -primary_rank mod n
    so coordinate 0 is primary_rank; cut at original rank 0 so every piece is contiguous in
    original rank order."""
    n = len(psi)
    shifted_psi = [(psi[(u + primary_rank) % n] - primary_rank) % n for u in range(n)]
    shifted_cuts = {0, (-primary_rank) % n}
    for x in range(1, n):
        if shifted_psi[x] != shifted_psi[x - 1] + 1:
            shifted_cuts.add(x)
    for c in extra_cuts:
        if 0 <= c < n:
            shifted_cuts.add((c - primary_rank) % n)
    sorted_cuts = sorted(shifted_cuts)

    piece_ranges = []
    for pid, u_start in enumerate(sorted_cuts):
        u_end = sorted_cuts[pid + 1] if pid + 1 < len(sorted_cuts) else n
        orig_lo = (u_start + primary_rank) % n
        orig_hi = (u_end - 1 + primary_rank) % n
        assert orig_lo <= orig_hi
        piece_ranges.append((orig_lo, orig_hi))

    nodes, root_id, steps = _run_accelerated_rauzy(shifted_psi, sorted_cuts)
    return nodes, root_id, piece_ranges, steps


def fl_rauzy_unshifted_primary_split(psi, primary_rank: int, extra_cuts=()):
    """Variant B (Unshifted + primary split): run Rauzy on unshifted FL (terminating at rank 0),
    isolating singleton {primary_rank}, locate primary offset d0 via one first-visit pass,
    and split the power-SLP root at d0 into suffix [d0..n) followed by prefix [0..d0)."""
    n = len(psi)
    cuts = {0, primary_rank}
    if primary_rank + 1 < n:
        cuts.add(primary_rank + 1)
    for x in range(1, n):
        if psi[x] != psi[x - 1] + 1:
            cuts.add(x)
    for c in extra_cuts:
        if 0 <= c < n:
            cuts.add(c)
    sorted_cuts = sorted(cuts)

    piece_ranges = []
    primary_pid = None
    for pid, start in enumerate(sorted_cuts):
        end = sorted_cuts[pid + 1] if pid + 1 < len(sorted_cuts) else n
        piece_ranges.append((start, end - 1))
        if start == primary_rank and end - 1 == primary_rank:
            primary_pid = pid
    assert primary_pid is not None

    nodes, raw_root, steps = _run_accelerated_rauzy(psi, sorted_cuts)
    raw_min = first_visit_min_sa(nodes, raw_root, len(piece_ranges))
    d0 = raw_min[primary_pid]

    if d0 == 0:
        return nodes, raw_root, piece_ranges, steps

    # Split power-SLP node nid into (prefix of length k, suffix of length len-k)
    def split_node(nid, k):
        length = nodes[nid][-1]
        assert 0 <= k <= length
        if k == 0:
            return None, nid
        if k == length:
            return nid, None
        rec = nodes[nid]
        if rec[0] == "cat":
            _, a, b, _ = rec
            la = nodes[a][-1]
            if k <= la:
                a_pre, a_suf = split_node(a, k)
                suf = b if a_suf is None else _cat(a_suf, b)
                return a_pre, suf
            b_pre, b_suf = split_node(b, k - la)
            pre = a if b_pre is None else _cat(a, b_pre)
            return pre, b_suf
        elif rec[0] == "pow":
            _, a, exp, _ = rec
            la = nodes[a][-1]
            q, rem = divmod(k, la)
            a_pre, a_suf = split_node(a, rem)
            pre_parts = []
            if q > 0:
                pre_parts.append(_pow(a, q))
            if a_pre is not None:
                pre_parts.append(a_pre)
            suf_parts = []
            if a_suf is not None:
                suf_parts.append(a_suf)
            rem_full = exp - q - (1 if rem > 0 else 0)
            if rem_full > 0:
                suf_parts.append(_pow(a, rem_full))
            return _cat_list(pre_parts), _cat_list(suf_parts)
        raise AssertionError("Cannot split leaf of length 1 at 0 < k < 1")

    def _cat(a, b):
        nid = len(nodes)
        nodes.append(("cat", a, b, nodes[a][-1] + nodes[b][-1]))
        return nid

    def _pow(a, exp):
        if exp == 1:
            return a
        nid = len(nodes)
        nodes.append(("pow", a, exp, nodes[a][-1] * exp))
        return nid

    def _cat_list(parts):
        if not parts:
            return None
        cur = parts[0]
        for nxt in parts[1:]:
            cur = _cat(cur, nxt)
        return cur

    pre, suf = split_node(raw_root, d0)
    assert pre is not None and suf is not None
    rotated_root = _cat(suf, pre)
    assert nodes[rotated_root][-1] == n
    return nodes, rotated_root, piece_ranges, steps


def first_visit_min_sa(nodes, root_id: int, num_pieces: int):
    """Single O(|G'|) top-down (min, +) pass computing earliest physical position per leaf."""
    INF = 10**18
    dist = [INF] * len(nodes)
    dist[root_id] = 0
    for nid in range(len(nodes) - 1, -1, -1):
        d = dist[nid]
        if d == INF:
            continue
        rec = nodes[nid]
        if rec[0] == "cat":
            _, a, b, _ = rec
            if d < dist[a]:
                dist[a] = d
            da = d + nodes[a][-1]
            if da < dist[b]:
                dist[b] = da
        elif rec[0] == "pow":
            _, a, _, _ = rec
            if d < dist[a]:
                dist[a] = d
    leaf_min = [INF] * num_pieces
    for nid, rec in enumerate(nodes):
        if rec[0] == "leaf":
            leaf_min[rec[1]] = dist[nid]
    return leaf_min


def interval_min_from_pieces(piece_ranges, leaf_min, lo: int, hi: int) -> int:
    covered = 0
    best = 10**18
    for pid, (plo, phi) in enumerate(piece_ranges):
        if plo >= lo and phi <= hi:
            covered += phi - plo + 1
            if leaf_min[pid] < best:
                best = leaf_min[pid]
    assert covered == hi - lo + 1, f"Interval [{lo},{hi}] not exact union of pieces"
    return best


# ---------------------------------------------------------------------------
# RLE1 sequential transducer, minimal entry-state quotient, product cocycle
# ---------------------------------------------------------------------------

def rle1_step(state, byte_val: int):
    last, run = state
    if run == 4:
        return (None, 0), bytes([last]) * byte_val
    if byte_val == last:
        return (last, run + 1), bytes([byte_val])
    return (byte_val, 1), bytes([byte_val])


def rle1_run_word(state, w: bytes):
    cur = state
    steps = []
    for b in w:
        cur, out = rle1_step(cur, b)
        steps.append(out)
    return cur, tuple(steps), b"".join(steps)


def rle1_trace_word(state, w: bytes):
    cur = state
    st_seq = []
    steps = []
    for b in w:
        cur, out = rle1_step(cur, b)
        st_seq.append(cur)
        steps.append(out)
    return cur, tuple(st_seq), tuple(steps), b"".join(steps)


def rle1_decode(enc: bytes) -> bytes:
    cur = (None, 0)
    out = bytearray()
    for b in enc:
        cur, em = rle1_step(cur, b)
        out.extend(em)
    return bytes(out)


def rle1_canonical_encode(raw: bytes) -> bytes:
    out = bytearray()
    for val, grp in groupby(raw):
        rem = len(list(grp))
        while rem > 0:
            chunk = min(rem, 255)
            out.extend([val] * min(chunk, 4))
            if chunk >= 4:
                out.append(chunk - 4)
            rem -= chunk
    return bytes(out)


def rle1_canonical_entry_signature(state, w: bytes, mode: str):
    """Closed-form entry-state certificate signature on encoded word w = a^k u.

    mode in {'total', 'step', 'trans'}:
    First projects the 4|Sigma|+1 RLE1 entry states to the exact reduced entry tag:
      - count-byte entry (run == 4):
          ('cnt', None) if w[0] == 0 else ('cnt', last)
      - literal entry (run < 4):
          ('lit', 0) if (last != w[0] or run == 0)
          else:
            let k = leading run length of w[0] in w, L = len(w).
            If run + k < 4:
              if k < L: ('lit', 0)   # resets before hitting 4; merges cleanly for ALL modes!
              else (monochromatic w = a^L):
                ('lit', run) if mode == 'trans' else ('lit', 0)
            Else (run + k >= 4):
              if 4 - run < L: ('lit', run)  # triggers count byte at index 4 - run < L!
              else (4 - run == L, so k == L and run + L == 4):
                ('lit', run) if mode == 'trans' else ('lit', 0)

    Notice: for mode == 'step' or 'trans', two distinct reduced tags can still merge ONLY in
    the exact count-vs-literal coincidence where w[0] == 1 and last == w[0] (count=1 emits one
    copy of w[0] and resets to (None, 0)), OR for mode == 'total' in cross-boundary count shifts
    (like w = [0, 0] with (0, 3) vs (0, 4)). Thus evaluating rle1_run_word on at most 1 representative
    per reduced tag gives the EXACT minimal equivalence class with at most 4 literal tags + count tags!
    """
    a = w[0]
    L = len(w)
    k = 0
    while k < L and w[k] == a:
        k += 1
    last, run = state
    if run == 4:
        return ("cnt", None) if a == 0 else ("cnt", last)
    if last != a or run == 0:
        return ("lit", 0)
    # last == a and run in {1, 2, 3}
    if run + k < 4:
        if k < L:
            return ("lit", 0)
        return ("lit", run) if mode == "trans" else ("lit", 0)
    # run + k >= 4
    if 4 - run < L:
        return ("lit", run)
    # 4 - run == L (implies k == L and run + L == 4)
    return ("lit", run) if mode == "trans" else ("lit", 0)


def rle1_product_cocycle(nodes, root_id: int, piece_ranges, first_letter):
    """RLE1-state-annotated FL orbit-grammar product cocycle delivering BOTH:
      min_encoded_pos AND exact decoded output-buffer offset D(min_encoded_pos)
    for every (leaf piece Q, reachable RLE1 entry state s).

    Requires every leaf piece Q to lie inside a single F-bucket (constant first_letter[Q]).
    Power rules X -> A^t expand to at most 6 distinct RLE1 entry states per incoming state.
    """
    memo = {}

    def eval_node(nid, state):
        key = (nid, state)
        if key in memo:
            return memo[key]
        rec = nodes[nid]
        kind = rec[0]
        if kind == "leaf":
            nxt, out = rle1_step(state, first_letter[rec[1]])
            res = (nxt, len(out))
        elif kind == "cat":
            _, a, b, _ = rec
            mid, la = eval_node(a, state)
            nxt, lb = eval_node(b, mid)
            res = (nxt, la + lb)
        else:
            _, a, exp, _ = rec
            seen = {}
            seq = []
            pref_dec = [0]
            cur = state
            step = 0
            while step < exp and cur not in seen:
                seen[cur] = step
                seq.append(cur)
                nxt, dl = eval_node(a, cur)
                pref_dec.append(pref_dec[-1] + dl)
                cur = nxt
                step += 1
            if step == exp:
                res = (cur, pref_dec[exp])
            else:
                pre = seen[cur]
                per = step - pre
                q_full, r_rem = divmod(exp - pre, per)
                cycle_dec = pref_dec[step] - pref_dec[pre]
                total_dec = pref_dec[pre] + q_full * cycle_dec + (pref_dec[pre + r_rem] - pref_dec[pre])
                res = (seq[pre + r_rem], total_dec)
        memo[key] = res
        return res

    by_node = defaultdict(dict)
    by_node[root_id][(None, 0)] = (0, 0)
    max_power_visits = 0

    for nid in range(len(nodes) - 1, -1, -1):
        smap = by_node.get(nid)
        if not smap:
            continue
        rec = nodes[nid]
        kind = rec[0]
        if kind == "cat":
            _, a, b, _ = rec
            la_enc = nodes[a][-1]
            amap = by_node[a]
            bmap = by_node[b]
            for st, (enc_d, dec_d) in smap.items():
                if st not in amap or enc_d < amap[st][0]:
                    amap[st] = (enc_d, dec_d)
                st_mid, la_dec = eval_node(a, st)
                b_pair = (enc_d + la_enc, dec_d + la_dec)
                if st_mid not in bmap or b_pair[0] < bmap[st_mid][0]:
                    bmap[st_mid] = b_pair
        elif kind == "pow":
            _, a, exp, _ = rec
            la_enc = nodes[a][-1]
            amap = by_node[a]
            for st, (enc_d, dec_d) in smap.items():
                cur = st
                cur_dec = dec_d
                visited = set()
                for j in range(exp):
                    if cur in visited:
                        break
                    visited.add(cur)
                    pair = (enc_d + j * la_enc, cur_dec)
                    if cur not in amap or pair[0] < amap[cur][0]:
                        amap[cur] = pair
                    nxt, dl = eval_node(a, cur)
                    cur = nxt
                    cur_dec += dl
                assert len(visited) <= 6
                if len(visited) > max_power_visits:
                    max_power_visits = len(visited)

    leaf_out = [dict() for _ in piece_ranges]
    for nid, rec in enumerate(nodes):
        if rec[0] == "leaf" and nid in by_node:
            leaf_out[rec[1]] = dict(by_node[nid])
    return leaf_out, max_power_visits


# ---------------------------------------------------------------------------
# Suite C1: FL first-visit cocycle (both variants) + primary-seam gate
# ---------------------------------------------------------------------------

def suite_c1():
    words = 0
    intervals = 0
    queries_checked = 0
    for alpha, max_n in ((2, 9), (3, 6)):
        for n in range(2, max_n + 1):
            for tup in product(range(alpha), repeat=n):
                text = bytes(tup)
                if not is_primitive(text):
                    continue
                sa, isa, sorted_rots = cyclic_sa(text)
                bwt, psi, _ = bwt_and_psi(text, sa, isa)
                x0 = isa[0]
                for L in (1, 2, 3):
                    if L > n:
                        continue
                    classes, r2c = prefix_classes(sorted_rots, L)
                    extra_cuts = [lo for lo, _ in classes]
                    # Variant A: primary-shifted
                    n_a, r_a, pr_a, _ = fl_rauzy_primary_shifted(psi, x0, extra_cuts)
                    lm_a = first_visit_min_sa(n_a, r_a, len(pr_a))
                    # Variant B: unshifted + primary-split
                    n_b, r_b, pr_b, _ = fl_rauzy_unshifted_primary_split(psi, x0, extra_cuts)
                    lm_b = first_visit_min_sa(n_b, r_b, len(pr_b))

                    mu_by_cid = []
                    for lo, hi in classes:
                        pat = sorted_rots[lo][:L]
                        assert backward_search_rlbwt(bwt, pat) == (lo, hi)
                        got_a = interval_min_from_pieces(pr_a, lm_a, lo, hi)
                        got_b = interval_min_from_pieces(pr_b, lm_b, lo, hi)
                        exp = min(sa[y] for y in range(lo, hi + 1))
                        assert got_a == exp and got_b == exp
                        mu_by_cid.append(got_a)
                        intervals += 1

                    # Verify exact encoded-byte copy-discovery equivalence (overlap & ordinary)
                    for p in range(n):
                        mu = mu_by_cid[r2c[isa[p]]]
                        if p > n - L:
                            # Primary seam forbids any non-wrapping length-L copy at p
                            continue
                        # Overlap-allowing
                        has_ov = any(text[q:q + L] == text[p:p + L] for q in range(p))
                        assert (mu < p) == has_ov
                        if has_ov:
                            assert mu < p and mu + L <= n and text[mu:mu + L] == text[p:p + L]
                        # Ordinary (disjoint)
                        has_dj = any(text[q:q + L] == text[p:p + L] for q in range(max(0, p - L + 1)))
                        assert (mu <= p - L) == has_dj
                        if has_dj:
                            assert mu <= p - L and text[mu:mu + L] == text[p:p + L]
                        queries_checked += 2
                words += 1

    # Primary-seam wrapping false-positive witness: T = 0010, L = 2, p = 3 > n - L = 2
    wit = bytes((0, 0, 1, 0))
    sa, isa, srots = cyclic_sa(wit)
    classes, r2c = prefix_classes(srots, 2)
    lo, hi = classes[r2c[isa[3]]]
    mu = min(sa[y] for y in range(lo, hi + 1))
    assert is_primitive(wit) and mu == 0 and mu <= 3 - 2 and srots[lo][:2] == bytes((0, 0))
    print(f"C1 PASS: {words} primitive words, {intervals} prefix intervals (both shifted & unshifted-split FL cocycles), "
          f"{queries_checked} encoded queries; primary-seam wrapping witness T=0010 (n=4, L=2, p=3, mu=0) verified.")


# ---------------------------------------------------------------------------
# Suite C2: Minimal obstructions & grammar-boundary independence
# ---------------------------------------------------------------------------

def suite_c2():
    # Verify exact minimality of mono-run, left-maximal, and strict->p run-end (+ primary) obstructions
    found_any = {}
    found_lmax = {}
    found_lmax_gt = {}
    for n in range(2, 13):
        for tup in product(range(2), repeat=n):
            text = bytes(tup)
            if not is_primitive(text):
                continue
            sa, isa, srots = cyclic_sa(text)
            bwt, _, _ = bwt_and_psi(text, sa, isa)
            ends = run_ends(bwt, isa[0])
            for L in (2, 3):
                if L >= n:
                    continue
                classes, r2c = prefix_classes(srots, L)
                for strict in (False, True):
                    key = (L, strict)
                    if key in found_any and key in found_lmax and key in found_lmax_gt:
                        continue
                    for p in range(1, n - L + 1):
                        lo, hi = classes[r2c[isa[p]]]
                        lim = p - L if strict else p - 1
                        valid_qs = [sa[y] for y in range(lo, hi + 1) if sa[y] <= lim]
                        if not valid_qs:
                            continue
                        if any(sa[y] <= lim for y in range(lo, hi + 1) if y in ends):
                            continue
                        ends_sa = [sa[y] for y in range(lo, hi + 1) if y in ends]
                        rec = ("".join(map(str, text)), n, p, min(valid_qs), (lo, hi), ends_sa)
                        if key not in found_any:
                            found_any[key] = rec
                        has_lmax = any(q > 0 and text[q - 1] != text[p - 1] for q in valid_qs)
                        if has_lmax and key not in found_lmax:
                            found_lmax[key] = rec
                        if has_lmax and len(ends_sa) >= 2 and all(s > p for s in ends_sa) and key not in found_lmax_gt:
                            found_lmax_gt[key] = rec

    assert found_any[(2, False)][:4] == ("0001001", 7, 5, 2) and found_any[(2, False)][5] == []
    assert found_any[(3, False)][:4] == ("0010010", 7, 4, 1) and found_any[(3, False)][5] == []
    assert found_lmax[(2, True)][:4] == ("0101101", 7, 4, 1) and found_lmax[(2, True)][5] == [4, 6]
    assert found_lmax[(3, True)][:4] == ("0101101", 7, 4, 1) and found_lmax[(3, True)][5] == [4, 6]
    assert found_lmax_gt[(2, True)][:4] == ("00110100101", 11, 4, 1) and found_lmax_gt[(2, True)][5] == [9, 7]
    assert found_lmax_gt[(3, True)][:4] == ("010110101011", 12, 4, 1) and found_lmax_gt[(3, True)][5] == [11, 6]

    # Unrefined r-piece FL Rauzy false-positive obstruction (minimal n=4, T=0001, L=2)
    unref_min_n = None
    for n in range(3, 8):
        for tup in product(range(2), repeat=n):
            text = bytes(tup)
            if not is_primitive(text):
                continue
            sa, isa, srots = cyclic_sa(text)
            _, psi, _ = bwt_and_psi(text, sa, isa)
            nodes, root_id, pr, _ = fl_rauzy_primary_shifted(psi, isa[0], extra_cuts=())
            lm = first_visit_min_sa(nodes, root_id, len(pr))
            classes, r2c = prefix_classes(srots, 2)
            for p in range(1, n - 1):
                x = isa[p]
                lo, hi = classes[r2c[x]]
                if min(sa[y] for y in range(lo, hi + 1)) < p:
                    continue
                for pid, (plo, phi) in enumerate(pr):
                    if plo <= x <= phi and lm[pid] < p:
                        unref_min_n = ("".join(map(str, text)), n, p, (lo, hi), (plo, phi), lm[pid])
                        break
                if unref_min_n:
                    break
            if unref_min_n:
                break
        if unref_min_n:
            break
    assert unref_min_n == ("001", 3, 1, (1, 1), (0, 1), 0)

    # Grammar-boundary independence witness: T = 00001000, n = 8, L = 3, w = 000
    gtext = bytes((0, 0, 0, 0, 1, 0, 0, 0))
    sa, isa, srots = cyclic_sa(gtext)
    bwt, psi, _ = bwt_and_psi(gtext, sa, isa)
    unodes, uroot, _, _ = fl_rauzy_primary_shifted(psi, isa[0], extra_cuts=())

    def collect_spans(nodes, nid, off=0):
        rec = nodes[nid]
        res = [(off, off + rec[-1], nid, rec[0])]
        if rec[0] == "cat":
            res.extend(collect_spans(nodes, rec[1], off))
            res.extend(collect_spans(nodes, rec[2], off + nodes[rec[1]][-1]))
        elif rec[0] == "pow":
            la = nodes[rec[1]][-1]
            for j in range(rec[2]):
                res.extend(collect_spans(nodes, rec[1], off + j * la))
        return res

    spans = collect_spans(unodes, uroot)
    q_enc = min((e - s, s, e, k) for s, e, _, k in spans if s <= 0 and 3 <= e)
    p_enc = min((e - s, s, e, k) for s, e, _, k in spans if s <= 5 and 8 <= e)
    assert q_enc[0] == 8 and p_enc[0] == 3  # [5, 8) is an exact nonterminal; [0, 3) straddles the root split!
    lo, hi = backward_search_rlbwt(bwt, bytes((0, 0, 0)))
    rnodes, rroot, rpr, _ = fl_rauzy_primary_shifted(psi, isa[0], extra_cuts=(lo, (hi + 1) % 8))
    rlm = first_visit_min_sa(rnodes, rroot, len(rpr))
    assert interval_min_from_pieces(rpr, rlm, lo, hi) == 0  # recovers q*=0 for p=5 across grammar boundaries!

    print("C2 PASS: minimal run-end obstructions verified (mono-run: 0001001 n=7 L=2, 0010010 n=7 L=3; "
          "left-max: 0101101 n=7 L=2,3 ends=[4,6]; left-max all-ends>p: 00110100101 n=11 L=2 ends=[9,7], "
          "010110101011 n=12 L=3 ends=[11,6]); minimal unrefined FL Rauzy obstruction 001 (n=3, L=2, p=1); "
          "grammar-boundary independence witness 00001000 (n=8, L=3, min-enclosing 8 vs 3).")


# ---------------------------------------------------------------------------
# Suite C3: RLE1 certificate partial order, interior cuts, decoded-offset safety, non-convexity
# ---------------------------------------------------------------------------

def suite_c3():
    alpha = (0, 1, 2)
    states = [(None, 0)] + [(b, r) for b in alpha for r in (1, 2, 3, 4)]

    # 1. Verify reduced entry-state signature refines exact equivalence (total/step/trans/step_trans)
    #    AND exhaustively verify the exact partial order & interior-cut characterizations over |Sigma|=3, L<=5
    words_checked = 0
    trans_not_step = 0
    step_not_trans = 0
    step_trans_not_all_cuts = 0
    for L in range(1, 6):
        for tup in product(alpha, repeat=L):
            w = bytes(tup)
            traces = {s: rle1_trace_word(s, w) for s in states}
            for mode in ("total", "step", "trans", "step_trans"):
                sig_mode = "trans" if mode == "step_trans" else mode
                by_sig = defaultdict(set)
                lit_sigs = set()
                for s in states:
                    sig = rle1_canonical_entry_signature(s, w, sig_mode)
                    if sig[0] == "lit":
                        lit_sigs.add(sig)
                    exit_s, _, steps, tot = traces[s]
                    val = (
                        tot if mode == "total" else
                        steps if mode == "step" else
                        (tot, exit_s) if mode == "trans" else
                        (steps, exit_s)
                    )
                    by_sig[sig].add(val)
                assert len(lit_sigs) <= 4
                assert all(len(vals) == 1 for vals in by_sig.values()), (w, mode, by_sig)

            # Exhaustive pairwise partial-order and interior-cut checks
            for i, s1 in enumerate(states):
                e1, seq1, st1, tot1 = traces[s1]
                cut_lens1 = tuple(len(x) for x in st1)
                step0_1 = (seq1[0], st1[0])
                for s2 in states[i + 1:]:
                    e2, seq2, st2, tot2 = traces[s2]
                    cut_lens2 = tuple(len(x) for x in st2)
                    step0_2 = (seq2[0], st2[0])

                    eq_tot = (tot1 == tot2)
                    eq_step = (st1 == st2)
                    eq_trans = (tot1 == tot2 and e1 == e2)
                    eq_step_trans = (eq_step and eq_trans)
                    eq_all_cuts = (st1 == st2 and seq1 == seq2)

                    # Universal inclusions
                    assert (not eq_step) or eq_tot
                    assert (not eq_trans) or eq_tot
                    assert (not eq_step_trans) or (eq_step and eq_trans)
                    assert (not eq_all_cuts) or eq_step_trans

                    # Exact interior-cut characterizations
                    assert eq_step == (eq_tot and cut_lens1 == cut_lens2)
                    assert eq_all_cuts == (step0_1 == step0_2)

                    if eq_trans and not eq_step:
                        trans_not_step += 1
                    if eq_step and not eq_trans:
                        step_not_trans += 1
                    if eq_step_trans and not eq_all_cuts:
                        step_trans_not_all_cuts += 1
            words_checked += 1

    assert trans_not_step == 220 and step_not_trans == 262 and step_trans_not_all_cuts > 0

    # 2. Verify canonical strict separations in the diamond partial order:
    #    E_all_cuts < E_step&trans < {E_step, E_trans} < E_total with E_step || E_trans
    def canonical_states_and_dec(enc: bytes):
        raw = rle1_decode(enc)
        assert rle1_canonical_encode(raw) == enc, (list(raw), list(enc))
        cur = (None, 0)
        sts, decs = [], []
        acc = 0
        for b in enc:
            sts.append(cur)
            decs.append(acc)
            cur, out = rle1_step(cur, b)
            acc += len(out)
        return raw, sts, decs

    # (a) E_trans \ E_step (canonical primitive; refutes equal output + exit determining interior cuts):
    #     enc = 000001111001 (raw = 0000111101), w = 001 at zero-based 3 and 9
    enc_tns = bytes((0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1))
    raw_tns, st_tns, dec_tns = canonical_states_and_dec(enc_tns)
    assert raw_tns == bytes((0, 0, 0, 0, 1, 1, 1, 1, 0, 1)) and is_primitive(enc_tns)
    assert enc_tns[3:6] == enc_tns[9:12] == bytes((0, 0, 1))
    assert st_tns[3] == (0, 3) and dec_tns[3] == 3
    assert st_tns[9] == (1, 4) and dec_tns[9] == 8
    e_q, seq_q, em_q, tot_q = rle1_trace_word(st_tns[3], bytes((0, 0, 1)))
    e_p, seq_p, em_p, tot_p = rle1_trace_word(st_tns[9], bytes((0, 0, 1)))
    assert em_q == (b"\x00", b"", b"\x01") and em_p == (b"", b"\x00", b"\x01")
    assert tot_q == tot_p == b"\x00\x01" and e_q == e_p == (1, 1)
    assert em_q != em_p  # E_trans holds, E_step fails!
    # Interior cut k = 1: decoded offset delta 1 != 0 and interior state (0, 4) != (None, 0)
    assert len(em_q[0]) == 1 and len(em_p[0]) == 0 and seq_q[0] == (0, 4) and seq_p[0] == (None, 0)
    # Interior cut k = 2: decoded offset deltas agree (1 == 1) yet interior states still differ!
    assert len(em_q[0]) + len(em_q[1]) == len(em_p[0]) + len(em_p[1]) == 1
    assert seq_q[1] == (None, 0) and seq_p[1] == (0, 1)

    # (b) E_step \ E_trans (converse failure, canonical enc = 00 and primitive canonical enc = 001):
    enc_snt = bytes((0, 0))
    raw_snt, st_snt, _ = canonical_states_and_dec(enc_snt)
    assert raw_snt == bytes((0, 0))
    e1, _, em1, tot1 = rle1_trace_word(st_snt[0], bytes((0,)))
    e2, _, em2, tot2 = rle1_trace_word(st_snt[1], bytes((0,)))
    assert st_snt[0] == (None, 0) and st_snt[1] == (0, 1)
    assert em1 == em2 == (b"\x00",) and tot1 == tot2 == b"\x00" and e1 == (0, 1) and e2 == (0, 2)
    enc_snt_prim = bytes((0, 0, 1))
    _, st_snt_p, _ = canonical_states_and_dec(enc_snt_prim)
    assert is_primitive(enc_snt_prim) and st_snt_p[:2] == st_snt[:2]

    # (c) (E_step & E_trans) \ E_all_cuts (canonical primitive enc = 01001, w = 01 at 0 and 3):
    enc_int = bytes((0, 1, 0, 0, 1))
    raw_int, st_int, _ = canonical_states_and_dec(enc_int)
    assert raw_int == enc_int and is_primitive(enc_int)
    ei1, seqi1, emi1, toti1 = rle1_trace_word(st_int[0], bytes((0, 1)))
    ei2, seqi2, emi2, toti2 = rle1_trace_word(st_int[3], bytes((0, 1)))
    assert st_int[0] == (None, 0) and st_int[3] == (0, 1)
    assert emi1 == emi2 == (b"\x00", b"\x01") and ei1 == ei2 == (1, 1) and seqi1[0] == (0, 1) and seqi2[0] == (0, 2)

    # (d) E_total \ (E_step U E_trans): general [0, 0] and canonical nonzero-count [251, 251]
    e1, st1, tot1 = rle1_run_word((0, 3), bytes((0, 0)))
    e2, st2, tot2 = rle1_run_word((0, 4), bytes((0, 0)))
    assert tot1 == tot2 == bytes((0,)) and st1 != st2 and e1 != e2

    raw_can = bytes([251] * 256 + [1, 2])
    enc_can = rle1_canonical_encode(raw_can)
    assert enc_can[:6] == bytes([251] * 6)
    _, st_can, _ = canonical_states_and_dec(enc_can)
    e3, st3, tot3 = rle1_run_word(st_can[3], enc_can[3:5])
    e4, st4, tot4 = rle1_run_word(st_can[4], enc_can[4:6])
    assert enc_can[3:5] == enc_can[4:6] == bytes((251, 251))
    assert tot3 == tot4 and len(tot3) == 252 and st3 != st4 and e3 != e4

    # 3. Decoded-coordinate safety:
    #    (a) Zero-count overlap separation where q* < p and E_total holds yet D(q*) == D(p):
    #        Holds iff p = q + 1, q in Z_cnt, w = 0^L, and 5 | L (never under E_step or E_trans).
    for L_zc in range(1, 21):
        w0 = bytes([0] * L_zc)
        ez1, stz1, totz1 = rle1_run_word((1, 4), w0)
        ez2, stz2, totz2 = rle1_run_word((None, 0), w0)
        assert (totz1 == totz2) == (L_zc % 5 == 0)
        assert stz1 != stz2 and ez1 != ez2
    #        Canonical witness: raw = [1]*4 + [0]*4 -> enc = [1,1,1,1,0,0,0,0,0,0], L = 5, q = 4, p = 5
    raw_zc = bytes([1] * 4 + [0] * 4)
    enc_zc = rle1_canonical_encode(raw_zc)
    assert enc_zc == bytes([1, 1, 1, 1, 0, 0, 0, 0, 0, 0]) and is_primitive(enc_zc)
    _, st_zc, dec_zc = canonical_states_and_dec(enc_zc)
    assert enc_zc[4:9] == enc_zc[5:10] == bytes([0] * 5)
    assert rle1_run_word(st_zc[4], enc_zc[4:9])[2] == rle1_run_word(st_zc[5], enc_zc[5:10])[2] == bytes([0] * 4)
    assert dec_zc[4] == dec_zc[5] == 4  # q* = 4 < p = 5, yet D(4) == D(5) == 4!

    #    (b) Non-wrapping canonical bzip2 RLE1 non-convexity inside one Wheeler prefix class:
    #        22:25 mibz2 witness enc = 1112222112, L = 2, w = 11, class [0, 2]
    enc_2225 = bytes((1, 1, 1, 2, 2, 2, 2, 1, 1, 2))
    raw_2225 = bytes((1, 1, 1, 2, 2, 2, 2, 2, 1, 2))
    assert rle1_canonical_encode(raw_2225) == enc_2225
    sa, isa, srots = cyclic_sa(enc_2225)
    classes, r2c = prefix_classes(srots, 2)
    lo, hi = classes[r2c[isa[0]]]
    assert (lo, hi) == (0, 2) and [sa[y] for y in range(lo, hi + 1)] == [0, 7, 1]
    _, st_2225, _ = canonical_states_and_dec(enc_2225)
    outs = [list(rle1_run_word(st_2225[sa[y]], bytes((1, 1)))[2]) for y in range(lo, hi + 1)]
    assert outs == [[1, 1], [2, 1], [1, 1]]  # fragmentation Gamma = 3/2 on non-wrapping ranks!

    print(f"C3 PASS: closed-form RLE1 entry-state quotient verified on {words_checked} words (|Sigma|=3, L<=5, "
          f"total/step/trans/step_trans); exact partial order E_all_cuts < E_step&trans < {{E_step, E_trans}} < E_total "
          f"with E_step || E_trans ({trans_not_step} trans\\step, {step_not_trans} step\\trans pairs; "
          "E_step <=> total+interior-cut-offsets; E_all_cuts <=> step-0 match) and canonical witnesses "
          "000001111001 (trans\\step), 00/001 (step\\trans), 01001 (step&trans\\all_cuts), [251,251] (total\\(step|trans)) "
          "verified; exact 5|L zero-count overlap (1^4 0^4 -> 1111000000, L=5, D(4)=D(5)=4) and canonical "
          "non-convexity 1112222112 (L=2, w=11, class [0,2], outs=[11,21,11], Gamma=3/2) verified.")


# ---------------------------------------------------------------------------
# Suite C4: RLE1 power-orbit bound <= 6 & product cocycle (q*, D(q*))
# ---------------------------------------------------------------------------

def suite_c4():
    # 1. Exhaustive verification of power-orbit bound <= 6 over |Sigma|=3, |A|<=6
    alpha = (0, 1, 2)
    states = [(None, 0)] + [(b, r) for b in alpha for r in (1, 2, 3, 4)]
    max_orb = 0
    tight_wit = None
    orbit_cases = 0
    for m in range(1, 7):
        for tup in product(alpha, repeat=m):
            w = bytes(tup)
            delta = {s: rle1_run_word(s, w)[0] for s in states}
            for s in states:
                seen = set()
                cur = s
                while cur not in seen:
                    seen.add(cur)
                    cur = delta[cur]
                if len(seen) > max_orb:
                    max_orb = len(seen)
                    tight_wit = (list(w), s)
                orbit_cases += 1
    assert max_orb == 6 and tight_wit == ([0], (1, 1))

    # 2. Exhaustive verification of RLE1 product cocycle delivering (min_enc_pos, exact_dec_offset)
    #    plus exact E_total / E_step / E_trans copy queries & disjoint/canonical-overlap decoded safety!
    blocks = 0
    classes_checked = 0
    rle_queries = 0
    max_pow_vis = 0
    for raw_n in range(5, 13):
        for tup in product((1, 2), repeat=raw_n):
            raw = bytes(tup)
            enc = rle1_canonical_encode(raw)
            n = len(enc)
            if n < 4 or not is_primitive(enc):
                continue
            sa, isa, srots = cyclic_sa(enc)
            _, psi, first = bwt_and_psi(enc, sa, isa)
            x0 = isa[0]

            cur = (None, 0)
            st_at, dec_off = [], []
            acc = 0
            for b in enc:
                st_at.append(cur)
                dec_off.append(acc)
                cur, out = rle1_step(cur, b)
                acc += len(out)

            # F-bucket starts guarantee constant first_letter on every leaf piece!
            f_cuts = [x for x in range(1, n) if first[x] != first[x - 1]]
            for L in (2, 3):
                if L > n:
                    continue
                classes, r2c = prefix_classes(srots, L)
                extra_cuts = set(f_cuts)
                for lo, _ in classes:
                    extra_cuts.add(lo)
                nodes, root_id, pr, _ = fl_rauzy_primary_shifted(psi, x0, extra_cuts)
                first_letter = [first[plo] for plo, _ in pr]
                for pid, (plo, phi) in enumerate(pr):
                    assert all(first[y] == first_letter[pid] for y in range(plo, phi + 1))

                leaf_out, mpv = rle1_product_cocycle(nodes, root_id, pr, first_letter)
                if mpv > max_pow_vis:
                    max_pow_vis = mpv

                # Aggregate per class
                class_state_min = []
                for lo, hi in classes:
                    got = {}
                    for pid, (plo, phi) in enumerate(pr):
                        if plo >= lo and phi <= hi:
                            for st, pair in leaf_out[pid].items():
                                if st not in got or pair[0] < got[st][0]:
                                    got[st] = pair
                    exp = {}
                    for y in range(lo, hi + 1):
                        p = sa[y]
                        st = st_at[p]
                        if st not in exp or p < exp[st][0]:
                            exp[st] = (p, dec_off[p])
                    assert got == exp
                    class_state_min.append(got)
                    classes_checked += 1

                # Verify exact E_total / E_step / E_trans copy queries & decoded-offset safety
                for p in range(n - L + 1):
                    w = enc[p:p + L]
                    cid = r2c[isa[p]]
                    smap = class_state_min[cid]
                    ep, stp, totp = rle1_run_word(st_at[p], w)
                    ldec = len(totp)
                    for mode in ("total", "step", "trans"):
                        best_pair = None
                        for st, pair in smap.items():
                            es, sts, tots = rle1_run_word(st, w)
                            ok = (tots == totp) if mode == "total" else (
                                (sts == stp) if mode == "step" else (tots == totp and es == ep)
                            )
                            if ok and (best_pair is None or pair[0] < best_pair[0]):
                                best_pair = pair
                        assert best_pair is not None
                        q_star, dq_star = best_pair
                        # Compare against brute-force earliest earlier matching source
                        brute = [
                            q for q in range(p)
                            if enc[q:q + L] == w and (
                                rle1_run_word(st_at[q], w)[2] == totp if mode == "total" else (
                                    rle1_run_word(st_at[q], w)[1] == stp if mode == "step" else
                                    (rle1_run_word(st_at[q], w)[2] == totp and rle1_run_word(st_at[q], w)[0] == ep)
                                )
                            )
                        ]
                        assert (q_star < p) == bool(brute)
                        if brute:
                            assert q_star == brute[0]
                            assert dq_star == dec_off[q_star]
                            # For L <= 4 (or alphabet excluding literal 0), q_star < p implies D(q_star) < D(p)
                            # under E_total (at 5|L with byte 0, canonical 1111000000 has D(4)==D(5); tested below).
                            assert dq_star < dec_off[p]
                            # Disjoint encoded ALWAYS implies disjoint decoded!
                            if q_star <= p - L:
                                assert dq_star + ldec <= dec_off[p]
                        rle_queries += 1
            blocks += 1

    # 3. Direct RLE1 product-cocycle regressions on canonical primitive boundary witnesses
    def query_product_cocycle(enc: bytes, L: int, p: int):
        assert is_primitive(enc) and rle1_canonical_encode(rle1_decode(enc)) == enc
        n = len(enc)
        sa, isa, srots = cyclic_sa(enc)
        _, psi, first = bwt_and_psi(enc, sa, isa)
        cur = (None, 0)
        st_at, dec_off = [], []
        acc = 0
        for b in enc:
            st_at.append(cur)
            dec_off.append(acc)
            cur, out = rle1_step(cur, b)
            acc += len(out)
        classes, r2c = prefix_classes(srots, L)
        f_cuts = [x for x in range(1, n) if first[x] != first[x - 1]]
        lo, hi = classes[r2c[isa[p]]]
        extra_cuts = set(f_cuts) | {lo, (hi + 1) % n}
        nodes, root_id, pr, _ = fl_rauzy_primary_shifted(psi, isa[0], extra_cuts)
        first_letter = [first[plo] for plo, _ in pr]
        leaf_out, _ = rle1_product_cocycle(nodes, root_id, pr, first_letter)
        smap = {}
        for pid, (plo, phi) in enumerate(pr):
            if plo >= lo and phi <= hi:
                for st, pair in leaf_out[pid].items():
                    if st not in smap or pair[0] < smap[st][0]:
                        smap[st] = pair
        w = enc[p:p + L]
        ep, seqp, stp, totp = rle1_trace_word(st_at[p], w)
        ans = {}
        for mode in ("total", "step", "trans", "step_trans", "all_cuts"):
            best = None
            for st, pair in smap.items():
                es, seqs, sts, tots = rle1_trace_word(st, w)
                ok = (
                    tots == totp if mode == "total" else
                    sts == stp if mode == "step" else
                    (tots == totp and es == ep) if mode == "trans" else
                    (sts == stp and es == ep) if mode == "step_trans" else
                    (sts == stp and seqs == seqp)
                )
                if ok and (best is None or pair[0] < best[0]):
                    best = pair
            ans[mode] = best
        return ans, dec_off[p]

    # (a) 000001111001, L=3, p=9 (w=001): total & trans certify q*=3 (D=3); step/step_trans/all_cuts reject q=3
    ans_tns, dp_tns = query_product_cocycle(bytes((0, 0, 0, 0, 0, 1, 1, 1, 1, 0, 0, 1)), 3, 9)
    assert dp_tns == 8
    assert ans_tns["total"] == (3, 3) and ans_tns["trans"] == (3, 3)
    assert ans_tns["step"] == (9, 8) and ans_tns["step_trans"] == (9, 8) and ans_tns["all_cuts"] == (9, 8)

    # (b) 1111000000 (raw=1^4 0^4), L=5, p=5 (w=0^5): total returns q*=4 with D(4)==D(5)==4; step/trans return q*=5
    ans_zc, dp_zc = query_product_cocycle(bytes((1, 1, 1, 1, 0, 0, 0, 0, 0, 0)), 5, 5)
    assert dp_zc == 4
    assert ans_zc["total"] == (4, 4)
    assert ans_zc["step"] == (5, 4) and ans_zc["trans"] == (5, 4) and ans_zc["step_trans"] == (5, 4)

    # (c) 01001, L=2, p=3 (w=01): total/step/trans/step_trans certify q*=0 (D=0); all_cuts rejects q=0
    ans_int, dp_int = query_product_cocycle(bytes((0, 1, 0, 0, 1)), 2, 3)
    assert dp_int == 3
    assert ans_int["total"] == ans_int["step"] == ans_int["trans"] == ans_int["step_trans"] == (0, 0)
    assert ans_int["all_cuts"] == (3, 3)

    print(f"C4 PASS: RLE1 power-orbit bound <= 6 verified across {orbit_cases} (word,state) pairs (tight at [0], (1,1)); "
          f"RLE1 product cocycle verified on {blocks} canonical blocks, {classes_checked} prefix classes, "
          f"{rle_queries} (E_total/E_step/E_trans) copy queries (max power-rule visits observed: {max_pow_vis} <= 6), "
          "plus canonical regressions on 000001111001 (L=3), 1111000000 (L=5), and 01001 (L=2).")


# ---------------------------------------------------------------------------
# Suite C5: Coverage & acquisition comparison vs k-local run-boundary sweep
# ---------------------------------------------------------------------------

def k_local_has_source(text: bytes, sa, isa, k: int, L: int, p: int, strict: bool) -> bool:
    if p > len(text) - L:
        return False
    x = isa[p]
    lim = p - L if strict else p - 1
    for y in range(max(0, x - k), min(len(text), x + k + 1)):
        q = sa[y]
        if q <= lim and text[q:q + L] == text[p:p + L]:
            return True
    return False


def suite_c5():
    # 1. Exact 22:25 mibz2 rank-obstruction witness (n=1027, r=186, k=4, L=16)
    k, threshold, m, d, b = 4, 16, 160, 32, 16
    u = bytes(range(64, 64 + m))
    bridge = bytes(range(32, 32 + b))
    e, a, cs, h = bytes([0]), bytes([1]), range(2, 2 + k), bytes([2 + k])
    text = u + a + bridge + u[:d] + e + bridge + u + h + b"".join(u[1:] + bytes([c]) for c in cs)
    n = len(text)
    sa, isa, srots = cyclic_sa(text)
    bwt, psi, first = bwt_and_psi(text, sa, isa)
    x0 = isa[0]

    r_runs = 1 + sum(1 for i in range(1, n) if bwt[i] != bwt[i - 1])
    r_psi = 1 + sum(1 for i in range(1, n) if psi[i] != psi[i - 1] + 1)

    target = len(u) + len(a) + len(bridge) + d + len(e)
    blocked_pos = target + b + d  # p = 258
    # Count M_4(16) vs M_prefix(16) across all positions in [0, n - L]
    m4_missed = 0
    mpref_missed = 0
    classes_16, r2c_16 = prefix_classes(srots, threshold)

    # Sparse writer marks at target + copy landings
    sparse_marks = [target, target + b, blocked_pos, target + b + d + 1]
    sparse_cuts = set()
    for p in sparse_marks:
        lo, hi = backward_search_rlbwt(bwt, text[p:p + threshold])
        sparse_cuts.add(lo)
        sparse_cuts.add((hi + 1) % n)
    snodes, sroot, spr, ssteps = fl_rauzy_primary_shifted(psi, x0, sparse_cuts)
    slm = first_visit_min_sa(snodes, sroot, len(spr))
    lo_b, hi_b = backward_search_rlbwt(bwt, text[blocked_pos:blocked_pos + threshold])
    mu_blocked = interval_min_from_pieces(spr, slm, lo_b, hi_b)
    assert mu_blocked == 32 and abs(isa[blocked_pos] - isa[32]) == 5 > k
    assert not k_local_has_source(text, sa, isa, k, threshold, blocked_pos, strict=True)

    # Full all-class FL refinement on 22:25 witness
    all_cuts = [lo for lo, _ in classes_16]
    anodes, aroot, apr, asteps = fl_rauzy_primary_shifted(psi, x0, all_cuts)
    alm = first_visit_min_sa(anodes, aroot, len(apr))
    mu_all = [interval_min_from_pieces(apr, alm, lo, hi) for lo, hi in classes_16]

    for p in range(n - threshold + 1):
        has_unr = any(text[q:q + threshold] == text[p:p + threshold] for q in range(max(0, p - threshold + 1)))
        has_k4 = k_local_has_source(text, sa, isa, k, threshold, p, strict=True)
        has_pref = mu_all[r2c_16[isa[p]]] <= p - threshold
        if has_unr and not has_k4:
            m4_missed += 1
        if has_unr != has_pref:
            mpref_missed += 1
    assert m4_missed == m - threshold  # all 144 interior eligible starts of the second U lack a k=4 local source!
    assert mpref_missed == 0

    # 2. Exhaustive M_k(L) vs M_prefix(L) and piece-count comparison on binary primitive words 4 <= n <= 10
    total_words = 0
    missed_k = {1: 0, 2: 0, 3: 0}
    missed_pref = 0
    sum_r = 0
    sum_r_psi = 0
    sum_ref_pieces = 0
    sum_slp_nodes = 0
    for n2 in range(4, 11):
        for tup in product(range(2), repeat=n2):
            t2 = bytes(tup)
            if not is_primitive(t2):
                continue
            sa2, isa2, srots2 = cyclic_sa(t2)
            bwt2, psi2, _ = bwt_and_psi(t2, sa2, isa2)
            r2 = 1 + sum(1 for i in range(1, n2) if bwt2[i] != bwt2[i - 1])
            rp2 = 1 + sum(1 for i in range(1, n2) if psi2[i] != psi2[i - 1] + 1)
            sum_r += r2
            sum_r_psi += rp2
            total_words += 1
            for L2 in (2, 3):
                c2, r2c2 = prefix_classes(srots2, L2)
                nd2, rt2, pr2, _ = fl_rauzy_primary_shifted(psi2, isa2[0], [lo for lo, _ in c2])
                lm2 = first_visit_min_sa(nd2, rt2, len(pr2))
                mu2 = [interval_min_from_pieces(pr2, lm2, lo, hi) for lo, hi in c2]
                if L2 == 3:
                    sum_ref_pieces += len(pr2)
                    sum_slp_nodes += len(nd2)
                for p in range(n2 - L2 + 1):
                    has_unr = any(t2[q:q + L2] == t2[p:p + L2] for q in range(p))
                    if has_unr != (mu2[r2c2[isa2[p]]] < p):
                        missed_pref += 1
                    if has_unr:
                        for kk in (1, 2, 3):
                            if not k_local_has_source(t2, sa2, isa2, kk, L2, p, strict=False):
                                missed_k[kk] += 1

    assert missed_pref == 0 and missed_k[1] > missed_k[2] > missed_k[3] > 0
    print(f"C5 PASS: 22:25 witness (n={n}, r={r_runs}, r_psi={r_psi}, k=4, L=16): "
          f"M_4(16)={m4_missed} vs M_prefix(16)=0; blocked p={blocked_pos} -> mu={mu_blocked} (rank_dist=5); "
          f"sparse 4-mark FL IET={len(spr)} pieces / {len(snodes)} SLP nodes ({ssteps} steps), "
          f"all-{len(classes_16)}-class FL IET={len(apr)} pieces / {len(anodes)} SLP nodes ({asteps} steps).")
    print(f"         Exhaustive binary n=4..10 ({total_words} primitive words, L in {{2,3}}): "
          f"M_prefix=0 vs M_1={missed_k[1]}, M_2={missed_k[2]}, M_3={missed_k[3]}; "
          f"mean r={sum_r/total_words:.2f}, r_psi={sum_r_psi/total_words:.2f}, "
          f"all-L3 refined pieces={sum_ref_pieces/total_words:.2f}, SLP nodes={sum_slp_nodes/total_words:.2f}.")


def main():
    suite_c1()
    suite_c2()
    suite_c3()
    suite_c4()
    suite_c5()
    print("ALL CHECKS C1-C5 PASSED")


if __name__ == "__main__":
    main()
