#!/usr/bin/env python3
"""update-energy-dashboard.py — refresh EIA electricity data in energy-dashboard.html.

Pulls live data from the EIA Electric Power Monthly API and rewrites the figures
listed in `subs` below — NOT, despite what this docstring used to claim, "every
electricity-rate figure on the dashboard". It writes:

  * Latest monthly residential rates (hero stats, overview cards, the New England
    rate table, the overview bar chart, and the rate figures woven into the
    H.5151 / Boston / lifecycle prose).
  * The 2010-2025 annual history series (ELEC_MA / ELEC_US) and the closed-year
    annual-average comparison card.

Everything else on the page is either derived in-browser from the rate table this
script writes (see the "Derived figures" block in the HTML — that is the
preferred home for any new figure) or is a deliberately frozen vintage.

Why this script looks different from a naive find-and-replace:

  Every substitution below is *value-agnostic* — the regex matches whatever
  number is on the page right now (e.g. `[\\d.]+`), not a hard-coded previous
  value. That makes the script idempotent and, crucially, self-renewing: it can
  never silently freeze the way a literal "31.16" -> "30.46" swap does once the
  old literal is gone.

  If any anchor is missing (the surrounding HTML changed), the script exits
  non-zero so the GitHub Action FAILS LOUDLY instead of committing nothing and
  looking healthy.

  That anchor check only ever caught the *loud* failure mode. The quiet one --
  a figure with no anchor at all, which no pattern claims and nothing checks --
  is what actually rotted the page: the S.3143 card sat at 30.21c/$819 and two
  charts plotted $765's predecessor $922 for months while every anchored figure
  moved on. The staleness guard at the bottom closes that hole: after
  substitution it re-reads the file and fails if any live region still carries a
  rate or per-year figure this run did not produce.

Requires the EIA_API_KEY environment variable (set as a repo secret).
"""
import json
import os
import re
import ssl
import sys
import time
from urllib.request import urlopen, Request
from urllib.error import HTTPError, URLError

import envfile  # noqa: E402  -- fills missing keys from .env
envfile.load()

API_KEY = os.environ.get("EIA_API_KEY", "").strip()
if not API_KEY:
    sys.exit("ERROR: set the EIA_API_KEY environment variable.")

HERE = os.path.dirname(os.path.abspath(__file__))
HTML_FILE = os.path.join(HERE, "energy-dashboard.html")
CONSTANTS_FILE = os.path.join(HERE, "data", "burden-constants.json")
# states.<ST>.utility.retailElectricCentsPerKwh — BOTH states, always together.
# The burden model is a MA-vs-NH comparison, so refreshing one and not the other
# would silently compare two different EIA months. Verified against the live
# file, not assumed: the path is states -> ST -> utility, not layers -> utility.
CONSTANTS_STATES = ("MA", "NH")
EIA_BASE = "https://api.eia.gov/v2/electricity/retail-sales/data/"

MON_ABBR = ["", "Jan", "Feb", "Mar", "Apr", "May", "Jun",
            "Jul", "Aug", "Sep", "Oct", "Nov", "Dec"]
MON_FULL = ["", "January", "February", "March", "April", "May", "June",
            "July", "August", "September", "October", "November", "December"]

# States shown in the New England table and the overview bar chart.
STATES = ["MA", "US", "RI", "CT", "NY", "FL", "TX"]

KWH_PER_MONTH = 600          # billing assumption used across the dashboard
KWH_PER_YEAR = KWH_PER_MONTH * 12


# --------------------------------------------------------------------------
# EIA API
# --------------------------------------------------------------------------
EIA_USER_AGENT = "MA-Data-Hub/1.0 (+https://massachusettsdatahub.com)"


