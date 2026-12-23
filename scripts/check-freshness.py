#!/usr/bin/env python3
"""Fail when any published figure has gone stale.

WHY THIS EXISTS
A feed that BREAKS is loud: the workflow goes red and mails you. A feed that
quietly stops updating is silent, and silence is the failure mode that actually
bit. update-cbp exits 75 and reports a neutral skip when cbp.gov blocks it --
deliberately, so a transient block does not mail a failure -- but that also means
the immigration page can age for weeks with every workflow green. It did: found
at 18 days stale only because someone happened to look at the page.

So: freshness is checked as its own thing, on its own schedule, and it is the one
job allowed to be noisy. Everything here is a number already published on the
site, so an alert means readers are looking at something older than it claims.

MAX AGES are set from each feed's OWN observed history (median and worst gap
between real updates, measured over its last ~14 commits) with roughly 2x
headroom, so a normal slow week is not an alert and a stopped feed is.
"""
import datetime
import json
import re
import subprocess
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import register  # noqa: E402  -- the shape-agnostic register parser

REPO = Path(__file__).resolve().parent.parent
TODAY = datetime.datetime.now(datetime.timezone.utc).date()

# path, max age in days, why that number
DATA = [
    # CTHRU posts the Comptroller checkbook daily, but the payments in it run
    # about a month behind (payments through 17 Sep were posted 20 Oct when this
    # was built). 21 days ages a stopped feed without firing on that normal lag.
    # Semi-annual filings (due Jul 15 and Jan 15) read by hand from a browser
    # session -- the Secretary blocks server-side fetches, so no workflow can
    # own this. 200 days clears one full cycle; a skipped filing cannot hide.
    ("data/lobbying-immigration-latest.json", 200,
     "MA SoC lobbyist registry; semi-annual, manual browser read, no workflow can fetch it"),
    ("data/immigrant-spending-latest.json", 21,
     "CTHRU budget-vs-actual + Comptroller spending; posted daily, ~1 month lag"),
    ("data/nh-figures.json",              7,  "daily pull; worst real gap 3d"),
    ("data/nh-state-monthly.json",        7,  "daily pull; worst real gap 3d"),
    ("data/housing-history-latest.json",  5,  "daily pull; worst real gap 1d"),
    ("data/price-distribution-latest.json", 5, "daily pull; worst real gap 1d"),
    ("data/employment-latest.json",      21,  "tracks BLS releases; worst real gap 7d"),
    # BLS state U-1..U-6, quarterly, about three weeks after the quarter's final
    # month. 130 days clears one late release; two quarters missed cannot hide.
    # These figures were a hand-typed constant until 2026-09-24 and went three
    # quarters stale unnoticed, because nothing fetched them and nothing here
    # measured them.
    ("data/u6-latest.json",             130,  "BLS state alternative measures; quarterly + ~3wk lag"),
    # PRIM reports the PRIT fiscal-year balance and net return once a year, in
    # its August quarterly update. 400 days so a missed August is impossible to
    # ignore. The typed version of these cards sat on FY2024 for two years.
    ("data/prit-latest.json",           400,  "PRIM publishes FY figures each August"),
    # EOHLC reissues the compliance sheet and the 3A development tracker every
    # few weeks and the filenames carry the edition date, so a stalled feed
    # shows up here rather than as a page quietly stuck on an old edition.
    ("data/mbta-3a-latest.json",         60,  "EOHLC reissues the 3A tables every few weeks"),
    # Behind all 351 town pages, and untracked until 2026-12-13. The writer is
    # update-mls.yml, which IS daily -- but this particular file is not:
    # update-mls-figures.py refreshes it only when TODAY.weekday() == 6, and
    # prints "is current (<date>); refreshed Sundays" on the other six days.
    #
    # It was given its siblings' 5d limit on 2026-12-13, a Sunday, when the file
    # had just been written and a 5d age looked impossible. It is not: a weekly
    # file is 6 days old every Saturday. This fired on 2026-12-19, a Saturday,
    # with the feed working perfectly -- and would have fired every Friday and
    # Saturday from then on.
    #
    # 21d is not picked, it is 3 x 7 -- the MARGIN that
    # scripts/test-freshness-cadence-survivable.py applies to every entry,
    # against the 7d gap the weekly gate actually produces. An earlier pass here
    # set 10d by feel; that survives ZERO dropped Sundays, and the test could
    # not say so because it was scoring this entry on the daily cron. It now
    # reads the gate (workflow_owners.write_gate_gap_days) and fails anything
    # under 21d, so this limit can no longer drift away from the cadence.
    #
    # The other way to clear it is to write the file more often -- the test says
    # every 1.75d to carry a 10d limit. That means running the statewide pass
    # daily instead of Sundays, which is the expensive query this gate exists to
    # avoid, so it is a cost decision rather than a code one.
    ("data/mls-ytd-latest.json",        21,   "MLS PIN via Bridge, closed sales by CloseDate; written WEEKLY (Sundays) by update-mls-figures.py, despite update-mls.yml running daily"),
    # PERAC appropriation letters, read from the scans by hand -- 267 systems.
    # Annual: PERAC issues the next fiscal year's assessments each autumn. No
    # script fetches this and none can, so it is declared hand-maintained in
    # scripts/test-freshness-cadence-survivable.py rather than left silent.
    ("data/pension-bills.json",          400, "PERAC appropriation letters, read by hand from the scans"),
    # The feed behind all 351 town pages AND the /towns/ picker card. The pages
    # are shells: towns/town.js fetches data/towns/<slug>.json at runtime, so
    # their freshness is ENTIRELY this directory's, and regenerating the HTML
    # does nothing for it. Untracked until 2026-12-13 because the audit that
    # found the other gaps globbed data/*.json and never looked in data/towns/.
    #
    # 45d against a weekly cron (update-town-profiles.yml, added the same day),
    # so the feed survives five dropped runs. That margin is not generosity: a
    # third of this repo's scheduled runs land over six hours late and some
    # never land. Weekly rather than daily is a cost decision -- --all makes
    # per-town Socrata calls across all 351 towns.
    ("data/towns/index.json",            45,  "all 351 town pages and the /towns/ card; update-town-profiles.py --all, weekly"),
    # Was 45 days on "worst real gap 13d". That gap was the cron, not the data:
    # meta.generated was rewritten every run so the file committed monthly whether
    # or not BEA had published. With that heartbeat removed the file only moves
    # when the source does, and BEA publishes Regional Price Parities and real
    # per-capita income once a year. 45 days could not survive a single missed
    # run -- and one was missed: the Sep 20 job was cancelled at the 6-hour
    # ceiling. Not in a queue, as first recorded here: it started on time and
    # was killed INSIDE update-cost-of-living.py, whose 51-state FRED loop had
    # a 7.2-hour worst case. That loop is now budgeted and the job timed out.
    ("data/cost-of-living-latest.json", 400,  "annual BEA RPP + MIT living wage"),
    # Polled daily by the self-hosted runner, but only committed when CBP
    # actually publishes -- the updater keeps the old fetched_at on a no-op run
    # precisely so this check keeps measuring the data and not the heartbeat.
    ("data/cbp-encounters-latest.json",  60,  "monthly source; runner polls daily"),
    # MA lobbying entity filings. Annual registration year, and the Secretary of
    # the Commonwealth blocks server-side fetches, so there is no workflow that
    # can own this -- it is refreshed by hand from a browser session via
    # The-Peoples-Audit/userscripts/sos-lobbyist-detail-scraper.user.js. That is
    # exactly why it needs ageing here: a source no job can touch is the one most
    # likely to rot unnoticed. 400 days so a skipped year cannot hide, given
    # disclosure closes each registration year the following January 15.
    ("data/ma-lobbying-firms-latest.json", 400, "annual; manual browser scrape, no workflow can fetch it"),
    # Statewide property levy, summed from the DLS Municipal Databank. The DLS
    # gateway refuses scripted requests, so this is a by-hand browser read with no
    # workflow behind it. Each fiscal year is complete once all 351 towns set
    # rates (late spring); 240 days from a November read lands in early July, so
    # a missed FY refresh cannot pass a second summer.
    ("data/property-levy-latest.json", 240, "annual DLS levy; manual browser read, no workflow can fetch it"),
    # 75 days was calibrated on a commit cadence that no longer exists. Until
    # 2026-07-16 this file carried a fetched_at timestamp rewritten on every run,
    # so the monthly job committed every month whether or not ACS had moved --
    # the "worst gap 26d" was measuring the heartbeat, not the data. That commit
    # stopped the timestamp-only writes, and the file has correctly not moved
    # since: ACS publishes one vintage a year, in December. The old limit was
    # therefore guaranteed to trip every autumn on a feed that is working
    # exactly as intended, which it did on 2026-10-01 at 77 days.
    #
    # 400 days matches the other annual sources here (prit-latest.json, the ACS
    # vintage row) and still makes a genuinely skipped December impossible to
    # miss. A broken job is caught by the workflow going red, not by this.
    ("data/census-latest.json",         400,  "annual ACS vintage, published each December"),
    ("data/irs-soi-migration-latest.json", 75, "monthly job, annual source; worst gap 31d"),
    # Census releases one vintage a year, in December, and restates every earlier
    # year when it does. 400 days so a missed release is impossible to ignore -
    # the number this replaced went a full vintage out of date unnoticed until a
    # newspaper printed the current one.
    # MCAS publishes once a year, in the second half of September (2026 landed
    # on the 22nd). 430 days clears a release that slips a few weeks while a
    # wholly missed year still trips it.
    ("data/mcas-latest.json",           430,  "DESE MCAS; annual, published each September"),
    ("data/domestic-migration-latest.json", 400,
     "Census population estimates; one vintage a year, each restating the last"),
]

