"""The transferred protocol, run on this repository's own frontier state (frontier/TRANSFER.md).

The other suites test the mechanisms on hermetic fixtures, as they did in mibz2. This one seeds a
disposable bare remote with *this* checkout's frontier, library and instruction files, then
exercises the loop as independent participants would: `check`, `brief --rules` on a fresh clone,
an acquisition race for one investigation, coexisting investigations in one programme, a refused
conflicting record path, `verify` and `release`, and the swarm settings. It also covers the
transfer's own adaptations: the unconfigured workstation queue, the coverage contrast and the
release-path configuration. Nothing here touches a real remote.
"""

from __future__ import annotations

import concurrent.futures
import importlib.util
import os
import pathlib
import re
import shutil
import subprocess
import sys
import tempfile
import unittest

REPO_ROOT = pathlib.Path(__file__).resolve().parents[1]
GIT_ENV = {
    "GIT_AUTHOR_NAME": "Transfer Test",
    "GIT_AUTHOR_EMAIL": "transfer-test@example.invalid",
    "GIT_COMMITTER_NAME": "Transfer Test",
    "GIT_COMMITTER_EMAIL": "transfer-test@example.invalid",
    "FRONTIER_PRESENCE": "off",
}
SEED_PATHS = ("frontier", "library", "sources", "docs", "CLAUDE.md", "AGENTS.md",
              "GEMINI.md", "CHATGPT.md", "README.md", ".gitignore")


def _git(cwd, *args):
    res = subprocess.run(["git", "-C", str(cwd), *args], capture_output=True, text=True,
                         env={**os.environ, **GIT_ENV})
    if res.returncode:
        raise AssertionError(f"git {' '.join(args)}: {res.stdout}{res.stderr}")
    return res.stdout.strip()


def _load(path, name):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod


