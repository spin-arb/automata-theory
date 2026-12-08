#!/usr/bin/env python3
"""The exact-head merge check (frontier/OPERATIONS.md, "The merge gates").

    head-sha --pr N --sha SHA [--merged]   exit 0 only if SHA is the PR's exact full head;
                                           with --merged, only if the PR is merged at that head

Exit status: 0 when the check passes, 1 when it does not, 2 on a usage or network error.
Nothing here posts, edits or deletes anything. GitHub reads go through the REST API
(GITHUB_TOKEN if set, else unauthenticated).

The repository is this checkout's GitHub origin (or $GITHUB_REPOSITORY in Actions), never a
hard-coded name: transferred from lmmx/mibz2 on 4 December 2026, where it was fixed to that
repository. Reads use `gh api` when the GitHub CLI is installed (it carries the session's
credentials, which a private repository needs), else urllib with GH_TOKEN or GITHUB_TOKEN.
"""

import argparse
import json
import os
import pathlib
import re
import shutil
import subprocess
import sys
import urllib.parse
import urllib.request

API_ROOT = "https://api.github.com/repos/"


def repository():
    """owner/name of this checkout's GitHub origin, or $GITHUB_REPOSITORY; ValueError otherwise."""
    env = os.environ.get("GITHUB_REPOSITORY", "")
    if re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", env):
        return env
    proc = subprocess.run(["git", "-C", str(pathlib.Path(__file__).resolve().parents[2]),
                           "remote", "get-url", "origin"], capture_output=True, text=True)
    remote = proc.stdout.strip()
    if proc.returncode or not remote:
        raise ValueError("no origin remote: cannot tell which repository to check")
    if remote.startswith("git@github.com:"):
        name = remote.split(":", 1)[1]
    else:
        url = urllib.parse.urlsplit(remote)
        if url.hostname == "github.com":
            name = url.path.lstrip("/")
        elif url.hostname in ("localhost", "127.0.0.1", "::1", "local_proxy") and \
                url.path.startswith("/git/"):
            name = url.path.removeprefix("/git/")
        else:
            raise ValueError(f"origin {remote!r} is not a GitHub repository")
    name = name.rstrip("/").removesuffix(".git")
    if not re.fullmatch(r"[A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+", name):
        raise ValueError(f"cannot read a repository name from origin {remote!r}")
    return name


def get(url):
    if shutil.which("gh") and url.startswith("https://api.github.com/"):
        proc = subprocess.run(["gh", "api", "--hostname", "github.com",
                               url.removeprefix("https://api.github.com/")],
                              capture_output=True, text=True, timeout=60)
        if proc.returncode == 0:
            return json.loads(proc.stdout)
        raise OSError(f"gh api failed: {proc.stderr.strip()[:200]}")
    req = urllib.request.Request(url, headers={"Accept": "application/vnd.github+json",
                                               "User-Agent": "frontier-merge-check"})
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token:
        req.add_header("Authorization", f"Bearer {token}")
    with urllib.request.urlopen(req, timeout=30) as r:
        return json.load(r)


def head_sha(pr, sha, merged=False):
    """A merge's expected head must be the PR's exact 40-hex head, never a prefix or guess.

    Before a merge this checks the value; it cannot check that the value reached the merge.
    The merge tool takes it as `expectedHeadSha` and silently drops an unknown name such as
    `sha`, which is how #167, #170 and #184-#189 merged with no head check at all. So the
    check runs again after the merge with `merged=True`: it passes only if the PR is merged
    and its head, which GitHub keeps as the merged head, is still exactly `sha`.
    """
    pull = get(f"{API_ROOT}{repository()}/pulls/{pr}")
    head = pull["head"]["sha"]
    ok = bool(re.fullmatch(r"[0-9a-f]{40}", sha)) and sha == head
    out = {"pr": pr, "head": head, "given": sha}
    if merged:
        out["merged"] = bool(pull.get("merged"))
        ok = ok and out["merged"]
    out["ok"] = ok
    return out


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split("\n\n")[0])
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("head-sha"); a.add_argument("--pr", type=int, required=True)
    a.add_argument("--sha", required=True)
    a.add_argument("--merged", action="store_true",
                   help="after the merge: the PR must be merged, at exactly this head")
    a = sub.add_parser("checks"); a.add_argument("--pr", type=int, required=True)
    a.add_argument("--sha", required=True)
    args = p.parse_args(argv)
    try:
        out = head_sha(args.pr, args.sha, getattr(args, "merged", False))
        if args.cmd == "checks" and out["ok"]:
            sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[2]))
            from frontier.tools.continuation import summarise_checks
            from frontier.tools.ci_checks import complete_items
            api = API_ROOT + repository()
            payload = get(f"{api}/commits/{args.sha}/check-runs?filter=latest&per_page=100")
            runs = complete_items(payload, "check_runs")
            status = get(f"{api}/commits/{args.sha}/status?per_page=100")
            complete_items(status, "statuses")
            out["validation"] = summarise_checks(runs, status, args.sha)[0]
            out["ok"] = out["validation"] == "success"
    except (OSError, ValueError, KeyError) as e:
        print(json.dumps({"error": str(e)}), file=sys.stderr)
        return 2
    print(json.dumps(out, indent=2))
    return 0 if out["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