# Figures whose freshness lives in the page, not in a data file.
STAMPS = [
    # The front page's own "Last refreshed", written by update-homepage-stats.py
    # from the newest commit touching data/. It is first in this list because it
    # is the first figure any reader sees and the one that went wrong worst: it
    # sat on a typed "18 Aug 2026" for 63 days, under a label claiming it was
    # computed, while every feed underneath it was current to the hour. Nothing
    # here could see it, because this file ages the figures a page PUBLISHES and
    # that was a figure about the publishing.
    #
    # 5 days, and it catches both failure directions. If the feeds stall, the
    # stamp stops advancing and ages. If the feeds keep running but the rebuild
    # job stops writing the stamp, it freezes and ages just the same.
    ("index.html",
     r'data-field="hub-updated">([^<]+)<', "%d %b %Y", 5,
     "newest data/ commit, written daily by update-homepage-stats.py"),
    ("ma-housing-dashboard.html", r"DATA_ASOF\s*=\s*'([^']+)'", "%B %d, %Y", 5,
     "MLS tail is refetched nightly by update-mls-figures.py (update-mls.yml)"),
    # 14 days, not 45. This stamp is FUEL_NOW, the weekly EIA pump-price survey,
    # and 45 was inherited from when the only job touching it ran twice a month -
    # a limit set to the job's cadence rather than the data's. It let the page
    # show a 31 Aug price on 18 Sep without complaint. Two missed weekly releases
    # is the real signal.
    ("energy-dashboard.html", r"FUEL_NOW = \{asOf:'([^']+)'", "%Y-%m-%d", 14,
     "EIA weekly retail fuel survey; job runs Tuesdays"),
    # Written by update-tax-budget-dashboard.py from the OLDER of its EIA and
    # BLS vintages, so this ages the stalest figure on the page, not the freshest.
    #
    # The limit is set by EIA, not BLS. This was 90 days, reasoned from CPI --
    # BLS publishes a month about six weeks after it ends, so a stamp of M-01
    # peaks near 74 days and 90 looked like comfortable headroom. But the stamp
    # is the OLDER of the two vintages, and EIA electricity is always the older
    # one, so CPI never governs. Reasoning from the wrong series made this fire
    # on 2026-09-10 against a stamp that was completely correct: EIA's newest
    # month really was June, checked against the API.
    #
    # EIA's real cadence is on the record in update-energy-data.yml, measured
    # from runs rather than assumed -- May data appeared between Jul 16 and
    # Aug 1, June between Aug 26 and Sep 2. Month M lands at the very end of
    # M+2. So a stamp of M-01 stays newest for about 124 days (Jun 1 to the
    # release of July around Oct 2), and 140 leaves headroom for a release that
    # slips a couple of weeks while a genuinely missed month, which would run
    # past 155, still trips it.
    ("tax-budget-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 140,
     "EIA electricity + BLS CPI; the CPI block is written by "
     "update_cumulative_inflation.py (update-cpi.yml). Stamp is the covered "
     "month, EIA lands end of M+2"),

    # --- Hand-maintained pages ------------------------------------------------
    # Most have no updater; a few are automated for SOME blocks only, and each
    # note below says which. They cannot go stale "quietly" any more, but they can
    # still go stale -- so they are aged by an explicit stamp rather than by their
    # git date, which is worthless here: the last commit touching all four was a
    # cosmetic social-card pass that changed no data at all.
    #
    # 400 days, because every source behind them publishes annually. That is long
    # enough not to nag during a release window and short enough that missing a
    # full cycle is impossible to ignore.
    ("tax-burden-dashboard.html", r'generated:"([^"]+)"', "%Y-%m-%d", 400,
     "annual sources; regenerate with update-burden-constants.py"),
    ("tax-burden-nh-comparison.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 400,
     "annual sources; hand-maintained, no updater exists"),
    # Corrected 2026-12-05. These two said "ingest is by hand, no API", and both
    # halves were false: update-mcas.py pulls DESE from the Socrata API at
    # educationtocareer.data.mass.gov (MCAS i9w6-niyt, absence ak6h-9k7x,
    # graduation n2xa-p822) and update-mcas.yml stages both pages monthly. The
    # note sent a search for "what here could be automated" straight past three
    # pages that already were. What IS still by hand is the data-checked stamp
    # below: update-mcas.py rewrites the figures and does not touch it, so this
    # window ages a human's last look, not the feed.
    ("education-statewide.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 400,
     "DESE via Socrata (educationtocareer.data.mass.gov), written by "
     "update-mcas.py monthly; DESE publishes annually. The stamp itself is "
     "hand-set -- the updater writes the figures, not this date"),
    ("education-merrimack-valley.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 400,
     "DESE via Socrata, written by update-mcas.py monthly; DESE publishes "
     "annually. The stamp itself is hand-set -- the updater writes the "
     "figures, not this date"),

    # Four more that had neither a feed nor a stamp, so nothing aged them at all
    # and they could not show up here even as a warning. Each opening date is the
    # vintage the page already declared -- in its own footer, or in the latest
    # quarter it charts -- rather than a date chosen here, which would have been
    # a guess dressed up as a check.
    ("healthcare-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 400,
     "CMS/KFF/CHIA publish annually; hand-maintained, no updater"),
    ("pay-to-play-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 220,
     "OCPF and OpenSecrets; hand-maintained, no updater. 220d, not 400d: the governing source is the SOS lobbyist register, and MA lobbying disclosure is SEMI-annual (due 15 Jul and 15 Jan), so an annual window is two releases wide"),
    ("corporate-ledger.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 120,
     "agency releases, CTHRU, OCPF, FEC and the lobbying search; built in a research project and copied by hand, no updater"),
    # Its method page, carrying the same stamp and tracked by nothing until
    # 2026-12-13. Found by auditing every page that HAS a data-checked stamp
    # against this list, rather than trusting that a page with a stamp was a
    # page somebody wired up. Same sources, same curator, same 120d.
    ("corporate-ledger-method.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 120,
     "how the corporate ledger was built; moves when the ledger does, same "
     "hand-ingested sources, no updater"),
    # The Boston page's twin, and it was wired NOWHERE until 2026-12-13: no entry
    # here, not in HAND_MAINTAINED, and its data/all-things-haverhill.json feed
    # untracked below. Boston got the full treatment on 2026-12-05 and the twin
    # was not audited for the same gap, which is the failure this repo keeps
    # repeating -- fix the instance, miss the class.
    ("all-things-haverhill.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 200,
     "MassDEP, DESE, DLS cherry sheet and Schedule A, CTHRU and MLS PIN. The "
     "sales figures come from update-mls-figures.py nightly under update-mls.yml "
     "-- which only began STAGING this page on 2026-12-13, so every write before "
     "that was discarded. The rest is "
     "hand-reconciled into data/all-things-haverhill.json, whose meta.currency "
     "names what each visit actually covered. 200d for the same reason as Boston "
     "below: several annual sources landing in different months, so no single "
     "annual window covers it. The shelter series is dead on purpose -- the state "
     "dropped the municipal table after 4 Sep 2025 -- and that is a fact about "
     "the publisher, not staleness here"),
    ("all-things-boston.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 200,
     "City of Boston ACFR and data.boston.gov, hand-ingested -- EXCEPT the MCAS "
     "block, which update-mcas.py writes from Socrata and update-mcas.yml stages "
     "(corrected 2026-12-05: this said plain 'hand-maintained'). 200d, not 400d: "
     "this page has FOUR annual sources landing in different months -- ACFR and "
     "the classified tax rates in Dec/Jan, Employee Earnings in Feb/Mar, MCAS in "
     "the autumn, FBI UCR in the autumn -- so one annual window cannot cover it"),
    ("commercial-re-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 150,
     "quarterly brokerage reports; hand-maintained, no updater. 150d, not 400d: the note always said quarterly while the limit was annual, so this page could sit THREE releases behind and stay green. One quarter plus six weeks for the brokerages to publish"),
    ("pension-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 400,
     # Corrected 2026-12-05: "no updater" was wrong -- update-prit.py writes the
     # PRIT fund figures here and update-prit.yml stages them monthly. The rest
     # genuinely is by hand, and checked before saying so: the Public Plans
     # Database API carries 3 Massachusetts plans against this page's 99
     # municipal systems and returns blank funded ratios for FY2025, PERAC
     # publishes per-system PDFs with no data feed behind its own map, and the
     # ACFR is a PDF. Automating the 99 means parsing ~99 PDFs a year.
     "PERAC/ACFR publish annually and are ingested by hand; the PRIT figures "
     "come from update-prit.py monthly. 400d covers the annual sources"),
    # Three pages were aged by NOTHING until 2026-11-12: no stamp this script
    # read, and no feed in DATA above. They were green because they were
    # invisible, which is the same failure this file was written to stop.
    ("affordability-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 35,
     # Corrected twice. 2026-12-05: "no updater" was wrong. 2026-12-11: "RPP and
     # the Living Wage are ingested by hand" was ALSO wrong -- update-cost-of-
     # living.py fetches both, from BEA's key-free regional zips and MIT, and
     # update-census.yml has run it all along. The claim survived because it was
     # checked by grepping scripts/ while that updater sits at the repo root.
     # Nothing on this page is hand-fed.
     "BEA RPP (SARPP/MARPP) + BEA real per-capita income (SARPI) + per-capita "
     "income via FRED + ACS 1-year + MIT Living Wage, all written by "
     "update-cost-of-living.py and update-census-data.py under update-census.yml. "
     "Kept at 35d, NOT widened to 400d: until 2026-12-11 the data-checked stamp "
     "was bumped by hand once a year, so a tight limit was noise. The updater now "
     "bumps it on every run, which makes 35d a dead-man's switch on a stopped "
     "feed -- 400d would hide one for over a year. The annual release itself is "
     "caught by the due-date below, not by the limit"),
    ("mbta-3a-dashboard.html",
     r'name="data-checked" content="([^"]+)"', "%Y-%m-%d", 120,
     "EOHLC reissues the 3A compliance and capacity tables every few weeks, and "
     "data/mbta-3a-latest.json is aged at 60d above, and update-mbta-3a.py "
     "(update-mbta-3a.yml) writes this page from it -- but that feed ages the FILE, "
     "and this page does not read it, so the page can freeze while the feed stays "
     "green. 120d is two feed cycles"),
    # Reads the town-band blob's own generated date rather than a hand stamp,
    # because update-town-band.py rewrites this page and would not touch a stamp.
    ("haverhill-market-report.html",
     r'"generated":"([^"]+)"', "%Y-%m-%d", 240,
     "town-band blob written by update-town-band.py. Only one commit of that "
     "data exists so there is no observed cadence yet; tighten 240d once there is. "
     "The page's other input, data/mls-history.json, is deliberately unchecked "
     "below -- this does not override that"),

    # Found stale on 2026-12-02: the page had neither a data-checked stamp nor an
    # entry here, so nothing aged it, and a promise that the annual state JOLTS
    # release was "expected July 2026" sat there until December. The figures were
    # all current -- it was the prose that rotted, which is exactly what no check
    # catches.
    #
    # Keyed on the BLS release date the updater writes into the source lines, NOT
    # on a hand-stamped data-checked meta. A stamp records when someone looked;
    # this records which release the page is actually showing, so it cannot read
    # fresh while the data behind it stands still. BLS publishes State Employment
    # and Unemployment monthly, on roughly the third Friday, so the gap between
    # release dates is about 28 days. 45 fires about two weeks after a missed
    # release without tripping on the normal lag.
    ("employment-dashboard.html",
     r'released ([A-Z][a-z]+ \d{1,2}, \d{4})', "%B %d, %Y", 45,
     "BLS LAUS/CES state release date, written by fetch-bls-data.js "
     "(update-employment.yml). Monthly, "
     "~3rd Friday, so ~28d between releases; 45d catches a stopped feed. Note "
     "the MA JOLTS tile is deliberately frozen at Dec 2025 -- state JOLTS is "
     "annual now, so it must not be aged on this monthly window"),
]