def _fetch(params, tries=4):
    """GET the EIA API and return the `response.data` list.

    Retries transient network failures. This used to have no retry at all except
    the TLS one below, and a read timeout is not a URLError — it is a bare
    TimeoutError — so nothing caught it: one slow EIA response killed the whole
    nightly on 2026-09-02, and because this step runs first it took the
    fuel-price and tax-budget steps down with it. Timeout raised from 30s to 60s
    for the same reason; EIA is occasionally just slow.
    """
    url = EIA_BASE + "?api_key=" + API_KEY + "".join(
        f"&{k}={v}" for k, v in params)
    # The User-Agent is load-bearing, which is not obvious and cost three red
    # nightlies to learn. api.eia.gov sits behind Akamai, and on 2026-12-20 a
    # controlled test from a desktop -- 16 requests, same key, same URL, only
    # this header varying -- came back perfectly deterministic:
    #
    #   "ma-data-hub-energy"                            403 403 403 403
    #   "MA-Data-Hub/1.0"                               403 403 403 403
    #   "Mozilla/5.0 (Massachusetts-Data-Hub updater)"  403 403 403 403
    #   "MA-Data-Hub/1.0 (+https://massachusettsdatahub.com)"   200 200 200 200
    #   urllib's own default                            200 200 200 200
    #   "curl/8.4.0"                                    200 200 200 200
    #
    # Akamai takes an honest tool agent, or a bot agent that carries a contact
    # URL -- the ordinary well-behaved-crawler convention. A bare private token
    # is refused, and so is a fake browser string, which is the worse offence:
    # claiming Chrome from a non-Chrome TLS stack is exactly what WAF
    # fingerprinting looks for.
    #
    # So this is the form update-domestic-migration.py and
    # update-immigrant-spending.py were already using. scripts/test-eia-user-
    # agent.py fails the build if it drifts back to a bare token or a browser
    # impersonation.
    req = Request(url, headers={"User-Agent": EIA_USER_AGENT})
    for attempt in range(tries):
        last = attempt == tries - 1
        try:
            with urlopen(req, timeout=60) as r:
                return json.loads(r.read())["response"]["data"]
        except HTTPError as e:
            # 403 is in this list, which is not the usual reading of it. EIA
            # throttles with 403, not only 429: on 2026-12-19 the nightly died
            # 1.5s in, on the FIRST state of the loop, while the same key
            # answered 200 in 0.5s from a desktop minutes later, and the same
            # key had succeeded on the 17th and 18th. A 403 that clears on
            # retry is a rate limit wearing the wrong status code.
            #
            # The risk of retrying a real 403 is bounded: 4 tries, 5/10/15s
            # apart, and the message below says what to check when they all
            # fail, so a genuinely revoked key is diagnosed rather than retried
            # forever.
            # An Akamai edge block is deterministic, so retrying it only burns
            # 30 seconds and reports the wrong thing. Tell the two 403s apart by
            # what comes back: the API answers in JSON, the edge in HTML.
            #
            # Yesterday's version of this message said to test the key from
            # another machine. That is the wrong advice and it cost a round --
            # the key was fine, the header was not.
            if e.code == 403 and "html" in (e.headers.get("Content-Type") or ""):
                print("ERROR: EIA returned an HTML 403 -- that is the Akamai edge "
                      "refusing this client, NOT the API rejecting the key (the API "
                      "answers in JSON). The User-Agent is the usual cause: EIA takes "
                      "an honest tool agent or one carrying a contact URL, and refuses "
                      "bare tokens and fake browser strings. Check EIA_USER_AGENT "
                      "before touching the key.", file=sys.stderr)
                raise
            if e.code in (403, 429, 500, 502, 503, 504) and not last:
                time.sleep(5 * (attempt + 1))
                continue
            if e.code == 403:
                print("ERROR: EIA returned a JSON 403 on every attempt -- this one "
                      "really is the key or its quota, not the edge.", file=sys.stderr)
            raise
        except URLError as e:
            # Some runners ship a broken trust store (urlopen wraps the
            # SSLCertVerificationError in a URLError). EIA data is public and the
            # API key already travels in the URL, so an unverified retry leaks
            # nothing extra — but warn so it is never silently relied upon.
            if isinstance(e.reason, ssl.SSLError):
                print("WARN: TLS verification failed; retrying without verification.",
                      file=sys.stderr)
                with urlopen(req, timeout=60,
                             context=ssl._create_unverified_context()) as r:
                    return json.loads(r.read())["response"]["data"]
            if last:
                raise
            time.sleep(5 * (attempt + 1))
        except TimeoutError:
            if last:
                raise
            print(f"WARN: EIA read timed out; retry {attempt + 2}/{tries}.",
                  file=sys.stderr)
            time.sleep(5 * (attempt + 1))


def latest_monthly(state):
    """Return (price float, 'YYYY-MM') for the most recent residential month."""
    rows = _fetch([
        ("frequency", "monthly"), ("data[0]", "price"),
        ("facets[sectorid][]", "RES"), ("facets[stateid][]", state),
        ("sort[0][column]", "period"), ("sort[0][direction]", "desc"),
        ("length", "1"),
    ])
    if not rows:
        sys.exit(f"ERROR: EIA returned no monthly data for {state}.")
    return float(rows[0]["price"]), rows[0]["period"]


def annual_series(state, start, end):
    """Return ([price floats ascending], latest_year_str) for RES rates."""
    rows = _fetch([
        ("frequency", "annual"), ("data[0]", "price"),
        ("facets[sectorid][]", "RES"), ("facets[stateid][]", state),
        ("start", str(start)), ("end", str(end)),
        ("sort[0][column]", "period"), ("sort[0][direction]", "asc"),
        ("length", "100"),
    ])
    return [round(float(r["price"]), 2) for r in rows], rows[-1]["period"]


