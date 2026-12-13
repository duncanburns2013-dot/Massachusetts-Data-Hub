#!/usr/bin/env python3
"""Every page carrying a data-checked stamp is actually tracked.

A stamp is a promise that something ages this page. Twice on 2026-12-13 that
promise was empty: all-things-haverhill.html carried a stamp while its twin
all-things-boston.html had an entry, HAND_MAINTAINED membership and a due date;
and corporate-ledger-method.html carried one while corporate-ledger.html beside
it was fully wired. Both were found by hand, after a CI failure, by auditing
what the other had.

Fix the instance, miss the class -- the pattern this repo keeps repeating. So
the audit stops being something somebody remembers to run.

Two assertions:
  1. A page with a data-checked stamp has an entry in check-freshness.py.
  2. That entry is in HAND_MAINTAINED, so the stamp-understates rule applies,
     unless it is listed in STAMP_IS_A_VINTAGE below with its reason.
"""
import importlib.util
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(Path(__file__).resolve().parent))
from workflow_owners import freshness_entries

# Pages whose data-checked stamp is NOT a human's check date, so the
# stamp-understates rule in check-freshness.py would be nonsense on them.
# check-freshness.py's own comment is the authority here: tax-budget stamps the
# covered month of its oldest EIA vintage. Adding to this set needs the same
# kind of reason -- "it was failing" is not one.
STAMP_IS_A_VINTAGE = {
    "tax-budget-dashboard.html": "stamps the covered month of its oldest EIA vintage",
}


def check_freshness_module():
    spec = importlib.util.spec_from_file_location("cf", REPO / "scripts" / "check-freshness.py")
    cf = importlib.util.module_from_spec(spec)
    try:
        spec.loader.exec_module(cf)
    except SystemExit:
        pass
    return cf


def main():
    cf = check_freshness_module()
    hand = set(getattr(cf, "HAND_MAINTAINED", ()) or ())
    if not hand:
        print("could not read HAND_MAINTAINED out of check-freshness.py -- "
              "this reader is broken, not the repo", file=sys.stderr)
        return 1
    entries = dict(freshness_entries())

    stamped = [p.name for p in sorted(REPO.glob("*.html"))
               if 'name="data-checked"' in p.read_text(encoding="utf-8", errors="ignore")]
    if not stamped:
        print("found no stamped pages at all -- this reader is broken", file=sys.stderr)
        return 1

    bad = []
    for name in stamped:
        if name not in entries:
            bad.append(f"{name}: carries a data-checked stamp and has NO entry in "
                       f"check-freshness.py. Nothing ages it.")
        elif name not in hand and name not in STAMP_IS_A_VINTAGE:
            bad.append(f"{name}: has an entry but is not in HAND_MAINTAINED, so the "
                       f"stamp-understates rule never runs on it. Add it there, or to "
                       f"STAMP_IS_A_VINTAGE in this file with the reason.")

    for name in stamped:
        mark = "ok   " if name not in [b.split(":")[0] for b in bad] else "FAIL "
        note = " (vintage stamp)" if name in STAMP_IS_A_VINTAGE else ""
        print(f"  {mark} {name}{note}")

    print(f"\n{len(stamped)} stamped page(s); {len(hand)} declared hand-maintained")
    if bad:
        print("\nFAIL")
        for b in bad:
            print(f"  {b}")
        return 1
    print("every stamped page is tracked, and its stamp rule is on or excused by name")
    return 0


if __name__ == "__main__":
    sys.exit(main())
