"""Run one shard of a regression suite, so CI can run a long suite as parallel jobs.

    python3 tests/shard.py SUITE INDEX COUNT    run tests i with i % COUNT == INDEX
    python3 tests/shard.py SUITE --list         print the suite's test ids, one per line

SUITE is the name after `test_` (e.g. `frontier`). Test ids are taken in the loader's stable
order and dealt round-robin, so every test lands in exactly one shard and the shards of a suite
together are the whole suite: nothing is skipped to save time. `tests/test_shards.py` checks that
the CI matrix still covers every suite. Exit status is unittest's.
"""

import importlib.util
import pathlib
import sys
import unittest

HERE = pathlib.Path(__file__).resolve().parent


def suite_tests(name):
    path = HERE / f"test_{name}.py"
    spec = importlib.util.spec_from_file_location(f"test_{name}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses and pickling resolve the module by name
    spec.loader.exec_module(mod)
    found = []

    def walk(s):
        for t in s:
            if isinstance(t, unittest.TestSuite):
                walk(t)
            else:
                found.append(t)

    walk(unittest.defaultTestLoader.loadTestsFromModule(mod))
    return found


def main(argv):
    if len(argv) == 2 and argv[1] == "--list":
        for t in suite_tests(argv[0]):
            print(t.id())
        return 0
    if len(argv) != 3:
        print(__doc__, file=sys.stderr)
        return 2
    name, index, count = argv[0], int(argv[1]), int(argv[2])
    if not 0 <= index < count:
        print(f"shard index {index} is outside 0..{count - 1}", file=sys.stderr)
        return 2
    tests = suite_tests(name)
    mine = unittest.TestSuite(t for i, t in enumerate(tests) if i % count == index)
    print(f"test_{name}: shard {index + 1}/{count}, {mine.countTestCases()} of {len(tests)} tests",
          flush=True)
    result = unittest.TextTestRunner(verbosity=1).run(mine)
    return 0 if result.wasSuccessful() else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
