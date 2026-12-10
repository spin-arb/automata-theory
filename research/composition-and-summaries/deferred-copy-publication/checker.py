#!/usr/bin/env python3
"""Finite abstract publication models, not a machine-memory or BWT test."""
from itertools import combinations, product
import json

FIELDS = ('src', 'length', 'landing', 'visits')

def certs(word, dst):
    # Unit-edge path; all donor bytes lie before the destination.
    return [(src, length, dst + length, length)
            for length in range(1, min(dst, len(word)-dst)+1)
            for src in range(dst-length+1)
            if word[src:src+length] == word[dst:dst+length]]

def valid(word, dst, cert):
    src, length, landing, visits = cert
    return (length > 0 and src >= 0 and src+length <= dst and
            dst+length <= len(word) and landing == dst+length and
            visits == length and word[src:src+length] == word[dst:dst+length])

def schedules(nw, nr):
    for ws in combinations(range(nw+nr), nw):
        ws = set(ws)
        yield ''.join('W' if i in ws else 'R' for i in range(nw+nr))

def read_model(old, new, mode, order):
    # All operations are sequentially consistent scalar steps. In particular,
    # no real-language permission to race on non-atomic data is assumed here.
    state = dict(zip(FIELDS, old))
    state.update(ready=True, version=0)
    if mode == 'plain':
        writes = list(zip(FIELDS, new)); reads = list(FIELDS)
    elif mode == 'ready':
        writes = [('ready', False), *zip(FIELDS, new), ('ready', True)]
        reads = ['ready', *FIELDS, 'ready']
    else:
        writes = [('version', 1), *zip(FIELDS, new), ('version', 2)]
        reads = ['version', *FIELDS, 'version']
    wi = ri = 0
    observed = []
    for op in order:
        if op == 'W':
            key, value = writes[wi]; state[key] = value; wi += 1
        else:
            observed.append(state[reads[ri]]); ri += 1
    if mode == 'plain':
        return True, tuple(observed)
    if mode == 'ready':
        return observed[0] and observed[-1], tuple(observed[1:-1])
    return observed[0] == observed[-1] and observed[0] % 2 == 0, tuple(observed[1:-1])

def main():
    report = {'bound': 'binary words length 1..7; donors strictly before destination',
              'words': 0, 'valid_pairs': 0, 'mixed_tuples': 0,
              'first_landing_failure': None, 'first_byte_failure': None}
    for n in range(1, 8):
        for word in map(''.join, product('01', repeat=n)):
            report['words'] += 1
            for dst in range(n):
                cs = certs(word, dst)
                for old, new in product(cs, repeat=2):
                    report['valid_pairs'] += 1
                    assert valid(word, dst, old) and valid(word, dst, new)
                    # All whole-certificate selections are sound, regardless
                    # of order. Every fieldwise mix is independently checked.
                    for mask in product((0, 1), repeat=4):
                        mixed = tuple((old, new)[mask[i]][i] for i in range(4))
                        report['mixed_tuples'] += 1
                        witness = dict(word=word, dst=dst, old=old, new=new, mixed=mixed)
                        s, length, landing, visits = mixed
                        if (landing != dst+length or visits != length) and report['first_landing_failure'] is None:
                            report['first_landing_failure'] = witness
                        if (s+length <= dst and dst+length <= n and
                            word[s:s+length] != word[dst:dst+length] and report['first_byte_failure'] is None):
                            report['first_byte_failure'] = witness
    # Fixed pair with a byte mismatch possible and individually valid geometry.
    word, dst, old, new = '00100', 3, (1, 1, 4, 1), (0, 2, 5, 2)
    assert not valid(word, dst, (1, 2, 5, 2))  # geometry-correct, byte-wrong mix
    assert not valid('0000', 2, (0, 1, 4, 1))  # wrong landing
    model = {}
    for mode, size in [('plain', 4), ('ready', 6), ('version', 6)]:
        accepted = bad = total = 0; first_bad = None
        for order in schedules(size, size):
            total += 1
            ok, result = read_model(old, new, mode, order)
            if ok:
                accepted += 1
                if not valid(word, dst, result):
                    bad += 1
                    if first_bad is None:
                        first_bad = dict(schedule=order, result=result)
                if mode == 'version':
                    assert result in (old, new)
        model[mode] = dict(schedules=total, accepted=accepted, invalid=bad, first_bad=first_bad)
    assert model['plain']['invalid'] > 0 and model['ready']['invalid'] > 0
    assert model['version']['invalid'] == 0
    assert len(report['first_landing_failure']['word']) == 4
    assert len(report['first_byte_failure']['word']) == 5
    report['interleavings'] = model
    # Independent epoch and boundary countermodels: old valid tuple is invalid
    # in another word; unchanged tuple can be too long for a lane ending at 4.
    assert valid('00100', 3, new) and not valid('00101', 3, new)
    assert new[2] > 4
    report['stale_epoch'] = {'old_word': '00100', 'new_word': '00101', 'dst': 3, 'certificate': new}
    print(json.dumps(report, indent=2, sort_keys=True))

if __name__ == '__main__':
    main()
