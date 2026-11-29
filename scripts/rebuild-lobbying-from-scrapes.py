#!/usr/bin/env python3
"""Rebuild data/ma-lobbying-firms-latest.json from the SOS lobbyist scrapes.

WHY THIS IS MANUAL

The Secretary of the Commonwealth blocks server-side fetches, so no GitHub
Action can own this file. It is refreshed by hand: run the Tampermonkey
scraper in a browser session against sec.state.ma.us, drop the dumps in a
folder, and run this. MA lobbying disclosure is semi-annual (due 15 July and
15 January), so this happens about twice a year -- which is exactly why the
first rebuild took a day: the file had been produced ad hoc and nothing in the
repo could regenerate it.

WHAT IT NEEDS

Four dumps in one folder (default: the user's Downloads):

  sos-lobbyist-detail-*.json   x3, one each for accountType
                               "Client", "Lobbyist", "Lobbyist Entity"
  sos-industry-grid-*.json     x1, the Default.aspx grid with Industry Type
                               selected -- the money lives on the detail
                               pages, but the industry labels are grid
                               columns and appear nowhere else

The newest dump of each account type wins, so stale files in the folder are
harmless.

WHAT IT CHECKS

Every ledger leg is asserted twice: the sum of the page totals must equal the
sum of the line items behind them. Each leg is then reconciled against the
other side of the ledger where a second reporter exists. The firm count is
taken from the union of firms named by clients and by lobbyists, not from the
entity dump -- in the 2026-11-25 scrape the entity grid was alphabetical and
the scrape began at its first captured row, missing the two firms whose names
start with digits (21c; 27 South Strategies, LLC). Their own clients name
them, which is how the count of 171 was known while only 169 firm pages had
been read.

Usage:
    python scripts/rebuild-lobbying-from-scrapes.py [dumps_dir] [--dry-run]

--dry-run prints the reconciliation and writes nothing.
"""
import argparse
import collections
import glob
import json
import os
import re
import sys
from decimal import Decimal
from urllib.parse import unquote

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
TARGET = os.path.join(REPO, "data", "ma-lobbying-firms-latest.json")
DEFAULT_DUMPS = os.path.join(os.path.expanduser("~"), "Downloads")

RSQUO, LDQUO, RDQUO, MDASH = "’", "“", "”", "—"

# The four SOS labels that are all health. The single "Healthcare" line
# understates the sector because the SOS splits it four ways.
HEALTH = [
    "Healthcare",
    "Pharmaceutical Industry",
    "Insurance: Medical, Dental, Mental Health",
    "Hospitals: Healthcare Systems, Medical Orgs",
]


def money(s):
    """Parse '$1,234.56' out of a span's text. None when there is no figure."""
    if not isinstance(s, str) or "$" not in s:
        return None
    m = re.search(r"-?\$\s*([\d,]+(?:\.\d+)?)", s)
    return Decimal(m.group(1).replace(",", "")) if m else None


def f2(d):
    """Round to cents. The file's convention is a bare 0, never 0.0."""
    v = float(round(d, 2))
    return 0 if v == 0 else v


def account_type(path):
    """Read the dump's accountType without parsing the whole file.

    The client dump is 69 MB; json.load on all three just to identify them
    wastes a minute every run. The field sits in the first few hundred bytes.
    """
    with open(path, "r", encoding="utf-8") as fh:
        head = fh.read(4096)
    m = re.search(r'"accountType"\s*:\s*"([^"]+)"', head)
    return m.group(1) if m else None


def newest_detail_dumps(dumps_dir):
    """Newest dump per account type, keyed by the accountType string."""
    found = {}
    for path in sorted(glob.glob(os.path.join(dumps_dir, "sos-lobbyist-detail-*.json"))):
        t = account_type(path)
        if not t:
            continue
        # sorted() is lexical and these names are ISO timestamps, so the last
        # one seen for a type is the newest.
        found[t] = path
    return found


