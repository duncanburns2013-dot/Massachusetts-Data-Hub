#!/usr/bin/env python3
"""
update-town-profiles.py -- one data file and one page shell per town, for /towns/.

    python update-town-profiles.py                      # the three prototype towns
    python update-town-profiles.py Newburyport Lowell   # any other town
    python update-town-profiles.py --all                # all 351 (hours the first time)
    python update-town-profiles.py --cache DIR          # reuse downloads while developing

Every figure comes from a statewide source filtered by town, so adding a town
adds no new scraper. No sentence about any particular town is written here:
the pages show figures and computed comparisons only.

MLS PIN: only aggregates (counts, medians) ever reach disk, as in
update-mls-figures.py. Requires BRIDGE_TOKEN, and CENSUS_API_KEY (env or .env).
"""
import argparse, csv, datetime as dt, hashlib, html, http.cookiejar, io, json, os, pickle
import re, statistics, subprocess, sys, threading, time, urllib.error, urllib.parse, urllib.request
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path

import openpyxl
import pymupdf

from mls_year import sales_year

REPO = Path(__file__).resolve().parent
SITE = "https://massachusettsdatahub.com"
TODAY = dt.date.today()
YEAR = TODAY.year
SALES_YEAR = sales_year(TODAY)  # home sales start a new year in April
UA = "Mozilla/5.0"
FY = list(range(2004, 2027))
MIN_SALES = 5          # below this a median is one or two houses, so none is shown
FULL_PAGES = {"Haverhill": "all-things-haverhill.html", "Boston": "all-things-boston.html"}
# A town with no retirement board of its own belongs to a county or regional one.
# PERAC publishes the member lists only as scanned appropriation letters, so these
# were read by eye on 2026-12-12: the FY2027 letter, or FY2026 where FY2027 lists
# no members (Barnstable, Dukes).
# name in PERAC's funded-ratio table: (system name, letter, member towns)
SYSTEMS = {
    "Barnstable County": ("Barnstable County", "barnstable-county-2026",
        "Barnstable, Bourne, Brewster, Chatham, Dennis, Eastham, Harwich, Mashpee, Nantucket, Orleans, "
        "Provincetown, Sandwich, Truro, Wellfleet, Yarmouth"),
    "Berkshire County": ("Berkshire Regional", "berkshire-county-2027",
        "Alford, Becket, Cheshire, Clarksburg, Dalton, Egremont, Florida, Great Barrington, Hancock, Hinsdale, "
        "Lanesborough, Lee, Lenox, Monterey, Mount Washington, New Ashford, New Marlborough, Otis, Peru, "
        "Richmond, Sandisfield, Savoy, Sheffield, Stockbridge, Tyringham, Washington, West Stockbridge, "
        "Williamstown, Windsor"),
    "Bristol County": ("Bristol County", "bristol-county-2027",
        "Acushnet, Berkley, Dartmouth, Dighton, Easton, Freetown, Mansfield, Norton, Raynham, Rehoboth, "
        "Seekonk, Somerset, Swansea, Westport"),
    "Dukes County": ("Dukes County", "dukes-county-2026",
        "Aquinnah, Chilmark, Edgartown, Gosnold, Oak Bluffs, Tisbury, West Tisbury"),
    "Essex Regional": ("Essex Regional", "essex-regional-2027",
        "Boxford, Essex, Georgetown, Groveland, Hamilton, Ipswich, Lynnfield, Manchester By The Sea, Merrimac, "
        "Middleton, Nahant, Newbury, North Andover, Rockport, Rowley, Salisbury, Topsfield, Wenham, West Newbury"),
    "Franklin County": ("Franklin Regional", "franklin-regional-2027",
        "Ashfield, Bernardston, Buckland, Charlemont, Colrain, Conway, Deerfield, Erving, Gill, Hawley, Heath, "
        "Leverett, Leyden, Monroe, New Salem, Northfield, Orange, Rowe, Shelburne, Shutesbury, Sunderland, "
        "Warwick, Wendell, Whately"),
    "Hampden County Regional": ("Hampden County Regional", "hampden-county-2027",
        "Agawam, Blandford, Brimfield, Chester, East Longmeadow, Granville, Hampden, Holland, Longmeadow, "
        "Ludlow, Monson, Montgomery, Palmer, Russell, Southwick, Tolland, Wales, Wilbraham"),
    "Hampshire County": ("Hampshire County", "hampshire-county-2027",
        "Amherst, Belchertown, Chesterfield, Cummington, Goshen, Granby, Hadley, Hatfield, Huntington, "
        "Middlefield, Pelham, Plainfield, South Hadley, Southampton, Ware, Westhampton, Williamsburg, Worthington"),
    "Middlesex": ("Middlesex County", "middlesex-county-2027",
        "Acton, Ashby, Ashland, Ayer, Bedford, Billerica, Boxborough, Burlington, Carlisle, Chelmsford, Dracut, "
        "Dunstable, Groton, Holliston, Hopkinton, Hudson, Lincoln, Littleton, North Reading, Pepperell, Sherborn, "
        "Shirley, Stow, Sudbury, Tewksbury, Townsend, Tyngsborough, Wayland, Westford, Weston, Wilmington"),
    "Norfolk County": ("Norfolk County", "norfolk-county-2027",
        "Avon, Bellingham, Canton, Cohasset, Dover, Foxborough, Franklin, Holbrook, Medfield, Medway, Millis, "
        "Norfolk, Plainville, Randolph, Sharon, Stoughton, Walpole, Westwood, Wrentham"),
    "Plymouth County": ("Plymouth County", "plymouth-county-2027",
        "Abington, Bridgewater, Carver, Duxbury, East Bridgewater, Halifax, Hanover, Hanson, Kingston, Lakeville, "
        "Marion, Marshfield, Mattapoisett, Middleborough, Norwell, Pembroke, Plympton, Rochester, Rockland, "
        "Scituate, Wareham, West Bridgewater, Whitman"),
    "Worcester Regional": ("Worcester Regional", "worcester-regional-2027",
        "Ashburnham, Athol, Auburn, Barre, Berlin, Blackstone, Bolton, Boylston, Brookfield, Charlton, Douglas, "
        "Dudley, East Brookfield, Grafton, Hardwick, Harvard, Holden, Hopedale, Hubbardston, Lancaster, "
        "Leicester, Lunenburg, Mendon, Millbury, Millville, New Braintree, North Brookfield, Northborough, "
        "Oakham, Oxford, Paxton, Petersham, Phillipston, Princeton, Royalston, Rutland, Southborough, Spencer, "
        "Sterling, Sturbridge, Sutton, Templeton, Upton, Uxbridge, Warren, West Boylston, West Brookfield, "
        "Westborough, Westminster, Winchendon"),
}
MEMBERS = {town: (name, key, f"https://www.mass.gov/doc/{letter}/download")
           for key, (name, letter, towns) in SYSTEMS.items() for town in towns.split(", ")}

# Where a source spells a town differently from DLS. MLS takes a comma list.
MLS_NAMES = {"Foxborough": "Foxborough,Foxboro", "Manchester By The Sea": "Manchester",
             "Middleborough": "Middleborough,Middleboro", "New Marlborough": "New Marlborough,New Marlboro",
             "North Attleborough": "North Attleborough,North Attleboro"}
FBI_NAMES = {"Lanesborough": "Lanesboro", "Manchester By The Sea": "Manchester-by-the-Sea",
             "Middleborough": "Middleboro", "North Attleborough": "North Attleboro", "Tyngsborough": "Tyngsboro"}
DESE_NAMES = {"Manchester By The Sea": "Manchester"}
CENSUS_NAMES = {"Manchester By The Sea": "Manchester-by-the-Sea"}
# Boston's teachers are in a separate system, so its row is the non-teacher one
FUNDED_NAMES = {"North Attleborough": "North Attleboro", "Boston": "Boston (non teachers)"}
OPEB_NAMES = {"Manchester By The Sea": "Manchester-by-the-Sea"}
CACHE = None


def cached(key, fn):
    if not CACHE:
        return fn()
    p = CACHE / (hashlib.sha1(key.encode()).hexdigest() + ".pkl")
    if p.exists():
        return pickle.loads(p.read_bytes())
    v = fn()
    tmp = p.with_suffix(f".{threading.get_ident()}.tmp")   # towns are built in parallel
    tmp.write_bytes(pickle.dumps(v))
    try:
        os.replace(tmp, p)
    except OSError:                                         # another thread got there first
        tmp.unlink()
    return v


