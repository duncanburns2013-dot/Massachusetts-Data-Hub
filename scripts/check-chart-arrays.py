#!/usr/bin/env python3
"""check-chart-arrays.py -- pin every numeric chart array on every page.

WHY THIS EXISTS
---------------
On 2026-12-20 an outside review pointed out that a figure inside a <script>
chart array is invisible to this entire suite, and it reproduced: changing
`const GAS_MA = [2.802, ...]` to `[9.999, ...]` on energy-dashboard.html put a
$9.999 gasoline price on a published page and all 24 checks exited 0.

Every other net has a reason for missing it:

  check-cross-page.py        strips <script> blocks before comparing labels
  check-stats-documented.py  only enters stat-box/stat-card/kpi/hero-stat divs
  check-consistency.py       compares feeds to MASTER_DATA.md, not page arrays
  the .mjs chart tests       name specific charts; most arrays have no test

Proof that the page itself is not unguarded: changing the visible hero figure
on the same file from 30.97 to 99.99 DOES fail check-stats-documented.py. The
hole is the script block, not the page.

WHAT THIS CHECKS
----------------
Every `const/let/var NAME = [numbers]` inside a <script> on a root page is
recorded in data/chart-array-owners.json with a fingerprint of its values.
The check fails on:

  changed      an array's values differ from the fingerprint
  unaccounted  an array exists on a page and is in no manifest entry
  stale        a manifest entry names an array no longer on the page
  false owner  an entry claims an owner script that does not name both the
               page and the array (an owner claim that rots silently is worse
               than none, because it reads as provenance)

OWNERSHIP IS DETECTED, NOT ASSERTED
-----------------------------------
A script owns an array when it names BOTH the page and the array. Both halves
are needed. Matching the bare array name alone reported 47 owners for an array
called `d` and 19 for one called `ma`, because those substrings occur in every
script in the tree. That is the same escaped-scope mistake that produced two
false detectors in this repo already, so it is tested here instead of trusted:
run with --list to see what resolves.

SOURCING IS A SEPARATE JOB AND THIS DOES NOT FAKE IT
----------------------------------------------------
35 of the 51 arrays have no owning script. This file pins their values so a
hand-edit cannot pass unnoticed, and records them as UNDOCUMENTED rather than
inventing a provenance for them. --summary prints that count so it stays
visible instead of quietly becoming the normal state.

A legitimate change (an updater rewriting its arrays) is blessed with:

    python scripts/check-chart-arrays.py --update

Run it in the same job as the updater, after the write. Note the limit that
buys: it blesses whatever is in the file at that moment, so it confirms a
figure has not drifted since the last blessing, not that the figure is right.
"""
import argparse
import hashlib
import json
import re
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import chart_sources

REPO = Path(__file__).resolve().parent.parent
MANIFEST = REPO / "data" / "chart-array-owners.json"

# const/let/var NAME = [ ... ]  where the brackets hold only numeric literals.
NAMED = re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*(\[[\s\-0-9.,e]*\])", re.S)
SCRIPT = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)
NUM = re.compile(r"-?\d+(?:\.\d+)?(?:e-?\d+)?\Z")
MIN_VALUES = 3          # two numbers is a pair of bounds, not a data series


def _values(body):
    """The numeric literals in a bracket body, or None if it is not all numbers."""
    items = [x for x in re.split(r"[,\s]+", body.strip("[]")) if x]
    if len(items) < MIN_VALUES or not all(NUM.match(x) for x in items):
        return None
    return items


# Section statements read one by one and matched to their chart's subject, and
# assigned the same way by an independent review of the same pages. Listed by
# chart id rather than by caption text so rewording the caption cannot silently
# re-point a confirmation at different words.
CONFIRMED_SECTIONS = {
    ("all-things-boston.html", "c1"),    # Veterans vs DEI  <- Boston ACFRs, Sched. of Expenditures
    ("all-things-boston.html", "h8"),    # tax bill at $800K <- Residential & Commercial Tax Rates
    ("all-things-boston.html", "s4"),    # 311 resolution    <- data.boston.gov 311 Service Requests
    ("all-things-boston.html", "s6"),    # 311 share > 30d   <- same 311 extract
    ("all-things-boston.html", "pp2"),   # net pension liab. <- Boston ACFR FY2025, pp. 61 and 78
}


# Arrays governed by a SHARED block comment that sits above an earlier
# declaration in the same group. Read and confirmed 2026-12-20: the comment on
# education-statewide.html says in terms that it covers the statewide series
# ("Held in one place here so the two pages that already show them and this one
# cannot drift apart"). Recorded as a judgement, pointed at the declaration the
# comment governs rather than at its text, so rewording it still flows through.
# ST_ABSENT_YTD is deliberately absent: it carries its own card statement.
SHARED_COMMENT = {
    ("education-statewide.html", "ST_ABSENT"): "ST_GROUPS",
    ("education-statewide.html", "ST_ABSENT_CHG"): "ST_GROUPS",
    ("education-statewide.html", "ST_GRAD"): "ST_GROUPS",
    ("education-statewide.html", "ST_DROP"): "ST_GROUPS",
}