# A PUBLISHER'S OWN SCHEDULE BEATS A ROLLING WINDOW.  (added 2026-11-22)
#
# Every limit above is an age: "fail if the stamp is older than N days". That
# answers "has anyone looked lately", which is not the question. The question
# is "has the publisher released something we have not taken in", and for an
# annual source a rolling window answers it late by construction -- a 400-day
# limit on a source that publishes each December cannot fire until the release
# is nearly a year old.
#
# The affordability note below is this gap written out by hand: "35d, not 400d,
# ON PURPOSE ... a 400d limit would hide it until 2028. Widen to 400 once RPP
# 2025 is in." That is a due date impersonating an age limit, and it has to be
# un-impersonated by hand afterwards or it nags forever.
#
# So: a known release date, and the page fails once it passes while the stamp
# still predates it. Only dates taken from the publisher go here. A cadence I
# could not establish is left out rather than guessed -- an invented deadline
# is worse than none, because it fires on a page that is perfectly current and
# teaches everyone to ignore the check.
NEXT_RELEASE = {
    "affordability-dashboard.html": (
        "2027-12-15",
        "BEA Real Personal Consumption Expenditures by State and Real Personal "
        "Income by State, 2026 -- the release that will carry RPP 2026. BEA gives "
        "15 December 2027 as the next release on its own regional-price-parities "
        "page, read 2026-12-11. Rolled forward from 2026-12-10, which fired "
        "correctly on 2026-12-11 and was satisfied the same day: RPP 2025 is on "
        "the page at MA 106.732. update-census.yml now fires daily 8-20 December "
        "so the next one is caught without this having to be the alarm."),
    "all-things-boston.html": (
        "2027-01-31",
        "City of Boston ACFR for FY2026 (year ended 30 June 2026) and the FY2027 "
        "classified tax rates. The FY2025 ACFR was transmitted 21 January 2026 and the "
        "FY26 Tax Rate History is dated December 2025, so both land around January; "
        "dates read off boston.gov 2026-11-22."),
    "pay-to-play-dashboard.html": (
        "2027-01-31",
        "SOS lobbyist disclosure for Jul-Dec 2026, due 15 January 2027. Deadlines "
        "confirmed on sec.state.ma.us/divisions/lobbyist/lobbying-faqs.htm 2026-11-22: "
        "15 July covers Jan-Jun, 15 January covers Jul-Dec of the preceding year. Scrape "
        "AFTER the deadline -- one taken a week early read $0 for all 162 firms."),
    "commercial-re-dashboard.html": (
        "2027-01-31",
        "Q4 2026 brokerage market reports. The page is at Q3 2026 with an "
        "Oct 14 2026 MLS PIN read; Q4 books close 31 Dec and the brokerages "
        "publish through January."),
}

