#!/usr/bin/env python3
"""Fail if a workflow runs a script that writes MASTER_DATA.md but never stages it.

WHY THIS EXISTS

update-employment.yml ran fetch-bls-data.js, which stamps the employment rows in
MASTER_DATA.md, and its commit step listed four files -- not that one. So every
run rewrote the file on the runner and threw the change away. The rows could not
advance, and the drift surfaced twice as what looked like separate one-off
mistakes:

  2026-12-02  US job openings      7.523M (Sep) vs a feed saying 7.739M (Oct)
  2026-12-04  US unemployment rate 4.1%  (Oct) vs a feed saying 4.0%  (Nov)

The first was "fixed" by editing the row, which fixed nothing: the next release
put it back. Seven other workflows that write MASTER_DATA.md all stage it, so
this was one missing line in one file, invisible because the symptom appeared
somewhere else entirely.

A workflow that writes a file it does not commit is silent by construction --
nothing fails, the run is green, and only a later consistency check two days
on says anything. This makes it loud at the point of the omission.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO / ".github" / "workflows"
TARGET = "MASTER_DATA.md"

# A script writes MASTER_DATA.md if it binds the path to a name --
#   MD_FILE = os.path.join(HERE, "MASTER_DATA.md")
#   MD = REPO / "MASTER_DATA.md"
#   const MASTER_DATA_PATH = path.join(__dirname, '..', 'MASTER_DATA.md')
# -- which is how all of them do it, and then writes something. Merely naming
# the file is not writing it: update-irs-soi-migration.py prints "MASTER_DATA.md
# needs a manual pass" in a message and touches nothing, and a looser rule
# reported it as a bug in a workflow that was fine.
# check-*/test-*/build_method are excluded as readers.
BINDS_PATH = re.compile(
    r"^\s*(?:const|let|var)?\s*[A-Za-z_][\w.]*\s*=\s*[^\n]*MASTER_DATA\.md", re.M)
WRITES = re.compile(r"write_text\(|writeFile|\.write\(|open\([^)]*['\"][wa]")
# Some scripts never name the file: they call scripts/register.py, which holds
# the path and does the writing. update-mbta-3a.py and update-gold-reserve.py
# both write rows that way, and a detector that only looked for the filename
# missed them -- under-reporting, which in a guard is the dangerous direction.
WRITES_VIA_HELPER = re.compile(r"\bwrite_rows\s*\(")
# Staging it: an explicit `git add MASTER_DATA.md`, or a glob that covers it.
STAGES = re.compile(r"git add[^\n]*(?:MASTER_DATA\.md|'\*\.md'|\"\*\.md\"|\s\.\s*$|\s-A\b)")


def writer_scripts():
    """Repo-relative paths of scripts that write MASTER_DATA.md."""
    out = set()
    for pattern in ("*.py", "scripts/*.py", "scripts/*.js", "scripts/*.mjs", "*.mjs"):
        for path in REPO.glob(pattern):
            if path.name.startswith(("check-", "test-", "build_method")):
                continue
            try:
                body = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                continue
            direct = BINDS_PATH.search(body) and WRITES.search(body)
            if direct or WRITES_VIA_HELPER.search(body):
                out.add(path.relative_to(REPO).as_posix())
    return out


def main():
    writers = writer_scripts()
    if not writers:
        print(f"found no script that writes {TARGET} -- the detector is broken",
              file=sys.stderr)
        return 1
    print(f"{len(writers)} script(s) write {TARGET}")

    failures = []
    for wf in sorted(WORKFLOWS.glob("*.yml")):
        body = wf.read_text(encoding="utf-8")
        # Which writer scripts does this workflow actually RUN? Naming one in a
        # comment is not running it -- freshness.yml mentions fetch-bls-data.js
        # while only reading what it produced, and counting that made this check
        # fail against a workflow that commits nothing.
        commands = "\n".join(
            line for line in body.splitlines()
            if not line.lstrip().startswith("#")
        )
        run = sorted(
            s for s in writers
            if re.search(r"(?:python3?|node|npm run \S+|\./)\s*\S*" + re.escape(Path(s).name),
                         commands)
        )
        if not run:
            continue
        if STAGES.search(body):
            print(f"  ok    {wf.name}: runs {', '.join(Path(s).name for s in run)} and stages it")
        else:
            print(f"  FAIL  {wf.name}: runs {', '.join(Path(s).name for s in run)}, "
                  f"which writes {TARGET}, but never stages it")
            failures.append(wf.name)

    if failures:
        print(f"\nEach run of these rewrites {TARGET} on the runner and discards it, "
              f"so its rows can never advance.")
        print(f"Add `git add {TARGET}` to the commit step, and {TARGET} to the "
              f"change-detection diff so a stamp-only change still commits.")
        return 1

    print(f"every workflow that writes {TARGET} stages it")
    return 0


if __name__ == "__main__":
    sys.exit(main())