def classify(values):
    """Not every numeric array is a published figure.

    An outside review flagged this: the first cut demanded a source for
    `RY`/`BY` (2004, 2005, 2006 ... axis labels) and for `LEVELS`
    ([50000 ... 1000000], the income brackets a model is evaluated at). Asking
    where a year label was published is noise, and noise is what gets a check
    switched off.
    """
    nums = [float(v) for v in values]
    if all(n == 0 for n in nums):
        # `var byTier = [0, 0, 0, 0];` on immigration-dashboard is an
        # accumulator that drawEvidence() fills from rows at runtime. Nothing
        # published is stored here, so there is no source to record.
        return "runtime-accumulator"
    if len(nums) > 1 and all(n.is_integer() and 1900 <= n <= 2100 for n in nums) \
            and all(nums[i + 1] - nums[i] == 1 for i in range(len(nums) - 1)):
        return "year-labels"
    if len(nums) > 2 and all(n.is_integer() and n >= 1000 for n in nums) \
            and all(nums[i + 1] > nums[i] for i in range(len(nums) - 1)) \
            and all(n % 1000 == 0 for n in nums):
        return "model-inputs"
    return "series"


def fingerprint(values):
    return hashlib.sha256(",".join(values).encode()).hexdigest()[:16]


def scan_pages():
    """[(page, array, values, occurrence)] for every numeric array in a <script>.

    The occurrence counter makes a repeated name on one page distinguishable;
    see key().
    """
    found, seen = [], {}
    for page in sorted(REPO.glob("*.html")):
        src = page.read_text(encoding="utf-8", errors="replace")
        for block in SCRIPT.findall(src):
            for m in NAMED.finditer(block):
                values = _values(m.group(2))
                if values is None:
                    continue
                tag = (page.name, m.group(1), len(values))
                seen[tag] = seen.get(tag, 0) + 1
                found.append((page.name, m.group(1), values, seen[tag]))
    return found


def owners_of(page, array, scripts):
    """Scripts naming BOTH the page and the array. Both halves, see the docstring."""
    pat = re.compile(r"""['"]%s['"]|const\s+%s\b""" % (re.escape(array), re.escape(array)))
    return sorted(name for name, src in scripts.items() if page in src and pat.search(src))


def load_scripts():
    paths = list(REPO.glob("*.py")) + list((REPO / "scripts").glob("*.py"))
    return {p.name: p.read_text(encoding="utf-8", errors="replace") for p in paths
            if not p.name.startswith(("check-", "test-"))}


def key(page, array, values, occurrence):
    """One key per OCCURRENCE, not per name.

    The first cut keyed on page::array::length, assuming a repeated name would
    differ in length. pension-dashboard.html has two `const natl=[...]` in
    separate chart scopes, both 24 values, so both collapsed into one entry:
    the manifest held 50 entries for 51 arrays while the run still printed
    "51 ... every chart array matches its pin". An outside audit counted the
    file and found the gap.

    Today those two are identical, so one fingerprint happened to cover both.
    Had they differed, --update would have recorded whichever came last and
    the other would have failed on every run afterwards: a permanent false
    alarm, which is how a check gets switched off.
    """
    return f"{page}::{array}::{len(values)}#{occurrence}"


def _declaration_positions(html):
    """[(name, offset)] for every numeric array declared in a <script>."""
    out = []
    for block in re.finditer(r"<script\b[^>]*>(.*?)</script>", html, re.S | re.I):
        for m in NAMED.finditer(block.group(1)):
            vals = _values(m.group(2))
            if vals is not None:
                out.append((m.group(1), block.start(1) + m.start(), len(vals)))
    return out


