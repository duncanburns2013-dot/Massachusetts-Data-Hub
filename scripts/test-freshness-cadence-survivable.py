#!/usr/bin/env python3
"""Fail when a freshness limit is tighter than its feed's own schedule can keep.

WHY THIS EXISTS

GitHub does not run a cron when it says it will. Measured over this repo's own
last 90 days -- 1,245 scheduled firings across 18 workflows, each counted
against the cron that was actually in the file at the time -- roughly a third
landed more than six hours late, and the worst landed 22 hours late, which is
a different day. Some never ran: the 15:00 firing on 2026-12-08 produced no
run within 24 hours or since, and update-energy-data.yml went from
2026-12-03T12:10Z to a hand dispatch at 2026-12-09T00:37Z without running at
all -- 5.5 days against a weekly cron.

That workflow fed energy-dashboard.html's FUEL_NOW stamp from a weekly Tuesday
cron against a 14-day limit. Two firings is the entire budget, so one late
firing spent half of it and one absent firing spent the rest, and the page
published a 15-day-old pump price -- $3.905 when Massachusetts was paying
$3.634.

Every previous fix to that workflow moved the cron to a better day: the 15th,
then the 26th, then the 28th, then adding Tuesdays. None of them changed the
arithmetic, because the arithmetic was the bug. A schedule that fires N days
apart, checked against a limit of L days, survives exactly L/N - 1 firings that
do not arrive.
At L/N = 2 that is zero: the feed is one GitHub hiccup from a red dashboard, and
no amount of choosing the right weekday fixes it.

This makes that ratio a fact the build checks instead of a thing nobody computes.
For every freshness entry that a scheduled workflow actually writes, it works out
the worst gap between firings from the real cron expressions and requires the
limit to cover at least two of them. Pairings that cannot survive one dropped
run fail here, at the point someone sets them, rather than months later on a
Monday night.

It deliberately does not read the limits as wrong. A limit is set from the DATA's
cadence and should stay there; the thing to change when this fails is how often
the job runs.
"""
import ast
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workflow_owners import (freshness_entries, owners_of, script_sources,
                             workflows, worst_gap_days, write_gate_gap_days)

REPO = Path(__file__).resolve().parent.parent
FRESHNESS = REPO / "scripts" / "check-freshness.py"

# A limit must cover this many whole firing gaps, so the feed survives MARGIN-1
# firings that arrive late or not at all.
#
# 3, not 2, and the difference is the whole incident. At 2 the weekly/14-day
# energy pairing PASSES this check -- and that pairing is the one that put a
# 15-day-old pump price on the site. Two things make 2 too thin:
#
#   Lateness compounds across consecutive firings. A 22-hour delay on one
#   Tuesday and no run at all on the next is the observed event, not a
#   worst case someone imagined.
#
#   The stamp is the DATA's period, not the run's date. A weekly series is
#   already up to a cycle old the moment a healthy run fetches it, so one
#   missed firing spends two gaps of the budget, not one.
#
# 3 makes the check fail on the configuration that actually broke.
# Entries with no scheduled writer in this repo. Listing one here is a claim
# that a human refreshes it, and the only thing holding it up is that human.
# An entry that is NOT here and has no writer FAILS, because that is how 14 of
# 37 entries stayed invisible until 2026-12-11.
HAND_MAINTAINED = {
    "commercial-re-dashboard.html":          "Trepp CMBS delinquency, read by hand",
    "corporate-ledger.html":                 "assembled by hand from filings",
    "corporate-ledger-method.html":          "its method page, same sources",
    "data/cbp-encounters-latest.json":       "self-hosted runner on the PC, not a "
                                             "GitHub cron -- Akamai refuses Python's "
                                             "HTTP client from Actions",
    "data/lobbying-immigration-latest.json": "SoS lobbying scrape, run by hand",
    "data/pension-bills.json":               "PERAC appropriation letters, read by "
                                             "hand from the scans -- 267 systems, "
                                             "no machine-readable source exists",
    "data/ma-lobbying-firms-latest.json":    "SoS lobbying scrape, run by hand",
    "pay-to-play-dashboard.html":            "written from the lobbying scrapes above",
    "tax-burden-nh-comparison.html":         "NH comparison, refreshed by hand",
}

