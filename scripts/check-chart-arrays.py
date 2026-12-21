#!/usr/bin/env python3
r"""check-chart-arrays.py -- pin every numeric chart array on every page.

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
Every numeric array inside a <script> on a root page is recorded in
data/chart-array-owners.json with a fingerprint of its values. Two forms, in
both cases where the brackets hold only numeric literals:

  const/let/var NAME = [ ... ]     a named declaration
  NAME: [ ... ]                    a series written into a chart call
                                   (`data:`), or an object property a page
                                   keeps its series in (`price:`, `sqft:`)

The second form was added on 2026-12-20 after the audit described below. The
check fails on:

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

PINNING ONLY NAMED DECLARATIONS WAS MOST OF THE HOLE
----------------------------------------------------
The first cut matched only `const NAME = [...]`, found 51 arrays, and printed
"every chart array matches its pin". A second outside audit counted the same
files and found 442 more numeric arrays, 328 of them in a `data:` property
written straight into a chart call -- a plotted series by definition. It
reproduced: changing the "Original Budget" bar on all-things-boston.html from
4700 to 9999 left all 25 checks exiting 0.

ma-housing-dashboard.html was the worst of it. It keeps every series in object
properties, so the named-only scan pinned ONE array on a page carrying about a
hundred MLS PIN figures. Both forms are now pinned: 415 arrays on 15 pages.

The lesson is the one this file already records twice in other words: a scan
reports what its pattern admits, and "every array matches" means nothing until
you have counted the arrays by a second method.

WHAT THE CHARACTER CLASS USED TO MISS
-------------------------------------
A third outside audit, 2026-12-21, changed eight published figures in a copy and
ran this checker: seven exited 0. Every one was a shape the bracket pattern
could not spell. The pattern was [\s\-0-9.,e]*, so an array it could not spell
was not "an array with a problem", it was not an array at all, and the run still
printed "every chart array matches its pin".

  .016            leading-dot decimals. Boston c5 plots data:[.016,.016,.018,
                  .211,.252,.307,.601] -- the DEI share of the city budget.
  null            a gap is a value. healthcare c-ov-growth plots
                  [null,4.2,13.0,15.4] and [null,null,8.4,12.7]; two of its
                  three datasets were invisible while the chart counted as
                  pinned. immigration ch-census, tax-budget chartBudgetGap the
                  same.
  /*@mcas-ela*/   sentinel markers INSIDE the brackets, so an updater can find
                  the array it rewrites. education grELA and employment
                  c-msp-yoy. These are the arrays most likely to move, because
                  a script moves them.
  Array(17).fill  a constructed series with no literal brackets at all. Boston
                  s4 draws its citywide 311 average as Array(17).fill(8.3).

411 arrays became 520. The bracket pattern is now permissive about content and
_values() validates instead, which is the right order: see it first, judge it
second.

KNOWN LIMIT, NOT FIXED HERE
---------------------------
The eighth edit stands: tax-budget chartMASqueeze builds its Massachusetts line
as cumBos.map(v => (105.8*(1+v/100))). 105.8 is the BEA regional price parity,
a published figure, and changing it moves the plotted line. It is a SCALAR, and
nothing in a checker named for arrays will catch it. The chart's own caption
does cite "BLS CPI-U (inflation) + BEA RPP (cost premium)", so the figure is
sourced; it is simply not pinned. Pinning scalar constants is a different job
with a much fuzzier boundary, and it has not been done.

SOURCING IS A SEPARATE JOB AND THIS DOES NOT FAKE IT
----------------------------------------------------
Many arrays have no statement this can find. This file pins their values so a
hand-edit cannot pass unnoticed, and records them as UNDOCUMENTED or
UNCONFIRMED rather than inventing a provenance. --summary prints the count so
it stays visible instead of quietly becoming the normal state.

Where a page DOES state a source, that statement is recorded in preference to
the owning script: a script is how a figure arrives, not where it came from.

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
# A bracket body. Deliberately permissive about WHAT is inside: quotes and
# nested brackets are excluded so label arrays and matrices are not swallowed,
# but comments, `null` and leading-dot decimals are allowed in and then
# validated by _values(). The earlier pattern was the character class
# [\s\-0-9.,e]*, which silently skipped any array it could not spell. See
# WHAT THE CHARACTER CLASS USED TO MISS in the module docstring.
BODY = r"""(\[[^\[\]{}()'"`;]*\])"""
NAMED = re.compile(r"\b(?:const|let|var)\s+([A-Za-z_$][\w$]*)\s*=\s*" + BODY, re.S)
# NAME: [ ... ]  -- a plotted series written straight into a chart call
# (`data:[4700,...]`), or an object property a page keeps its series in
# (`price:`, `sqft:`, `dom:` on the housing and market-report pages).
PROP = re.compile(r"([A-Za-z_$][\w$]*)\s*:\s*" + BODY, re.S)
# NAME: Array(n).fill(v) -- a constructed reference line. all-things-boston
# draws its citywide 311 average as Array(17).fill(8.3): a plotted series with
# no literal brackets anywhere, so no bracket pattern can ever see it.
FILLED = re.compile(r"([A-Za-z_$][\w$]*)\s*:\s*Array\(\s*(\d+)\s*\)\s*\.fill\(\s*(-?[\d.]+)\s*\)")
SCRIPT = re.compile(r"<script\b[^>]*>(.*?)</script>", re.S | re.I)
# Leading-dot decimals are real: Boston c5 plots data:[.016,.016,.018,...].
# Requiring a digit before the point skipped that entire series.
NUM = re.compile(r"-?(?:\d+(?:\.\d+)?|\.\d+)(?:e-?\d+)?\Z")
# A gap in a series is a value. Charts here use null for "not published yet"
# and "before this series began" -- healthcare c-ov-growth plots
# [null,4.2,13.0,15.4], immigration ch-census [19886,...,null,null,null].
# Demanding every item be numeric made every gapped series invisible, which on
# c-ov-growth meant pinning one of its three plotted datasets.
NULLS = {"null", "undefined", "NaN"}
BLOCK_COMMENT = re.compile(r"/\*.*?\*/", re.S)
MIN_VALUES = 3          # two numbers is a pair of bounds, not a data series

# Property names that never carry a published figure. Chart.js styling options
# that happen to take a numeric array, and the position/target vectors
# instrument.html feeds its 3D scene. Everything NOT listed here is treated as a
# candidate series, so a data property nobody thought of is caught by default
# rather than skipped by default -- which is the error this file exists to fix.
NON_FIGURE_PROPS = {
    "backgroundColor", "borderColor", "hoverBackgroundColor", "hoverBorderColor",
    "pointBackgroundColor", "pointBorderColor", "borderDash", "borderWidth",
    "pointRadius", "pointHoverRadius", "barThickness", "weight", "offset",
    "radius", "circumference", "spacing", "padding", "margin",
    "p", "t", "pos", "target", "rotation", "scale", "lookAt", "up", "eye",
}

# Property names too generic to carry an owner claim. owners_of() asks whether a
# script names both the page and the array; the string 'data' is in every script
# in the tree, so matching it would hand all 328 inline series a false owner.
# That is the same escaped-scope mistake the module docstring records twice.
GENERIC_PROPS = {"data", "labels", "values", "items", "rows", "cols"}


def _values(body):
    """The values in a bracket body, or None if it is not a numeric series.

    Comments are stripped first. Several pages carry sentinel markers INSIDE the
    brackets so an updater can find the array to rewrite -- education has
    data:[/*@mcas-ela*/43,37,38,...,45/*@*/] and employment has
    data:[/*@msp-yoy-data*/1.3,...]. Those are the arrays most likely to move,
    because a script moves them, and they were the ones skipped.
    """
    body = BLOCK_COMMENT.sub("", body.strip("[]"))
    items = [x for x in re.split(r"[,\s]+", body) if x]
    if len(items) < MIN_VALUES:
        return None
    if not all(NUM.match(x) or x in NULLS for x in items):
        return None
    if not any(NUM.match(x) for x in items):
        return None        # all-null is not a series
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
    # Read in full and subject-matched 2026-12-20. Each names the publisher, the
    # document, and the date it was read; no card caption exists above them.
    ("all-things-haverhill.html", "a4"),   # cherry sheet aid  <- DOR DLS, Cherry Sheet Detail by Program
    ("all-things-haverhill.html", "b1"),   # where money goes  <- Haverhill FY2026/FY2027 budgets, audited FY2025
    ("all-things-haverhill.html", "pn8"),  # benefits paid     <- Haverhill Retirement System valuation + PERAC
    ("all-things-boston.html", "pp2"),   # net pension liab. <- Boston ACFR FY2025, pp. 61 and 78
}


# Arrays governed by a SHARED block comment that sits above an earlier
# declaration in the same group. Read and confirmed 2026-12-20: the comment on
# education-statewide.html says in terms that it covers the statewide series
# ("Held in one place here so the two pages that already show them and this one
# cannot drift apart"). Recorded as a judgement, pointed at the declaration the
# comment governs rather than at its text, so rewording it still flows through.
# ST_ABSENT_YTD is deliberately absent: it carries its own card statement.
#
# ST_ABSENT_CHG was removed 2026-12-21. An outside audit was right about it: the
# comment names the statewide DESE series, and ST_ABSENT_CHG is a year-over-year
# CHANGE derived from two of them. Naming the family does not say which two years
# were subtracted, so the comment does not document the derivation. A level and a
# difference are not the same claim, and I had grouped them as one.
SHARED_COMMENT = {
    ("education-statewide.html", "ST_ABSENT"): "ST_GROUPS",
    ("education-statewide.html", "ST_GRAD"): "ST_GROUPS",
    ("education-statewide.html", "ST_DROP"): "ST_GROUPS",
    # The comment above MA_NG names both series in terms ("US_NG 2025 read 1.25
    # against EIA's 1.80"), so it governs US_NG as well as the declaration it
    # sits on. Without this US_NG fell back to the bare owner string while its
    # twin carried the EIA citation.
    ("energy-dashboard.html", "US_NG"): "MA_NG",
    # The comment above GAS_US opens "Fuel series are annual averages of EIA's
    # own weekly retail workbooks" and names GAS_US, GAS_MA and DIESEL_NE by
    # name. It governs the whole block of four, which sit consecutively beneath
    # it. GAS_US takes it directly; these three were recording the bare owner
    # string while their own citation sat five lines above them.
    ("energy-dashboard.html", "GAS_MA"): "GAS_US",
    ("energy-dashboard.html", "DIESEL_US"): "GAS_US",
    ("energy-dashboard.html", "DIESEL_NE"): "GAS_US",
}


def classify(values, plotted=False):
    """Not every numeric array is a published figure.

    An outside review flagged this: the first cut demanded a source for
    `RY`/`BY` (2004, 2005, 2006 ... axis labels) and for `LEVELS`
    ([50000 ... 1000000], the income brackets a model is evaluated at). Asking
    where a year label was published is noise, and noise is what gets a check
    switched off.
    """
    # Gaps are values to the pin but not to this reasoning: a series of
    # [null, 4.2, 13.0] is not an accumulator and not a year label.
    nums = [float(v) for v in values if v not in NULLS]
    if not nums:
        return "series"
    if all(n == 0 for n in nums) and not plotted:
        # `var byTier = [0, 0, 0, 0];` on immigration-dashboard is an
        # accumulator that drawEvidence() fills from rows at runtime. Nothing
        # published is stored here, so there is no source to record.
        #
        # `plotted` is what keeps that from swallowing a real series of zeros.
        # tax-budget chartFraudCompare draws
        #   {label:'Massachusetts', data:[0,0,0,0,0]}
        # beside Florida [1,0,1,1,1] and Texas [1,1,1,1,1]: binary policy
        # indicators asserting that Massachusetts runs none of five anti-fraud
        # checks its neighbours run. Every value is zero and every one is a
        # claim. An outside audit caught it being classified as an accumulator
        # and so exempted from needing a source. A literal inside a chart call
        # is plotted by definition, whatever its values.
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


# Pages whose arrays are demonstration data, not figures. template.html plots
# "Trend A" = [10, 12, 15, 14, 18, 20] under the heading "Dashboard Title Here".
# Asking where that was published is the same noise as asking it of a year
# label. It IS served at /template.html, which is worth deciding about
# separately -- excluding it here does not unpublish it.
SCAFFOLDS = {"template.html"}


def _arrays_in(html):
    """[(label, offset, values)] for every numeric array in a <script>.

    TWO FORMS, because pinning only the first left most of the site unguarded.
    The first cut matched `const NAME = [...]` and reported "51 numeric chart
    arrays ... every chart array matches its pin". An outside audit counted the
    same files and found 442 more numeric arrays. 328 of them sit in a `data:`
    property written straight into a chart call, which is a plotted series by
    definition. Proof it mattered: changing the "Original Budget" series on
    all-things-boston.html from 4700 to 9999 -- a visible bar on a published
    chart -- left all 25 checks exiting 0.

    ma-housing-dashboard.html was the worst of it. It keeps every series in
    object properties (`price:`, `sqft:`, `dom:`, `units:`), so the named-only
    scan pinned ONE array on a page carrying about a hundred MLS PIN figures.

    A property array is labelled `<canvas id>:<property>` when it falls inside a
    chart call, so its key survives a chart moving up or down the page. A
    page-wide counter would not: reordering two charts would re-point every key
    after them and fail the lot, and a check that cries wolf gets switched off.
    """
    calls, out = None, []
    for block in SCRIPT.finditer(html):
        body, base = block.group(1), block.start(1)
        for m in NAMED.finditer(body):
            values = _values(m.group(2))
            if values is not None:
                out.append((m.group(1), base + m.start(), values))
        for m in PROP.finditer(body):
            prop = m.group(1)
            if prop in NON_FIGURE_PROPS:
                continue
            values = _values(m.group(2))
            if values is None:
                continue
            if calls is None:
                calls = chart_sources.chart_calls(html)
            off = base + m.start()
            cid = next((c[0] for c in calls if c[1] <= off < c[2]), None)
            out.append((f"{cid}:{prop}" if cid else prop, off, values))
        for m in FILLED.finditer(body):
            prop, n, val = m.group(1), int(m.group(2)), m.group(3)
            if prop in NON_FIGURE_PROPS or n < MIN_VALUES:
                continue
            if calls is None:
                calls = chart_sources.chart_calls(html)
            off = base + m.start()
            cid = next((c[0] for c in calls if c[1] <= off < c[2]), None)
            # Pinned as the repeated value, so changing either the constant or
            # the length fails.
            out.append((f"{cid}:{prop}" if cid else prop, off, [val] * n))
    return out


def scan_pages():
    """[(page, array, values, occurrence)] for every numeric array in a <script>.

    The occurrence counter makes a repeated name on one page distinguishable;
    see key().
    """
    found, seen = [], {}
    for page in sorted(REPO.glob("*.html")):
        if page.name in SCAFFOLDS:
            continue
        src = page.read_text(encoding="utf-8", errors="replace")
        for label, _pos, values in _arrays_in(src):
            tag = (page.name, label, len(values))
            seen[tag] = seen.get(tag, 0) + 1
            found.append((page.name, label, values, seen[tag]))
    return found


def owners_of(page, array, scripts):
    """Scripts naming BOTH the page and the array. Both halves, see the docstring."""
    array = array.rsplit(":", 1)[-1]        # `c2:data` -> `data`
    if array in GENERIC_PROPS:
        # Nothing distinctive left to match on; see GENERIC_PROPS.
        return []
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
    """[(label, offset, length)] for every numeric array in a <script>."""
    return [(label, pos, len(vals)) for label, pos, vals in _arrays_in(html)]


# Cards whose statement does NOT open with "Source" but IS one. Read in full
# 2026-12-20 and kept only where the text names a publishing body and the
# dataset: DESE's enrolment and per-pupil files, RGGI Inc. plus DOER's 2023
# Annual Compliance Report Table 13, the Comptroller's CTHRU extract with its
# line items, and the four IRS cards that state their source in a closing
# sentence rather than an opening one.
#
# Keyed by chart id, not by caption text, so rewording a caption cannot silently
# carry the confirmation onto different words.
#
# What is deliberately NOT here, and now records UNCONFIRMED instead: five cards
# holding a glossary or an editorial caveat rather than a source -- "FMUA =
# family-unit adults. UAC = unaccompanied children", "FY2025 is the anomaly, not
# FY2026", and the two pay-to-play composition notes. The first cut of the guard
# below admitted all five, because "does not repeat the title" is not the same
# question as "states a source". Those five fall to the page's method-ledger
# deferral, which is true, rather than to a note dressed as provenance.
CONFIRMED_CARDS = {
    ("education-statewide.html", "absYTD"),
    ("education-statewide.html", "enrollTrend"),
    ("education-statewide.html", "enrollChart"),
    ("education-statewide.html", "enrollPop"),
    ("education-statewide.html", "spendTrend"),
    ("energy-dashboard.html", "cS3143gaps"),
    ("immigration-dashboard.html", "ch-encounters"),
    ("immigration-dashboard.html", "ch-shelter-timeline"),
    ("immigration-dashboard.html", "ch-shelter-families"),
    ("tax-budget-dashboard.html", "chartTop1Count"),
    ("tax-budget-dashboard.html", "chartTop1Floor"),
    ("tax-budget-dashboard.html", "chartAvgAgi"),
    ("tax-budget-dashboard.html", "chartAgiPremium"),
}


# Script comments that do NOT open with "Source" but ARE citations. Read in full
# 2026-12-21 and kept only where the comment names a publishing body and the
# dataset: CPS race-by-sex-and-education, EIA's weekly retail workbooks, EIA
# residential gas, Census NST-EST2023/2026 ALLDATA by name, and the BLS
# food-at-home series id.
#
# What is NOT here is the reason this set exists. The comment tier had no gate
# at all while the card tier had one, and all-things-boston.html labels each of
# its 311 charts with a one-line purpose comment -- "s2: categories", "s3:
# annual trend", "s5: rodent trend", "s6: unresolved by type". Five of those
# were recorded as the provenance of the series beneath them. A third outside
# audit found it. It is the same defect as a chart title read as a source, in a
# tier I had not thought to guard, which is the whole argument for guarding a
# tier rather than trusting what it happens to contain.
#
# employment c-unemp is deliberately absent: its comment explains which internal
# variable supplies the tail point, which is plumbing, not a publisher.
# Charts whose preceding comment covers EVERY dataset they draw, not only the
# declaration directly beneath it. Read 2026-12-21. immigration ch-census draws
# two series and its comment opens "Both series read from Census's own NST-EST
# files ... NST-EST2023-ALLDATA.csv and NST-EST2026-ALLDATA.csv": it names both
# by file. The second dataset was falling to the page-wide deferral while that
# citation sat ten lines above it.
COMMENT_COVERS_CHART = {
    ("immigration-dashboard.html", "ch-census"),
}

CONFIRMED_COMMENTS = {
    ("employment-dashboard.html", "grBarCur"),
    ("energy-dashboard.html", "MA_NG"),
    ("energy-dashboard.html", "GAS_US"),
    ("immigration-dashboard.html", "ch-census:data"),
    ("tax-budget-dashboard.html", "cumNatFood"),
}


# Where two charts share one card, the card's caption describes at most one of
# them. These pairs were read 2026-12-21 and the shared caption genuinely covers
# both: healthcare's two MassHealth enrolment views under one enrolment
# snapshot, and its two DOI views under one annual report. ch-shelter-timeline
# keeps the CTHRU spending caption because the spending chart is what it
# describes.
SHARED_CARD_OK = {
    ("healthcare-dashboard.html", "c-mh-all"),
    ("healthcare-dashboard.html", "c-mh-plan"),
    ("healthcare-dashboard.html", "c-lic-trend"),
    ("healthcare-dashboard.html", "c-mrb-out"),
    ("immigration-dashboard.html", "ch-shelter-timeline"),
}

# A chart whose own card belongs to its neighbour, pointed at the statement the
# page makes about ITS subject. The value is a needle, not the text: the page
# still supplies the words.
#
# ch-shelter-families plots "Families in EA Shelter", a caseload, and shared a
# card with ch-shelter-timeline, titled "MA Shelter System Spending, Actual
# (CTHRU)". So a caseload series was recorded against an expenditure extract. A
# third outside audit found it -- the exact neighbouring-statement failure the
# section-tier guard was built for, arriving through the card tier instead,
# because two canvases in one card are indistinguishable to a card walker.
CARD_OVERRIDE = {
    ("immigration-dashboard.html", "ch-shelter-families"): "Caseload and weekly cost",
}


def _is_source_comment(stmt, page, array):
    """Does this script comment cite a source, or just label the chart?"""
    t = " ".join((stmt or "").split())
    if not t:
        return False
    return t.lower().startswith(("source", "sources")) or (page, array) in CONFIRMED_COMMENTS


def _is_source_statement(stmt, page, cid):
    """Does this card text actually state a source?

    Opening "Source"/"Sources" is the site's convention and is accepted on
    sight; healthcare's sec-desc opens "Source of record:". Anything else has to
    be read by a person and listed in CONFIRMED_CARDS.

    The looser first version asked only whether the text repeated the chart
    title. That caught the `cd` bug it was written for and admitted five
    glossary cards straight afterwards, which is the lesson: a negative test
    ("not a title") does not establish a positive claim ("is a source").
    """
    t = " ".join((stmt or "").split())
    if not t:
        return False
    return t.lower().startswith(("source", "sources")) or (page, cid) in CONFIRMED_CARDS


# Tiers where the PAGE itself states a source. Preferred over an owner script;
# see the note in build().
STATED_TIERS = {
    "card": "page states it in the chart's own card",
    "text-sink": "card holding the text this array fills",
    "comment": "stated in the script comment above the declaration",
}


def build(found, scripts):
    out = {}
    html_cache, pos_cache, share_cache, comment_cache = {}, {}, {}, {}
    for page, array, values, occ in found:
        own = owners_of(page, array, scripts)
        kind = classify(values, plotted=":" in array)
        if page not in html_cache:
            html_cache[page] = (REPO / page).read_text(encoding="utf-8-sig", errors="replace")
            pos_cache[page] = _declaration_positions(html_cache[page])
        same = [p for n, p, ln in pos_cache[page] if n == array and ln == len(values)]
        pos = same[min(occ, len(same)) - 1] if same else 0
        cid, title, stmt, tier = chart_sources.resolve_with_comment(
            html_cache[page], array, pos,
            [(n, p) for n, p, _ in pos_cache[page]])
        if page not in share_cache:
            groups = {}
            for c in chart_sources.chart_calls(html_cache[page]):
                if c[4]:
                    groups.setdefault(c[4], set()).add(c[0])
            share_cache[page] = {cid for ids in groups.values() if len(ids) > 1
                                 for cid in ids}
        shared_card = cid in share_cache[page] and (page, cid) not in SHARED_CARD_OK
        override = CARD_OVERRIDE.get((page, cid))
        if override:
            got = chart_sources.statement_containing(html_cache[page], override)
            if got:
                stmt, tier, shared_card = got, "card", False
        if tier == "comment" and (page, cid) in COMMENT_COVERS_CHART:
            comment_cache[(page, cid)] = stmt
        elif (page, cid) in COMMENT_COVERS_CHART and tier not in STATED_TIERS:
            held = comment_cache.get((page, cid))
            if held:
                stmt, tier = held, "comment"
        deferral = chart_sources.page_deferral(html_cache[page])
        pstmt = chart_sources.page_statement(html_cache[page])
        anchor = SHARED_COMMENT.get((page, array))
        if anchor and tier not in STATED_TIERS:
            apos = next((p for n, p, _ in pos_cache[page] if n == anchor), None)
            if apos is None:
                apos = html_cache[page].find(f"const {anchor}")
            shared = chart_sources.preceding_comment(html_cache[page], apos) if apos > 0 else ""
            if shared:
                out[key(page, array, values, occ)] = {
                    "page": page, "array": array, "values": len(values),
                    "owner": own[0] if own else None, "kind": kind, "chart": cid,
                    "chartTitle": title or None, "source": shared,
                    "basis": (f"shared block comment above {anchor}, confirmed 2026-12-20"
                              + (f"; written by {own[0]}" if own else "")),
                    "sectionStatement": None, "fingerprint": fingerprint(values),
                }
                continue
        if kind != "series":
            # Decided before the tiers: asking where an axis label was
            # published is noise regardless of what statement sits near it.
            source, basis = f"not a measured figure ({kind})", "classified"
        elif tier == "card" and shared_card:
            # Two charts, one card: the caption describes at most one of them.
            if deferral:
                source = deferral
                basis = ("page defers to the method ledger; this chart shares a card "
                         "with another and the caption describes that one")
            else:
                source = "UNCONFIRMED"
                basis = "shares a card with another chart, attribution ambiguous"
        elif tier == "card" and not _is_source_statement(stmt, page, cid):
            # The resolver found SOMETHING in the card but it does not read as a
            # source. That is how 118 Boston rows briefly recorded their chart
            # titles as provenance: a caption class that was really the card
            # container. Demote rather than record it -- a title that looks like
            # an answer is worse than a blank that asks for one.
            if deferral:
                source = deferral
                basis = ("page defers to the method ledger; the card holds a note, "
                         "not a source")
            else:
                source = "UNCONFIRMED"
                basis = "card text does not read as a source, needs review"
        elif tier == "comment" and not _is_source_comment(stmt, page, array):
            if deferral:
                source = deferral
                basis = ("page defers to the method ledger; the comment above the "
                         "declaration labels the chart, it does not cite a source")
            else:
                source = "UNCONFIRMED"
                basis = "script comment labels the chart, needs a source"
        elif tier in STATED_TIERS:
            # The page's own statement beats "written by its owner script".
            # An outside audit returned 12 rows as unsupportable for exactly
            # this: the manifest named update-energy-dashboard.py for ELEC_MA
            # while the card directly above it read "Source: EIA, annual
            # residential average rates". A script is HOW the number arrives,
            # not WHERE it came from, and only the second is provenance. The
            # owner keeps its own field, where a claim that rots is still
            # caught as a false owner.
            source, basis = stmt, STATED_TIERS[tier]
            if own:
                basis += f"; written by {own[0]}"
        elif own and pstmt:
            # The two MLS pages carry no per-chart captions but DO print the
            # series basis page-wide, maintained by the same script that writes
            # the arrays. That outranks the bare owner string and the method
            # deferral both: it names the publisher, the basis and the window.
            source, basis = pstmt, f"page states the series basis; written by {own[0]}"
        elif own:
            source, basis = "written by its owner script", "owner-script"
        elif tier == "section":
            # Deliberately NOT recorded as the source. A section statement can
            # cover several charts and need not describe this array: on
            # education-statewide it picked up a note belonging to a different
            # card. Confirm by eye, then promote it by hand.
            if (page, cid) in CONFIRMED_SECTIONS:
                source, basis = stmt, "section statement, subject-checked 2026-12-20"
            elif pstmt:
                source, basis = pstmt, "page states the series basis"
            elif deferral:
                source = deferral
                basis = ("page defers to the method ledger; the nearest section "
                         "statement is narrative, not a source")
            else:
                source, basis = "UNCONFIRMED", "nearest section statement, needs review"
        elif deferral:
            source, basis = deferral, "page defers to the method ledger"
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
    deferred = sum(1 for e in manifest.values() if "method ledger" in (e.get("basis") or ""))
    unconfirmed = sum(1 for e in manifest.values() if e.get("source") == "UNCONFIRMED")
    print(f"\n{len(found)} numeric chart arrays on "
          f"{len({p for p, _, _, _ in found})} pages: {owned} written by a script, "
          f"{undocumented} pinned but UNDOCUMENTED")
    # Printed every run on purpose. A page-wide deferral to the method ledger is
    # real provenance but it is not a statement on the chart, and a count that
    # only ever shows UNDOCUMENTED would let 164 of those read as fully sourced.
    print(f"{deferred} rely on the page's method-ledger deferral rather than a "
          f"statement on the chart itself; {unconfirmed} UNCONFIRMED against a "
          f"section statement needing subject review")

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
