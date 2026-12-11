#!/usr/bin/env python3
"""Rebuild the cost-of-living dataset behind affordability-dashboard.html.

Sources, all public and key-free:
  * BEA Regional Price Parities, state    -> apps.bea.gov/regional/zip/SARPP.zip
      SARPP  (price level, US = 100, five categories)
      SARPI  (real per-capita personal income, chained 2017 dollars)
      SAIRPD (implicit regional price deflator)
  * BEA Regional Price Parities, metro    -> apps.bea.gov/regional/zip/MARPP.zip
  * Nominal per-capita personal income    -> FRED {ST}PCPI (mirrors BEA SAINC1)
  * MIT Living Wage Calculator, MA        -> livingwage.mit.edu/states/25

Writes data/cost-of-living-latest.json and injects the same payload into the
<script id="col-data"> block in affordability-dashboard.html.

Design note: the previous updater for this page did scattered regex
find-and-replace against individual figures in the HTML. Several of those
anchors silently stopped matching and the page sat on stale numbers for months
while still committing daily. This one has exactly one HTML anchor, and a
failure to match is fatal rather than silent.
"""
import csv, html as _html, io, json, os, re, sys, time, urllib.error, urllib.parse, urllib.request, zipfile

html_unescape = _html.unescape
from datetime import datetime, timezone

import envfile  # noqa: E402  -- fills missing keys from .env
envfile.load()

HERE = os.path.dirname(os.path.abspath(__file__))
HTML = os.path.join(HERE, "affordability-dashboard.html")
OUT = os.path.join(HERE, "data", "cost-of-living-latest.json")
UA = {"User-Agent": "Mozilla/5.0 (Massachusetts-Data-Hub updater)"}

STATES = {
    "Alabama": "AL", "Alaska": "AK", "Arizona": "AZ", "Arkansas": "AR", "California": "CA",
    "Colorado": "CO", "Connecticut": "CT", "Delaware": "DE", "Florida": "FL", "Georgia": "GA",
    "Hawaii": "HI", "Idaho": "ID", "Illinois": "IL", "Indiana": "IN", "Iowa": "IA",
    "Kansas": "KS", "Kentucky": "KY", "Louisiana": "LA", "Maine": "ME", "Maryland": "MD",
    "Massachusetts": "MA", "Michigan": "MI", "Minnesota": "MN", "Mississippi": "MS",
    "Missouri": "MO", "Montana": "MT", "Nebraska": "NE", "Nevada": "NV", "New Hampshire": "NH",
    "New Jersey": "NJ", "New Mexico": "NM", "New York": "NY", "North Carolina": "NC",
    "North Dakota": "ND", "Ohio": "OH", "Oklahoma": "OK", "Oregon": "OR", "Pennsylvania": "PA",
    "Rhode Island": "RI", "South Carolina": "SC", "South Dakota": "SD", "Tennessee": "TN",
    "Texas": "TX", "Utah": "UT", "Vermont": "VT", "Virginia": "VA", "Washington": "WA",
    "West Virginia": "WV", "Wisconsin": "WI", "Wyoming": "WY",
}
# BEA RPP line codes -> the key used in the JSON payload
RPP_LINES = {"1": "all", "2": "goods", "3": "housing", "4": "utilities", "5": "other"}
# Must carry the state suffix: BEA also publishes Springfield IL / Springfield MO,
# and a bare "Springfield" prefix match silently returned whichever came last.
MA_METROS = {
    "Boston-Cambridge-Newton, MA-NH": "Boston",
    "Worcester, MA": "Worcester",
    "Springfield, MA": "Springfield",
    "Barnstable Town, MA": "Barnstable",
    "Pittsfield, MA": "Pittsfield",
    "Providence-Warwick, RI-MA": "Providence-Warwick",
}


