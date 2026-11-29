#!/usr/bin/env python3
"""Generate the client-flow Sankey SVG on pay-to-play-dashboard.html.

The SVG on that page was machine-generated once -- its coordinates carry
thirteen decimal places -- but no generator survived in the repo, so the next
refresh meant reverse-engineering the layout from the committed markup before
a single number could move. That is this file. The model below was recovered
from the committed SVG and proved by reproducing it byte-for-byte from the
September figures before being used on the November ones.

Geometry, all of it load-bearing:

  the left bar is 382px tall and the three node-column segments share it,
  separated by 7px gaps, so the usable height is 382 - 2*7 = 368
  the ribbon left edges use 3.15px gaps instead, which is why they do not line
  up with the node tops
  stage-two heights scale against the firm segment's height, not the total
  a label sits at its segment's centre minus 4, its value at centre plus 15,
  and a third line at centre plus 31

Usage:
    python scripts/lobbying-flow-svg.py --from-data      # read the live JSON
    python scripts/lobbying-flow-svg.py TOTAL FIRMS INHOUSE EXPENSES PAID

Writes the SVG to stdout as UTF-8. Redirect it to a file rather than piping
through the shell on Windows, which will translate the newlines and mangle the
curly quotes.
"""
import argparse
import io
import json
import os
import sys

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(REPO, "data", "ma-lobbying-firms-latest.json")

Y0 = 56
H = 382.0          # left bar height
GAP_NODE = 7.0     # gap between node-column segments (x=232)
GAP_RIB = 3.15     # gap between ribbon left edges (x=36)
X_L, X_N, X_N2, X_R = 36, 232, 252, 560
CX1 = (X_L + X_N) / 2
CX2 = (X_N2 + X_R) / 2


def n(v):
    return str(v)


def millions(v):
    return "$%sM" % round(v / 1e6, 1)


def dollars(v):
    return "$%s" % format(int(round(v)), ",")


def band(x0, cx, x1, ltop, lh, rtop, rh, fill, opacity, title):
    lbot, rbot = ltop + lh, rtop + rh
    d = "M%s,%s C%s,%s %s,%s %s,%s L%s,%s C%s,%s %s,%s %s,%s Z" % (
        x0, n(ltop), n(cx), n(ltop), n(cx), n(rtop), x1, n(rtop),
        x1, n(rbot), n(cx), n(rbot), n(cx), n(lbot), x0, n(lbot))
    return ('<g class="f">\n<path d="%s" fill="%s" fill-opacity="%s"/>\n'
            '<rect x="%s" y="%s" width="20" height="%s" rx="3" fill="%s"/>\n'
            '<title>%s</title>\n</g>' % (d, fill, opacity, x1, n(rtop), n(rh), fill, title))