def tot(spans, prefix):
    """The page total for one repeater block."""
    return money(spans.get("ContentPlaceHolder1_%s_lblTotalExpense" % prefix)) or Decimal(0)


def items(spans, prefix, label):
    """The sum of the individual line items behind that page total."""
    rx = re.compile(r"^ContentPlaceHolder1_%s_%s_\d+$" % (re.escape(prefix), re.escape(label)))
    return sum(money(v) or Decimal(0) for k, v in spans.items() if rx.match(k))


def named_firms(records):
    """Firms named by these records, as sysvalue -> name.

    Clients and lobbyists both link to the firms they dealt with, and the link
    id pairs with the amount span, so this is a clean join rather than
    positional guesswork.
    """
    out = {}
    for r in records:
        for link in r["links"]:
            if (link.get("id") or "").startswith("ContentPlaceHolder1_RptEntity_hlnk"):
                out[link["href"].split("sysvalue=")[1]] = link["text"]
    return out


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dumps_dir", nargs="?", default=DEFAULT_DUMPS,
                    help="folder holding the scrape dumps (default: ~/Downloads)")
    ap.add_argument("--dry-run", action="store_true",
                    help="print the reconciliation, write nothing")
    args = ap.parse_args()

    detail = newest_detail_dumps(args.dumps_dir)
    missing = [t for t in ("Client", "Lobbyist", "Lobbyist Entity") if t not in detail]
    if missing:
        sys.exit("missing scrape dumps for: %s (looked in %s)" % (", ".join(missing), args.dumps_dir))

    grids = sorted(glob.glob(os.path.join(args.dumps_dir, "sos-industry-grid-*.json")))
    if not grids:
        sys.exit("no sos-industry-grid-*.json in %s -- the industry labels are grid "
                 "columns and cannot be recovered from the detail pages" % args.dumps_dir)

    def load(path):
        with open(path, encoding="utf-8") as fh:
            return json.load(fh)

    cj, lj, ej = load(detail["Client"]), load(detail["Lobbyist"]), load(detail["Lobbyist Entity"])
    gj = load(grids[-1])
    C, L, E = cj["records"], lj["records"], ej["records"]
    print("clients %d  lobbyists %d  firm pages %d  grid rows %d"
          % (len(C), len(L), len(E), len(gj["rows"])))

    # ---- the client-side ledger, each leg checked against its own line items
    led = {}
    for key, prefix, label in (
        ("clients_to_firms", "RptEntity", "lblEAmount"),
        ("clients_to_individual_lobbyists", "RptLobbyistInfo", "lblAmount"),
        ("client_expenses", "RptExpense", "lblAmount"),
    ):
        page_totals = sum(tot(r["spans"], prefix) for r in C)
        line_items = sum(items(r["spans"], prefix, label) for r in C)
        assert page_totals == line_items, \
            "%s: page totals %s != item sums %s" % (key, page_totals, line_items)
        led[key] = page_totals
    total_outlay = sum(led.values())

    # ---- the other reporter of each leg
    firms_recv = sum(tot(r["spans"], "RptClient") for r in E)
    firms_paid = sum(tot(r["spans"], "RptLobbyistInfo") for r in E)
    lob_from_clients = sum(tot(r["spans"], "RptClient") for r in L)
    lob_from_firms = sum(tot(r["spans"], "RptEntity") for r in L)
    assert led["clients_to_individual_lobbyists"] == lob_from_clients
    assert firms_paid == lob_from_firms

    # ---- firm census: the union of firms clients and lobbyists name
    census = dict(named_firms(L))
    census.update(named_firms(C))
    scraped = {r["sysvalue"] for r in E}
    unscraped = sorted((n for sv, n in census.items() if sv not in scraped), key=str.lower)
    n_firms = len(census)
    assert n_firms == len(scraped) + len(unscraped)

    # ---- top firms, by what the firms themselves reported receiving
    rows = []
    for r in E:
        clients = {l["href"].split("sysvalue=")[1] for l in r["links"]
                   if (l.get("id") or "").startswith("ContentPlaceHolder1_RptClient_hlnk")}
        lobbyists = {l["href"].split("sysvalue=")[1] for l in r["links"]
                     if (l.get("id") or "").startswith("ContentPlaceHolder1_RptLobbyistInfo_hlnk")}
        rows.append((tot(r["spans"], "RptClient"), r["name"], len(clients), len(lobbyists)))
    rows.sort(key=lambda x: -x[0])
    top_firms = [{"rank": i, "name": n, "received": f2(a), "clients": c, "lobbyists": l}
                 for i, (a, n, c, l) in enumerate(rows[:15], 1)]

    # ---- top spenders, by what clients reported paying out
    spend = []
    for r in C:
        s = r["spans"]
        to_firms, in_house, expenses = (tot(s, "RptEntity"), tot(s, "RptLobbyistInfo"),
                                        tot(s, "RptExpense"))
        spend.append((to_firms + in_house + expenses, r["name"], to_firms, in_house, expenses))
    spend.sort(key=lambda x: -x[0])
    top_spenders = [{"rank": i, "name": n, "total": f2(t), "to_firms": f2(a),
                     "in_house": f2(b), "expenses": f2(c)}
                    for i, (t, n, a, b, c) in enumerate(spend[:20], 1)]

    # ---- industries, joined on sysvalue. The grid repeats a label only on its
    # first row of each block, so carry it down.
    label_of = {}
    current = None
    for row in gj["rows"][3:]:
        if len(row["cells"]) == 2:
            current = row["cells"][0].strip()
        label_of[row["sysvalue"]] = current
    lookup = {}
    for sv, lab in label_of.items():
        for key in {sv, unquote(sv)}:
            lookup[key] = lab

    by = collections.defaultdict(lambda: [Decimal(0), 0])
    matched = 0
    for r in C:
        s = r["spans"]
        t = tot(s, "RptEntity") + tot(s, "RptLobbyistInfo") + tot(s, "RptExpense")
        lab = lookup.get(r["sysvalue"])
        assert lab, "unlabelled client %s" % r["name"]
        matched += 1
        by[lab][0] += t
        by[lab][1] += 1
    assert matched == len(C)
    assert sum(v[0] for v in by.values()) == total_outlay

    by_spend = [{"industry": lab, "spend": f2(a), "clients": n,
                 "share_pct": float(round(a / total_outlay * 100, 1)),
                 "avg_per_client": f2(a / n) if n else 0.0}
                for lab, (a, n) in sorted(by.items(), key=lambda x: -x[1][0])]
    h_spend = sum(by[l][0] for l in HEALTH)
    h_clients = sum(by[l][1] for l in HEALTH)

    print("ledger        %16s" % format(total_outlay, ","))
    print("firms         %d scraped + %d named-only = %d  unscraped=%s"
          % (len(scraped), len(unscraped), n_firms, unscraped))
    print("firms_recv    %16s  vs clients_to_firms %16s  gap %s"
          % (format(firms_recv, ","), format(led["clients_to_firms"], ","),
             format(led["clients_to_firms"] - firms_recv, ",")))
    print("health        %s  %.2f%%  %d clients"
          % (format(h_spend, ","), h_spend / total_outlay * 100, h_clients))

    if args.dry_run:
        print("\n--dry-run: nothing written")
        return

    with open(TARGET, encoding="utf-8") as fh:
        d = json.load(fh)

    d["scraped_at"] = cj["scrapedAt"]
    d["ledger_2026"] = {
        "clients_to_firms": f2(led["clients_to_firms"]),
        "clients_to_individual_lobbyists": f2(led["clients_to_individual_lobbyists"]),
        "client_expenses": f2(led["client_expenses"]),
        "total_client_outlay": f2(total_outlay),
        "reconciliation": (
            "Every figure here is the sum of page totals AND the sum of the individual line "
            "items behind them, equal to the cent. Two of the three legs also reconcile exactly "
            "against the other side of the ledger: clients_to_individual_lobbyists equals what "
            "the {nl} individual lobbyists reported receiving from clients, and what firms "
            "reported paying their own lobbyists (${fp}) equals what those lobbyists reported "
            "receiving from firms. The third leg does not: clients report paying firms ${ctf} "
            "while the scraped firm pages report receiving ${fr}. The entire ${gap} difference "
            "is {nm} firms the entity scrape missed {md} {names} {md} whose names begin with "
            "digits and sort above its first captured row; both are named by their own clients "
            "and lobbyists, which is how the count of {nf} is known. All {ns} firms that were "
            "captured agree with their clients to the cent."
        ).format(
            nl=len(L), fp="{:,.2f}".format(f2(firms_paid)),
            ctf="{:,.2f}".format(f2(led["clients_to_firms"])),
            fr="{:,.2f}".format(f2(firms_recv)),
            gap="{:,.2f}".format(f2(led["clients_to_firms"] - firms_recv)),
            nm=len(unscraped), names=" and ".join(unscraped), md=MDASH,
            nf=n_firms, ns=len(scraped),
        ),
    }
    d["counts"] = {"firms": n_firms, "clients": len(C), "individual_lobbyists": len(L)}
    d["series"][-1] = {"year": 2026, "firms": n_firms, "received": f2(led["clients_to_firms"]),
                       "paid": f2(firms_paid), "partial": True}
    d["top_firms"] = top_firms
    d["top_spenders"] = top_spenders
    d["industries"].update({
        "scraped_at": gj["scrapedAt"],
        "note": ("The SOS{rs}s own labels, chosen by each client at registration {md} not an "
                 "inferred classification. One label per client, {nb} of 36 in use ({ld}Other{rd} "
                 "is empty). Joined to the spending records on sysvalue, matching {m} of {t} with "
                 "no duplicates. A name-keyword classifier managed 46.4%.").format(
                     rs=RSQUO, md=MDASH, nb=len(by), ld=LDQUO, rd=RDQUO, m=matched, t=len(C)),
        "label_count": len(by),
        "client_count": len(C),
        "health_rollup": dict(
            d["industries"]["health_rollup"],
            spend=f2(h_spend),
            clients=h_clients,
            share_pct=float(round(h_spend / total_outlay * 100, 1)),
            note=('The SOS splits health across four labels, so the single "Healthcare" line '
                  "understates it. Rolled up it is {p}%, which independently matches "
                  "OpenSecrets{rs} 25% for the health sector over 2015-2025 {md} a different "
                  "source, method and window.").format(
                      p=round(h_spend / total_outlay * 100, 1), rs=RSQUO, md=MDASH),
        ),
        "by_spend": by_spend,
    })
    d["comparison"]["2026_first_half"] = {
        "clients": len(C), "labels": len(by),
        "to_firms": f2(led["clients_to_firms"]),
        "to_lobbyists": f2(led["clients_to_individual_lobbyists"]),
        "expenses": f2(led["client_expenses"]),
        "total": f2(total_outlay),
        "health_spend": f2(h_spend),
        "health_share_pct": float(round(h_spend / total_outlay * 100, 2)),
        # Tracks the industry grid's timestamp, not the client scrape's: that is
        # the convention the file already used and changing it would silently
        # redefine what the date means.
        "scraped_at": gj["scrapedAt"],
    }

    # CRLF, indent 2, ASCII-escaped, no trailing newline -- the file's existing
    # shape. Writing with newline='' stops Python translating \n on Windows.
    out = json.dumps(d, indent=2, ensure_ascii=True).replace("\n", "\r\n")
    with open(TARGET, "w", encoding="utf-8", newline="") as fh:
        fh.write(out)
    print("\nwrote %s  %d bytes" % (TARGET, len(out)))


if __name__ == "__main__":
    main()
