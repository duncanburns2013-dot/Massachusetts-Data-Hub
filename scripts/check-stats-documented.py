#!/usr/bin/env python3
"""Fail when a NEW headline statistic appears that nobody can check.

WHY THIS EXISTS
The immigration page showed "137K -- MA Residents Left" for a year. No script
wrote it, Method had no row for it, and the freshness watchdog could not see it
because the watchdog only ages sources that are registered with it. Census
published a new vintage, restated the series, and the card stayed where it was
until a Boston Herald piece quoted the current figure -- 182,000 -- back at us.
A reader found it. On a site whose argument is that every figure is checkable,
that is the failure that matters most.

THE RULE
A headline statistic must be one of:
  * script-written -- the element carries a data-field/data-mig anchor or its
    card names an updater in data-owned-by, so something OUTSIDE this file owns
    the value and it moves when the data moves; or
  * documented    -- the number appears in method.html, so a reader can trace it.

A number that is neither is a claim maintained by memory.

WHY NOT A BROWSER
An earlier version of this check rendered the pages, which was slow and needed
Chrome in CI. It is unnecessary: the two cases that matter are distinguishable
statically. Merrimack Valley's hero cards are empty in the HTML because JS
fills them, so they carry no digits for this check to judge and never reach the
rule at all. The immigration figure was bare text in a div, so the rule flags
it. Reading the DOM added cost and no signal.

WHAT A BARE id= PROVES, AND WHAT IT DOES NOT  (changed 2026-11-22)
Until today a bare id= counted as script-written, on the stated grounds that it
meant "some updater owns the value and it moves when the data moves." That
inference was simply false, and it was load-bearing. <strong id="bgTrioIncome">
is filled by putTxt() from a constant hardcoded forty lines further up the SAME
file. An id proves a value is COMPUTED, never that it is FRESH -- and a figure
typed into a const and rendered through an id is exactly the figure this script
was written to catch, wearing the one mark that made it invisible.

It was not a near miss. Of the 38 headline figures that rested on a bare id,
every one was unreferenced by any script, workflow or data file in the repo,
and not one of the four pages carrying them fetches anything at runtime. The
rule had a 100% false-positive rate on its own population. The income figure
that reversed a headline on tax-budget-dashboard.html sat four months past its
own code comment while this check reported it accounted for.

So id= is gone from the test. A value that JS computes in-page is owned when
something outside the file writes it -- a data-field or data-mig anchor, or a
data-owned-by naming the script -- or it is documented in method.html, or it is
declared frozen. Those three say who is responsible. An id says only that a
line of JavaScript put a character there.

RATCHET, NOT A CLIFF
143 statistics do not meet the rule today. Failing the build on all of them
would mean turning the check off, so the current set is recorded in
stat-baseline.json and the build fails only on something NEW. The baseline is
meant to shrink; it must never grow silently.

  python scripts/check-stats-documented.py            # check
  python scripts/check-stats-documented.py --update   # re-record the baseline
"""
import io
import json
import os
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parent.parent
# The figures this script prints are the ones off the page, so they carry the
# page's typography -- U+2212 MINUS SIGN among it. On Windows the default console
# encoding is cp1252, which cannot encode it, so printing the report raised
# UnicodeEncodeError and the script exited 1 with its real verdict ("No new
# unaccountable figures") already on screen above the traceback. The weekly local
# health check read that as a failed gate. Same idiom as pdftext.py.
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")

BASELINE = Path(__file__).resolve().parent / "stat-baseline.json"

SKIP = {"template.html", "404.html", "method.html", "instrument.html"}

# a headline value: the value element inside a headline card
CARD = re.compile(
    r'<div[^>]*class="[^"]*\b(?:stat-box|stat-card|kpi|hero-stat)\b[^"]*"[^>]*>(.{0,900}?)</div>\s*</div>',
    re.S)