def fetch(url, headers=None, opener=None, tries=5):
    req = urllib.request.Request(url, headers={"User-Agent": UA, **(headers or {})})
    for i in range(tries):
        try:
            with (opener.open if opener else urllib.request.urlopen)(req, timeout=300) as r:
                return r.read()
        except urllib.error.HTTPError as e:
            if e.code not in (429, 500, 502, 503, 504) or i == tries - 1:
                raise
            time.sleep(60 if e.code == 429 else 5 * (i + 1))
        except (urllib.error.URLError, TimeoutError):
            if i == tries - 1:
                raise
            time.sleep(5 * (i + 1))


def num(v):
    if isinstance(v, (int, float)):
        return v
    try:
        return float(str(v or "").replace(",", "").replace("$", "").replace("%", "").strip())
    except ValueError:
        return None


def slug(name):
    return re.sub(r"[^a-z0-9]+", "-", name.lower()).strip("-")


# --------------------------------------------------------------------- mass.gov
def massgov(url):
    """Plain request first, browser headers second. mass.gov has refused each of them at different
    times (bare requests in 2026, browser headers on 2027-01-01), so whichever it accepts is used."""
    browser = [
        "User-Agent: Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/142.0.0.0 Safari/537.36",
        "Accept: text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language: en-US,en;q=0.9", "Sec-Fetch-Dest: document", "Sec-Fetch-Mode: navigate",
        "Sec-Fetch-Site: none", "Sec-Fetch-User: ?1", "Upgrade-Insecure-Requests: 1",
    ]

    def go():
        args = ["curl", "-sL", "--fail", "--compressed", url]
        plain = subprocess.run(args, capture_output=True)
        if plain.returncode == 0:
            return plain.stdout
        return subprocess.run(args + [x for h in browser for x in ("-H", h)], capture_output=True, check=True).stdout
    return cached("mass:" + url, go)


def massgov_csv(page, name_part):
    """The CSV behind a mass.gov table. Filenames carry the edition date, so find it on the page."""
    text = massgov(page).decode("utf-8", "replace")
    links = sorted({u for u in re.findall(r"(?:https?://www\.mass\.gov)?/files/csv/[^\"'<>\s]+", text)
                    if name_part in urllib.parse.unquote(u)})
    if not links:
        sys.exit(f"no CSV matching {name_part!r} on {page}: the page layout changed")
    url = links[-1] if links[-1].startswith("http") else "https://www.mass.gov" + links[-1]
    blob = massgov(url)
    try:
        body = blob.decode("utf-8-sig")
    except UnicodeDecodeError:
        body = blob.decode("cp1252")
    return url, [[c.strip() for c in r] for r in csv.reader(io.StringIO(body)) if r]


# --------------------------------------------------------- DLS Gateway (state)
DLS = "https://dls-gw.dor.state.ma.us/reports/"


class DLSBlocked(Exception):
    """The state's DLS Gateway turned this machine away with a bot challenge."""


def dls(report, link=0, **params):
    """A DLS report as rows. The filters must be repeated on the export link."""
    def go():
        # From GitHub's runners DLS answers 202 with no body and "x-amzn-waf-action: challenge": an AWS WAF
        # bot challenge that only a browser running JavaScript passes (seen 2026-12-18, retries do not help).
        # We do not work around it; run this script from a normal machine instead.
        op = urllib.request.build_opener(urllib.request.HTTPCookieProcessor(http.cookiejar.CookieJar()))
        q = "".join(f"&{k}={urllib.parse.quote(str(v))}" for k, v in params.items())
        url = f"{DLS}rdPage.aspx?rdReport={report}{q}"
        with op.open(urllib.request.Request(url, headers={"User-Agent": UA}), timeout=300) as r:
            page = r.read().decode("utf-8", "replace")
            if not page and r.headers.get("x-amzn-waf-action"):
                raise DLSBlocked(f"DLS answered {r.status} with an empty body and x-amzn-waf-action: "
                                 f"{r.headers['x-amzn-waf-action']} (AWS WAF bot challenge) for {url}")
        links = re.findall(r"SubmitForm\('([^']*NativeExcel[^']*)'", page)
        if len(links) <= link:
            title = (re.search(r"<title>([^<]*)", page, re.I) or [None, ""])[1]
            raise RuntimeError(f"DLS {report} {params}: {len(links)} export link(s), wanted #{link}; "
                               f"{len(page)} bytes, title {title!r}, head {' '.join(page[:300].split())!r}")
        x = html.unescape(links[link])
        if "rdExcelOutputFormat" not in x:
            x += "&rdExcelOutputFormat=Excel2007"
        blob = fetch(DLS + (x + q).replace(" ", "%20"), opener=op)
        wb = openpyxl.load_workbook(io.BytesIO(blob), data_only=True)
        return [list(r) for r in wb.active.iter_rows(values_only=True)]
    return cached(f"dls:{report}:{link}:{sorted(params.items())}", go)


def table(rows):
    head = [str(h).strip() for h in rows[0]]
    return [dict(zip(head, r)) for r in rows[1:] if len(r) > 1 and r[1] not in (None, "")]


def schedule_a(report, total_col, **params):
    """{fy: {town: row}}. A town that has not filed shows as zeros: that is absent, not zero."""
    out = {}
    for y in FY:
        rows = table(dls(report, islYear=y, **params))
        wrong = [r for r in rows if str(r["Fiscal Year"]) != str(y)]
        if wrong or not rows:
            sys.exit(f"{report} FY{y}: the year filter did not apply")
        out[y] = {r["Municipality"]: r for r in rows if num(r[total_col])}
    return out


def by_town_year(rows):
    out = {}
    for r in rows:
        out.setdefault(r["Municipality"], {})[int(r["Fiscal Year"])] = r
    return out


def statewide_dls():
    print("DLS: statewide reports ...", flush=True)
    return {
        "exp": schedule_a("ScheduleA.GeneralFund", "Total Expenditures", islAmountType="Expenditures"),
        "rev": schedule_a("ScheduleA.GeneralFund", "Total Revenues", islAmountType="Revenues"),
        "pay": schedule_a("ScheduleA.PesonnelExpenditures.PersonnelExpenditures", "Total Salaries & Wages"),
        "bill": by_town_year(table(dls("AverageSingleTaxBill.SingleFamTaxBill_wRange"))),
        "rate": by_town_year(table(dls("PropertyTaxInformation.taxratesbyclass.taxratesbyclass"))),
        "levy": by_town_year(table(dls("PropertyTaxInformation.taxlevies.LeviesByClass"))),
        "inc": {r["Municipality"]: r for r in table(dls("DOR_Income_EQV_Per_Capita"))},
    }


def cherry(town):
    """Cherry sheet receipts and charges by program, {program: {fy: dollars}}."""
    def parse(muni):
        out = {}
        for link in (0, 1):
            years = None
            for r in dls("CherrySheets.CSbyProgMunis.cs_prog_munis", link=link, islMuni=muni):
                # A year header is a run of consecutive years. One cell that looks like
                # a year is not enough: a $2,027 library grant once read as FY2027.
                cells = [str(x) for x in r[1:]]
                if r[0] and re.fullmatch(r"20\d\d", cells[0]) and cells == [str(int(cells[0]) + i) for i in range(len(cells))]:
                    years = [int(x) for x in cells]
                elif r[0] and years:
                    name = str(r[0]).strip()
                    out[name] = {y: num(v) for y, v in zip(years, r[1:])}
                    if link:
                        out.setdefault("_charges", {})[name] = 1
        return out
    mine, everyone = parse(town), parse("All Municipal")
    if mine.get("Total Estimated Receipts") in (None, everyone.get("Total Estimated Receipts")):
        sys.exit(f"{town}: the cherry sheet town filter did not apply")
    years = set(mine["Total Estimated Receipts"])
    if any(set(v) != years for k, v in mine.items() if k != "_charges") or YEAR not in years:
        sys.exit(f"{town}: cherry sheet rows did not parse to the same years")
    return mine