def get(url, binary=False, tries=4, timeout=120):
    """Fetch a URL, retrying transient failures.

    This had no retry at all. On 2026-08-22 every one of the 50 state income
    requests came back TimeoutError and the run aborted -- correctly, because the
    partial-series guard refused to publish 0 of 50, but the whole pass was lost
    to what was almost certainly a brief BEA wobble. Note TimeoutError is NOT a
    URLError and has to be named explicitly; catching only URLError is the same
    hole that took the energy nightly down on 2026-09-02.
    """
    req = urllib.request.Request(url, headers=UA)
    for attempt in range(tries):
        last = attempt == tries - 1
        try:
            raw = urllib.request.urlopen(req, timeout=timeout).read()
            return raw if binary else raw.decode("utf-8", "replace")
        except urllib.error.HTTPError as e:
            if e.code in (429, 500, 502, 503, 504) and not last:
                time.sleep(5 * (attempt + 1))
                continue
            raise
        except (urllib.error.URLError, TimeoutError):
            if last:
                raise
            time.sleep(5 * (attempt + 1))


def bea_zip(name):
    """Download a BEA regional zip and return {csv_basename: parsed rows}."""
    z = zipfile.ZipFile(io.BytesIO(get(f"https://apps.bea.gov/regional/zip/{name}.zip", True)))
    out = {}
    for n in z.namelist():
        if n.lower().endswith(".csv"):
            out[n] = list(csv.reader(io.StringIO(z.read(n).decode("utf-8", "replace"))))
    return out


def num(x):
    x = (x or "").strip().strip('"').replace(",", "")
    try:
        return float(x)
    except ValueError:
        return None


def geo(row):
    return row[1].strip().strip('"')


# ── BEA state: price parities, real income, deflator ─────────────────────────
def state_tables():
    files = bea_zip("SARPP")
    rpp_csv = next(v for k, v in files.items() if k.startswith("SARPP_STATE"))
    rpi_csv = next(v for k, v in files.items() if k.startswith("SARPI_STATE"))
    year = rpp_csv[0][-1].strip()

    rpp = {}
    hist = {}
    years = [c.strip() for c in rpp_csv[0][8:]]
    for r in rpp_csv[1:]:
        if len(r) < 9:
            continue
        st = STATES.get(geo(r))
        line = r[4].strip().strip('"')
        if not st or line not in RPP_LINES:
            continue
        rpp.setdefault(st, {})[RPP_LINES[line]] = num(r[-1])
        if st == "MA":
            hist[RPP_LINES[line]] = [num(v) for v in r[8:]]

    real = {}
    for r in rpi_csv[1:]:
        if len(r) < 9:
            continue
        st = STATES.get(geo(r))
        if st and "Real per capita personal income" in r[6]:
            real[st] = num(r[-1])
    return year, years, rpp, hist, real


# ── BEA metro price parities ─────────────────────────────────────────────────
def metro_table():
    files = bea_zip("MARPP")
    rows = next(v for k, v in files.items() if k.startswith("MARPP_MSA"))
    out = {}
    for r in rows[1:]:
        if len(r) < 9:
            continue
        name = geo(r)
        line = r[4].strip().strip('"')
        if line not in RPP_LINES:
            continue
        for full, short in MA_METROS.items():
            if name.startswith(full + " ") or name == full:
                out.setdefault(short, {})[RPP_LINES[line]] = num(r[-1])
    missing = [s for s in MA_METROS.values() if s not in out]
    if missing:
        raise SystemExit(f"BEA metro RPP: no rows for {missing} — check MARPP geography names")
    return out


# ── FRED: nominal per-capita personal income, pinned to the BEA vintage ──────
FRED_KEY = os.environ.get("FRED_API_KEY", "").strip()


def fred_url(series_id):
    """One series from the FRED API, on the host that actually answers.

    This used fred.stlouisfed.org/graph/fredgraph.csv -- the WEB front end,
    keyless. On 2026-10-20 that host stopped responding entirely: it timed out
    from the GitHub runner and from a second network, while
    api.stlouisfed.org answered the same query in 0.19s. Two independent
    networks timing out on one host and not its sibling is the host, not us.

    So this now uses the API, with FRED_API_KEY -- which has been a repo secret
    since 2026-06-03, and which scripts/update_cumulative_inflation.py has been
    using against this same endpoint all along. This script was simply never
    brought over to it.
    """
    if not FRED_KEY:
        raise RuntimeError(
            "FRED_API_KEY is not set. It is a repo secret; the workflow step "
            "that runs this script has to pass it through in `env:`.")
    return ("https://api.stlouisfed.org/fred/series/observations?"
            + urllib.parse.urlencode({"series_id": series_id,
                                      "api_key": FRED_KEY,
                                      "file_type": "json"}))


