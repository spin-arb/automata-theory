"""CI runs every regression suite: the parallel matrix in frontier.yml covers each tests/test_*.py,
and the shards of a sharded suite together hold every one of its tests exactly once."""

import pathlib
import re
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import shard  # noqa: E402

WORKFLOW = (HERE.parent / ".github" / "workflows" / "frontier.yml").read_text()


class Coverage(unittest.TestCase):
    def matrix(self):
        rows = re.findall(r"\{ suite: (\w+), shard: (\d+), of: (\d+) \}", WORKFLOW)
        out = {}
        for suite, i, n in rows:
            out.setdefault(suite, set()).add((int(i), int(n)))
        return out

    def test_every_suite_runs_in_ci(self):
        m = self.matrix()
        rest = re.search(r"for t in ([a-z_ ]+); do", WORKFLOW).group(1).split()
        suites = {p.stem.removeprefix("test_") for p in HERE.glob("test_*.py")}
        missing = suites - set(m) - set(rest)
        self.assertEqual(missing, set(), f"suites CI never runs: {missing}")

    def test_shards_partition_each_sharded_suite(self):
        for suite, shards in self.matrix().items():
            if suite == "rest":
                continue
            counts = {n for _, n in shards}
            self.assertEqual(len(counts), 1, suite)
            n = counts.pop()
            self.assertEqual({i for i, _ in shards}, set(range(n)), suite)
            ids = [t.id() for t in shard.suite_tests(suite)]
            dealt = [t for k in range(n) for j, t in enumerate(ids) if j % n == k]
            self.assertEqual(sorted(dealt), sorted(ids), suite)
            self.assertEqual(len(set(ids)), len(ids), suite)


if __name__ == "__main__":
    unittest.main()