def town_debt():
    """The measures behind the map on /towns/, for the newest fiscal year at least
    9 in 10 towns have filed. A blank is not filed; a zero is no debt."""
    rows = table(dls("dashboard.cat_6_reports.longtermdebt351"))
    cols = {"eqv": ("Outstanding Debt as a % of EQV", 100), "ds": ("Debt Service as a % of Budget", 100),
            "pc": ("Outstanding Debt Per Capita", 1)}
    filed = lambda r, c: r[c] not in (None, "")
    for year in sorted({int(r["Fiscal Year"]) for r in rows}, reverse=True):
        mine = {r["Municipality"]: r for r in rows if int(r["Fiscal Year"]) == year}
        if all(sum(filed(r, c) for r in mine.values()) >= 0.9 * len(mine) for c, _ in cols.values()):
            break
    else:
        sys.exit("debt: no fiscal year is 90% filed")
    return {"fy": year, "checked": TODAY.isoformat(), "towns": {
        t: {k: round(num(r[c]) * scale, 2) if filed(r, c) else None for k, (c, scale) in cols.items()}
        for t, r in mine.items()}}


# ------------------------------------------------------------------ DESE schools
ED = "https://educationtocareer.data.mass.gov/resource/"


def ed(dataset, where, select="*"):
    url = ED + dataset + ".json?" + urllib.parse.urlencode({"$select": select, "$where": where, "$limit": 5000})
    return cached(url, lambda: json.loads(fetch(url)))


def ed_series(dataset, where, col):
    return {int(r["sy"]): num(r.get(col)) for r in ed(dataset, where) if r.get(col) is not None}


def district_series(code):
    org = f"org_code='{code}'"
    mcas = org + " AND test_grade='ALL (03-08)' AND stu_grp='All Students' AND subject_code="
    return {
        "enrollment": ed_series("t8td-gens", org, "total_cnt"),
        "ela": ed_series("i9w6-niyt", mcas + "'ELA'", "m_plus_e_pct"),
        "math": ed_series("i9w6-niyt", mcas + "'MATH'", "m_plus_e_pct"),
        "grad": ed_series("n2xa-p822", org + " AND grad_rate_type='4-Year Graduation Rate' AND stu_grp='All Students'", "grad_pct"),
        "chronic": ed_series("ak6h-9k7x", org + " AND attend_period='End of Year' AND stu_grp='All Students'", "pct_chron_abs_10"),
        "per_pupil": ed_series("8szy-v4ed", f"dist_code='{code}'", "in_dist_exp_per_pupil"),
        "teachers": ed_series("4684-cw3t", org + " AND subject='All Teachers'", "tchr_cnt"),
        "grades_to": highest_grade(ed("t8td-gens", org)),
        "flne": ed_series("t8td-gens", org, "flne_cnt"),
        "el": ed_series("t8td-gens", org, "el_cnt"),
        "swd_pct": ed_series("t8td-gens", org, "swd_pct"),
        "stu_per_teacher": ed_series("4684-cw3t", org + " AND subject='All Teachers'", "stu_tchr_ratio"),
        "nss_required": ed_series("5izv-jyrd", f"dist_code='{code}'", "req_nss_amt"),
        "nss_actual": ed_series("5izv-jyrd", f"dist_code='{code}'", "actl_nss_amt"),
    }


def residents_by_year(town):
    """{how resident students enroll: {school year: count}}"""
    out = {}
    for r in ed("vxt3-k35x", f"town_name='{DESE_NAMES.get(town, town)}'"):
        by = out.setdefault(r["enr_reason"], {})
        by[int(r["sy"])] = by.get(int(r["sy"]), 0) + int(r["enr_cnt"])
    return out


def highest_grade(rows):
    """The last grade a district teaches, newest year: says why it has no graduation rate."""
    if not rows:
        return None
    newest = max(rows, key=lambda r: int(r["sy"]))
    return max((g for g in range(1, 13) if num(newest.get(f"g{g}_cnt"))), default=None)


def schools(town):
    latest = ed("vxt3-k35x", "sy IS NOT NULL", "max(sy) as latest")[0]["latest"]
    rows = ed("vxt3-k35x", f"town_name='{DESE_NAMES.get(town, town)}' AND sy='{latest}'")
    if not rows:
        return None
    reasons, home = {}, []
    for r in rows:
        reasons[r["enr_reason"]] = reasons.get(r["enr_reason"], 0) + int(r["enr_cnt"])
        if r["enr_reason"] == "Resident/Member":
            home.append(r)
    total = sum(int(r["enr_cnt"]) for r in home)
    home = sorted((r for r in home if int(r["enr_cnt"]) >= 0.02 * total), key=lambda r: -int(r["enr_cnt"]))
    return {
        "sy": int(latest), "where_residents_go": reasons, "residents": residents_by_year(town),
        "districts": [{"code": r["dist_code"], "name": r["dist_name"], "residents": int(r["enr_cnt"]),
                       **district_series(r["dist_code"])} for r in home[:3]],
        "state": district_series("00000000"),
    }


# ------------------------------------------ debt, reserves, levy limit and votes
def taxpayer_tables():
    """The DLS reports behind the Debt & Reserves tab and the votes on the Taxes tab."""
    def rows(report):
        out = {}
        for r in table(dls(report)):
            out.setdefault(r["Municipality"], []).append(r)
        return out
    return {
        "debt": rows("dashboard.cat_6_reports.longtermdebt351"),
        "free": rows("Dashboard.Cat_1_Reports.CertifiedFreeCashBudget351"),
        "stab": rows("Dashboard.Cat_1_Reports.StablPerBudget351"),
        "levy": rows("Prop2.5.ExcessLevyCapandOverride_10_pres"),
        "override": rows("Votes.Prop2_5.OverrideUnderride"),
        "exclusion": rows("Votes.Prop2_5.DebtExclusionVotes"),
        "capital": rows("Votes.Prop2_5.Capital"),
    }


def yearly(rows, cols, year="Fiscal Year"):
    """{"years": [...], key: [...]}. A blank is not filed; cols is {key: (column, scale)}."""
    by = {int(r[year]): r for r in rows}
    out = {"years": sorted(by)}
    for k, (c, scale) in cols.items():
        out[k] = [None if num(by[y].get(c)) is None else round(num(by[y][c]) * scale, 2) for y in out["years"]]
    return out


def money(town, x):
    votes = []
    for key, kind in (("override", "Override"), ("exclusion", "Debt exclusion"), ("capital", "Capital exclusion")):
        for r in x[key].get(town, []):
            when = r.get("Vote Date")
            votes.append({"fy": int(r["Fiscal Year"]), "date": when.date().isoformat() if hasattr(when, "date") else str(when or ""),
                          "kind": r.get("Vote Type") or kind, "desc": str(r.get("Description") or "").strip().replace("'S ", "'s "),
                          "dept": str(r.get("Department") or "").strip().title(),
                          "win": str(r.get("Win / Loss") or "").strip().upper() == "WIN",
                          "yes": num(r.get("Yes Votes", r.get("Number Yes"))), "no": num(r.get("No Votes", r.get("Number No"))),
                          "amount": num(r.get("Amount"))})
    return {
        "debt": yearly(x["debt"].get(town, []), {
            "total": ("Total Outstanding Debt (Schedule A Part 10)", 1), "per_capita": ("Outstanding Debt Per Capita", 1),
            "pct_eqv": ("Outstanding Debt as a % of EQV", 100), "service": ("GF Debt Service (Schedule A Part 2)", 1),
            "pct_budget": ("Debt Service as a % of Budget", 100)}),
        "free_cash": yearly(x["free"].get(town, []), {
            "amount": ("Certified Free Cash as of 7/1", 1), "pct_budget": ("Certified Free Cash as a % of the Budget", 100)}),
        "stabilization": yearly(x["stab"].get(town, []), {
            "general": ("Stabilization Fund Balance", 1), "special": ("Special Purpose Stabilization Fund Balance", 1),
            "total": ("Total Stabilization Fund Balance", 1), "pct_budget": ("Total Stabilization as % of Budget", 100)},
            year="Schedule A Fiscal Year"),
        "levy": yearly(x["levy"].get(town, []), {
            "max_levy": ("Maximum Levy Limit", 1), "levy": ("Total Tax Levy", 1), "unused": ("Excess Levy Capacity", 1),
            "override_room": ("Override Capacity", 1)}),
        "votes": sorted(votes, key=lambda v: (v["date"], v["desc"]), reverse=True),
    }


# A regional district has a cherry sheet of its own: the Chapter 70 for its
# students is on that sheet, not on the member town's.
REGIONAL = "https://dls-gw.dor.state.ma.us/reports/rdPage.aspx?rdReport=CherrySheets.CSbyProgMunis.RegSchBudgFinal"