def nominal_income(year):
    """Every request used to fail silently into `continue`, so a bad run
    returned {} and the writer published it. Failures are counted now and a
    result too small to be real raises instead of shipping."""
    out, failed = {}, []
    # This loop's worst case used to exceed the job it runs in. 51 states x
    # (4 tries x 120s timeout + 30s backoff) is about 7.2 hours, against a
    # GitHub ceiling of 6 -- so a slow FRED did not fail the run, it got the run
    # KILLED, with every step after this one skipped. That is what happened on
    # 2026-09-20 (cancelled at exactly 360 minutes, inside this step) and it is
    # why cost-of-living-latest.json then sat 60 days old. A normal pass takes
    # under a minute, so a budget this generous only ever bites the degraded
    # path, and the <45 guard below still decides whether what we got is
    # publishable.
    deadline = time.monotonic() + 15 * 60
    for st in STATES.values():
        if time.monotonic() > deadline:
            raise RuntimeError(
                f"nominal_income exceeded its 15-minute budget after "
                f"{len(out)} of {len(STATES)} states ({len(failed)} failed) - "
                "stopping rather than being killed mid-run by the job timeout")
        try:
            txt = get(fred_url(f"{st}PCPI"), timeout=25)
        except Exception as e:
            failed.append(f"{st}:{type(e).__name__}")
            continue
        for obs in json.loads(txt).get("observations", []):
            if obs.get("date", "")[:4] == year and obs.get("value") != ".":
                out[st] = num(obs["value"])
    if failed:
        print(f"  nominal_income: {len(failed)} state(s) failed: {', '.join(failed[:8])}")
    if len(out) < 45:
        raise RuntimeError(
            f"nominal_income returned {len(out)} of {len(STATES)} states for {year} - "
            "refusing to publish a partial series")
    return out


# ── MIT Living Wage Calculator ───────────────────────────────────────────────
def living_wage():
    s = get("https://livingwage.mit.edu/states/25")
    tables = []
    for m in re.finditer(r"(?is)<table[^>]*>(.*?)</table>", s):
        rows = []
        for tr in re.findall(r"(?is)<tr[^>]*>(.*?)</tr>", m.group(1)):
            # unescape after stripping tags: MIT's labels carry &amp; ("Computer &
            # Mathematical"), which reached the page verbatim without this.
            cells = [re.sub(r"\s+", " ", html_unescape(re.sub(r"<[^>]+>", " ", c))).strip()
                     for c in re.findall(r"(?is)<t[dh][^>]*>(.*?)</t[dh]>", tr)]
            if any(cells):
                rows.append(cells)
        if rows:
            tables.append(rows)

    def money(x):
        x = (x or "").replace("$", "").replace(",", "").strip()
        try:
            return float(x)
        except ValueError:
            return None

    # The household grid is 12 wide: three adult configurations x 0-3 children.
    # Slicing it to 8 silently drops the entire "2 adults (both working)" block,
    # which is the configuration most Massachusetts families actually run.
    NCOL = 12
    rows = {}
    for t in tables:
        for r in t:
            if not r:
                continue
            k = r[0].strip().lower()
            if k and len(r) >= NCOL + 1 and k not in rows:
                rows[k] = [money(x) for x in r[1:NCOL + 1]]
    occ = [(r[0], money(r[1])) for t in tables for r in t
           if len(r) == 2 and money(r[1]) and not r[0].lower().startswith("occupational")]

    need = ("living wage", "housing", "child care", "required annual income before taxes")
    missing = [k for k in need if k not in rows]
    if missing or not occ:
        raise SystemExit(f"MIT Living Wage: table layout changed (missing {missing}) — "
                         "refusing to write partial data")
    cols = []
    for adults in ("1 adult", "2 adults (1 working)", "2 adults (both working)"):
        for kids in ("", ", 1 child", ", 2 children", ", 3 children"):
            cols.append(adults + kids)
    return {"columns": cols, "hourly": rows["living wage"],
            "minimum_wage": rows.get("minimum wage"), "poverty_wage": rows.get("poverty wage"),
            "budget": {k: v for k, v in rows.items()
                       if k not in ("living wage", "minimum wage", "poverty wage")},
            "occupations": occ}