MARGIN = 3


def main():
    entries = freshness_entries()
    if not entries:
        print("parsed no entries from check-freshness.py -- the reader is broken",
              file=sys.stderr)
        return 1

    wfs, sources = workflows(), script_sources()
    print(f"{len(entries)} freshness entr(ies); "
          f"{sum(1 for v in wfs.values() if v[1])} scheduled workflow(s)")

    failures, unowned, checked = [], [], 0
    for target, limit in sorted(entries):
        owners = owners_of(target, wfs, sources)
        gaps = {n: worst_gap_days(c) for n, c in owners.items()}
        gaps = {n: g for n, g in gaps.items() if g is not None}
        if not gaps:
            # NOT `continue`. An entry with no resolvable scheduled writer is
            # either hand-maintained (fine, but say so out loud) or a writer
            # this reader failed to resolve (not fine, and invisible until
            # something goes stale). 14 of 37 entries sat here in silence
            # until 2026-12-11. Silence is how this class of bug survives.
            if target not in HAND_MAINTAINED:
                unowned.append((target, limit))
            continue
        # The SLOWEST writer, not the fastest. A page can have several owners --
        # tax-budget-dashboard.html is rewritten daily by update-tax-budget-
        # dashboard.py and monthly-ish by the CPI updater -- and scoring it on
        # the fastest one certifies a page whose CPI figures refresh every 25
        # days as safe at a 1-day cadence.
        best = max(gaps, key=gaps.get)
        best_gap = gaps[best]
        # The cron is not the last word on how often a FILE is written. A script
        # can gate its own write on the weekday -- update-mls-figures.py runs
        # daily and writes data/mls-ytd-latest.json only on Sundays -- and then
        # the cron overstates the cadence by sevenfold. Scoring that entry on
        # the cron certified a 5-day limit on a weekly file as surviving four
        # dropped runs, and it survives none: it fired on Saturday 2026-12-19
        # with the feed working perfectly.
        gate_gap = write_gate_gap_days(target, sources)
        if gate_gap and gate_gap > best_gap:
            best = f"{best} + in-script weekly gate"
            best_gap = gate_gap
        checked += 1
        need = MARGIN * best_gap
        survives = int(limit // best_gap) - 1 if best_gap else 0
        if limit >= need:
            print(f"  ok    {target}: limit {limit}d vs {best_gap:.3g}d gap "
                  f"({best}) -- survives {survives} dropped run(s)")
        else:
            print(f"  FAIL  {target}: limit {limit}d vs {best_gap:.3g}d gap "
                  f"({best}) -- survives {survives} dropped run(s), needs >= {need:.3g}d")
            failures.append((target, limit, best, best_gap))

    print(f"\n{checked} entr(ies) have a scheduled writer")
    print(f"{len(HAND_MAINTAINED)} entr(ies) are declared hand-maintained")
    if unowned:
        print(f"\n{len(unowned)} entr(ies) have NO scheduled writer and are NOT "
              f"declared hand-maintained:")
        for target, limit in unowned:
            print(f"  FAIL  {target}: limit {limit}d -- nothing scheduled writes this")
        print("\nEither wire a scheduled workflow to it, or add it to\n"
              "HAND_MAINTAINED at the top of this file with the reason.\n"
              "Do not leave it silent: silence is what this check exists to end.")
    if failures:
        print("\nEach pairing above goes stale the first time a run lands late,\n"
              "and a third of this repo's scheduled runs land over six hours late.\n"
              "Fix it by running the job more often, not by raising the limit:\n"
              "the limit describes how old the DATA may be, which has not changed.")
        for target, limit, wf, gap in failures:
            want = gap
            while limit < MARGIN * want:
                want /= 2
            print(f"  {wf}: fire at least every {want:.3g}d to carry {target} "
                  f"at its {limit}d limit")
        return 1

    if unowned:
        return 1

    print("every scheduled feed can lose a run without going stale, "
          "and every entry has a writer or a declared owner")
    return 0


if __name__ == "__main__":
    sys.exit(main())