def region_key(name):
    return re.sub(r"[^a-z]|regional|reg\b|school|district", "", name.lower().replace("-", " "))


def regional_codes():
    page = cached("regcs:index", lambda: fetch(REGIONAL)).decode("utf-8", "replace")
    options = re.findall(r'(?i)<option[^>]*value="(\d+)"[^>]*>([^<]*)<', page[page.index('NAME="islRegSch"'):])
    return {region_key(html.unescape(n)): (c, html.unescape(n).strip()) for c, n in options if c != "5999"}


def regional_aid(district_name, codes):
    """The district's own cherry sheet for the current fiscal year, or None if it is not regional."""
    hit = codes.get(region_key(district_name))
    if not hit:
        return None
    fy = YEAR + (TODAY.month >= 7)
    url = f"{REGIONAL}&islYear={fy}&islRegSch={hit[0]}"
    page = cached(url, lambda: fetch(url)).decode("utf-8", "replace")
    text = html.unescape(re.sub(r"<[^>]+>", "|", re.sub(r"(?s)<(script|style|select).*?</\1>", "", page)))
    cells = [c.strip() for c in text.split("|") if c.strip()]
    value = lambda label: next((num(cells[i + 1]) for i, c in enumerate(cells[:-1]) if c == label), None)
    if f"FY{fy}" not in cells or value("Chapter 70") is None:
        return None
    return {"name": hit[1], "fy": fy, "url": url, "chapter70": value("Chapter 70"),
            "transportation": value("Regional School Transportation"),
            "charter_charged": value("Charter School Sending Tuition"),
            "choice_charged": value("School Choice Sending Tuition")}


# ----------------------------------------- shelter counts and the state checkbook
# The last bi-weekly shelter reports that still open and list every town. The
# state dropped the town table after the 4 September 2025 data.
SHELTER_REPORTS = [("2024-07-25", "193/SD3359"), ("2025-02-20", "194/SD2694"), ("2025-07-10", "194/SD3060"),
                   ("2025-08-21", "194/SD3158"), ("2025-09-04", "194/SD3178")]


def shelter_towns(towns):
    """{"dates", "sources", "towns": {town: [families]}}. A town the appendix does
    not list, or lists with no count, had none reported."""
    names = {t.lower(): t for t in towns}
    out = {"dates": [], "sources": [], "towns": {t: [] for t in towns}}
    hav = json.loads((REPO / "data/all-things-haverhill.json").read_text(encoding="utf-8"))["shelter"]
    hav_totals = dict(zip(hav["dates"], hav["state_families"]))
    for date, doc_id in SHELTER_REPORTS:
        url = f"https://malegislature.gov/Bills/{doc_id}.pdf"
        doc = pymupdf.open(stream=massgov(url), filetype="pdf")
        got, inside, right = {}, False, float("inf")
        for p in doc:
            text = p.get_text()
            if not inside and "by Municipality" in text and "Acton" in text:
                inside = True
                # some reports add hotel-room columns after the two family columns
                if "of Hotel" in text:
                    right = min(w[0] for w in p.get_text("words") if w[4] == "Number")
            elif inside and re.search(r"Appendix [B-Z]", text):
                break
            if not inside:
                continue
            # read by printed row, so a page number is never taken for a count
            rows = []
            for w in sorted(p.get_text("words"), key=lambda w: ((w[1] + w[3]) / 2, w[0])):
                y = (w[1] + w[3]) / 2
                if not rows or y - rows[-1][0] > 4:
                    rows.append([y, []])
                rows[-1][1].append(w)
            for _, words in rows:
                words = sorted(words, key=lambda w: w[0])
                cells = [w[4] for w in words]
                for n in range(min(4, len(cells)), 0, -1):      # "North Andover" before "North"
                    town = names.get(" ".join(cells[:n]).lower())
                    if town:
                        got[town] = sum(int(w[4].replace(",", "")) for w in words[n:]
                                        if w[2] < right and re.fullmatch(r"\d{1,3}(,\d{3})*", w[4]))
                        break
        if len(got) < 40 or "Haverhill" not in got:
            sys.exit(f"shelter {date}: the town table did not parse ({len(got)} towns)")
        total = hav_totals.get(date)
        if total and sum(got.values()) > total:     # towns can fall short (Devens), never exceed
            sys.exit(f"shelter {date}: towns add to {sum(got.values())}, more than the state's {total}")
        out["dates"].append(date)
        out["sources"].append(url)
        for t in towns:
            out["towns"][t].append(got.get(t, 0))
    known = dict(zip(hav["dates"], hav["haverhill_families"]))
    for date, n in zip(out["dates"], out["towns"]["Haverhill"]):
        if known.get(date, n) != n:
            sys.exit(f"shelter {date}: read {n} families in Haverhill, the hub page has {known[date]}")
    out["state"] = [hav_totals.get(d) for d in out["dates"]]
    return out


CTHRU = "https://cthru.data.socrata.com/resource/pegc-naaa.json?"
CTHRU_FY = 2026          # the newest complete state fiscal year
SHELTER_ACCOUNTS = ("70040101", "70040103", "70040108", "70040109", "70040110", "15990514")
# The shelter accounts also pay private people (landlords). Only a name that reads
# as an organization is published, so an unfamiliar one is left out, not shown.
ORGANIZATION = re.compile(
    r"\b(INC|LLC|LLP|CORP|CORPORATION|CITY|TOWN|HOUSING|AUTHORITY|SERVICES?|CENTER|CTR|ASSOC\w*|COMMUNITY|AGENCY|INN|"
    r"COUNCIL|COALITION|CHARITIES|CHARITABLE|CHURCH|HEALTH|HOUSE|HOMES?|UNIVERSITY|YMCA|SHELTER|COMMIS\w*|TRAINING|"
    r"DISABILITIES|FRIENDS|OPPORTUNITY|PROGRAMS?|PROJECT|INSTITUTE|MISSION|BUREAU|PATHWAYS)\b")


def cthru_rows(select, where, group):
    url = CTHRU + urllib.parse.urlencode({"$select": select, "$where": where, "$group": group, "$limit": 50000})
    rows = cached(url, lambda: json.loads(fetch(url)))
    if len(rows) >= 50000:
        sys.exit("CTHRU: the query was cut off")
    return rows


def state_payments():
    """What the Comptroller paid each city or town last fiscal year, by account,
    and what shelter accounts paid to organizations with a mailing address there."""
    towns, orgs = {}, {}
    for r in cthru_rows("vendor,appropriation_name,sum(amount) as total",
                        f"budget_fiscal_year='{CTHRU_FY}' AND (vendor like 'TOWN OF %' OR vendor like 'CITY OF %')",
                        "vendor,appropriation_name"):
        who = re.sub(r"^(TOWN|CITY) OF ", "", r["vendor"])
        what = re.sub(r"^\([^)]*\)\s*", "", r.get("appropriation_name", "")).title()
        mine = towns.setdefault(who, {})
        mine[what] = mine.get(what, 0) + float(r["total"])
    codes = ",".join(f"'{c}'" for c in SHELTER_ACCOUNTS)
    for r in cthru_rows("city,vendor,sum(amount) as total",
                        f"budget_fiscal_year='{CTHRU_FY}' AND appropriation_code in ({codes})", "city,vendor"):
        if ORGANIZATION.search(r.get("vendor", "")):
            orgs.setdefault(str(r.get("city", "")).upper(), []).append([r.get("vendor", ""), round(float(r["total"]))])
    return {"fy": CTHRU_FY, "towns": towns, "shelter_orgs": orgs}


def checkbook(town, pay):
    mine = pay["towns"].get(town.upper(), {})
    rows = sorted(([k, round(v)] for k, v in mine.items() if round(v)), key=lambda r: -r[1])
    return {"fy": pay["fy"], "total": sum(v for _, v in rows) if rows else None, "top": rows[:10],
            "other": sum(v for _, v in rows[10:]),
            "shelter_orgs": sorted(pay["shelter_orgs"].get(town.upper(), []), key=lambda r: -r[1])}


# ----------------------------------------------------------- Census and MLS PIN
def census_key():
    if os.environ.get("CENSUS_API_KEY"):
        return os.environ["CENSUS_API_KEY"]
    for line in (REPO / ".env").read_text(encoding="utf-8").splitlines():
        if line.startswith("CENSUS_API_KEY="):
            return line.split("=", 1)[1].strip().strip('"')
    sys.exit("CENSUS_API_KEY not set")