# ── Income benchmark the living wage is measured against ─────────────────────
def income_benchmark():
    """Median household and (where a Census key is available) family income.

    The Census API stopped serving keyless requests, so the family figure only
    resolves in CI. Locally we fall back to the household figure this repo
    already stores, rather than inventing one: the number this page used to lead
    with ($313,747 "to live comfortably") carried no source at all.
    """
    out = {"household": None, "family": None, "vintage": None,
           "source": "Census ACS via data/census-latest.json"}
    try:
        with open(os.path.join(HERE, "data", "census-latest.json"), encoding="utf-8") as f:
            c = json.load(f)
        out["household"] = c.get("ma_median_hh_income")
        out["vintage"] = c.get("acs_vintage")
    except Exception as e:
        print(f"  ! census-latest.json unreadable ({e})")

    key = os.environ.get("CENSUS_API_KEY")
    if not key:
        print("  · CENSUS_API_KEY not set — skipping median family income")
        return out
    # Newest release first. This loop used to start from census-latest.json's
    # acs_vintage, which is the ACS *5-year* vintage, and only ever tried that year
    # and 2023 -- so when ACS 2025 1-year came out in September 2026 it was never
    # asked for and the feed sat on $104,828 (2024) while burden-constants.json
    # had moved to $106,539 (2025). The 1-year release for year Y lands in
    # September of Y+1; a 404 for a year not yet out raises at once and falls through.
    this_year = datetime.now(timezone.utc).year
    for yr in range(this_year - 1, this_year - 4, -1):
        try:
            url = ("https://api.census.gov/data/%d/acs/acs1?get=NAME,B19113_001E,B19013_001E"
                   "&for=state:25&key=%s" % (yr, key))
            rows = json.loads(get(url))
            out["family"] = float(rows[1][1])
            out["household"] = float(rows[1][2])
            out["vintage"] = yr
            out["source"] = f"Census ACS 1-Year {yr} (B19113 family, B19013 household)"
            break
        except Exception as e:
            print(f"  · Census ACS {yr} 1-year not available ({e})")
    if out.get("source", "").startswith("Census ACS 1-Year"):
        out.update(household_by_state(out["vintage"], key))
    return out


def household_by_state(yr, key):
    """Median household income (B19013) for every state and the US, same release as MA.

    tax-budget-dashboard.html's income-vs-purchasing-power chart compares states,
    and its bars were hand-typed from a CPS vintage that matched no published
    year. Pinned to the vintage the MA figure came from, so every bar shares one
    release. Returns {} on failure: the consumer refuses to write a partial chart.
    """
    base = "https://api.census.gov/data/%d/acs/acs1?get=NAME,B19013_001E" % yr
    try:
        st_rows = json.loads(get(base + "&for=state:*&key=" + key))
        us_rows = json.loads(get(base + "&for=us:1&key=" + key))
        by_state = {STATES[r[0]]: float(r[1]) for r in st_rows[1:] if r[0] in STATES}
        if len(by_state) != len(STATES):
            raise ValueError(f"{len(by_state)} of {len(STATES)} states")
        return {
            "household_by_state": by_state,
            "household_us": float(us_rows[1][1]),
            "household_by_state_url": base + "&for=state:*",
            "household_by_state_retrieved": datetime.now(timezone.utc).strftime("%Y-%m-%d"),
        }
    except Exception as e:
        print(f"  ! Census ACS {yr} B19013 by state failed ({e})")
        return {}


