#!/usr/bin/env python3
"""Which scheduled workflow writes a given file, and how often it fires.

This is the machine answer to a question that keeps getting answered wrong by
hand. On 2026-12-11 the claim "no fetcher exists for the BEA RPP figure" was
made twice, in a commit message and to Duncan, on the strength of a grep of
scripts/ -- while update-cost-of-living.py, which fetches exactly that, sits at
the repo root. The feed had been wired to update-census.yml the whole time.

A grep answers "does this string appear where I looked". That is not the
question. The question is "does any workflow on a schedule run something that
writes this file", and answering it needs three things a grep does not do:

  * Look in both places updaters live -- the repo root and scripts/.
  * Match a path a script never spells out. update-gold-reserve.py wrote
    data/gold-reserve-latest.json as os.path.join(ROOT, "data", "<name>.json"),
    so the joined path appeared nowhere in its source.
  * Follow `python -m scripts.refresh.runner`, where the workflow names a
    module and the writing happens in a file the workflow never mentions.

Each of those three was a live bug in the cadence guard until 2026-12-11, and
each one hid a real feed. Import this rather than grepping, or run it:

    python scripts/who-writes.py data/cost-of-living-latest.json
    python scripts/who-writes.py --all
"""
import ast
import re
from datetime import date, datetime, timedelta
from pathlib import Path, PurePosixPath

REPO = Path(__file__).resolve().parent.parent
WORKFLOWS = REPO / ".github" / "workflows"
FRESHNESS = REPO / "scripts" / "check-freshness.py"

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

def workflows():
    """{name: (joined body, [crons], [scripts], [modules], [staged paths])}."""
    out = {}
    for path in sorted(WORKFLOWS.glob("*.yml")):
        text = path.read_text(encoding="utf-8").replace("\r\n", "\n")
        body = re.sub(r"\\\n\s*", " ", text)
        crons = [m.group(1).strip() for m in
                 re.finditer(r"- *cron: *['\"]([^'\"]+)['\"]", body)]
        scripts = [Path(m.group(1)).name for m in
                   re.finditer(r"(?:python3?|node)\s+(\S+?\.(?:py|js|mjs))", body)]
        mods = [m.group(1) for m in re.finditer(r"python3? -m ([\w.]+)", body)]
        # What the workflow STAGES. Not a replacement for reading the scripts --
        # update-energy-data.yml stages with `git add '*.html'`, which names no
        # page -- but a filter on top of it. A script naming a path proves it
        # touched it, not that it wrote it: update-town-profiles.py READS
        # data/mls-ytd-latest.json and writes towns/<slug>/index.html, and on
        # 2026-12-13 that made a weekly workflow look like the owner of a daily
        # MLS feed and of the root index.html. A workflow cannot own what it
        # never stages, and globs stay permissive, so the energy case survives.
        staged = []
        for m in re.finditer(r"git add ([^\n;&|]+)", body):
            for tok in m.group(1).split():
                tok = tok.strip("'\"")
                if "$" in tok:
                    # `git add -- "$f"` in a shell loop: we cannot resolve what it
                    # expands to, and refusing ownership on that basis would hide a
                    # real writer. Staging is only ever used to EXCLUDE, so an
                    # unresolvable argument has to be permissive.
                    staged.append("*")
                elif tok and not tok.startswith("-"):
                    staged.append(tok)
            if re.search(r"git add\s+(-A\b|\.\s*$)", m.group(0)):
                staged.append("*")
        out[path.name] = (body, crons, scripts, mods, staged)
    return out

def script_sources():
    """{script filename: source text} for every updater in the repo."""
    out = {}
    for pattern in ("update-*.py", "scripts/**/*.py", "scripts/*.js", "scripts/*.mjs"):
        for path in REPO.glob(pattern):
            if path.name.startswith(("check-", "test-")):
                continue
            try:
                # Keyed by repo-relative path, NOT basename. Keying by basename
                # threw away the directory, so the `python -m pkg.mod` fallback
                # below compared "scripts/refresh/runner" against "runner.py"
                # and never matched once -- refresh-loop.yml owned four entries
                # it was never credited with.
                out[path.relative_to(REPO).as_posix()] = path.read_text(
                    encoding="utf-8", errors="ignore")
            except OSError:
                pass
    return out

def _names(target):
    """Both ways a script can name its output: the repo path, or just the file.

    `target in source` alone is not enough. update-gold-reserve.py wrote
    data/gold-reserve-latest.json as os.path.join(ROOT, "data", "<name>.json"),
    so the joined path never appears as a literal, no owner resolved, and the
    entry was dropped in silence -- the exact failure check-freshness.py's own
    header warns about. Match the basename too.
    """
    return (target, PurePosixPath(target).name)

def owners_of(target, wfs, sources):
    """Scheduled workflows that run something which writes this target.

    Staging is NOT used to decide ownership. update-energy-data.yml stages with
    `git add '*.html'`, so a stage-based reading finds no owner for exactly the
    page that prompted this file. What a script's own source names is the fact.
    """
    wanted = _names(target)
    names_target = lambda src: any(w in src for w in wanted)
    def stages(staged):
        """Does this workflow stage something that covers the target?"""
        from fnmatch import fnmatch
        for pat in staged:
            if pat == "*" or fnmatch(target, pat) or fnmatch(PurePosixPath(target).name, pat):
                return True
            if target == pat or target.startswith(pat.rstrip("/") + "/"):
                return True
        return False

    found = {}
    for name, (body, crons, scripts, mods, staged) in wfs.items():
        if not crons:
            continue
        hit = any(names_target(src) for p, src in sources.items()
                  if PurePosixPath(p).name in scripts)
        if not hit and mods:
            # `python -m scripts.refresh.runner` and friends: fall back to any
            # script under the named package directory.
            for mod in mods:
                pkg = "/".join(mod.split("."))        # scripts.refresh.runner
                for p, src in sources.items():
                    if names_target(src) and p.startswith(pkg.rsplit("/", 1)[0]):
                        hit = True
                        break
        if hit and (not staged or stages(staged)):
            found[name] = crons
    return found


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