def household_income():
    """{town: {year: ACS 5-year median household income}}"""
    key, out = census_key(), {}
    for y in range(2015, 2025):
        url = (f"https://api.census.gov/data/{y}/acs/acs5?get=NAME,B19013_001E"
               "&for=county%20subdivision:*&in=state:25&in=county:*")
        rows = cached(url, lambda: json.loads(fetch(url + "&key=" + key)))
        for name, val, *_ in rows[1:]:
            town = re.sub(r"( Town)? (city|town), .*$", "", name)
            out.setdefault(town, {})[y] = int(val) if int(val) > 0 else None
    return out


BRIDGE = "https://api.bridgedataoutput.com/api/v2/mlspin/listings"


def sales(town):
    """{sf|co|mf: {year: {count, median_price, avg_dom}}}. Same closed-sale filter as
    update-mls-figures.py. Listing rows are reduced here and never written."""
    def go():
        token = os.environ.get("BRIDGE_TOKEN") or sys.exit("BRIDGE_TOKEN env var not set")
        out = {"sf": {}, "co": {}, "mf": {}}
        for y in range(2014, SALES_YEAR + 1):
            end = min(dt.date(y + 1, 1, 1), TODAY + dt.timedelta(days=1))
            base = {"City.in": MLS_NAMES.get(town, town), "StandardStatus.in": "Closed",
                    "PropertyType.in": "Residential,Residential Income",
                    "CloseDate.gte": f"{y}-01-01", "CloseDate.lt": end.isoformat(), "limit": 200,
                    "fields": "ClosePrice,PropertyType,PropertySubType,MLSPIN_MARKET_TIME,ListingKey"}
            rows, total, offset = {}, 1, 0
            while offset < total:
                time.sleep(0.6)
                page = json.loads(fetch(BRIDGE + "?" + urllib.parse.urlencode({**base, "offset": offset}),
                                        {"Authorization": "Bearer " + token}))
                total = page.get("total", 0)
                if total > 10000:
                    sys.exit(f"{town} {y}: over Bridge's 10k offset cap")
                for r in page.get("bundle", []):
                    rows[r["ListingKey"]] = r
                offset += 200
            if len(rows) < total:
                sys.exit(f"{town} {y}: fetched {len(rows)} of {total} sales, refusing a partial year")
            groups = {"sf": [], "co": [], "mf": []}
            for r in rows.values():
                if r.get("PropertyType") == "Residential Income":
                    groups["mf"].append(r)
                elif r.get("PropertySubType") == "Single Family Residence":
                    groups["sf"].append(r)
                elif r.get("PropertySubType") == "Condominium":
                    groups["co"].append(r)
            for k, g in groups.items():
                prices = [r["ClosePrice"] for r in g if r.get("ClosePrice")]
                days = [r["MLSPIN_MARKET_TIME"] for r in g if r.get("MLSPIN_MARKET_TIME") is not None]
                enough = len(prices) >= MIN_SALES
                out[k][y] = {"count": len(g),
                             "median_price": round(statistics.median(prices)) if enough else None,
                             "avg_dom": round(statistics.mean(days), 1) if enough and days else None}
        return out
    return cached(f"mls:{town}:{TODAY}", go)


def state_sf_median():
    hist = json.loads((REPO / "data/mls-history.json").read_text(encoding="utf-8"))["cells"]
    out = {int(k.split("|")[2]): v["median_price"] for k, v in hist.items() if k.startswith("ma|sf|")}
    ytd = json.loads((REPO / "data/mls-ytd-latest.json").read_text(encoding="utf-8"))["years"]
    cell = ytd.get(str(SALES_YEAR), {}).get("cells", {}).get(f"ma|sf|{SALES_YEAR}")
    if cell:
        out[SALES_YEAR] = cell["median_price"]
    return out


# ------------------------------------------------------------------- FBI crime
CDE = "https://cde.ucr.cjis.gov/LATEST/"
CRIME_YEARS = list(range(2016, 2026))


def crime(town):
    url = CDE + "agency/byStateAbbr/MA"
    agencies = cached(url, lambda: json.loads(fetch(url)))
    name = f"{FBI_NAMES.get(town, town)} Police Department"
    hit = next((a for v in agencies.values() for a in v
                if a["agency_type_name"] == "City" and a["agency_name"] == name), None)
    if not hit:
        return None
    out = {"ori": hit["ori"], "years": CRIME_YEARS}
    for key, offense in (("violent", "violent-crime"), ("property", "property-crime")):
        u = f"{CDE}summarized/agency/{hit['ori']}/{offense}?from=01-2016&to=12-2025"
        r = cached(u, lambda: json.loads(fetch(u)))
        mine = r["offenses"]["rates"].get(name + " Offenses", {})
        ma = r["offenses"]["rates"]["Massachusetts Offenses"]
        covered = r["populations"]["participated_population"].get(name, {})
        town_rate, ma_rate = [], []
        for y in CRIME_YEARS:
            months = [f"{m:02d}-{y}" for m in range(1, 13)]
            full = all(m in mine and covered.get(m) for m in months)
            town_rate.append(round(sum(mine[m] for m in months), 1) if full else None)
            ma_rate.append(round(sum(ma.get(m, 0) for m in months), 1))
        out[key] = {"town": town_rate, "ma": ma_rate}

    # offense counts, assault rate and the share cleared, from the same endpoint
    out["counts"], out["cleared"] = {}, {}
    for key, offense in (("violent", "violent-crime"), ("homicide", "homicide"), ("rape", "rape"), ("robbery", "robbery"),
                         ("agg_assault", "aggravated-assault"), ("property", "property-crime"), ("burglary", "burglary"),
                         ("larceny", "larceny"), ("mvt", "motor-vehicle-theft")):
        u = f"{CDE}summarized/agency/{hit['ori']}/{offense}?from=01-2016&to=12-2025"
        r = cached(u, lambda: json.loads(fetch(u)))
        acts, rts = r["offenses"]["actuals"], r["offenses"]["rates"]
        covered = r["populations"]["participated_population"].get(name, {})

        def yearly_sum(series, y):
            months = [f"{m:02d}-{y}" for m in range(1, 13)]
            return sum(series[m] for m in months) if all(m in series and covered.get(m) for m in months) else None

        def state_sum(series, y):
            return sum(rts.get(series, {}).get(f"{m:02d}-{y}", 0) for m in range(1, 13))
        counts = [yearly_sum(acts.get(name + " Offenses", {}), y) for y in CRIME_YEARS]
        out["counts"][key] = counts
        if key == "agg_assault":
            mine = [yearly_sum(rts.get(name + " Offenses", {}), y) for y in CRIME_YEARS]
            out[key] = {"town": [None if v is None else round(v, 1) for v in mine],
                        "ma": [round(state_sum("Massachusetts Offenses", y), 1) for y in CRIME_YEARS]}
        if key in ("violent", "property"):
            done = [yearly_sum(acts.get(name + " Clearances", {}), y) for y in CRIME_YEARS]
            ma = [(state_sum("Massachusetts Clearances", y), state_sum("Massachusetts Offenses", y)) for y in CRIME_YEARS]
            out["cleared"][key] = {"town": [round(c / n, 3) if c is not None and n else None for c, n in zip(done, counts)],
                                   "ma": [round(c / n, 3) if n else None for c, n in ma]}

    u = f"{CDE}pe/agency/{hit['ori']}?from=2016&to=2025"
    r = cached(u, lambda: json.loads(fetch(u)))
    males, females = r["actuals"].get("Male Officers", {}), r["actuals"].get("Female Officers", {})
    out["officers"] = [None if males.get(str(y)) is None else males[str(y)] + (females.get(str(y)) or 0) for y in CRIME_YEARS]
    return out


# ------------------------------------------------------------ PERAC and MassDEP
def pension_tables():
    funded_url, funded = massgov_csv("https://www.mass.gov/info-details/funded-ratios", ".csv")
    opeb_page = "https://www.mass.gov/info-details/opeb-summary-reports"
    opeb_url, opeb = massgov_csv(opeb_page, "OPEB Funding Report")
    _, noplan = massgov_csv(opeb_page, "No_Plans")
    # the last earlier edition that lists cities and towns (2024's covers districts only)
    _, prior = massgov_csv(opeb_page, "2021 OPEB Summary Report")
    return {
        "history": perac_history(), "opeb_prior": {r[0]: r for r in prior[1:]},
        "funded_url": funded_url, "funded": {r[0]: r for r in funded[1:]},
        "opeb_url": opeb_url, "opeb": {r[0]: r for r in opeb[1:]},
        "noplan": {r[0] for r in noplan[1:]},
    }