# --------------------------------------------------------------------------
# Formatting helpers
# --------------------------------------------------------------------------
def cents(v):
    """Rate display: always two decimals, e.g. 30.21, 17.30."""
    return f"{v:.2f}"


def dollars(v):
    """Whole-dollar display with thousands separators, e.g. 2,175."""
    return f"{round(v):,}"


def premium_pct(rate, us):
    """Whole-percent premium of `rate` over the US average."""
    return round((rate - us) / us * 100)


# --------------------------------------------------------------------------
# Fetch everything
# --------------------------------------------------------------------------
print("Fetching EIA residential electricity rates...")
rate = {}
period = None
for st in STATES:
    price, per = latest_monthly(st)
    rate[st] = price
    if st == "MA":
        period = per
    print(f"  {st}: {price}c/kWh ({per})")

year, month = (int(x) for x in period.split("-"))
mon_abbr = f"{MON_ABBR[month]} {year}"
mon_full = f"{MON_FULL[month]} {year}"

ma, us = rate["MA"], rate["US"]
prem = premium_pct(ma, us)
overpay = round((ma - us) / 100 * KWH_PER_YEAR)
print(f"\nLatest month {mon_abbr}: MA {ma}c  US {us}c  +{prem}%  ${overpay}/yr")

# Annual history series — year range is taken from the YEARS array already in
# the HTML so the rebuilt arrays always match its length.
with open(HTML_FILE, "r", encoding="utf-8") as f:
    html = f.read()

years_match = re.search(r"const YEARS = \[([^\]]+)\]", html)
if not years_match:
    sys.exit("ERROR: could not find the YEARS array in the HTML.")
years = re.findall(r"\d{4}", years_match.group(1))
y_start, y_end = int(years[0]), int(years[-1])

elec_ma, _ = annual_series("MA", y_start, y_end)
elec_us, ann_year = annual_series("US", y_start, y_end)
ann_ma, ann_us = elec_ma[-1], elec_us[-1]
ann_prem = premium_pct(ann_ma, ann_us)
print(f"Annual {ann_year} avg: MA {ann_ma}c  US {ann_us}c  +{ann_prem}%")

if len(elec_ma) != len(years) or len(elec_us) != len(years):
    sys.exit(f"ERROR: EIA annual series ({len(elec_ma)} pts) does not match "
             f"the {len(years)}-year YEARS array.")


# --------------------------------------------------------------------------
# Build the New England rate table + overview bar chart
# --------------------------------------------------------------------------
def table_row(name, st, highlight=False, good=False):
    cls = ' class="highlight"' if highlight else (' class="good"' if good else "")
    r = rate[st]
    annual = r / 100 * KWH_PER_YEAR
    if st == "US":
        vs_nat, extra = "&#x2014;", "&#x2014;"
    else:
        p = premium_pct(r, us)
        vs_nat = f"{p:+d}%"
        diff = round((r - us) / 100 * KWH_PER_YEAR)
        extra = f"+${diff:,}" if diff >= 0 else f"-${abs(diff):,}"
    td = lambda v: f'<td{cls}>{v}</td>' if (highlight or good) else f'<td>{v}</td>'
    name_td = (f'<td class="highlight">{name}</td>' if highlight
               else f'<td>{name}</td>')
    # vs-National and Annual-Cost cells inherit the row tint only when present.
    cell = (lambda v: f'<td class="highlight">{v}</td>') if highlight else (
        lambda v: f'<td>{v}</td>')
    return (f'<tr>{name_td}{td(cents(r))}{cell(vs_nat)}'
            f'{td("$" + dollars(annual))}{cell(extra)}</tr>')


table_rows = "\n".join([
    table_row("Massachusetts", "MA", highlight=True),
    table_row("Rhode Island", "RI"),
    table_row("Connecticut", "CT"),
    table_row("New York", "NY"),
    table_row("US Average", "US", good=True),
    table_row("Florida", "FL", good=True),
    table_row("Texas", "TX", good=True),
])

# Overview bar chart order: MA, CT, NY, RI, US Avg, TX, FL
bar_data = ",".join(str(rate[s]) for s in ["MA", "CT", "NY", "RI", "US", "TX", "FL"])
# Same states at 600 kWh/month, whole dollars, for the State Comparison bill chart (c4c)
bill_data = ",".join(str(round(rate[s] * 6)) for s in ["MA", "CT", "NY", "RI", "US", "TX", "FL"])

elec_ma_js = ",".join(str(v) for v in elec_ma)
elec_us_js = ",".join(str(v) for v in elec_us)


# --------------------------------------------------------------------------
# Substitutions — every pattern matches the CURRENT value, not a fixed literal.
# --------------------------------------------------------------------------
S, F, D = re.S, 0, re.S  # flag aliases for readability