VALUE = re.compile(
    r'<div[^>]*class="[^"]*\b(?:num|val|stat-value|kpi-num|value)\b[^"]*"([^>]*)>(.*?)</div>',
    re.S)
TAG = re.compile(r"<[^>]+>")


def digits(text):
    """The comparable core of a printed statistic.

    HTML entities are stripped FIRST. Without that, the numeric escape in a
    currency or unit symbol leaks into the comparison: "30.49&#x00A2;" (the cent
    sign) reduced to "30.49002", which can never match the "30.49" written in
    method.html. Every cent-denominated figure on the energy dashboard was
    therefore permanently unverifiable by this check -- it reported them as
    undocumented no matter what MASTER_DATA.md said. Found 2026-10-01, when the
    EIA release moved the values and made the breakage visible.
    """
    text = re.sub(r"&#?\w+;", "", text)
    d = re.sub(r"[^0-9.]", "", text)
    d = d.rstrip(".").lstrip("0")
    return d or None


def register_numbers():
    """Digits documented in MASTER_DATA.md itself, above the update log."""
    p = REPO / "MASTER_DATA.md"
    if not p.exists():
        return set()
    text = p.read_text(encoding="utf-8")
    cut = text.find("Update Log")
    if cut > 0:
        text = text[:cut]
    out = {digits(x) for x in re.findall(r"[\d][\d,]*\.?\d*", text)}
    out.discard(None)
    return out


def stale_basis(items):
    """Of these findings, the ones the REGISTER documents but method.html lacks.

    This check compares published figures against method.html, which
    build_method.py generates from MASTER_DATA.md. When a data job moves the
    register and the rebuild has not run yet, those figures are real,
    documented, and still reported unaccountable -- sending whoever reads the
    failure hunting for a row that already exists. That is what 2026-10-28
    was: the EIA pull advanced the register while rebuild-generated.yml was
    scheduled AFTER this check.

    Timestamps cannot answer this. Committing a rollback of method.html makes
    it the newer file while its contents are older, which is exactly how the
    first version of this guard was fooled. So it asks a content question --
    is the figure in the register but missing from method.html? -- which is
    true only when the rebuild is behind, whatever the commit order says.
    """
    reg = register_numbers()
    return [i for i in items if digits(i["value"]) in reg]


def method_numbers():
    p = REPO / "method.html"
    if not p.exists():
        return set()
    text = TAG.sub(" ", p.read_text(encoding="utf-8"))
    out = {digits(x) for x in re.findall(r"[\d][\d,]*\.?\d*", text)}
    out.discard(None)
    return out


def method_values():
    """Every number in method.html as a float, for the abbreviation check.

    digits() compares printed strings, which cannot see an ABBREVIATED figure.
    The immigration page prints "182K" for a quantity the register carries as
    182,145; digits() reduces the first to "182" and the second to "182145" and
    they can never match, so a figure that IS documented reported as
    unaccountable. Same for "32.06M", "613.2K", "$129.5B".

    That mattered little while a data-field attribute was accepted as proof of
    ownership, because these figures passed on the attribute instead. Once
    ownership had to be declared, the gap became visible: of the 23 figures that
    surfaced, several were documented all along and simply printed short.
    """
    p = REPO / "method.html"
    if not p.exists():
        return []
    text = TAG.sub(" ", p.read_text(encoding="utf-8"))
    out = []
    for tok in re.findall(r"[\d][\d,]*\.?\d*", text):
        try:
            out.append(float(tok.replace(",", "")))
        except ValueError:
            pass
    return out


SUFFIX = {"K": 1e3, "M": 1e6, "B": 1e9, "T": 1e12}
ABBREV = re.compile(r"^[^\d]*([\d,]+(?:\.\d+)?)\s*([KMBT])(?![A-Za-z])")