# Newest first. Each annual report has one profile page per retirement system.
PERAC_REPORTS = [(2025, "2025-annual-report-full"), (2024, "2024-annual-report-full-0"),
                 (2023, "2023-annual-report-full-0"), (2022, "2022-annual-report-full"),
                 (2021, "2021-annual-report-full")]
# profile page titles that differ from the names in PERAC's funded-ratio table
PROFILE_NAMES = {"Franklin Regional": "Franklin County", "Hampden County": "Hampden County Regional",
                 "Middlesex County": "Middlesex", "Boston (City)": "Boston (non teachers)"}


def money_m(text, label, before=False):
    """A figure PERAC prints as "$19.9 M", in dollars. The 2021-2023 reports print
    some values before their labels (before=True)."""
    value = r"(\()?\$\s*([\d.,]+)\s*([KMB])"
    m = re.search(value + r"\)?\s*(?:\(FY\s*\d{4}\)\s*)?" + label if before else label + r"\s*" + value, text)
    if not m:
        return None
    return round(num(m[2]) * {"K": 1e3, "M": 1e6, "B": 1e9}[m[3]]) * (-1 if m[1] else 1)


def funded_line(page):
    """[[year, funded %]] from the "Funded Ratio History" chart. PERAC prints no
    table, but the chart is a vector line, so each point is exact to about 0.2."""
    words = page.get_text("words")
    top = next((w[1] for w in words if w[4] == "History"), None)
    if top is None:
        return []
    bottom = next((w[1] for w in words if w[4] == "Allocation" and w[1] > top), page.rect.height)
    lines = [d for d in page.get_drawings()
             if d["type"] == "s" and top < d["rect"].y0 < bottom and all(i[0] == "l" for i in d["items"])
             and d.get("color") and max(d["color"]) - min(d["color"]) > 0.2 and len(d["items"]) > 1]
    if not lines:
        return []
    pts = sorted({(round(p.x, 1), round(p.y, 1)) for d in lines for i in d["items"] for p in (i[1], i[2])})
    left, right = pts[0][0], pts[-1][0]
    ylab = sorted((float(w[4][:-1]), (w[1] + w[3]) / 2) for w in words
                  if re.fullmatch(r"\d+%", w[4]) and left - 60 < w[2] <= left + 2 and top < w[1] < bottom)
    zero = next((y for v, y in ylab if v == 0), None)
    xlab = sorted(((w[0] + w[2]) / 2, 2000 + int(w[4])) for w in words
                  if re.fullmatch(r"\d\d", w[4]) and left - 20 < w[0] < right + 20 and zero and zero < w[1] < zero + 25)
    if len(ylab) < 2 or len(xlab) < 2:
        return []
    (v0, y0), (v1, y1) = ylab[0], ylab[-1]
    (x0, a), (x1, b) = xlab[0], xlab[-1]
    return [[round(a + (x - x0) / (x1 - x0) * (b - a)), round(v0 + (y - y0) / (y1 - y0) * (v1 - v0), 1)] for x, y in pts]


def perac_history():
    """{system name: history}, from the profile pages of the annual reports."""
    out = {}
    for year, slug in PERAC_REPORTS:
        url = f"https://www.mass.gov/doc/{slug}/download"
        doc = pymupdf.open(stream=massgov(url), filetype="pdf")
        old = year <= 2023
        for page in doc:
            text = " ".join(page.get_text().split())
            if "Active Members" not in text or "Unfunded" not in text or "Appropriation" not in text:
                continue
            # the system's name is the page title, the largest type on it (text order varies by year)
            spans = [s for b in page.get_text("dict")["blocks"] for l in b.get("lines", []) for s in l["spans"] if s["text"].strip()]
            big = max(s["size"] for s in spans)
            name = " ".join(s["text"].strip() for s in spans if s["size"] > big - 0.5)
            name = PROFILE_NAMES.get(name, name)
            if year == PERAC_REPORTS[0][0]:
                out[name] = {"url": url, "report": year, "funded": funded_line(page), "returns": {}, "years": {},
                             "appropriation": {},
                             "featured_pct": num((re.search(r"Funded Ratio ([\d.]+)%", text) or [0, None])[1])}
                # the five yearly returns come first after the heading, then the averages
                rets = re.findall(r"-?\d+\.\d+(?=%)", text.split("Averages)")[-1])[:5]
                if len(rets) == 5:
                    out[name]["returns"] = {str(y): float(v) for y, v in zip(range(year - 4, year + 1), rets)}
            h = out.get(name)
            if not h:
                continue
            count = lambda label: num((re.search(label + r"[\s.]*([\d,]+)", text) or [0, None])[1])
            h["years"][str(year)] = {"active": count("Active Members"), "retired": count("Retired Members"),
                                     "benefits": money_m(text, r"Benefits Paid[\s.]*"),
                                     "unfunded": money_m(text, r"Unfunded Liability", before=old)}
            tail = r"\(FY\s*(\d{4})\)"
            bill = re.search(tail + r"\s*Total Pension Appropriation" if old else r"Appropriation \$\s*[\d.,]+\s*[KMB]\s*" + tail, text)
            if bill:
                h["appropriation"].setdefault(bill[1], money_m(text, "Total Pension Appropriation" if old else "Appropriation", before=old))
    return out


def pension(town, t):
    mine = FUNDED_NAMES.get(town, town)
    own = mine in t["funded"]
    label = "Boston (non-teacher)" if town == "Boston" else town
    system, key, letter = (label, mine, None) if own else MEMBERS.get(town, (None, None, None))
    if key not in t["funded"]:
        return None
    _, ratio, valued, assumed, done = t["funded"][key][:5]
    history = t["history"].get(key)
    if history:
        line, year = list(history["funded"]), 2000 + int(valued.split("/")[-1])
        if line and year > line[-1][0]:     # a valuation newer than the annual report's chart
            line.append([year, num(ratio)])
        history = {**history, "funded": line}
    return {"system": system, "own": own, "funded_pct": num(ratio), "valuation_date": valued,
            "return_assumption_pct": num(assumed), "full_funding_fy": done,
            "url": t["funded_url"], "membership_url": letter, "history": history}


def retiree_health(town, t):
    r = t["opeb"].get(OPEB_NAMES.get(town, town))
    if r:
        # PERAC publishes these in thousands of dollars
        liab, assets, net = (num(x) for x in r[1:4])
        out = {"total_liability": liab and liab * 1000, "assets": None if assets is None else assets * 1000,
               "net_liability": net and net * 1000, "funded_pct": num(r[4]), "measured": r[6], "url": t["opeb_url"]}
        p = t["opeb_prior"].get(OPEB_NAMES.get(town, town))
        if p and p[6] != r[6]:      # same measurement date = the town has not revalued since
            was, had = num(p[1]), num(p[2])
            out["prior"] = {"total_liability": was and was * 1000, "assets": None if had is None else had * 1000,
                            "measured": p[6]}
        return out
    return {"no_plan": True, "url": t["opeb_url"]} if town in t["noplan"] else None


def water_table():
    url = "https://www.mass.gov/doc/rgpcd-and-uaw-spreadsheet-0/download"
    doc = pymupdf.open(stream=massgov(url), filetype="pdf")
    head = doc[0].get_text()
    as_of = re.search(r"as of (\d+/\d+/\d+)", head).group(1)
    rows = [r for page in doc for tab in page.find_tables().tables for r in tab.extract()]
    years = next([int(c) for c in r if c and re.fullmatch(r"20\d\d", c)] for r in rows if r[1] == "PWS Name")[:6]
    return {"url": url, "as_of": as_of, "years": years, "rows": [r for r in rows if re.fullmatch(r"\d{7}", r[0] or "")]}


def town_numbers(towns, w):
    """{town: the state's town number}, which is digits 2-4 of every water supplier ID.
    The numbering is alphabetical, with Aquinnah still filed as Gay Head."""
    nums = {t: i + 1 for i, t in enumerate(sorted(towns, key=lambda t: "Gay Head" if t == "Aquinnah" else t))}
    for r in w["rows"]:     # every supplier named after a town must carry that town's number
        named = max((t for t in towns if re.match(rf"{re.escape(t)}\b", r[1], re.I)), key=len, default=None)
        if named and int(r[0][1:4]) != nums[named]:
            sys.exit(f"water: {r[1]} is {r[0]} but {named} is town {nums[named]}")
    return nums


