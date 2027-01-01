"""Year labels on the two market pages must come from the data arrays, never be typed.

Typed labels broke twice: in July 2026 condo and multi-family got 13 points against
five labels, so the 2018 price showed as current until 2027-01-01; and the January
rollover would have left every chart one year behind its data."""
import re
import sys
from pathlib import Path

REPO = Path(__file__).resolve().parents[1]
RULES = {
    "ma-housing-dashboard.html": ["const years = d.ma.price.map(", "const last5 = years.slice(-5);",
                                  "co[m] = dpt[g].co[m].slice(", "mf[m] = dpt[g].mf[m].slice("],
    "haverhill-market-report.html": ["var Y = sf.price.map("],
}
TYPED = [r"categories:\s*\[\s*['\"]?'?\d\d", r"\b(?:years5?|last5|Y)\s*=\s*\[", r"price\[1\d\]\s*/",
         r"<(?:h3|(?:p|div) class=\"(?:ct|cl|sec-d|hero-sub)\")[^>]*>[^<]*(?:20\d\d[–→]20\d\d|\b1\d[- ][Yy]ear)"]

fails = []
# The same April rule in both languages, and every sales feed using it.
for f, needle in (("update-mls-figures.py", "YEAR = sales_year(TODAY)"), ("update-nh-figures.py", "sales_year(TODAY)"),
                  ("update-town-profiles.py", "SALES_YEAR = sales_year(TODAY)"),
                  ("update-price-distribution.js", "(TODAY.getUTCMonth() < 3 ? 1 : 0)")):
    if needle not in (REPO / f).read_text(encoding="utf-8"):
        fails.append(f"{f}: no longer holds the new-year column until April")
for page, required in RULES.items():
    html = (REPO / page).read_text(encoding="utf-8")
    fails += [f"{page}: missing {r!r}" for r in required if r not in html]
    for pat in TYPED:
        fails += [f"{page}: typed year near {m.group(0)[:90]!r}" for m in re.finditer(pat, html)
                  if "footer-date" not in m.group(0)]   # placeholder, replaced on load
print("\n".join(fails) or "PASS: year labels on both market pages come from the data")
sys.exit(bool(fails))