def documented_abbrev(raw, values):
    """Is an abbreviated figure backed by a number in method.html?

    "182K" is not 182,000 exactly -- it is a rounded print, so it stands for
    anything in [181,500, 182,500). The window is taken from the precision the
    page CHOSE to show: "182K" allows 500 either way, "613.2K" only 50, and
    "32.06M" only 5,000. A figure printed to more decimals therefore gets a
    tighter test, which is the right way round.
    """
    m = ABBREV.match(raw)
    if not m:
        return False
    mant, suf = m.group(1).replace(",", ""), m.group(2)
    scale = SUFFIX[suf]
    step = 10 ** -len(mant.split(".")[1]) if "." in mant else 1
    half = step * scale / 2.0
    target = float(mant) * scale
    return any(target - half <= v < target + half for v in values)


FROZEN = re.compile(r'data-frozen="([^"]{8,})"')
# A figure can also be owned by a markup-anchored regex substitution rather than
# by a data-field. update-energy-dashboard.py works that way throughout -- 31
# labelled substitutions that match on surrounding markup and rewrite the value
# in place -- so its figures ARE script-written, and this check could not see it.
# "+76%" on the annual-average card is written by substitution 17 every run, and
# was being reported as unaccountable anyway.
#
# Adding a data-field there is not free: those regexes match the value element's
# own tag, so a new attribute on it breaks the writer. data-owned-by goes on the
# CARD instead, naming the script, which no substitution matches against.
# .js and .mjs as well as .py: the pattern accepted only Python, so marking a
# card data-owned-by="fetch-bls-data.js" was silently ignored and the figure
# still reported unaccountable. The employment dashboard's updater is Node --
# 63 of that page's 67 substitution anchors are written by fetch-bls-data.js --
# so the one dashboard with the most script-owned figures was the one this
# regex could not describe.
OWNED_BY = re.compile(r'data-owned-by="([a-z0-9_.-]+\.(?:py|js|mjs))"')