def water(number, w):
    suppliers = []
    for r in w["rows"]:
        if int(r[0][1:4]) == number:
            suppliers.append({"name": r[1].title().replace("Dpw", "DPW"), "rgpcd": [num(c) for c in r[2:2 + len(w["years"])]]})
    return {"url": w["url"], "as_of": w["as_of"], "years": w["years"], "standard": 65, "suppliers": suppliers}


# ------------------------------------------------------------------------ pages
# ---------------------------------------------------- people on public programs
DTA_PAGE = "https://www.mass.gov/lists/department-of-transitional-assistance-caseload-by-zip-code-reports"
DTA_FIRST = 2017            # the oldest year with a town file on that page
# five-year periods that do not overlap, so they can be compared; newest last (2021-2025 is due January 2027)
ACS_YEARS = (2014, 2019, 2024)
MONTHS = ("january february march april may june july august september october november december").split()
PROGRAMS = ("SNAP", "TAFDC", "EAEDC")


def dta_month(url, month, names):
    """{town: {program: [people, a count was hidden]}} for one month of a DTA report,
    monthly or annual: both carry the same data sheet."""
    wb = openpyxl.load_workbook(io.BytesIO(massgov(url)), data_only=True, read_only=True)
    rows = wb[next(n for n in wb.sheetnames if "Caseload Data" in n)].iter_rows(values_only=True)
    col = {str(h).strip(): i for i, h in enumerate(next(rows)) if h}
    out = {}
    for r in rows:
        town, prog = names.get(str(r[col["CITY"]] or "").strip().upper()), r[col["AU_PGM_CD"]]
        if not town or prog not in PROGRAMS or r[col["CYCLE_MONTH"]].month != month:
            continue
        one = out.setdefault(town, {p: [0, False] for p in PROGRAMS})[prog]
        if isinstance(r[col["CLIENTS"]], int):
            one[0] += r[col["CLIENTS"]]
        else:
            one[1] = True               # blank: fewer than 11 in that ZIP code
    if len(out) < 300:
        sys.exit(f"{url}: only {len(out)} towns read for month {month}: the layout changed")
    return wb, out


def assistance(towns):
    """{town: {...}}, one entry per program and never a sum of programs. SNAP, TAFDC
    and EAEDC come from DTA's files as [people, a count was hidden], with the same
    month of each earlier year; Medicaid and SSI from the Census survey as
    [estimate, margin of error]. A town DTA's file does not name gets dta None,
    never 0."""
    text = massgov(DTA_PAGE).decode("utf-8", "replace")
    found = re.findall(r"/doc/caseload-by-zip-code-report-([a-z]+)-(\d{4})/download", text)
    if not found:
        sys.exit(f"no monthly caseload report on {DTA_PAGE}: the page layout changed")
    month, year = max(found, key=lambda m: (int(m[1]), MONTHS.index(m[0])))
    url = f"https://www.mass.gov/doc/caseload-by-zip-code-report-{month}-{year}/download"
    names = {t.upper(): t for t in towns}
    names["MANCHESTER"] = "Manchester By The Sea"
    number = MONTHS.index(month) + 1
    wb, now = dta_month(url, number, names)
    summary = wb["City-Town Summary"].iter_rows(values_only=True)
    total = next(r[3] for r in summary if r[0] == "Grand Total")
    read = sum(v["SNAP"][0] for v in now.values())
    # The summary tab is a pivot: SNAP only in most months, all three programs in November 2026.
    if total not in (read, sum(v[p][0] for v in now.values() for p in PROGRAMS)):
        sys.exit(f"DTA {month} {year}: read {read} SNAP people, the file totals {total}")

    history = {}
    for y in range(DTA_FIRST, int(year)):
        doc = f"dta-annual-caseload-summary-zip-code-report-{y}"
        if doc not in text:     # the annual file appears after the year ends
            doc = f"caseload-by-zip-code-report-{month}-{y}"
        history[y] = dta_month(f"https://www.mass.gov/doc/{doc}/download", number, names)[1]
    history[int(year)] = now

    medicaid = [f"C27007_{n:03d}" for n in (4, 7, 10, 14, 17, 20)]     # "with coverage", by sex and age
    get = ",".join(["NAME"] + [v + e for v in medicaid + ["B19056_002"] for e in "EM"])
    acs = []
    for y in ACS_YEARS:
        q = (f"https://api.census.gov/data/{y}/acs/acs5?get={get}"
             "&for=county%20subdivision:*&in=state:25&in=county:*")
        head, *found = cached(q, lambda: json.loads(fetch(q + "&key=" + census_key())))
        acs.append({re.sub(r"( Town)? (city|town), .*$", "", r[0]): dict(zip(head, r)) for r in found})

    def estimate(period, town, keys):
        a = period.get(CENSUS_NAMES.get(town, town)) or sys.exit(f"{town}: not in the Census five-year file")
        moe = round(sum(max(int(a[k + "M"]), 0) ** 2 for k in keys) ** 0.5)
        return [sum(int(a[k + "E"]) for k in keys), moe]

    periods = [f"{y - 4}–{y}" for y in ACS_YEARS]
    out = {}
    for t in towns:
        series = None
        if t in now:        # a count with every ZIP code hidden is unknown, not 0
            series = {"years": list(history), **{p: [
                h[t][p][0] if t in h and (h[t][p][0] or not h[t][p][1]) else None
                for h in history.values()] for p in PROGRAMS}}
        med = [estimate(a, t, medicaid) for a in acs]
        ssi = [estimate(a, t, ["B19056_002"]) for a in acs]
        out[t] = {"month": f"{month.title()} {year}", "report": url, "acs": periods[-1],
                  "read": TODAY.isoformat(), "dta": now.get(t), "history": series,
                  "medicaid": med[-1], "ssi_households": ssi[-1],
                  "periods": periods, "medicaid_history": med, "ssi_history": ssi}
    return out


def build(town, d, income, pt, wt, number, state_price, shelter, rates, tx, codes, beds, pay, aid_people):
    print(f"{town} ...", flush=True)
    if town not in d["inc"]:
        sys.exit(f"{town!r} is not a DLS municipality name")
    inc = d["inc"][town]
    county = str(inc["County"]).upper()
    cs = cherry(town)
    home = sales(town)

    def pick(block, cols, years, zeros=False):
        """A zero is normally "not filed". With zeros=True (levies) it stands when the
        same row has other money in it: a town can have no industrial property."""
        def one(y, c):
            r = block.get(town, {}).get(y)
            if not r:
                return None
            v = num(r.get(c))
            return v if v or (zeros and any(num(r.get(x)) for x in cols.values())) else None
        return {k: [one(y, c) for y in years] for k, c in cols.items()}

    bill_years, tax_years = list(range(2019, 2028)), list(range(2023, 2028))
    afford = []
    for y in range(2015, 2025):
        price = home["sf"].get(y, {}).get("median_price")
        rate = rates.get(str(y))
        hh = income.get(CENSUS_NAMES.get(town, town), {}).get(y)
        if price and rate and hh:
            r, n = rate / 1200, 360
            monthly = 0.8 * price * r / (1 - (1 + r) ** -n)
            afford.append({"year": y, "price": price, "household_income": hh,
                           "income_needed": round(monthly * 12 / 0.28)})
    school = schools(town)
    data = {
        "town": town, "slug": slug(town), "county": county.title(), "checked": TODAY.isoformat(),
        "population": num(inc["Population"]), "population_fy": int(inc["Cherry Sheet FY"]),
        "full_page": FULL_PAGES.get(town),
        "home": {"sales": home, "state_sf_median": state_price, "affordability": afford, "min_sales": MIN_SALES},
        "tax": {
            "bill_years": bill_years,
            **pick(d["bill"], {"bill": "Single-Family Tax Bill", "value": "Average Single-Family Value"}, bill_years),
            "years": tax_years,
            **pick(d["rate"], {"res_rate": "Residential", "com_rate": "Commercial"}, tax_years),
            **pick(d["levy"], {"res_levy": "Residential Levy", "com_levy": "Commercial Levy", "ind_levy": "Industrial Levy",
                               "pp_levy": "Personal Property Levy", "cip_pct": "CIP Levy as a % of Total"}, tax_years, zeros=True),
        },
        "budget": {
            "years": FY,
            "spending": {c: [num(d["exp"][y][town][c]) if town in d["exp"][y] else None for y in FY]
                         for c in ("General Government", "Public Safety", "Education", "Public Works", "Human Services",
                                   "Culture and Recreation", "Fixed Costs", "Intergov Assessments",
                                   "Other Expenditures", "Debt Service", "Total Expenditures")},
            "revenue": {c: [num(d["rev"][y][town][c]) if town in d["rev"][y] else None for y in FY]
                        for c in ("Taxes", "State Revenue", "Total Revenues")},
        },
        "aid": {k: cs.get(v, {}) for k, v in (
            ("receipts", "Total Estimated Receipts"), ("charges", "Total Estimated Charges"),
            ("chapter70", "Chapter 70"), ("ugga", "Unrestricted General Government Aid"),
            ("charter_tuition", "Charter School Sending Tuition"), ("choice_tuition", "School Choice Sending Tuition"))},
        "payroll": {"years": FY,
                    # a town that leaves head count blank shows as 0 employees: that is absent
                    "employees": [num(d["pay"][y][town]["Total Employees"]) or None if town in d["pay"][y] else None for y in FY],
                    "salaries": [num(d["pay"][y][town]["Total Salaries & Wages"]) if town in d["pay"][y] else None for y in FY]},
        "schools": school,
        "regions": [a for a in (regional_aid(x["name"], codes) for x in (school or {}).get("districts", [])) if a],
        **money(town, tx),
        "crime": crime(town),
        "pension": pension(town, pt),
        # a county-system town's own line in PERAC's appropriation letter, transcribed from the scan
        "pension_bill": json.loads((REPO / "data/pension-bills.json").read_text(encoding="utf-8"))["towns"].get(town),
        "opeb": retiree_health(town, pt),
        "water": water(number, wt),
        "shelter": shelter,
        "shelter_town": {"dates": beds["dates"], "sources": beds["sources"], "state": beds["state"],
                         "families": beds["towns"][town]},
        "checkbook": checkbook(town, pay),
        "assistance": aid_people,
        "charges": {k: cs[k] for k in cs.get("_charges", {})},
    }
    (REPO / "data/towns").mkdir(exist_ok=True)
    (REPO / f"data/towns/{data['slug']}.json").write_text(json.dumps(data, separators=(",", ":")), encoding="utf-8")
    page(town, data["slug"])