subs = [
    # (label, pattern, replacement, flags)
    ("hero strip — MA rate",
     r'(<div class="val bad">)[\d.]+(&#x00A2;</div><div class="lbl">Per kWh \(EIA )[A-Za-z]+ \d{4}(\))',
     rf'\g<1>{cents(ma)}\g<2>{mon_abbr}\g<3>', F),

    ("hero strip — premium",
     r'(<div class="val bad">\+)\d+(%</div><div class="lbl">Above National Avg)',
     rf'\g<1>{prem}\g<2>', F),

    ("overview alert — MA/US/period",
     r'(MA residential rate: <strong>)[\d.]+(&#x00A2;/kWh</strong> &#x2014; national average: )[\d.]+(&#x00A2; \(EIA )[A-Za-z]+ \d{4}(\))',
     rf'\g<1>{cents(ma)}\g<2>{cents(us)}\g<3>{mon_abbr}\g<4>', F),

    ("overview card — MA rate",
     r'(MA Residential Rate</div><div class="value red">)[\d.]+(&#x00A2;</div><div class="sub">Per kWh \(EIA )[A-Za-z]+ \d{4}',
     rf'\g<1>{cents(ma)}\g<2>{mon_abbr}', F),

    ("overview card — US rate",
     r'(National Average</div><div class="value green">)[\d.]+(&#x00A2;)',
     rf'\g<1>{cents(us)}\g<2>', F),

    ("overview card — overpayment",
     r'(Annual Overpayment</div><div class="value red">\$)[\d,]+',
     rf'\g<1>{dollars(overpay)}', F),

    ("overview card — FL rate",
     r'(FL Rate</div><div class="value green">)[\d.]+(&#x00A2;)',
     rf'\g<1>{cents(rate["FL"])}\g<2>', F),

    ("annual-average card",
     r'(<div class="label">)\d{4}( Annual Avg Premium</div><div class="value red">\+)\d+(%</div><div class="sub">)[\d.]+(&#x00A2; MA vs )[\d.]+(&#x00A2; US &#x2014; full-year EIA)',
     rf'\g<1>{ann_year}\g<2>{ann_prem}\g<3>{cents(ann_ma)}\g<4>{cents(ann_us)}\g<5>', F),

    # The `</div>` anchor keeps this off the sector table's source line
    # (line ~259), which carries an intentionally older "October 2025" vintage.
    ("overview bar-chart source",
     r'(EIA Electric Power Monthly Table 5\.6\.A, )[A-Za-z]+ \d{4}(</div>)',
     rf'\g<1>{mon_full}\g<2>', F),

    ("New England table — header period",
     r'(All Among the Highest \(EIA )[A-Za-z]+ \d{4}(\))',
     rf'\g<1>{mon_abbr}\g<2>', F),

    ("New England table — rows",
     r'(New England Electricity Rates.*?<tbody>)(.*?)(</tbody>)',
     rf'\g<1>\n{table_rows}\n\g<3>', S),

    ("New England table — source period",
     r'(EIA Electric Power Monthly, Table 5\.6\.A, )[A-Za-z]+ \d{4}',
     rf'\g<1>{mon_full}', F),

    ("H.5151 chart source — period",
     r'(Source: EIA )[A-Za-z]+ \d{4}(, bill text analysis)',
     rf'\g<1>{mon_abbr}\g<2>', F),

    ("H.5151 card — overpayment + MA/US",
     r'(Annual MA Overpayment</div><div class="value red">\$)[\d,]+(</div><div class="sub">)[\d.]+(&#x00A2; vs )[\d.]+(&#x00A2; &#x00D7; 600 kWh/mo)',
     rf'\g<1>{dollars(overpay)}\g<2>{cents(ma)}\g<3>{cents(us)}\g<4>', F),

    # The rank that used to sit here ("Still #2 most expensive") is now derived
    # in-page from this table's own rows -- see the "Derived figures" block in
    # the HTML. Only the dollar figure is written from here.
    ("H.5151 gap-closed card",
     r'(<span id="reliefHH4">&#x2014;</span> of \$)[\d,]+(\. <span id="gapClosedRank">)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("H.5151 state-comparison source",
     r'(Source: EIA )[A-Za-z]+ \d{4}( rates &#x00D7;)',
     rf'\g<1>{mon_abbr}\g<2>', F),

    ("lifecycle — YOUR BILL rate + overpayment",
     r'(<div class="lc-name">)[\d.]+(&#x00A2;/kWh &#x2014; <span id="lcRank">.*?</span></div>'
     r'<div class="lc-year">\$)[\d,]+(/yr above national avg)',
     rf'\g<1>{cents(ma)}\g<2>{dollars(overpay)}\g<3>', F),

    ("lifecycle source — period",
     r'(Acts of the Legislature; EIA )[A-Za-z]+ \d{4}',
     rf'\g<1>{mon_abbr}', F),

    # NOTE: the "Equivalence" tab is a separate hand-built model — its
    # per-gallon figures ($1.97/gal), progress-bar widths and the $6.83
    # headline are all derived from the overpayment. Updating one number
    # there without recomputing the rest would make it *less* consistent,
    # so this script deliberately leaves that tab alone.

    ("Boston alert — mandate premium",
     r'(The \$)[\d,]+(/yr mandate premium is untouched)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("Boston card — mandate premium",
     r'(<div class="value red">\$)[\d,]+(/yr</div><div class="sub">What policy actually costs)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("Boston chart source — overpayment",
     r'(EIA rate data \(\$)[\d,]+(/yr overpayment)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("Boston info-box — mandate premium",
     r'(while paying \$)[\d,]+( in mandate premiums)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("Boston vs-item — grid rate",
     r'(on a grid already at )[\d.]+(&#x00A2;/kWh)',
     rf'\g<1>{cents(ma)}\g<2>', F),

    ("Boston total — mandate premium",
     r'(<div class="tn" style="color:var\(--red\)">\$)[\d,]+(/yr</div><div class="tl">Mandate Premium)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("Boston expose — gas decommission rate",
     r'(onto the electric grid &#x2014; at )[\d.]+(&#x00A2;/kWh)',
     rf'\g<1>{cents(ma)}\g<2>', F),

    ("Boston chain — RATES HIT + premium",
     r'(RATES HIT )[\d.]+(&#x00A2;</div><div class="sd"><span id="chainRank">.*?</span>\. \+)\d+(% above national avg)',
     rf'\g<1>{cents(ma)}\g<2>{prem}\g<3>', F),

    ("Boston chain — BCCE problem",
     r'(BCCE saves \$200/yr on a \$)[\d,]+(/yr problem)',
     rf'\g<1>{dollars(overpay)}\g<2>', F),

    ("Boston verdict — rate + problem",
     r'(They drove rates to )[\d.]+(&#x00A2;\. Now they offer you \$200/yr on a \$)[\d,]+(/yr problem)',
     rf'\g<1>{cents(ma)}\g<2>{dollars(overpay)}\g<3>', F),

    ("overview bar-chart data",
     r"(chartRatesOverview',\{type:'bar',data:\{labels:\['MA','CT','NY','RI','US Avg','TX','FL'\],datasets:\[\{data:\[)[\d.,]+(\])",
     rf'\g<1>{bar_data}\g<2>', F),

    ("state-comparison bill chart (c4c)",
     r"(safeChart\('c4c',\{type:'bar',data:\{labels:\['MA','CT','NY','RI','US Avg','TX','FL'\],datasets:\[\{data:\[)[\d.,]+(\])",
     rf'\g<1>{bill_data}\g<2>', F),

    ("ELEC_MA annual series",
     r'(const ELEC_MA = \[)[^\]]+(\])',
     rf'\g<1>{elec_ma_js}\g<2>', F),

    ("ELEC_US annual series",
     r'(const ELEC_US = \[)[^\]]+(\])',
     rf'\g<1>{elec_us_js}\g<2>', F),
]