# HOW LONG A HAND-MAINTAINED PAGE MAY GO UNREVIEWED.
#
# This is a WARNING, never a failure, and the distinction is the whole point.
# It is not a claim that the page is wrong -- it is a claim that nobody has
# looked, which is a different thing and cannot be fixed by a script.
#
# Two pages are well past it today: pay-to-play at 294 days and
# all-things-boston at 205. Both are inside their 400-day limits and both
# report "ok", which is exactly the kind of green this file exists to distrust.
# Failing on them would turn CI red on a backlog nobody chose, so they are
# listed every run instead, the way stat-baseline.json records its own: a
# number that should fall and must never quietly rise.
# Dates a page states for its own data collection: "Collected 2026-09-27",
# "retrieved":"2026-11-20", "read 2026-11-22". Used by the stamp invariant in
# main(); only a date NEWER than the stamp is a problem, so an archival note
# about an old retrieval cannot trip it.
COLLECTED_RE = re.compile(
    r'(?:[Cc]ollected|[Ss]craped|[Rr]etrieved|[Rr]ead)[^<>{}]{0,60}?'
    r'(\d{4}-\d{2}-\d{2})')

# A re-read of ONE source on a page that has several:
#
#   <meta name="data-partial" content="2026-12-21: Trepp CMBS figures only">
#
# data-checked means a person reconciled the whole page, and max_age counts from
# it. Bumping it for one source would restart that clock for sources nobody
# opened, so a partial re-read is declared here and the stamp stays put. The
# date must match the collection date it explains, and the scope is required.
PARTIAL_RE = re.compile(
    r'<meta name="data-partial" content="(\d{4}-\d{2}-\d{2}): ([^"]{8,})">')