PAGE = """<!DOCTYPE html>
<!-- Generated by update-town-profiles.py. Edit towns/town.js or town.css, not this file. -->
<html lang="en">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>All Things {town} | Massachusetts Data Hub</title>
<meta name="description" content="{desc}">
<link rel="canonical" href="{site}/towns/{slug}/">
<link rel="icon" href="../../favicon.svg" type="image/svg+xml">
<meta property="og:type" content="website">
<meta property="og:url" content="{site}/towns/{slug}/">
<meta property="og:title" content="All Things {town}">
<meta property="og:description" content="{desc}">
<meta property="og:image" content="{site}/cards/towns/{slug}.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta name="twitter:card" content="summary_large_image">
<link rel="stylesheet" href="https://use.typekit.net/irk1bar.css">
<link rel="stylesheet" href="../town.css?v={ver}">
<script src="https://cdnjs.cloudflare.com/ajax/libs/Chart.js/4.4.1/chart.umd.min.js" integrity="sha384-bs/nf9FbdNouRbMiFcrcZfLXYPKiPaGVGplVbv7dLGECccEXDW+S3zjqSKR5ZEaD" crossorigin="anonymous"></script>
<script src="../../assets/hub-palette.js"></script>
</head>
<body data-town="{slug}">
<div id="app"><p class="loading">Loading {town}&hellip;</p></div>
<script src="../town.js?v={ver}"></script>
<script defer src="../../assets/credit-footer.js"></script>
</body>
</html>
"""


def page(town, s):
    desc = html.escape(f"{town}'s home prices, taxes, budget, schools, crime and pensions, "
                       "from state, FBI and MLS PIN records.", quote=True)
    d = REPO / "towns" / s
    d.mkdir(parents=True, exist_ok=True)
    # a changed script or stylesheet gets a new address, so no browser keeps the old one
    ver = hashlib.sha1((REPO / "towns/town.js").read_bytes() + (REPO / "towns/town.css").read_bytes()).hexdigest()[:8]
    (d / "index.html").write_text(PAGE.format(town=html.escape(town), slug=s, desc=desc, site=SITE, ver=ver), encoding="utf-8")
    card(town, s)


def card(town, s):
    """The share image, drawn by build_cards.py so a town card matches every other hub card."""
    import tempfile
    from PIL import Image
    import build_cards as bc
    if (REPO / "cards" / "towns" / f"{s}.jpg").exists():
        return      # the card carries only the town's name: delete cards/towns to redraw
    if not bc.CHROME:
        print(f"  no Chrome: {town} has no share card")
        return
    work = Path(tempfile.mkdtemp(prefix="towncard-"))
    markup = (bc.TEMPLATE.replace("__MAP__", (REPO / bc.MAP).as_uri()).replace("__EYEBROW__", bc.SITE)
              .replace("__TITLE__", html.escape(f"All Things {town}", quote=False))
              .replace("__DESC__", "Home prices, taxes, budget, schools, crime and pensions, from public records.")
              .replace("__DOMAIN__", bc.DOMAIN))
    (work / "card.html").write_text(markup, encoding="utf-8")
    bc.render(str(work / "card.html"), str(work / "card.png"))
    out = REPO / "cards" / "towns"
    out.mkdir(parents=True, exist_ok=True)
    Image.open(work / "card.png").convert("RGB").save(out / f"{s}.jpg", "JPEG", quality=86, optimize=True, progressive=True)


def main():
    global CACHE
    ap = argparse.ArgumentParser()
    ap.add_argument("towns", nargs="*", default=["Haverhill", "Worcester", "Hawley"])
    ap.add_argument("--all", action="store_true", help="every city and town")
    ap.add_argument("--cache", help="download cache for development; keep it outside the repo")
    args = ap.parse_args()
    if args.cache:
        CACHE = Path(args.cache)
        CACHE.mkdir(parents=True, exist_ok=True)

    try:
        d = statewide_dls()
    except DLSBlocked as e:    # exit 75 = skipped, nothing written; the workflow turns it into a warning
        print(f"SKIPPED: {e}\nNothing written; the published town profiles stand.", flush=True)
        sys.exit(75)
    print("Census, PERAC, MassDEP ...", flush=True)
    income, pt, wt, state_price = household_income(), pension_tables(), water_table(), state_sf_median()
    hav = json.loads((REPO / "data/all-things-haverhill.json").read_text(encoding="utf-8"))
    numbers = town_numbers(d["inc"], wt)
    tx, codes = taxpayer_tables(), regional_codes()
    print("shelter reports, state checkbook ...", flush=True)
    beds, pay = shelter_towns(sorted(d["inc"])), state_payments()
    print("DTA caseload, Census programs ...", flush=True)
    helps = assistance(sorted(d["inc"]))
    failed = {}

    def one(town):
        try:
            build(town, d, income, pt, wt, numbers.get(town), state_price,
                  hav["shelter_statewide"], hav["affordability"]["pmms30_annual_avg"], tx, codes, beds, pay,
                  helps.get(town))
        except (Exception, SystemExit) as e:    # one bad town must not stop the other 350
            failed[town] = repr(e)

    with ThreadPoolExecutor(4) as pool:
        list(pool.map(one, sorted(d["inc"]) if args.all else args.towns))
    card("Your Town", "index")    # the picker page's own preview, cards/towns/index.jpg

    (REPO / "data/towns/debt.js").write_text(
        "window.TOWN_DEBT=" + json.dumps(town_debt(), separators=(",", ":")) + ";\n", encoding="utf-8")
    built = sorted(json.loads(p.read_text(encoding="utf-8"))["town"] for p in (REPO / "data/towns").glob("*.json") if p.name != "index.json")
    (REPO / "data/towns/index.json").write_text(json.dumps(
        {"checked": TODAY.isoformat(), "built": {t: slug(t) for t in built}, "full_pages": FULL_PAGES}), encoding="utf-8")
    print(f"done: {len(built)} towns built")
    if failed:
        sys.exit("FAILED:\n" + "\n".join(f"  {t}: {e}" for t, e in sorted(failed.items())))


if __name__ == "__main__":
    main()