class RepositoryState(unittest.TestCase):
    """This repository's actual frontier on a throwaway origin."""

    def setUp(self):
        self._td = tempfile.TemporaryDirectory(prefix="transfer-")
        tmp = pathlib.Path(self._td.name)
        self.tmp = tmp
        self.remote = tmp / "origin.git"
        _git(tmp, "init", "--bare", "-b", "master", str(self.remote))
        seed = tmp / "seed"
        _git(tmp, "clone", str(self.remote), str(seed))
        for rel in SEED_PATHS:
            src = REPO_ROOT / rel
            if src.is_dir():
                shutil.copytree(src, seed / rel, ignore=shutil.ignore_patterns(
                    "__pycache__", "STATUS.md"))
            elif src.exists():
                (seed / rel).parent.mkdir(parents=True, exist_ok=True)
                shutil.copy2(src, seed / rel)
        _git(seed, "add", ".")
        _git(seed, "commit", "-q", "-m", "seed")
        _git(seed, "push", "-q", "origin", "master")

    def tearDown(self):
        self._td.cleanup()

    def clone(self, name):
        dst = self.tmp / name
        _git(self.tmp, "clone", "-q", str(self.remote), str(dst))
        _git(dst, "config", "--local", "user.name", GIT_ENV["GIT_AUTHOR_NAME"])
        _git(dst, "config", "--local", "user.email", GIT_ENV["GIT_AUTHOR_EMAIL"])
        return dst

    def run_tool(self, repo, tool, *args):
        return subprocess.run([sys.executable, str(repo / "frontier" / "tools" / tool), *args],
                              cwd=str(repo), capture_output=True, text=True,
                              env={**os.environ, **GIT_ENV})

    def claim_investigation(self, repo, slug, mechanism, *paths):
        extra = [a for p in paths for a in ("--path", p)]
        return self.run_tool(repo, "frontier.py", "claim", "monoids-and-congruences", "--investigation",
                             slug, "--mechanism", mechanism, "--question",
                             f"Establish the construction of {mechanism}", "--by", "test", *extra)

    @staticmethod
    def session(out):
        m = re.search(r"your session is (\S+)", out)
        return m.group(1) if m else None

    def test_check_and_brief_on_a_fresh_clone(self):
        a = self.clone("a")
        chk = self.run_tool(a, "frontier.py", "check")
        self.assertEqual(chk.returncode, 0, chk.stdout + chk.stderr)
        brief = self.run_tool(a, "frontier.py", "brief", "--rules", "--can", "shell,long-context")
        out = brief.stdout
        self.assertEqual(brief.returncode, 0, out + brief.stderr)
        self.assertIn("The loop: autonomous work towards an operative theory of finite-state computation", out)
        self.assertIn("## Workstation\n- not configured", out)
        self.assertNotIn("Workstation replenishment pressure", out)
        self.assertIn("- none: no release tag on origin and no released software", out)
        self.assertNotIn("documented 0% vs verified 0%", out)
        self.assertNotIn("whole-queue evidence unavailable", out)
        r2r = out.split("## Result-to-release", 1)[1].split("\n## ", 1)[0]
        for prog in ("automata-foundations", "monoids-and-congruences", "order-and-geometry"):
            self.assertNotIn(prog, r2r)
        for prog in ("automata-foundations", "monoids-and-congruences", "order-and-geometry",
                     "construction-discovery", "explore"):
            self.assertIn(prog, out)
        self.assertNotIn("mibz2 has", out)

    def test_swarm_settings_are_this_projects(self):
        a = self.clone("a")
        res = self.run_tool(a, "swarm.py", "settings")
        self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
        self.assertIn("launch target: 8", res.stdout)
        self.assertIn("flux: enabled 0", res.stdout)
        self.assertIn("pulse: enabled 0", res.stdout)

    def test_race_coexistence_conflict_verify_release(self):
        a, b, c = self.clone("a"), self.clone("b"), self.clone("c")
        # Two participants race for the same investigation: exactly one acquires it.
        with concurrent.futures.ThreadPoolExecutor(2) as pool:
            runs = list(pool.map(lambda r: self.claim_investigation(
                r, "cycle-sorts-front", "construction:cycle-sorts:decomposition", "library/constructions/cycle-sorts/"),
                (a, b)))
        won = [r for r in runs if r.returncode == 0]
        self.assertEqual(len(won), 1, [r.stdout + r.stderr for r in runs])
        winner = a if runs[0].returncode == 0 else b
        loser = b if winner is a else a
        sess = self.session(won[0].stdout)
        self.assertTrue(sess, won[0].stdout)
        # A different range of the same programme coexists.
        other = self.claim_investigation(loser, "tree-path-front", "construction:tree-path:decomposition",
                                         "library/constructions/tree-path/")
        self.assertEqual(other.returncode, 0, other.stdout + other.stderr)
        # The same record path under a new slug and mechanism is refused.
        clash = self.claim_investigation(c, "cycle-sorts-again", "construction:cycle-sorts:alternative",
                                         "library/constructions/cycle-sorts/")
        self.assertNotEqual(clash.returncode, 0, clash.stdout)
        # The holder verifies; a wrong session does not.
        hid = "monoids-and-congruences--cycle-sorts-front"
        ok = self.run_tool(winner, "frontier.py", "verify", hid, "--session", sess)
        self.assertEqual(ok.returncode, 0, ok.stdout + ok.stderr)
        bad = self.run_tool(loser, "frontier.py", "verify", hid, "--session", "0" * 12)
        self.assertNotEqual(bad.returncode, 0)
        # Release, then the range can be acquired afresh.
        rel = self.run_tool(winner, "frontier.py", "release", hid, "--session", sess)
        self.assertEqual(rel.returncode, 0, rel.stdout + rel.stderr)
        again = self.claim_investigation(c, "cycle-sorts-front", "construction:cycle-sorts:decomposition",
                                         "library/constructions/cycle-sorts/")
        self.assertEqual(again.returncode, 0, again.stdout + again.stderr)

    def test_clean_departure_and_hold_ceiling(self):
        a = self.clone("departing")
        import tomllib
        self.assertEqual(tomllib.loads((a / "frontier/limits.toml").read_text())["max_live_holds"], 16)
        result = self.run_tool(a, "swarm.py", "depart")
        self.assertEqual(result.returncode, 0, result.stdout + result.stderr)
        self.assertIn("departure: work preserved", result.stdout)



