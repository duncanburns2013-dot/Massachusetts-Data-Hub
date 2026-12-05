#!/usr/bin/env python3
"""Fail when a freshness note does not name the updater that writes its page.

WHY THIS EXISTS

check-freshness.py carries a prose note per entry saying where that page's data
comes from. On 2026-12-05 five of those notes were wrong in the same direction
-- they said "no updater", "ingest is by hand, no API", "hand-maintained" about
pages that update-mcas.py, update-census.yml and update-prit.py had been writing
for months. Asked which dashboards were worth automating, I worked from the
notes and nearly reported three pages that already were.

A comment cannot go stale loudly. This makes it: if a workflow writes and stages
a page, that page's note has to name what does it. Rename a script, hand a page
to a different workflow, or add an updater to a page the notes call manual, and
this fails until the note is brought along.

It deliberately does NOT try to read the prose for phrases like "no updater".
That is a guess about English. Requiring the note to name the script or workflow
is a fact either side can be checked against, and it is the thing a reader
actually needs: not "is this automated" but "by what".
"""
import ast
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO / ".github" / "workflows"
FRESHNESS = REPO / "scripts" / "check-freshness.py"


def freshness_entries():
    """(page, note) for every DATA/PAGES entry whose target is an .html page."""
    tree = ast.parse(FRESHNESS.read_text(encoding="utf-8"))
    out = []
    for node in ast.walk(tree):
        if not isinstance(node, (ast.List, ast.Tuple)):
            continue
        for item in node.elts:
            if not isinstance(item, ast.Tuple) or len(item.elts) < 5:
                continue
            first, last = item.elts[0], item.elts[-1]
            page = first.value if isinstance(first, ast.Constant) else None
            if not isinstance(page, str) or not page.endswith(".html"):
                continue
            try:
                note = ast.literal_eval(last)
            except (ValueError, SyntaxError):
                continue
            if isinstance(note, str):
                out.append((page, note))
    return out


def workflow_bodies():
    bodies = {}
    for path in WORKFLOWS.glob("*.yml"):
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        # Join shell line-continuations so a multi-line `git add` reads as one.
        bodies[path.name] = re.sub(r"\\\n\s*", " ", text)
    return bodies


def updaters_for(page, bodies):
    """(workflows that stage the page BY NAME, scripts those workflows run).

    Glob stagers are ignored. seo-restamp.yml and update-all.yml use `git add -A`
    and update-energy-data.yml uses `git add '*.html'`, so all three sweep up
    every page in the repo. Counting them made each page look automated by
    whichever job last ran, which is not what a reader wants from the note: they
    want the job that OWNS the page, and that job names it.
    """
    staged, scripts = set(), set()
    for name, body in bodies.items():
        adds = re.findall(r"git add[^\n]*", body)
        if not any(page in a for a in adds):
            continue
        staged.add(name)
        for m in re.finditer(r"(?:python3?|node)\s+(\S+?\.(?:py|js|mjs))", body):
            scripts.add(Path(m.group(1)).name)
    return staged, scripts


def writers_of(page):
    """Scripts whose source names the page, so could be writing it."""
    out = set()
    for pattern in ("update-*.py", "scripts/*.py", "scripts/*.js", "scripts/*.mjs"):
        for path in REPO.glob(pattern):
            if path.name.startswith(("check-", "test-")):
                continue
            try:
                if page in path.read_text(encoding="utf-8", errors="ignore"):
                    out.add(path.name)
            except OSError:
                pass
    return out


def main():
    entries = freshness_entries()
    if not entries:
        print("parsed no page entries from check-freshness.py -- the reader is broken",
              file=sys.stderr)
        return 1

    bodies = workflow_bodies()
    print(f"{len(entries)} page entr(ies) in check-freshness.py")
    failures = []

    for page, note in entries:
        staged, run_by = updaters_for(page, bodies)
        writers = writers_of(page) & run_by
        if not (staged and writers):
            continue          # genuinely nothing automated writes it
        named = [n for n in (writers | staged) if n in note]
        if named:
            print(f"  ok    {page}: note names {', '.join(sorted(named))}")
        else:
            print(f"  FAIL  {page}: written by {', '.join(sorted(writers))} "
                  f"and staged by {', '.join(sorted(staged))}, named by neither")
            failures.append((page, sorted(writers | staged)))

    if failures:
        print("\nEach note above describes a page that a workflow writes without "
              "saying so.\nName the script or workflow in the note, so a reader "
              "asking what maintains\nthe page gets the answer from the note "
              "rather than from the workflows.")
        return 1

    print("every automated page's note names what writes it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