def undeclared_dates(body, stamp):
    """Collection dates newer than the stamp that no data-partial explains."""
    declared = {d for d, _ in PARTIAL_RE.findall(body)}
    return sorted(datetime.date.fromisoformat(x)
                  for x in set(COLLECTED_RE.findall(body)) - declared
                  if datetime.date.fromisoformat(x) > stamp)

REVIEW_DAYS = 180
# Pages whose data-checked STAMP a human sets. Not "pages nothing updates":
# update-mcas.py, update-prit.py and update-census.yml all write figures into
# members of this set and none of them touches the stamp. The distinction is
# the whole point of the two rules below -- they ask whether a person has
# looked lately, which an updater cannot answer. Read as "nothing automates
# these", the name sent a 2026-12-05 review of what could be automated past
# three pages that already were.
HAND_MAINTAINED = {
    "tax-burden-dashboard.html", "tax-burden-nh-comparison.html",
    "education-statewide.html", "education-merrimack-valley.html",
    "healthcare-dashboard.html", "pay-to-play-dashboard.html",
    "corporate-ledger.html", "corporate-ledger-method.html",
    "all-things-boston.html",
    "all-things-haverhill.html",
    "commercial-re-dashboard.html", "pension-dashboard.html",
    "affordability-dashboard.html", "mbta-3a-dashboard.html",
}