def main():
    year, years, rpp, hist, real = state_tables()
    payload = {
        "meta": {
            "generated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "rpp_year": year,
            "sources": {
                "rpp": "BEA Regional Price Parities (SARPP / MARPP)",
                "real_income": "BEA Real per-capita personal income (SARPI, chained 2017 dollars)",
                "nominal_income": "BEA per-capita personal income via FRED {ST}PCPI",
                "living_wage": "MIT Living Wage Calculator, Massachusetts",
            },
        },
        "years": years,
        "rpp": rpp,
        "ma_history": hist,
        "real_income": real,
        "nominal_income": nominal_income(year),
        "metros": metro_table(),
        "living_wage": living_wage(),
        "income": income_benchmark(),
    }

    # A section that comes back empty must never replace a populated one. The
    # Aug 20 run emptied nominal_income and the page published "$NaN" and a rank
    # of "0th"; carrying the last good values forward keeps a partial outage
    # from becoming a false figure.
    prev = {}
    if os.path.exists(OUT):
        try:
            prev = json.load(open(OUT, encoding="utf-8"))
        except Exception:
            prev = {}
        for key in ("rpp", "real_income", "nominal_income", "metros", "living_wage"):
            if not payload.get(key) and prev.get(key):
                payload[key] = prev[key]
                payload.setdefault("meta", {}).setdefault("carried_forward", []).append(key)
                print(f"  WARNING: {key} came back empty - carried the previous values forward")
        # income is carried whole or not at all: the MA figure and the by-state
        # block must come from one ACS release, so a run without a Census key (or
        # with Census down) keeps the last complete block rather than a half.
        if (not payload["income"].get("household_by_state")
                and prev.get("income", {}).get("household_by_state")):
            payload["income"] = prev["income"]
            payload.setdefault("meta", {}).setdefault("carried_forward", []).append("income")
            print("  WARNING: income by state unavailable - carried the previous ACS block forward")

    # meta.generated is rewritten on every run, so the file ALWAYS differed and the
    # monthly job ALWAYS committed -- whether or not BEA had published anything. The
    # git log therefore recorded the cron, not the data, and the 45-day freshness
    # limit was calibrated against that heartbeat rather than against the source.
    #
    # The source is annual: BEA Regional Price Parities and real per-capita income
    # publish once a year, and the MIT living-wage figures likewise. Compared on
    # payload alone, ignoring the timestamp, so a run that finds nothing new leaves
    # the file untouched and produces no commit. Same fix 9e43ff1 made for
    # census-latest.json on 2026-07-16.
    if prev:
        a = {k: v for k, v in payload.items() if k != "meta"}
        b = {k: v for k, v in prev.items() if k != "meta"}
        am = {k: v for k, v in payload.get("meta", {}).items() if k != "generated"}
        bm = {k: v for k, v in prev.get("meta", {}).items() if k != "generated"}
        if a == b and am == bm:
            print("no change since the last run (BEA has not republished) - "
                  "leaving the file and its timestamp alone")
            payload["meta"]["generated"] = prev["meta"]["generated"]

    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as f:
        json.dump(payload, f, indent=1)

    blob = json.dumps(payload, separators=(",", ":"))
    html = open(HTML, encoding="utf-8").read()
    pat = re.compile(r'(<script id="col-data" type="application/json">)(.*?)(</script>)', re.S)
    if not pat.search(html):
        raise SystemExit("affordability-dashboard.html: no <script id=\"col-data\"> block to fill")
    new = pat.sub(lambda m: m.group(1) + blob + m.group(3), html, count=1)

    # Bump the page's own data-checked stamp to the collection date. Without
    # this the page carried fresh BEA figures under a stale provenance line,
    # and check-freshness.py aged it on the stamp -- so the feed could run,
    # succeed, publish the newest vintage, and still be reported stale. That
    # is what happened on 2026-12-11 with RPP 2025. Fatal on no-match, same
    # rule as the col-data anchor above: a silent miss is how this page sat on
    # 2024 figures in the first place.
    today = payload["meta"]["generated"][:10]
    stamp = re.compile(r'(<meta name="data-checked" content=")([^"]+)(")')
    if not stamp.search(new):
        raise SystemExit('affordability-dashboard.html: no data-checked meta tag to bump')
    new = stamp.sub(lambda m: m.group(1) + today + m.group(3), new, count=1)

    if new != html:
        open(HTML, "w", encoding="utf-8", newline="\n").write(new)
        print(f"updated affordability-dashboard.html (RPP vintage {year})")
    else:
        print(f"no change (RPP vintage {year})")
    print(f"wrote {OUT}: {len(rpp)} states, {len(payload['metros'])} metros, "
          f"{len(payload['living_wage']['occupations'])} occupations")


if __name__ == "__main__":
    sys.exit(main())