original = html
missing = []
for label, pattern, repl, flags in subs:
    html, n = re.subn(pattern, repl, html, flags=flags)
    if n == 0:
        missing.append(label)
        print(f"  MISSING ANCHOR: {label}", file=sys.stderr)
    else:
        print(f"  updated: {label} ({n}x)")

if missing:
    sys.exit(f"\nERROR: {len(missing)} anchor(s) not found — the HTML structure "
             f"changed. Fix the patterns in this script before relying on it. "
             f"Nothing was written.")


# --------------------------------------------------------------------------
# Staleness guard
# --------------------------------------------------------------------------
# The `missing` check above fires only when a KNOWN anchor disappears. It says
# nothing about a figure that never had an anchor -- and that is exactly how this
# page rotted: the S.3143 card sat at 30.21c/$819 and two charts plotted $922
# for months, because no pattern above had ever claimed them.
#
# So: re-read the substituted HTML and assert that every rate and per-year figure
# in the LIVE regions is one this run actually produced. An unrecognised literal
# fails the build instead of shipping.
#
# Adding a genuinely new figure to the page WILL trip this. That is the point --
# it forces a decision about which state the figure is in (derived in-browser,
# anchored to a past moment, or a named constant) rather than letting an unowned
# number quietly drift.

# Regions allowed to carry a vintage other than the latest monthly EIA reading.
# The Equivalence tab used to be listed here. It no longer is: every figure on it
# now derives in-browser from the rate table, so it is live copy and the guard
# below holds it to the same standard as everything else.
FROZEN_REGIONS = (
    # The by-sector table and the industrial-rate alert above it are pinned to
    # their Oct-2025 vintage and labelled as such on the page.
    #
    # Terminated on the next section divider, whatever it is called. This used to
    # end at `<!-- ===== H.5151`, so when the bill was renumbered to H.5175 on
    # 2026-08-10 the lookahead stopped matching and this guard killed every run
    # from 2026-08-10 on -- the electricity feed went down over an editorial
    # rename. A structural anchor cannot be broken by renaming a bill.
    r'<!-- NEW: Industrial rate premium -->.*?(?=<!-- ===== )',
    # Annual history: every past year's rate legitimately lives here.
    r'const ELEC_(?:MA|US) = \[[^\]]*\]',
)