# Deliberately NOT checked, so the list is a decision rather than an oversight:
#   mls-history.json          written only by --backfill-history
#   all-things-haverhill.json  the PAGE carries the attestation stamp, as Boston
#                             does; a second entry on the blob would age the
#                             same reconciliation twice and disagree with itself
#   employment-previous.json  a kept snapshot; ageing is the point
#   claims.json, sources.json, refresh-receipt.json   NOT unchecked -- checked
#                             by check_refresh_receipt() below instead of by a
#                             DATA entry: the receipt is a dead-man's switch on
#                             the loop, sources.json fails on a passed `due`, and
#                             claims.json fails via broken_claims. Listed here
#                             because an audit of "untracked files a workflow
#                             writes" flags all three every time otherwise.
#   burden-constants.json, payments.json, bls-release-schedule.json,
#   national-payroll-vintages.json   hand-curated or single-write


def last_changed(rel: str):
    out = subprocess.run(
        ["git", "log", "-1", "--format=%ad", "--date=short", "--", rel],
        cwd=REPO, capture_output=True, text=True).stdout.strip()
    return datetime.date.fromisoformat(out) if out else None


def check_register_rechecks() -> int:
    """Age the MASTER_DATA.md rows a human has to re-read by hand.

    Some figures have no API behind them -- a broker's quarterly vacancy
    report, a subscription index, a PDF laid before the legislature. They were
    all carrying "hand verified <month>", which is a mark that never expires
    and therefore never prompts anyone. They now carry a due date instead, and
    this is what makes the date mean something.

    The whole point is that a forgotten row fails the build rather than
    sitting on the site looking checked.
    """
    # SHAPE-AGNOSTIC  (changed 2026-11-22)
    #
    # This used to parse the register itself and skip any row whose cell count
    # was not exactly 4:
    #
    #     cells = [c.strip() for c in line.strip("|").split("|")]
    #     if len(cells) != 4:
    #         continue
    #
    # 58 of the register's 140 hourglass rows sit in 5- and 6-column tables, so
    # 41% of the rows this watchdog exists to age were silently invisible to it
    # -- among them every row of the growth trio, the FY2026 revenue block, the
    # household-income block, the energy policy-charge rows, and the two U-6
    # rows. The skip was quiet: no count, no warning, nothing to notice.
    #
    # check-register-marks.py reads the same register through register.py,
    # whose all_marked_rows() takes "every row of any shape, with its last cell
    # -- where the mark lives", and that is why the lapse check added on
    # 2026-11-22 saw all 140. Two parsers over one file, one of them wrong.
    # This now uses the same one, so there is only one answer to what a row is.
    #
    # The 30-day warning below is the part that actually prevents a lapse
    # rather than reporting one after the fact, which is what made the blind
    # spot worth fixing rather than merely deduplicating.
    today = datetime.datetime.now(datetime.timezone.utc).date()
    due, soon = [], []
    for r in register.all_marked_rows():
        if register.RECHECK not in r["mark"]:
            continue
        m = re.search(r"re-?read by (\d{4}-\d{2}-\d{2})(?:\s*[—-]\s*(.*))?",
                      r["mark"])
        if not m:
            # An hourglass with no date is caught by check-register-marks.py,
            # which fails on it. Nothing to age here.
            continue
        when = datetime.date.fromisoformat(m.group(1))
        what = (m.group(2) or "").strip()
        label = r["label"]
        if when < today:
            due.append((label, when, what, (today - when).days))
        elif (when - today).days <= 30:
            soon.append((label, when, what))

    if soon:
        print(f"\n{len(soon)} register row(s) due for a re-read within 30 days:")
        for label, when, what in soon:
            print(f"  {label}  by {when}  — {what}")
    if not due:
        return 0
    print(f"\n{len(due)} register row(s) OVERDUE for a re-read:",
          file=sys.stderr)
    for label, when, what, days in due:
        print(f"  {label}: due {when}, {days}d ago — re-read {what}",
              file=sys.stderr)
    print("\nThese have no API behind them. Re-read the source, update the row "
          "in MASTER_DATA.md and set a new due date -- or, if a feed now "
          "exists, wire it to a script and give the row a written-by mark "
          "instead.", file=sys.stderr)
    return len(due)


REFRESH_RECEIPT = REPO / "data" / "refresh-receipt.json"
REFRESH_SOURCES = REPO / "data" / "sources.json"
RECEIPT_MAX_AGE = 8  # the loop runs weekly; one missed run plus a day of slack
RECEIPT_LABEL = "data/refresh-receipt.json (last_run)"
LOOP = "the refresh loop (scripts/refresh/runner.py, .github/workflows/refresh-loop.yml)"


