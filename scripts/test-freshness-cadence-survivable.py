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
from datetime import date, datetime, timedelta
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO / ".github" / "workflows"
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
MARGIN = 3

# Window to measure cron gaps over. Long enough that a monthly or day-of-month
# cron shows its real worst gap (February to March, 28-day months, and so on).
WINDOW_DAYS = 400


def cron_field(spec, lo, hi):
    """The set of values a single crontab field matches."""
    if spec == "*":
        return set(range(lo, hi + 1)), True
    out = set()
    for part in spec.split(","):
        step = 1
        if "/" in part:
            part, s = part.split("/", 1)
            step = int(s)
        if part in ("*", ""):
            a, b = lo, hi
        elif "-" in part.lstrip("-"):
            a, b = (int(x) for x in part.split("-", 1))
        else:
            a = b = int(part)
        out.update(range(a, b + 1, step))
    return out, False


def cron_firings(expr, start, days):
    """Every firing datetime of one 5-field cron in [start, start+days)."""
    minute, hour, dom, month, dow = expr.split()
    mins, _ = cron_field(minute, 0, 59)
    hours, _ = cron_field(hour, 0, 23)
    doms, dom_any = cron_field(dom, 1, 31)
    months, _ = cron_field(month, 1, 12)
    dows, dow_any = cron_field(dow, 0, 7)
    if 7 in dows:
        dows.add(0)

    out = []
    for n in range(days):
        d = start + timedelta(days=n)
        if d.month not in months:
            continue
        # crontab semantics: when BOTH day-of-month and day-of-week are
        # restricted the job fires when EITHER matches, not both. Getting this
        # wrong would under-count update-employment.yml, whose two crons each
        # restrict both fields.
        wd = (d.weekday() + 1) % 7          # Python Mon=0 -> cron Sun=0
        if dom_any and dow_any:
            ok = True
        elif dom_any:
            ok = wd in dows
        elif dow_any:
            ok = d.day in doms
        else:
            ok = d.day in doms or wd in dows
        if not ok:
            continue
        for h in sorted(hours):
            for m in sorted(mins):
                out.append(datetime(d.year, d.month, d.day, h, m))
    return out


def worst_gap_days(exprs):
    """Largest gap, in days, between consecutive firings of a set of crons."""
    start = date(2026, 1, 1)
    fires = sorted({f for e in exprs for f in cron_firings(e, start, WINDOW_DAYS)})
    if len(fires) < 2:
        return None
    # Trim the first and last month so a partial window does not invent a gap.
    inner = [f for f in fires
             if start + timedelta(days=31) <= f.date() <= start + timedelta(days=WINDOW_DAYS - 31)]
    if len(inner) < 2:
        inner = fires
    return max((b - a).total_seconds() / 86400.0
               for a, b in zip(inner, inner[1:]))


def freshness_entries():
    """(target, limit_days) for every DATA/STAMPS entry in check-freshness.py."""
    tree = ast.parse(FRESHNESS.read_text(encoding="utf-8"))
    out, seen = [], set()
    for node in ast.walk(tree):
        if not isinstance(node, (ast.List, ast.Tuple)):
            continue
        for item in node.elts:
            if not isinstance(item, ast.Tuple) or len(item.elts) < 3:
                continue
            first = item.elts[0]
            target = first.value if isinstance(first, ast.Constant) else None
            if not isinstance(target, str):
                continue
            if not (target.endswith(".html") or target.endswith(".json")):
                continue
            limit = next((e.value for e in item.elts[1:]
                          if isinstance(e, ast.Constant) and isinstance(e.value, int)
                          and not isinstance(e.value, bool)), None)
            if limit is None or target in seen:
                continue
            seen.add(target)
            out.append((target, limit))
    return out


def workflows():
    """{name: (joined body, [cron exprs], [scripts it runs])}."""
    out = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        body = re.sub(r"\\\n\s*", " ", text)
        crons = [m.group(1).strip() for m in
                 re.finditer(r"- *cron: *['\"]([^'\"]+)['\"]", body)]
        scripts = [Path(m.group(1)).name for m in
                   re.finditer(r"(?:python3?|node)\s+(\S+?\.(?:py|js|mjs))", body)]
        mods = [m.group(1) for m in re.finditer(r"python3? -m ([\w.]+)", body)]
        out[path.name] = (body, crons, scripts, mods)
    return out


def script_sources():
    """{script filename: source text} for every updater in the repo."""
    out = {}
    for pattern in ("update-*.py", "scripts/**/*.py", "scripts/*.js", "scripts/*.mjs"):
        for path in REPO.glob(pattern):
            if path.name.startswith(("check-", "test-")):
                continue
            try:
                out[path.name] = path.read_text(encoding="utf-8", errors="ignore")
            except OSError:
                pass
    return out


def owners_of(target, wfs, sources):
    """Scheduled workflows that run something which writes this target.

    Staging is NOT used to decide ownership. update-energy-data.yml stages with
    `git add '*.html'`, so a stage-based reading finds no owner for exactly the
    page that prompted this file. What a script's own source names is the fact.
    """
    found = {}
    for name, (body, crons, scripts, mods) in wfs.items():
        if not crons:
            continue
        hit = any(target in sources.get(s, "") for s in scripts)
        if not hit and mods:
            # `python -m scripts.refresh.runner` and friends: fall back to any
            # script under the named package directory.
            for mod in mods:
                pkg = REPO / Path(*mod.split("."))
                for s, src in sources.items():
                    if target in src and pkg.as_posix() in (REPO / s).as_posix():
                        hit = True
                        break
        if hit:
            found[name] = crons
    return found


def main():
    entries = freshness_entries()
    if not entries:
        print("parsed no entries from check-freshness.py -- the reader is broken",
              file=sys.stderr)
        return 1

    wfs, sources = workflows(), script_sources()
    print(f"{len(entries)} freshness entr(ies); "
          f"{sum(1 for _, (_, c, _, _) in wfs.items() if c)} scheduled workflow(s)")

    failures, checked = [], 0
    for target, limit in sorted(entries):
        owners = owners_of(target, wfs, sources)
        if not owners:
            continue                      # hand-maintained: nothing to schedule
        best, best_gap = None, None
        for name, crons in owners.items():
            gap = worst_gap_days(crons)
            if gap is not None and (best_gap is None or gap < best_gap):
                best, best_gap = name, gap
        if best_gap is None:
            continue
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

    print("every scheduled feed can lose a run without going stale")
    return 0


if __name__ == "__main__":
    sys.exit(main())
