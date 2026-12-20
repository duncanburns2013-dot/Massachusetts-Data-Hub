#!/usr/bin/env python3
"""Answer "what keeps this file up to date?" without guessing.

    python scripts/who-writes.py data/cost-of-living-latest.json
    python scripts/who-writes.py affordability-dashboard.html
    python scripts/who-writes.py --all

Prints the scheduled workflows that run something which writes the target, the
cron expressions behind them, and the worst gap between firings. Exits 1 when
nothing scheduled writes it, so it can be used as a check and not just read.

Written on 2026-12-11, after "no fetcher exists for the BEA RPP figure" was
asserted twice from a grep of scripts/ while the fetcher sat at the repo root.
A grep tells you whether a string is where you looked. This tells you whether
a feed exists. See scripts/workflow_owners.py for the three ways a real writer
hides from a grep.

"No scheduled writer" is a real answer, not a failure: plenty of entries here
are hand-maintained on purpose. It means nobody's cron is keeping it current,
which is a thing to know before saying the figure is stale, or that it is fine.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from workflow_owners import (freshness_entries, owners_of, script_sources,
                             workflows, worst_gap_days, write_gate_gap_days)


def report(target, wfs, sources):
    """One target. Returns True if some scheduled workflow writes it."""
    owners = owners_of(target, wfs, sources)
    print(f"\n{target}")
    if not owners:
        print("  nothing on a schedule writes this.")
        hits = sorted(p for p, src in sources.items()
                      if target in src or Path(target).name in src)
        if hits:
            # Named by a script, but no SCHEDULED workflow runs that script --
            # it is dispatch-only, hand-run, or on a self-hosted runner. Worth
            # printing: it is the difference between "no feed" and "a feed
            # nobody triggers", and those need different fixes.
            print("  named by, but not on any cron:")
            for h in hits:
                print(f"    {h}")
        else:
            print("  and no script in the repo names it at all.")
        return False

    # The cron is how often the JOB runs. Say so separately from how often the
    # FILE is written, because this tool answering "1d" for a file that
    # update-mls-figures.py writes on Sundays is how a 5-day limit got set on a
    # weekly file in the first place.
    gate = write_gate_gap_days(target, sources)
    for name, crons in sorted(owners.items()):
        gap = worst_gap_days(crons)
        gap_s = f"{gap:.3g}d worst gap" if gap is not None else "gap not computable"
        print(f"  {name}  ({gap_s})")
        for c in crons:
            print(f"    cron: {c}")
    if gate:
        print(f"  BUT the script gates its own write: this file is written every "
              f"{gate:.3g}d, not every run.")
    return True


def main(argv):
    if not argv or argv[0] in ("-h", "--help"):
        print(__doc__.strip())
        return 0

    wfs, sources = workflows(), script_sources()

    if argv[0] == "--all":
        # The guard's own AST reader, not a second regex. A regex over
        # check-freshness.py also matches paths that merely appear in its
        # prose -- data/sources.json did -- and a second parser that disagrees
        # with the first is how the two drift apart.
        targets = sorted({t for t, _ in freshness_entries()})
        if not targets:
            print("could not read any targets out of check-freshness.py", file=sys.stderr)
            return 1
        missing = [t for t in targets if not report(t, wfs, sources)]
        print(f"\n{len(targets) - len(missing)} of {len(targets)} have a scheduled writer")
        if missing:
            print("without one: " + ", ".join(missing))
        return 0

    ok = True
    for target in argv:
        ok = report(target, wfs, sources) and ok
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