def check_refresh_receipt(receipt=REFRESH_RECEIPT, today=None, sources=REFRESH_SOURCES):
    """The refresh loop's backstop. Returns (rows, problems); problems are (label, detail).

    THE DEAD-MAN'S SWITCH. The loop reports quiet runs by saying nothing, so silence only means
    all-clear if the loop ran. If the receipt is missing or older than RECEIPT_MAX_AGE days the
    loop has stopped, and silence looks identical to health -- the failure this exists to remove.

    Also fails on: `unresolved` (a publisher moved and we could not fetch it) and `broken_claims`
    (a registered sentence is false). `deferred` (apply:false, e.g. BEA) is reported by the loop
    and deliberately does NOT fail here. A human_fetch source past its `due` date fails; that is
    computed from the register now, not from the receipt, so it clears the day `due` is moved.
    """
    # UTC, because the receipt is written by a UTC runner and TODAY is local.
    # Added 2026-11-23. The loop committed its receipt at 01:47 UTC on the 23rd
    # while this machine still read the 22nd, so the age came out -1 and the
    # dead-man's switch reported STALE on a receipt eleven hours old. The
    # age < 0 branch below was written for a receipt genuinely from the future;
    # a one-day skew is just a clock difference and should not be either.
    #
    # Only the default moves. Every caller that passes `today` -- the refresh
    # tests all do -- still controls it, and TODAY stays local for the page
    # stamps and register dates, which are calendar dates a person wrote.
    if today is None:
        today = datetime.datetime.now(datetime.timezone.utc).date()
    rows, problems = [], []
    dead = "DEAD-MAN'S SWITCH: "
    try:
        r = json.loads(Path(receipt).read_text(encoding="utf-8"))
        if not isinstance(r, dict) or not all(isinstance(r.get(k), list) for k in ("unresolved", "broken_claims")):
            raise ValueError("not the receipt shape")
        last = datetime.date.fromisoformat(r["last_run"])
    except FileNotFoundError:
        rows.append((RECEIPT_LABEL, "missing", RECEIPT_MAX_AGE, "MISSING"))
        problems.append((RECEIPT_LABEL, dead + "receipt missing, so the loop has never completed a run "
                                        "(or its receipt was deleted)"))
        r = None
    except (OSError, ValueError, TypeError, KeyError) as e:
        rows.append((RECEIPT_LABEL, "unreadable", RECEIPT_MAX_AGE, "STALE"))
        problems.append((RECEIPT_LABEL, dead + f"receipt unreadable ({type(e).__name__}: {e}); "
                                        "cannot tell whether the loop ran"))
        r = None
    else:
        age = (today - last).days
        bad = age > RECEIPT_MAX_AGE or age < 0
        rows.append((RECEIPT_LABEL, f"{age}d", RECEIPT_MAX_AGE, "STALE" if bad else "ok"))
        if age < 0:
            problems.append((RECEIPT_LABEL, dead + f"last_run {last} is in the future"))
        elif bad:
            problems.append((RECEIPT_LABEL, dead + f"last completed run {last}, {age} days ago; "
                                            "the loop has stopped and silence is not all-clear"))
        if r["unresolved"]:
            problems.append((RECEIPT_LABEL, "UNRESOLVED: publisher moved and not fetched: "
                                            + ", ".join(map(str, r["unresolved"]))))
        if r["broken_claims"]:
            problems.append((RECEIPT_LABEL, "BROKEN CLAIMS: a registered sentence is now false: "
                                            + ", ".join(map(str, r["broken_claims"]))))
        # .get, so a receipt written before this field existed still loads rather than
        # crashing the gate. A divergence is the one thing the reconciler exists to catch:
        # the loop wrote a figure and some file that holds it still disagrees.
        if r.get("divergent"):
            problems.append((RECEIPT_LABEL, "DIVERGED: files still disagree after the write: "
                                            + ", ".join(map(str, r["divergent"]))))
    try:
        srcs = json.loads(Path(sources).read_text(encoding="utf-8"))
        for s in srcs:
            if not s.get("human_fetch"):
                continue
            due = s.get("due")
            if not due:
                problems.append((s["id"], f"OVERDUE HUMAN FETCH: {s['id']} has no due date, so nothing ages it"))
            elif datetime.date.fromisoformat(due) < today:
                problems.append((s["id"], f"OVERDUE HUMAN FETCH: {s['id']} due {due}, "
                                          f"{(today - datetime.date.fromisoformat(due)).days}d ago; "
                                          "re-read it and move `due` in data/sources.json"))
    except (OSError, ValueError, TypeError, KeyError) as e:
        problems.append(("data/sources.json", f"cannot read the register ({type(e).__name__}: {e})"))
    return rows, problems