live = html
for _pat in FROZEN_REGIONS:
    live, _n = re.subn(_pat, "", live, flags=re.S)
    if _n == 0:
        sys.exit(f"\nERROR: frozen-region marker not found: {_pat!r}\nThe "
                 f"staleness guard cannot tell live copy from a pinned vintage, "
                 f"so it would raise false alarms. Fix the marker. Nothing was "
                 f"written.")

# Strip comments before scanning. The page's own code comments cite the stale
# values they exist to warn about ("the caption read $922/yr extra ..."), and the
# guard must not trip over its own documentation. Frozen regions come off first,
# above, because their markers are themselves HTML comments.
live = re.sub(r'<!--.*?-->', "", live, flags=re.S)   # HTML comments
live = re.sub(r'^\s*//.*$', "", live, flags=re.M)    # whole-line JS comments

# Rates this run wrote: the monthly state/US figures, plus the two closed-year
# annual averages on the annual-average card.
allowed_cents = {cents(v) for v in rate.values()} | {cents(ann_ma), cents(ann_us)}
# DOER's own low/high estimate of 2023 RPS/APS/CPS compliance cost (2023 Annual
# Compliance Report, Table 13). A fixed vintage, not an EIA rate; recheck when the 2024 report posts.
allowed_cents |= {"1.86", "2.51"}

# Per-year dollar figures that are analysis constants rather than EIA output.
# Each is documented where it appears on the page.
allowed_per_yr = {
    dollars(overpay),  # MA overpayment vs the US average -- written by this run
    "200",   # Boston BCCE supply-only savings, per city program data
    "528",   # S.3143 claim per household: $14.9B (15 itemized items) / 2.83M households (ACS 2024) / 10 yrs
    "353",   # Equivalence timeline, anchored to 2010 (electricity + gas gap) -- a fact about a past year
    "265",   # Boston BCCE savings at current supply rates: (0.17323 - 0.13644) x 7,200 kWh; Eversource Basic Service window Aug 1 2026 - Jan 31 2027, recheck after
}

# Values that must never reappear anywhere live, in any context. These are the
# frozen figures the Equivalence tab was built on: $922 (the mislabelled caption)
# and $987 (the number the rest of its maths silently implied). Both are gone,
# both are derived now, and neither should ever be retyped -- so ban the literals
# outright rather than waiting for them to rot again.
BANNED_LITERALS = {
    "922": "the old mislabelled electricity premium -- derive from OVERPAY",
    "987": "the premium the old Equivalence maths implied -- derive from OVERPAY",
}

stale = set()
for m in re.finditer(r'(\d+\.\d+)&#x00A2;', live):
    if m.group(1) not in allowed_cents:
        stale.add(f"{m.group(1)}¢")
for m in re.finditer(r'\$([\d,]+)/yr', live):
    if m.group(1) not in allowed_per_yr:
        stale.add(f"${m.group(1)}/yr")
for _lit, _why in BANNED_LITERALS.items():
    # The ban exists to stop these figures being RETYPED. It must not fire on
    # the arithmetic itself: September 2026 EIA data put the MA premium at
    # exactly $922/yr, every anchor wrote it correctly, and the run then died
    # on its own output having written nothing -- taking the fuel,
    # burden-constant and tax-budget steps down with it. A literal this run
    # DERIVED is allowed; every other literal is still banned.
    #
    # Exempting the whole value, not just the "$922/yr" spelling, because the
    # anchors write it four different ways: "$922", "+$922" in the state
    # table, and bare "922" in prose. The case no guard can see is a stale 922
    # left somewhere in a run whose own overpayment is also 922 -- textually
    # identical to the live one.
    if _lit == dollars(overpay):
        continue
    # Not part of a longer number: bare 922, not 1922 or 922.5.
    if re.search(rf'(?<![\d.]){_lit}(?![\d.])', live):
        stale.add(f"{_lit} (banned: {_why})")