def build(found, scripts):
    out = {}
    html_cache, pos_cache = {}, {}
    for page, array, values, occ in found:
        own = owners_of(page, array, scripts)
        kind = classify(values)
        if page not in html_cache:
            html_cache[page] = (REPO / page).read_text(encoding="utf-8-sig", errors="replace")
            pos_cache[page] = _declaration_positions(html_cache[page])
        same = [p for n, p, ln in pos_cache[page] if n == array and ln == len(values)]
        pos = same[min(occ, len(same)) - 1] if same else 0
        cid, title, stmt, tier = chart_sources.resolve_with_comment(
            html_cache[page], array, pos,
            [(n, p) for n, p, _ in pos_cache[page]])
        anchor = SHARED_COMMENT.get((page, array))
        if anchor and not own:
            apos = next((p for n, p, _ in pos_cache[page] if n == anchor), None)
            if apos is None:
                apos = html_cache[page].find(f"const {anchor}")
            shared = chart_sources.preceding_comment(html_cache[page], apos) if apos > 0 else ""
            if shared:
                out[key(page, array, values, occ)] = {
                    "page": page, "array": array, "values": len(values),
                    "owner": None, "kind": kind, "chart": cid,
                    "chartTitle": title or None, "source": shared,
                    "basis": f"shared block comment above {anchor}, confirmed 2026-12-20",
                    "sectionStatement": None, "fingerprint": fingerprint(values),
                }
                continue
        if kind != "series":
            # Decided before the tiers: asking where an axis label was
            # published is noise regardless of what statement sits near it.
            source, basis = f"not a measured figure ({kind})", "classified"
        elif own:
            source, basis = "written by its owner script", "owner-script"
        elif tier == "card":
            source, basis = stmt, "page states it in the chart's own card"
        elif tier == "text-sink":
            source, basis = stmt, "card holding the text this array fills"
        elif tier == "comment":
            source, basis = stmt, "stated in the script comment above the declaration"
        elif tier == "section":
            # Deliberately NOT recorded as the source. A section statement can
            # cover several charts and need not describe this array: on
            # education-statewide it picked up a note belonging to a different
            # card. Confirm by eye, then promote it by hand.
            if (page, cid) in CONFIRMED_SECTIONS:
                source, basis = stmt, "section statement, subject-checked 2026-12-20"
            else:
                source, basis = "UNCONFIRMED", "nearest section statement, needs review"
        else:
            source, basis = "UNDOCUMENTED", "no statement found"
        out[key(page, array, values, occ)] = {
            "page": page,
            "array": array,
            "values": len(values),
            "owner": own[0] if own else None,
            "kind": kind,
            "chart": cid,
            "chartTitle": title or None,
            "source": source,
            "basis": basis,
            "sectionStatement": stmt[:400] if (tier == "section" and not own) else None,
            "fingerprint": fingerprint(values),
        }
    return out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--update", action="store_true", help="re-pin after a legitimate change")
    ap.add_argument("--list", action="store_true", help="print every array and its owner")
    ap.add_argument("--summary", action="store_true", help="print counts only")
    args = ap.parse_args()

    scripts = load_scripts()
    found = scan_pages()
    if not found:
        print("no numeric chart arrays found -- this reader is broken", file=sys.stderr)
        return 1

    if args.update:
        MANIFEST.parent.mkdir(exist_ok=True)
        MANIFEST.write_text(json.dumps(build(found, scripts), indent=2) + "\n",
                            encoding="utf-8")
        print(f"pinned {len(found)} arrays -> {MANIFEST.relative_to(REPO)}")
        return 0

    if not MANIFEST.exists():
        print(f"ERROR: {MANIFEST.relative_to(REPO)} is missing. Create it with "
              "--update, then read it before committing.", file=sys.stderr)
        return 1

    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    problems, seen, undocumented = [], set(), 0

    for page, array, values, occ in found:
        k = key(page, array, values, occ)
        seen.add(k)
        entry = manifest.get(k)
        if entry is None:
            problems.append(("unaccounted", f"{page} {array} ({len(values)} values) "
                                            "is on the page and in no manifest entry"))
            continue
        if entry.get("source") == "UNDOCUMENTED":
            undocumented += 1
        if entry.get("fingerprint") != fingerprint(values):
            problems.append(("changed", f"{page} {array} values differ from the pin "
                                        "(an updater wrote it: re-pin with --update; "
                                        "nothing wrote it: the figure moved by hand)"))
        claimed = entry.get("owner")
        if claimed and claimed not in owners_of(page, array, scripts):
            problems.append(("false owner", f"{page} {array} claims {claimed}, which does "
                                            "not name both the page and the array"))
        if args.list:
            print(f"  {page:34} {array:16} {len(values):<4} "
                  f"{claimed or entry.get('source')}")

    for k, entry in manifest.items():
        if k not in seen:
            problems.append(("stale", f"{entry.get('page')} {entry.get('array')} is pinned "
                                      "and no longer on the page"))

    owned = sum(1 for e in manifest.values() if e.get("owner"))
    print(f"\n{len(found)} numeric chart arrays on "
          f"{len({p for p, _, _, _ in found})} pages: {owned} written by a script, "
          f"{undocumented} pinned but UNDOCUMENTED")

    if args.summary:
        return 0

    if problems:
        print("\nchart arrays are not accountable:")
        for kind, msg in problems:
            print(f"  FAIL  [{kind}] {msg}")
        return 1

    print("every chart array matches its pin")
    return 0


if __name__ == "__main__":
    sys.exit(main())