def scan(collect_frozen=None):
    """Every headline statistic that is neither anchored, frozen, nor documented.

    THREE ways a figure can be accounted for, and the third was missing:

      declared    the CARD carries data-owned-by="<script>", naming what
                  writes it. A data-field or id attribute is not ownership:
                  it says a field exists, not who fills it.
      documented  its digits appear in method.html
      FROZEN      carries data-frozen="<why>", declaring it a point-in-time
                  claim that must NOT track the newest release

    Without the third, this check could not tell a deliberate vintage from a
    forgotten number, and both sat in the same undifferentiated backlog. They
    want opposite treatment. "+8,500 -- as first reported, since revised to
    +7,400" is CORRECT precisely because it does not move; wiring it to a feed
    would destroy the claim. "105.8 BEA Cost of Living" was simply unwired.
    Lumping them together meant the real backlog could never be driven to zero,
    so nobody tried.

    data-frozen takes a reason of at least 8 characters, because "frozen" with
    no stated why is how a stale figure gets relabelled instead of fixed. The
    reason is on the page, next to the figure, where the next reader finds it.
    """
    documented = method_numbers()
    mvalues = method_values()
    found = []
    for f in sorted(REPO.glob("*.html")):
        if f.name in SKIP:
            continue
        html = f.read_text(encoding="utf-8")
        for card in CARD.finditer(html):
            block = card.group(1)
            # The whole match, opening tag included. CARD's capture group starts
            # AFTER the card's own tag, so a data-frozen or data-owned-by placed
            # on the card element itself is invisible to `block` -- and the card
            # is exactly where data-owned-by has to go, since the writers' regexes
            # match the value element's tag and a new attribute there breaks them.
            whole = card.group(0)
            v = VALUE.search(block)
            if not v:
                continue
            attrs, inner = v.group(1), v.group(2)
            raw = TAG.sub("", inner).replace("&mdash;", "").strip()
            d = digits(raw)
            if not d or len(d) < 2:      # single digits are noise, not claims
                continue
            # NOT "id=" in attrs -- see WHAT A BARE id= PROVES above. An id
            # means in-page JS wrote the character, which is true of a figure
            # read off a feed and equally true of one typed into a const in
            # this file. Only an anchor naming an outside writer is ownership.
            # OWNERSHIP IS DECLARED, NOT INFERRED.  (changed 2026-11-22)
            #
            # This read:
            #
            #     anchored = ("data-field=" in attrs
            #                 or "data-field=" in block or "data-mig=" in block)
            #
            # which trusted data-field the way the line above it once trusted a
            # bare id=. Same mistake, one attribute along. data-field says "this
            # is a field". It does not say anybody fills it.
            #
            # CORRECTED 2026-11-22, later the same day. The measurement behind
            # this change scanned scripts/*.py, scripts/*.js,
            # .github/workflows/*.yml and data/*.json, and reported that of 68
            # headline values carrying a data-field or data-mig anchor, only 11
            # had a field name appearing in any of them.
            #
            # That scan missed the repo ROOT, where 31 updaters live --
            # update-mcas.py, update-u6.py, update-prit.py, update-mbta-3a.py
            # and the rest. Including them, 63 of the 68 have a writer, not 11.
            # I shipped a negative claim from a grep over the wrong directory
            # set, which is the exact failure figure-gate names: absence is a
            # positive claim and needs its own command.
            #
            # The rule still stands, on a narrower and truer ground. A
            # data-field says a field exists; it does not say WHICH script
            # fills it, so a reader cannot check ownership by reading the page.
            # data-owned-by names the script. And the 17 figures this surfaced
            # were genuinely absent from method.html -- that part of the
            # measurement was sound, and documenting them turned up a wrong
            # rest-of-state figure and an updater with no workflow.
            anchored = False
            frozen = FROZEN.search(whole)
            owned_by = OWNED_BY.search(whole)
            if frozen and collect_frozen is not None:
                collect_frozen.append({"page": f.name, "value": raw[:24],
                                       "why": frozen.group(1)})
            # A RANGE is documented when both its endpoints are. digits()
            # collapses "$135-225M" to "135225", which method_numbers() can
            # never produce: it reads numbers one at a time, so the same figure
            # appears there as "135" and "225". Without this, a range is
            # permanently unaccountable no matter how well it is documented --
            # which is what happened to the SNAP fraud estimate after it was
            # written into MASTER_DATA.md with its Auditor and USDA sources.
            parts = [digits(x) for x in re.split(r'[–—-]', raw)]
            parts = [x for x in parts if x and len(x) >= 2]
            ranged = len(parts) > 1 and all(x in documented for x in parts)

            if (anchored or frozen or owned_by or d in documented or ranged
                    or documented_abbrev(raw, mvalues)):
                continue
            label = re.sub(r"\s+", " ", TAG.sub(" ", block[v.end():])).strip()[:60]
            found.append({"page": f.name, "value": raw[:24], "label": label})
    return found


def key(item):
    return "%s|%s" % (item["page"], item["value"])