if stale:
    sys.exit(f"\nERROR: stale figure(s) survived the update: "
             f"{', '.join(sorted(stale))}\n"
             f"This run wrote MA {cents(ma)}¢ / US {cents(us)}¢ / "
             f"${dollars(overpay)}/yr ({mon_abbr}). Each figure above sits in a "
             f"live region but is not one this run produced, so no anchor owns "
             f"it. Either add a substitution for it, derive it in-browser from "
             f"the rate table, or move it into a labelled frozen region. "
             f"Nothing was written.")

if html == original:
    print("\nNo changes — dashboard already current.")
else:
    with open(HTML_FILE, "w", encoding="utf-8") as f:
        f.write(html)
    print(f"\nDone — energy-dashboard.html updated to {mon_abbr} EIA data.")


# --------------------------------------------------------------------------
# MASTER_DATA.md
# --------------------------------------------------------------------------
# MASTER_DATA.md carries the same EIA figures this script writes into the
# dashboard, and nothing kept them in step: on 2026-09-30 the dashboard moved to
# Jul 2026 (MA 30.49c, US 18.31c) while MASTER_DATA still said Jun 2026 (29.61c,
# 18.34c), and the freshness job went red. update-nh-figures.py and
# update-mls-figures.py already stamp their own rows; this is the same pattern.
#
# NH used to be excluded here. The note said NH was "not in STATES -- its
# 27.01c figure comes from somewhere else and is hand-kept, so advancing it
# here would be inventing a number". That stopped being true the day
# CONSTANTS_STATES gained NH: this script fetches NH from the same EIA series,
# in update_burden_constants below, and writes it into burden-constants.json.
# The register row was the last place still holding the hand-typed value, so
# method.html published NH at 27.01c (Jun 2026) while tax-burden-dashboard.html
# published 29.17c (Sep 2026) off this script's own fetch -- three EIA releases
# apart, both live at once, and no check compared them. (Found 2026-11-25.)
#
# The row carries its OWN month label, so unlike the MA-vs-NH burden comparison
# it does not need NH to be on the same month as MA. Whatever EIA's newest NH
# figure is, stamped with the month it actually belongs to, is correct.
#
# Fetched HERE and handed down to update_burden_constants rather than fetched
# twice: two calls minutes apart can straddle an EIA publication and write two
# different months into two files, which is the exact failure this is fixing.
#
# The New England figure is deliberately frozen with its own note in the file
# and is still left alone.
#
# An anchor that fails to match aborts rather than writing a half-updated file,
# per PLAYBOOK.md.
MD_FILE = os.path.join(HERE, "MASTER_DATA.md")

nh_price, nh_period = latest_monthly("NH")
_nh_y, _nh_m = nh_period.split("-")
nh_abbr = f"{MON_ABBR[int(_nh_m)]} {_nh_y}"
print(f"NH {nh_abbr}: {cents(nh_price)}c")

md_subs = [
    ("MA residential electricity",
     r'(\| \*\*MA residential electricity, all-in\*\* \| \*\*)[\d.]+(¢/kWh\*\* \()[A-Za-z]{3} \d{4}(\))',
     rf'\g<1>{cents(ma)}\g<2>{mon_abbr}\g<3>'),
    ("US residential electricity",
     r'(\| US / New England residential electricity \| )[\d.]+(¢ \()[A-Za-z]{3} \d{4}(\))',
     rf'\g<1>{cents(us)}\g<2>{mon_abbr}\g<3>'),
    ("annual overpayment",
     r'(\| \*\*MA annual overpayment vs US average\*\* \| \*\*\$)[\d,]+(/household\*\* \()[A-Za-z]{3} \d{4}(\))',
     rf'\g<1>{dollars(overpay)}\g<2>{mon_abbr}\g<3>'),
    ("NH residential electricity",
     r'(\| \*\*NH residential electricity, all-in\*\* \| \*\*)[\d.]+(¢/kWh\*\* \()[A-Za-z]{3} \d{4}(\))',
     rf'\g<1>{cents(nh_price)}\g<2>{nh_abbr}\g<3>'),
    ("FL comparison rate",
     r'(\| FL residential electricity — the dashboard’s low-rate comparison \| )[\d.]+(¢/kWh \()[A-Za-z]{3} \d{4}(\))',
     rf'\g<1>{cents(rate["FL"])}\g<2>{mon_abbr}\g<3>'),
    # Added 2026-10-29. The premium was computed and stamped onto the page but
    # existed in no register row, so check-stats-documented counted it as a
    # headline figure accountable to nothing -- correctly. It is derived from
    # the two rows above it, so it moves whenever they do and cannot be left
    # to a human to notice.
    ("MA premium over US",
     r'(\| \*\*MA premium over the US average\*\* \| \*\*\+)\d+(%\*\* \()[A-Za-z]{3} \d{4}(\))',
     rf'\g<1>{prem}\g<2>{mon_abbr}\g<3>'),
    ("state-comparison chart row",
     r'(Residential Electricity Rates — MA vs\. Selected States \(¢/kWh\) \| EIA Electric Power Monthly Table 5\.6\.A, )[A-Za-z]{3} \d{4}( \| 🔄 )[A-Za-z]{3} \d{4}',
     rf'\g<1>{mon_abbr}\g<2>{mon_abbr}'),
]

