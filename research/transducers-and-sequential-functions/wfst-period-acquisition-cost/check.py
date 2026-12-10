#!/usr/bin/env python3
"""Check the frozen PR25 extractor against independently evaluated unary tails."""

from pathlib import Path
import subprocess


PIN = "de5ecd5cf954ed9ec80d76e040d4cda1c030e87f"
SOURCE = "library/realisations/wfst_affine_period_collapse_check.py"


class CountedRows:
    def __init__(self, rows):
        self.rows = rows
        self.reads = 0

    def __getitem__(self, key):
        self.reads += 1
        return self.rows[key]


def main():
    repo = Path(__file__).resolve().parents[3]
    code = subprocess.check_output(
        ["git", "show", f"{PIN}:{SOURCE}"], cwd=repo, text=True
    )
    source = {"__name__": "frozen_pr25"}
    exec(compile(code, f"{PIN}:{SOURCE}", "exec"), source)
    print("source", PIN)
    print("N quotient_classes mu_D h_D tau_min p_min output_reads prefix_words")
    for n in (*range(1, 33), 64):
        # Tail states are 0,...,n; state n+1 is the zero reference.
        delta = [[i + 1] for i in range(n)] + [[n], [n + 1]]
        weights = [[1] for _ in range(n)] + [[0], [0]]
        fst = source["WeightedFST"](("a",), delta, weights)
        part, count, qdelta, qout = source[
            "build_relative_increment_moore_quotient"
        ](fst)
        counted_delta, counted_out = CountedRows(qdelta), CountedRows(qout)
        data = (part, count, counted_delta, counted_out)
        result = source["minimal_affine_params_via_quotient"](
            fst, data, ("a",), n + 1, 0
        )
        tau, period, drift, prefix, cycle, mu, h = result
        assert (tau, period, drift, mu, h) == (n, 1, 0, n, 1)
        assert prefix == list(range(n + 1)) and cycle == [0]
        assert counted_delta.reads == counted_out.reads == n + 1
        # Direct state execution and the closed form independently check output.
        left, right, difference = n + 1, 0, 0
        for j in range(3 * n + 4):
            assert difference == min(j, n)
            assert source["eval_minimal_affine"](
                tau, period, drift, prefix, cycle, j
            ) == difference
            difference += weights[right][0] - weights[left][0]
            left, right = delta[left][0], delta[right][0]
        # Every two tail classes have different residual streams.
        assert len({part[(n + 1, i)] for i in range(n + 1)}) == n + 1
        print(n, count, mu, h, tau, period, counted_out.reads, len(prefix))
    print("PASS: 33 unary-tail instances; explicit transient cost and source reads agree")


if __name__ == "__main__":
    main()