def main():
    frozen = []
    found = scan(collect_frozen=frozen)
    update = "--update" in sys.argv

    if update:
        BASELINE.write_text(
            json.dumps({"known": sorted({key(i) for i in found}),
                        "note": (
                            "Statistics that are neither declared script-written "
                            "(data-owned-by on the card) nor documented in "
                            "method.html. EMPTY as of 2026-11-22, and the way it "
                            "got there is the point. It read 0 that morning "
                            "only because a data-field attribute was accepted as "
                            "proof that an updater owned a value, which it never "
                            "was: of 68 headline values carrying one, the field "
                            "name of only 11 appeared in any script, workflow or "
                            "data file. Tightening the rule took it to 17, which "
                            "was the real backlog made visible. Those 17 were "
                            "then resolved rather than relabelled -- 11 DESE "
                            "figures re-derived from the DESE API, and the last 6 "
                            "verified against BLS CPS, PRIM, BEA RPP and EOHLC -- "
                            "and every one carries a source, a method and a "
                            "re-read date in MASTER_DATA.md. A 0 that means "
                            "something. Regenerate with --update only when "
                            "removing entries, or when the RULE changes and the "
                            "new backlog is recorded deliberately.")},
                       indent=1) + "\n", encoding="utf-8")
        print("baseline re-recorded: %d undocumented statistics" % len(found))
        return 0

    known = set()
    if BASELINE.exists():
        known = set(json.loads(BASELINE.read_text(encoding="utf-8")).get("known", []))

    # Compared as a set of page|value keys: the same figure can be printed in
    # more than one card on a page, and counting those separately would make the
    # totals disagree with the baseline for no useful reason.
    seen, new = set(), []
    for i in found:
        k = key(i)
        if k in seen:
            continue
        seen.add(k)
        if k not in known:
            new.append(i)
    fixed = known - seen

    print("headline statistics that are neither script-written nor documented")
    print("  in the baseline : %d" % len(known))
    print("  found now       : %d" % len(seen))
    print("  newly appeared  : %d" % len(new))
    print("  since documented: %d" % len(fixed))

    # Frozen figures are accounted for, not invisible. A declaration that is
    # never shown again is how a figure gets quietly relabelled instead of
    # fixed, so every one is listed with the reason it carries, for a human to
    # disagree with.
    if frozen:
        print()
        print("%d frozen as point-in-time claims (must NOT track the newest "
              "release):" % len({(f["page"], f["value"]) for f in frozen}))
        for f in sorted({(f["page"], f["value"], f["why"]) for f in frozen}):
            print("   %-28s %-14s %s" % (f[0], f[1], f[2]))

    if fixed:
        print()
        print("%d baseline entries are now accounted for. Re-record with --update "
              "so they cannot come back unnoticed:" % len(fixed))
        for k in sorted(fixed)[:12]:
            print("   " + k)

    # A figure that is in MASTER_DATA.md but not yet in method.html is NOT
    # undocumented: the register IS the documentation, and method.html is
    # generated from it. All that lag says is that build_method.py has not run
    # since the register moved -- a rebuild problem, owned by
    # rebuild-generated.yml, not a documentation gap for a reader to chase.
    #
    # Until 2026-12-16 those figures were counted as new and failed the build.
    # The job printed "this list is misleading" and then exited 1 on the
    # misleading list anyway. On 2026-12-16 the MBTA 3A updater committed three
    # moved figures at 05:11 UTC and freshness went red on them eight minutes
    # later; the scheduled rebuild closed the gap and the next run was green,
    # with nothing wrong at any point. A watchdog that cries wolf on its own
    # build order is a watchdog that stops being read, and this is the one job
    # here that is meant to be noisy.
    if new:
        behind = stale_basis(new)
        if behind:
            print()
            print("%d figure(s) are in MASTER_DATA.md but not yet in method.html."
                  % len(behind))
            print("They are documented -- the register is the documentation -- so")
            print("they are not counted as undocumented. rebuild-generated.yml")
            print("regenerates method.html and closes the gap:")
            for i in behind:
                print("   awaiting rebuild:  %s  (%s)" % (i["value"], i["page"]))
            new = [i for i in new if i not in behind]

    if new:
        print()
        print("NEW undocumented statistics. An id or a data-field attribute no")
        print("longer counts -- it says a field exists, not that anyone fills it.")
        print("Each needs one of: data-owned-by=\"<script>.py|.js\" on the CARD,")
        print("naming what writes it; a row in MASTER_DATA.md; or data-frozen with")
        print("a reason, if it is a point-in-time claim that must not move:")
        for i in new:
            print("   %-30s %-14s %s" % (i["page"], i["value"], i["label"]))
        return 1

    print()
    print("No new unaccountable figures.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
