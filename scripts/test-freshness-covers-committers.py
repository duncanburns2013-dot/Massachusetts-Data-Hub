#!/usr/bin/env python3
"""Fail if a workflow that commits data is not watched by the freshness job.

WHY THIS EXISTS

On 2026-12-02 the scheduled freshness run passed at 11:29, then two data jobs
committed at 11:32 and 12:00 and left published figures disagreeing: US job
openings had moved to 7.739M while MASTER_DATA.md still said 7.523M. Every
workflow was green and main was red.

The first attempt at a fix added a push trigger to freshness.yml, which does not
work for the jobs that matter: a commit pushed with the default GITHUB_TOKEN
does not fire push-event workflows, so the data jobs' own commits reach main
without a push event. They have to be named under workflow_run instead, exactly
as deploy-pages.yml already names them.

A hand-kept list rots. deploy-pages.yml proves it -- it names nine committing
workflows while eighteen commit, so nine of them only reach the site on the
three-hourly schedule. This check keeps freshness.yml's list honest: add a
workflow that pushes commits, and it fails until the workflow is listed.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO / ".github" / "workflows"
FRESHNESS = WORKFLOWS / "freshness.yml"

# A workflow commits if it pushes directly or uses a commit action.
COMMITS = re.compile(r"git push|commit-and-push|git-auto-commit")


def workflow_name(path: Path) -> str | None:
    for line in path.read_text(encoding="utf-8").splitlines():
        m = re.match(r'^name:\s*(.+?)\s*$', line)
        if m:
            return m.group(1).strip().strip('"').strip("'")
    return None


def watched_workflows(text: str) -> set[str]:
    """The names under freshness.yml's workflow_run.workflows list."""
    block = re.search(r"^\s*workflow_run:\s*\n\s*workflows:\s*\n((?:\s*-\s*.+\n)+)",
                      text, re.M)
    if not block:
        return set()
    return {
        line.strip().lstrip("-").strip().strip('"').strip("'")
        for line in block.group(1).splitlines() if line.strip()
    }


def main() -> int:
    if not FRESHNESS.exists():
        print("freshness.yml not found", file=sys.stderr)
        return 1

    text = FRESHNESS.read_text(encoding="utf-8")
    watched = watched_workflows(text)

    committers = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        if path.name == FRESHNESS.name:
            continue
        body = path.read_text(encoding="utf-8")
        if not COMMITS.search(body):
            continue
        name = workflow_name(path)
        if name:
            committers[name] = path.name

    missing = sorted(n for n in committers if n not in watched)
    # A name listed that no longer matches any workflow is just as broken: the
    # trigger silently never fires.
    stale = sorted(n for n in watched if n not in committers)

    print(f"{len(committers)} workflow(s) commit data; "
          f"{len(watched)} named in freshness.yml")

    if missing:
        print("\nThese workflows commit data but freshness.yml does not watch them,")
        print("so their commits reach main unchecked (GITHUB_TOKEN pushes fire no")
        print("push event). Add each to the workflow_run list in freshness.yml:")
        for n in missing:
            print(f"   {n}   ({committers[n]})")
    if stale:
        print("\nThese names are watched but match no workflow that commits, so the")
        print("trigger can never fire. Fix the name or drop it:")
        for n in stale:
            print(f"   {n}")

    if missing or stale:
        return 1
    print("every committing workflow is watched")
    return 0


if __name__ == "__main__":
    sys.exit(main())