with open(MD_FILE, "r", encoding="utf-8") as f:
    md = f.read()
md_before = md
for label, pat, repl in md_subs:
    md, n = re.subn(pat, repl, md, count=1)
    if n != 1:
        sys.exit(f"MASTER_DATA.md: anchor for '{label}' did not match - "
                 f"refusing to publish a half-updated file")
if md == md_before:
    print("MASTER_DATA.md: already current.")
else:
    with open(MD_FILE, "w", encoding="utf-8") as f:
        f.write(md)
    print(f"MASTER_DATA.md: EIA rows stamped to {mon_abbr}.")


# --------------------------------------------------------------------------
# Burden constants
# --------------------------------------------------------------------------
# The same EIA series the dashboard uses also backs the burden calculators, but
# it lived in data/burden-constants.json as a hand-verified value that nothing
# ever wrote. The dashboard advanced release by release while the constant sat
# at 28.82c (2026-05) with a 2026-08-08 stamp — a full month behind, and only
# noticeable if you compared the two by eye. Written here so the two figures
# cannot diverge again. (2026-09-09)
def update_burden_constants():
    if not os.path.exists(CONSTANTS_FILE):
        print(f"  skipped — {os.path.basename(CONSTANTS_FILE)} not found")
        return
    with open(CONSTANTS_FILE, "r", encoding="utf-8") as f:
        raw = f.read()
    doc = json.loads(raw)

    # Fetch every state first. If any leg fails the whole write is abandoned,
    # so the file can never end up half on one EIA month and half on another.
    fresh = {}
    for st in CONSTANTS_STATES:
        if st in rate and st == "MA":
            price, per = rate[st], period
        elif st == "NH":
            # Already fetched for the register stamp above. Reusing it keeps
            # both writes on one EIA read, so the register row and this file
            # cannot land on different months.
            price, per = nh_price, nh_period
        else:
            price, per = latest_monthly(st)
        if per != period:
            print(f"  ABORTED — {st} is {per}, MA is {period}; refusing to "
                  f"write a mixed-period comparison.")
            return
        fresh[st] = price

    changes, warnings = [], []
    for st, price in fresh.items():
        node = doc.get("states", {}).get(st, {}).get("utility", {}) \
                  .get("retailElectricCentsPerKwh")
        if node is None:
            print(f"  skipped — states.{st}.utility.retailElectricCentsPerKwh "
                  f"not present")
            return
        before = node.get("value")

        # Machine-owned fields. Every number this script knows lives here, in
        # its own key, so nothing has to be parsed back out of English.
        node["value"] = round(price, 2)
        node["period"] = period
        node["usAverageCentsPerKwh"] = round(us, 2)
        node["premiumPctVsUs"] = premium_pct(price, us)
        node["verified"] = time.strftime("%Y-%m-%d", time.gmtime())

        # Author-owned prose. Only the leading period stamp is rewritten, and
        # only because leaving it contradicting node["period"] is worse. The
        # body is NOT touched: NH's note carries hand-written analysis ("only
        # 1.49c cheaper than Massachusetts, and closing fast") that regexes
        # cannot safely maintain. Derived claims are flagged for a human
        # instead of silently edited — a substitution that matches the wrong
        # span here is invisible until it ships.
        note = node.get("note", "")
        node["note"] = re.sub(r"period \d{4}-\d{2}", f"period {period}",
                              note, count=1)
        if before != node["value"]:
            changes.append(f"{st} {before} -> {cents(price)}c")
            if re.search(r"\d+\.\d+c(/kWh)? (cheaper|more|higher|lower)"
                         r"|up \d+\.\d+%|FELL \d+\.\d+%", note):
                warnings.append(st)

    out = json.dumps(doc, indent=2, ensure_ascii=False) + "\n"
    if out == raw:
        print("  no change — burden constants already current.")
        return
    with open(CONSTANTS_FILE, "w", encoding="utf-8") as f:
        f.write(out)
    print(f"  burden-constants.json ({period}): "
          f"{', '.join(changes) if changes else 'stamps refreshed'}")
    for st in warnings:
        print(f"  ::warning::{st} note contains a hand-written comparison "
              f"whose figures just moved — re-read states.{st}.utility."
              f"retailElectricCentsPerKwh.note before publishing.")


print("\nUpdating burden constants...")
update_burden_constants()
