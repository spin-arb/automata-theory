#!/usr/bin/env python3
"""Exact entropy checks and a two-level class-encoded rank dictionary.

Standard library only. The word-RAM proof concerns packed word operations;
Python integers provide a convenient exact executable model, not a timing claim.
"""
from itertools import combinations, product
from math import comb
from random import Random


class EncodedRank:
    def __init__(self, bits):
        self.length = len(bits)
        self.block = max(1, (self.length.bit_length() - 1) // 2)
        self.group = max(1, self.length.bit_length() - 1)
        b = self.block
        # Every possible class pattern is included; this is charged in the proof.
        self.decode = {}
        self.widths = [(comb(b, c) - 1).bit_length() for c in range(b + 1)]
        encode = {}
        for c in range(b + 1):
            for index, positions in enumerate(combinations(range(b), c)):
                mask = sum(1 << p for p in positions)
                encode[mask] = (c, index)
                self.decode[c, index] = tuple(
                    (mask & ((1 << t) - 1)).bit_count() for t in range(b + 1)
                )
        self.supers, self.locals, self.classes = [], [], []
        self.codes = 0
        total_rank = total_offset = 0
        for k, start in enumerate(range(0, self.length, b)):
            if k % self.group == 0:
                self.supers.append((total_rank, total_offset))
            base_rank, base_offset = self.supers[-1]
            self.locals.append((total_rank - base_rank, total_offset - base_offset))
            mask = sum(bit << i for i, bit in enumerate(bits[start:start + b]))
            c, index = encode[mask]
            width = self.widths[c]
            self.classes.append(c)
            self.codes |= index << total_offset
            total_rank += c
            total_offset += width
        self.total = total_rank

    def rank(self, end):
        """Number of one bits in [0,end), allowing both endpoints."""
        assert 0 <= end <= self.length
        if end == self.length:
            return self.total
        k, within = divmod(end, self.block)
        sr, so = self.supers[k // self.group]
        lr, lo = self.locals[k]
        c = self.classes[k]
        width = self.widths[c]
        code = (self.codes >> (so + lo)) & ((1 << width) - 1)
        return sr + lr + self.decode[c, code][within]


def check_entropy():
    cases = 0
    for K in range(2, 129):
        for M in range(2, K + 1):
            N, d = K - 1, min(M - 1, K - M)
            count = comb(N, M - 1)
            assert count == comb(N, d)
            if d == 0:
                assert count == 1
            else:
                assert 1 <= d <= N // 2
                # Exact integer forms of lower bound and a looser e<3 upper.
                assert count * d ** d >= N ** d
                assert count * d ** d <= (3 * N) ** d
            cases += 1
    for M in (2, 4, 16, 256, 65536):
        assert comb(M, M - 1) == M  # K=M+1: log M, not Omega(M).
        assert comb(M - 1, M - 1) == 1  # K=M: zero distinguishing bits.
    print(f"entropy: {cases} parameter pairs; both near-diagonal families verified")


def check_rank():
    instances = queries = 0
    for length in range(1, 13):
        for bits in product((0, 1), repeat=length):
            index = EncodedRank(bits)
            expected = 0
            for end in range(length + 1):
                assert index.rank(end) == expected
                if end < length:
                    expected += bits[end]
                queries += 1
            instances += 1
    rng = Random(20261210)
    for _ in range(100):
        length = rng.randrange(13, 4097)
        bits = [rng.randrange(2) for _ in range(length)]
        # A boundary vector has no cut at 0; every other pattern is allowed.
        bits[0] = 0
        index = EncodedRank(bits)
        expected = 0
        for j in range(length):
            expected += bits[j]
            assert index.rank(j + 1) == expected  # exact stretch index
            queries += 1
        instances += 1
    print(f"rank: {instances} vectors and {queries} exact prefix/location queries")


if __name__ == '__main__':
    check_entropy()
    check_rank()
    print('ALL CHECKS PASSED')
