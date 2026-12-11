#!/usr/bin/env python3
"""update-cost-of-living.py's two HTML anchors still match the page.

The script rewrites affordability-dashboard.html through exactly two regexes:
the <script id="col-data"> blob, and the data-checked meta stamp. Both are
fatal on no-match at runtime -- but that failure only surfaces on a release
day, which for RPP is once a year.

This is the cheap version of that check: it runs on every push and fails the
moment somebody edits the page in a way the updater can no longer anchor to.

The stamp anchor is the one that bit. Before 2026-12-11 the script had no
stamp anchor at all: it published RPP 2025 under a 2026-11-20 provenance line,
and check-freshness.py -- which ages the page on that stamp, not on the data --
reported a page stale that was in fact current.
"""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
SCRIPT = REPO / "update-cost-of-living.py"
PAGE = REPO / "affordability-dashboard.html"

# label -> (regex against the page, substring the updater must still contain)
ANCHORS = {
    "col-data blob": (r'<script id="col-data" type="application/json">(.*?)</script>',
                      'id=\\"col-data\\"'),
    "data-checked stamp": (r'<meta name="data-checked" content="([^"]+)"',
                           'name="data-checked" content='),
}


def main():
    src = SCRIPT.read_text(encoding="utf-8")
    html = PAGE.read_text(encoding="utf-8")
    bad = []

    for label, (pattern, needle) in ANCHORS.items():
        hits = re.findall(pattern, html, re.S)
        if len(hits) == 1:
            print(f"ok    {label}: one match in {PAGE.name}")
        else:
            bad.append(f"{label}: matches {len(hits)} times in {PAGE.name}, need exactly 1")

        # A page that still matches while the updater no longer looks for it is
        # the same silent drift, pointing the other way.
        if needle not in src:
            bad.append(f"{label}: {SCRIPT.name} no longer carries an anchor for it")
        else:
            print(f"ok    {label}: {SCRIPT.name} still anchors on it")

    stamp = re.search(ANCHORS["data-checked stamp"][0], html)
    if stamp and not re.fullmatch(r"\d{4}-\d{2}-\d{2}", stamp.group(1)):
        bad.append(f"data-checked stamp is {stamp.group(1)!r}, not YYYY-MM-DD")

    if bad:
        print("\nFAIL")
        for b in bad:
            print(f"  {b}")
        print("\nThe updater rewrites this page through these anchors and dies if one\n"
              "stops matching. Fix the anchor or the page, not this test.")
        return 1

    print("\nboth anchors match, and the stamp parses as a date")
    return 0


if __name__ == "__main__":
    sys.exit(main())
