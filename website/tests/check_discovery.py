"""Check that a newly committed library record is published with no website edit.

In a temporary clone, commit a synthetic record that depends on an existing record and
names a research file, build the site with the unchanged website/ directory, and check that
the record is routed, navigable, catalogued, searchable and backlinked, and that the website
directory is untouched. Without zensical on the PATH, the generated pages, navigation and
catalogue are checked instead of the rendered site and its search index. check_site.py runs this.
"""
import json
import os
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile


SITE = Path(__file__).resolve().parents[1]
ROOT = SITE.parent
RECORD = """# Law: a discovery probe

- **id:** `discovery-probe`
- **kind:** `law`
- **standing:** `proved` (synthetic record for the publication test)
- **statement:** Every word $w$ satisfies $|w| \\ge 0$.
- **sources:** none; see research/composition-and-summaries/unknown-entry-interval-summary/check.py
- **dependencies:** [the shared-prefix left-multiplier kernel](shared-prefix-left-multiplier-kernel.md)

---

The probe links an [unreviewed page](https://example.com/unreviewed), which must keep only its text.
"""


def run(*args, cwd):
    subprocess.run(args, cwd=cwd, check=True)


def main():
    with tempfile.TemporaryDirectory() as temporary:
        clone = Path(temporary) / "repo"
        run("git", "clone", "--quiet", "--no-hardlinks", str(ROOT), str(clone), cwd=temporary)
        # Test the website code as it stands, not only as committed.
        shutil.rmtree(clone / "website")
        shutil.copytree(SITE, clone / "website", ignore=shutil.ignore_patterns(
            "_build", "_stage", "node_modules", "__pycache__"))
        (clone / "website/node_modules").symlink_to(SITE / "node_modules")
        before = subprocess.check_output(["git", "status", "--porcelain", "--", "website"], cwd=clone, text=True)
        (clone / "library/laws/discovery-probe.md").write_text(RECORD)
        env = dict(os.environ, GIT_AUTHOR_NAME="probe", GIT_AUTHOR_EMAIL="probe@example.invalid",
                   GIT_COMMITTER_NAME="probe", GIT_COMMITTER_EMAIL="probe@example.invalid")
        subprocess.run(["git", "add", "library/laws/discovery-probe.md"], cwd=clone, check=True)
        subprocess.run(["git", "commit", "--quiet", "-m", "Add a discovery probe (#9999)"], cwd=clone, check=True, env=env)
        env = dict(os.environ, AUTOMATA_THEORY_DISCOVERY_CLONE="1")
        rendered = shutil.which("zensical") is not None
        subprocess.run([sys.executable, "website/build.py"] + ([] if rendered else ["--generate-only"]),
                       cwd=clone, check=True, env=env)
        if rendered:
            subprocess.run([sys.executable, "website/tests/check_site.py"], cwd=clone, check=True, env=env)

        after = subprocess.check_output(["git", "status", "--porcelain", "--", "website"], cwd=clone, text=True)
        assert before == after, "the build must not need a website edit"
        stage = clone / "website/_stage"
        source = (stage / "docs/discovery-probe.md").read_text()
        assert "a discovery probe" in source
        assert "example.com" not in source, "unreviewed external links keep only their text"
        assert "unreviewed page" in source
        assert "/pull/9999" in source, "provenance names the introducing integration"
        assert "research/composition-and-summaries/unknown-entry-interval-summary/check.py" in source
        assert "$|w| \\ge 0$" in source
        assert "discovery-probe.md" in (stage / "docs/catalogue.md").read_text()
        assert "discovery-probe.md" in (stage / "docs/shared-prefix-left-multiplier-kernel.md").read_text(), \
            "backlink from the dependency"
        assert '"discovery-probe.md"' in (stage / "zensical.toml").read_text(), "navigation lists the record"
        if rendered:
            built = clone / "website/_build"
            assert "discovery-probe/" in (built / "shared-prefix-left-multiplier-kernel/index.html").read_text()
            items = json.loads((built / "search.json").read_text())["items"]
            assert any(i["location"].startswith("discovery-probe/") and "discovery-probe" in i["text"] for i in items)
        # A publication-safety exception withholds the record and reports why.
        manifest = clone / "website/public.toml"
        manifest.write_text(manifest.read_text() + '"library/laws/discovery-probe.md" = "test exception"\n')
        run(sys.executable, "website/build.py", "--generate-only", cwd=clone)
        report = json.loads((clone / "website/_stage/publication.json").read_text())
        assert "library/laws/discovery-probe.md" not in report["records"]
        assert report["excluded"]["library/laws/discovery-probe.md"] == "publication exception: test exception"
        assert not (clone / "website/_stage/docs/discovery-probe.md").exists()
        print("A new record was published, navigable, catalogued, backlinked"
              + (" and searchable" if rendered else " (generated pages; search needs zensical)")
              + " with no website edit; an exception withholds it.")


if __name__ == "__main__":
    main()
