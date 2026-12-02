#!/usr/bin/env python3
"""Fail if a workflow that commits data is not watched by the jobs that must see it.

WHY THIS EXISTS

On 2026-12-02 the scheduled freshness run passed at 11:29, then two data jobs
committed at 11:32 and 12:00 and left published figures disagreeing: US job
openings had moved to 7.739M while MASTER_DATA.md still said 7.523M. Every
workflow was green and main was red.

The first attempt at a fix added a push trigger to freshness.yml, which does not
work for the jobs that matter: a commit pushed with the default GITHUB_TOKEN
does not fire push-event workflows -- GitHub blocks it to stop workflows
retriggering themselves. deploy-pages.yml already said so in its own header
comment. Those jobs have to be named under workflow_run instead.

A hand-kept list rots, and both lists had. freshness.yml watched none of them;
deploy-pages.yml named nine of eighteen, so nine data jobs reached the site only
on its three-hourly schedule. This check derives the committers from the
workflow files themselves, so adding a workflow that pushes fails the build
until both lists name it.

Both directions are failures. A committing workflow that is not named means its
commits land unseen. A name that matches no committing workflow means that
trigger can never fire -- just as broken, and quieter.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO / ".github" / "workflows"

# The workflows that must react to a data commit, and why each one needs to.
WATCHERS = {
    "freshness.yml": "the agreement checks never see the commit",
    "deploy-pages.yml": "the commit waits up to 3h for the scheduled deploy",
}

# A workflow commits if it pushes directly or uses a commit action.
COMMITS = re.compile(r"git push|commit-and-push|git-auto-commit")


def workflow_name(path):
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r'^name:\s*(.+?)\s*$', line)
        if m:
            return m.group(1).strip().strip('"').strip("'")
    return None


def watched_workflows(text):
    """The names under a workflow's workflow_run.workflows list."""
    block = re.search(r"^\s*workflow_run:\s*\n(?:\s*#.*\n)*\s*workflows:\s*\n"
                      r"((?:\s*(?:#.*|-\s*.+)\n)+)", text, re.M)
    if not block:
        return set()
    out = set()
    for line in block.group(1).splitlines():
        s = line.strip()
        if not s or s.startswith("#"):
            continue
        out.add(s.lstrip("-").strip().strip('"').strip("'"))
    return out


def main():
    committers = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        if path.name in WATCHERS:
            continue
        if not COMMITS.search(path.read_text(encoding="utf-8")):
            continue
        name = workflow_name(path)
        if name:
            committers[name] = path.name

    print(f"{len(committers)} workflow(s) commit data")
    failed = False

    for watcher, consequence in WATCHERS.items():
        path = WORKFLOWS / watcher
        if not path.exists():
            print(f"\n{watcher} not found")
            failed = True
            continue

        watched = watched_workflows(path.read_text(encoding="utf-8"))
        missing = sorted(n for n in committers if n not in watched)
        stale = sorted(n for n in watched if n not in committers)
        mark = "FAIL" if (missing or stale) else "ok  "
        print(f"  {mark}  {watcher}: watches {len(watched)} of {len(committers)}")

        if missing:
            print(f"        not watched, so {consequence}:")
            for n in missing:
                print(f"          {n}   ({committers[n]})")
        if stale:
            print("        watched but matches no committing workflow, so the "
                  "trigger can never fire:")
            for n in stale:
                print(f"          {n}")
        if missing or stale:
            failed = True

    if failed:
        print("\nAdd each missing name to the workflow_run list in the file named "
              "above, or correct the stale one.")
        return 1
    print("every committing workflow is watched by every watcher")
    return 0


if __name__ == "__main__":
    sys.exit(main())