def build(total, firms, inhouse, expenses, paid):
    retained = firms - paid
    usable = H - 2 * GAP_NODE
    h_f = usable * (firms / total)
    h_i = usable * (inhouse / total)
    h_e = usable * (expenses / total)

    # node column tops (x=232), 7px gaps
    nf, ni, ne = Y0, Y0 + h_f + GAP_NODE, Y0 + h_f + GAP_NODE + h_i + GAP_NODE
    # ribbon left-edge tops (x=36), 3.15px gaps
    rf, ri, re = Y0, Y0 + h_f + GAP_RIB, Y0 + h_f + GAP_RIB + h_i + GAP_RIB

    h_p = h_f * (paid / firms)
    h_r = h_f * (retained / firms)
    tp, tr = Y0, Y0 + h_p + GAP_NODE

    pf = lambda v, t: "%s%%" % round(v / t * 100, 1)
    pi = lambda v, t: "%s%%" % round(v / t * 100)

    aria = ("Of %s in client lobbying spending in the first half of 2026, %s went to lobbying "
            "firms, %s to clients’ own in-house lobbyists and %s to expenses. Of the %s "
            "reaching firms, %s was paid on to individual lobbyists and %s was retained by the "
            "firms.") % (millions(total), millions(firms), millions(inhouse), millions(expenses),
                         millions(firms), millions(paid), millions(retained))

    out = []
    out.append('<svg viewBox="0 0 1000 452" width="100%%" role="img" aria-label="%s">' % aria)
    out.append('<style>.l{paint-order:stroke;stroke:#fff;stroke-width:3.5px;stroke-linejoin:round}'
               '.n{font:600 12.5px ui-sans-serif,system-ui,sans-serif;fill:#1a1a1a}'
               '.v{font:700 13px ui-monospace,monospace;fill:#1a1a1a}'
               '.s{font:11px ui-sans-serif,system-ui,sans-serif;fill:#7a756e}'
               '.h{font:600 11px ui-sans-serif,system-ui,sans-serif;fill:#9a948c;letter-spacing:.09em}'
               '.hv{font:700 15px ui-monospace,monospace;fill:#0f2942}'
               'g.f{transition:opacity .15s}svg:hover g.f{opacity:.4}svg g.f:hover{opacity:1}</style>')
    out.append('<text class="h" x="16" y="20">ALL CLIENT SPENDING</text>')
    out.append('<text class="hv" x="16" y="40">%s</text>' % millions(total))
    out.append('<text class="h" x="264" y="20">WHICH GOES TO</text>')
    out.append('<text class="h" x="592" y="20">AND ENDS UP</text>')
    out.append('<rect x="16" y="56" width="20" height="382" rx="3" fill="#0f2942"/>')

    out.append(band(X_L, CX1, X_N, rf, h_f, nf, h_f, "#14558F", "0.45",
                    "Lobbying firms: %s — %s of all client spending"
                    % (dollars(firms), pf(firms, total))))
    out.append('<text class="l n" x="262" y="71">Lobbying firms</text>')
    out.append('<text class="l v" x="262" y="89">%s<tspan class="s">  %s</tspan></text>'
               % (millions(firms), pi(firms, total)))

    out.append(band(X_L, CX1, X_N, ri, h_i, ni, h_i, "#1a7a4c", "0.45",
                    "Clients’ own in-house lobbyists: %s — %s of all client spending"
                    % (dollars(inhouse), pf(inhouse, total))))
    out.append('<text class="l n" x="262" y="%s">Clients’ own in-house lobbyists</text>' % n(ni + 15))
    out.append('<text class="l v" x="262" y="%s">%s<tspan class="s">  %s</tspan></text>'
               % (n(ni + 33), millions(inhouse), pi(inhouse, total)))

    out.append(band(X_L, CX1, X_N, re, h_e, ne, h_e, "#B07C20", "0.45",
                    "Client expenses: %s — %s of all client spending"
                    % (dollars(expenses), pf(expenses, total))))
    out.append('<text class="l n" x="262" y="%s">Client expenses</text>' % n(ne + 15))
    out.append('<text class="l v" x="262" y="%s">%s<tspan class="s">  %s</tspan></text>'
               % (n(ne + 33), millions(expenses), pi(expenses, total)))

    out.append(band(X_N2, CX2, X_R, tp, h_p, tp, h_p, "#14558F", "0.45",
                    "Paid on to individual lobbyists: %s — %s of the %s that reached lobbying firms"
                    % (dollars(paid), pf(paid, firms), millions(firms))))
    cp = tp + h_p / 2
    out.append('<text class="l n" x="590" y="%s">Paid on to individual lobbyists</text>' % n(cp - 4))
    out.append('<text class="l v" x="590" y="%s">%s<tspan class="s">  %s of the firm flow</tspan></text>'
               % (n(cp + 15), millions(paid), pi(paid, firms)))

    out.append(band(X_N2, CX2, X_R, tr, h_r, tr, h_r, "#A81733", "0.6",
                    "Retained by the firms: %s — %s of the %s that reached lobbying firms"
                    % (dollars(retained), pf(retained, firms), millions(firms))))
    cr = tr + h_r / 2
    out.append('<text class="l n" x="590" y="%s">Retained by the firms</text>' % n(cr - 4))
    out.append('<text class="l v" x="590" y="%s">%s<tspan class="s">  %s of the firm flow</tspan></text>'
               % (n(cr + 15), millions(retained), pi(retained, firms)))
    out.append('<text class="l s" x="590" y="%s">partner draw, overhead, profit</text>' % n(cr + 31))
    out.append('</svg>')
    return "\n".join(out)


def main():
    ap = argparse.ArgumentParser(description=__doc__,
                                 formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--from-data", action="store_true",
                    help="take the five figures from data/ma-lobbying-firms-latest.json")
    ap.add_argument("figures", nargs="*", type=float,
                    help="TOTAL FIRMS INHOUSE EXPENSES PAID")
    args = ap.parse_args()

    if args.from_data:
        with open(DATA, encoding="utf-8") as fh:
            d = json.load(fh)
        led = d["ledger_2026"]
        total = led["total_client_outlay"]
        firms = led["clients_to_firms"]
        inhouse = led["clients_to_individual_lobbyists"]
        expenses = led["client_expenses"]
        # What firms paid on to their own lobbyists: the second stage of the
        # diagram. The file records it as the latest series entry's "paid".
        paid = d["series"][-1]["paid"]
    elif len(args.figures) == 5:
        total, firms, inhouse, expenses, paid = args.figures
    else:
        sys.exit("give --from-data or five figures: TOTAL FIRMS INHOUSE EXPENSES PAID")

    svg = build(total, firms, inhouse, expenses, paid)
    # Write bytes: Python on Windows otherwise turns \n into \r\n and mangles
    # the curly quotes in the aria-label, and the diff against the page becomes
    # unreadable noise.
    with io.open(sys.stdout.fileno(), "wb", closefd=False) as raw:
        raw.write(svg.encode("utf-8"))


if __name__ == "__main__":
    main()