class Bootstrap(unittest.TestCase):
    """The change that installs the frontier passes `check` against a master without one."""

    def test_install_passes_and_a_broken_master_frontier_still_fails(self):
        with tempfile.TemporaryDirectory(prefix="bootstrap-") as td:
            tmp = pathlib.Path(td)
            remote = tmp / "origin.git"
            _git(tmp, "init", "--bare", "-b", "master", str(remote))
            work = tmp / "work"
            _git(tmp, "clone", "-q", str(remote), str(work))
            (work / "README.md").write_text("# empty\n")
            _git(work, "add", ".")
            _git(work, "commit", "-q", "-m", "initial")
            _git(work, "push", "-q", "origin", "master")
            for rel in ("frontier", "library", "sources", "docs"):
                shutil.copytree(REPO_ROOT / rel, work / rel,
                                ignore=shutil.ignore_patterns("__pycache__", "STATUS.md"))
            run = lambda: subprocess.run(
                [sys.executable, str(work / "frontier/tools/frontier.py"), "check"], cwd=str(work),
                capture_output=True, text=True, env={**os.environ, **GIT_ENV})
            res = run()
            self.assertEqual(res.returncode, 0, res.stdout + res.stderr)
            self.assertIn("origin/master has no frontier yet", res.stdout)
            # A master whose frontier exists but whose configuration is broken is not exempt.
            other = tmp / "other"
            _git(tmp, "clone", "-q", str(remote), str(other))
            (other / "frontier").mkdir()
            (other / "frontier" / "config.toml").write_text("max_live_holds = [broken\n")
            _git(other, "add", ".")
            _git(other, "commit", "-q", "-m", "broken")
            _git(other, "push", "-q", "origin", "master")
            _git(work, "fetch", "-q", "origin")
            res = run()
            self.assertNotEqual(res.returncode, 0, res.stdout)
            self.assertIn("invalid frontier configuration on origin/master", res.stdout)


class Adaptations(unittest.TestCase):
    """The transfer's own changes to the mechanisms."""

    @classmethod
    def setUpClass(cls):
        cls.rc = _load(REPO_ROOT / "frontier" / "tools" / "research_conditions.py", "rc_t")
        cls.fr = _load(REPO_ROOT / "frontier" / "tools" / "frontier.py", "fr_t")

    def test_coverage_contrast_names_complementary_gaps(self):
        rows = [
            {"target": "ch2", "part": "2.3", "documented": "80% (12 of 15)",
             "verified": "10% (20 of 200)"},
            {"target": "ch1", "part": "1.2", "documented": "5% (1 of 20)",
             "verified": "90% (180 of 200)"},
            {"target": "ch3", "part": "3.2", "documented": "unknown",
             "verified": "0%"},
        ]
        enc = self.rc.regime_contrasts(rows)
        keys = [e["key"] for e in enc]
        self.assertIn("regime:ch1/ch2", keys)
        self.assertNotIn("surface:ch3", keys)  # unknown contributes nothing, never zero
        same = [{"target": "intro", "part": "1-2", "documented": "0%", "verified": "0%"}]
        self.assertEqual(self.rc.regime_contrasts(same), [])  # equal coverage is no contrast
        self.assertTrue(all(e["kind"] == self.rc.REGIME for e in enc))

    def test_release_paths_are_configuration(self):
        self.assertEqual(list(self.fr.RELEASE_PATHS), ["software", "pyproject.toml"])
        self.assertEqual(list(self.fr.RECALIBRATION_PATHS), [])
        errs = self.fr.config_field_errors({"release_paths": "src"})
        self.assertTrue(any("release_paths" in e for e in errs))
        self.assertEqual(self.fr.config_field_errors({"release_paths": ["software"]}), [])

    def test_knowledge_paths_are_not_software(self):
        res = self.fr.classify_release_paths(["library/structures/example.toml",
                                              "sources/registry.tsv", "research/x/log.md"])
        self.assertEqual(res["performance_inputs"], [])


if __name__ == "__main__":
    unittest.main()