def main() -> int:
    rows, stale, unreviewed = [], [], []

    for rel, max_age, why in DATA:
        p = REPO / rel
        if not p.exists():
            stale.append((rel, "MISSING", max_age, why))
            rows.append((rel, "missing", max_age, "MISSING"))
            continue
        d = last_changed(rel)
        if d is None:
            rows.append((rel, "untracked", max_age, "skip"))
            continue
        age = (TODAY - d).days
        bad = age > max_age
        rows.append((rel, f"{age}d", max_age, "STALE" if bad else "ok"))
        if bad:
            stale.append((rel, f"{age} days old (last change {d})", max_age, why))

    for rel, pat, fmt, max_age, why in STAMPS:
        p = REPO / rel
        body = p.read_text(encoding="utf-8") if p.exists() else ""
        m = re.search(pat, body) if body else None
        if not m:
            stale.append((rel, "STAMP NOT FOUND", max_age, why))
            rows.append((rel, "no stamp", max_age, "STALE"))
            continue
        try:
            d = datetime.datetime.strptime(m.group(1).strip(), fmt).date()
        except ValueError:
            stale.append((rel, f"unparseable stamp {m.group(1)!r}", max_age, why))
            rows.append((rel, "unparseable", max_age, "STALE"))
            continue
        age = (TODAY - d).days
        bad = age > max_age
        rows.append((f"{rel} (stamp)", f"{age}d", max_age, "STALE" if bad else "ok"))

        # A STAMP CANNOT PREDATE THE DATA IT COVERS.  (added 2026-11-22)
        #
        # For these pages data-checked means "a human reconciled this page on
        # this date", so it can never be older than a collection date the page
        # itself publishes. When it is, the page claims to be staler than it is,
        # and this watchdog then ages it from the wrong date.
        #
        # pay-to-play-dashboard.html was stamped 2026-02-01 while carrying
        # "Collected 2026-09-27" in its own source lines and a footer reading
        # "Data compiled February 2026". It was refreshed in September and its
        # freshness claims were left behind, so it reported itself eight months
        # staler than it was, sat at 294 days against a 400-day limit, and
        # looked like the most neglected page on the site when it was not.
        #
        # Scoped to HAND_MAINTAINED on purpose. Other stamps are VINTAGES, not
        # check dates: tax-budget-dashboard.html stamps the covered month of its
        # oldest EIA vintage and energy-dashboard.html the week of the fuel
        # survey, so a newer collection date in those files is normal and this
        # rule would be nonsense applied to them.
        if rel in HAND_MAINTAINED:
            newer = undeclared_dates(body, d)
            if newer:
                rows[-1] = (f"{rel} (stamp)", f"{age}d", max_age, "STAMP OLD")
                stale.append((rel,
                              f"stamp says {d} but the page publishes data "
                              f"collected {newer[-1]}",
                              max_age,
                              "if the whole page was reconciled, bump the "
                              "stamp; if only some sources were, leave it and "
                              "add <meta name=\"data-partial\" content=\""
                              "YYYY-MM-DD: what was re-read\">"))
        if rel in HAND_MAINTAINED and age > REVIEW_DAYS:
            unreviewed.append((rel, d, age))
        if bad:
            stale.append((rel, f"page says {d}, {age} days ago", max_age, why))

        # A release the publisher has already made, which this page predates.
        # Independent of max_age: the point is that waiting out a rolling
        # window means hearing about an annual release up to a year late.
        if rel in NEXT_RELEASE:
            due_s, what = NEXT_RELEASE[rel]
            due = datetime.date.fromisoformat(due_s)
            if TODAY > due and d < due:
                rows[-1] = (f"{rel} (stamp)", f"{age}d", max_age, "PAST DUE")
                if not bad:
                    stale.append((rel,
                                  f"page stamped {d}, but {due} has passed",
                                  max_age, what))

    r_rows, r_problems = check_refresh_receipt()
    rows.extend(r_rows)
    stale.extend((label, detail, None, LOOP) for label, detail in r_problems)

    w = max(len(r[0]) for r in rows)
    print(f"{'source':<{w}}  {'age':>10}  {'limit':>6}  status")
    for name, age, lim, status in rows:
        print(f"{name:<{w}}  {age:>10}  {lim:>5}d  {status}")

    # Not a failure. See HAND_MAINTAINED above for why.
    if unreviewed:
        print()
        print(f"{len(unreviewed)} hand-maintained page(s) not reviewed in "
              f"over {REVIEW_DAYS} days (inside their limits, so not a "
              f"failure -- but nobody has looked):")
        for rel, d, age in sorted(unreviewed, key=lambda t: -t[2]):
            print(f"   {rel:<34} stamped {d}, {age}d ago")
        print("   These have no updater and no probe in data/sources.json, so "
              "the stamp is the")
        print("   only thing standing between them and a figure nobody has "
              "re-read in a year.")

    overdue = check_register_rechecks()

    if not stale and not overdue:
        print(f"\nAll {len(rows)} checked sources are current.")
        return 0
    if not stale:
        return 1

    print(f"\n{len(stale)} STALE:", file=sys.stderr)
    for rel, detail, max_age, why in stale:
        limit = f"limit {max_age}d — " if max_age is not None else ""
        print(f"  {rel}: {detail} ({limit}{why})", file=sys.stderr)
    print("\nA stale source means the site is publishing figures older than it "
          "implies.\n"
          "  a data/*.json file   re-run that feed's workflow.\n"
          "  a page stamp         that page has NO updater. Refresh it from its "
          "publisher by\n"
          "                       hand, then bump its data-checked stamp -- that "
          "is what clears\n"
          "                       the alert.\n"
          "  CBP                  check the self-hosted runner is online. Akamai "
          "refuses Python's\n"
          "                       HTTP client outright, so that feed can only "
          "come from\n"
          "                       duncanburns2013-dot/ma-data-hub-runner, which "
          "fetches via curl:\n"
          "    gh api repos/duncanburns2013-dot/ma-data-hub-runner/actions/runners"
          " --jq '.runners[].status'", file=sys.stderr)
    return 1


if __name__ == "__main__":
    sys.exit(main())
