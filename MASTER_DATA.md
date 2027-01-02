# Massachusetts Data Hub — Master Data Reference

> **Last Reviewed:** September 26, 2026
> **Maintainer:** Duncan Burns
> **Purpose:** Reference for hand-verified data points used across dashboards

---

## 📋 How to Use This File

When starting a new Claude chat, say:
> "See MASTER_DATA.md in my Massachusetts-Data-Hub repo for all verified figures."

Every entry includes: **figure → source → source URL → date verified → which dashboard uses it**

### ⚠️ This file is NOT the source of truth for API-fed figures

Anything a workflow refreshes on a schedule is authoritative in `data/*.json`, not here.
This file is a hand-kept reference and **will drift** between reviews. Where a row is
marked 🔄 below, read the JSON instead — that is what the dashboards actually render.

| Feed | Source of truth | Refresh |
|------|----------------|---------|
| MLS PIN housing (MA/Essex/Boston/Newburyport) | `data/mls-history.json` + live T12M in the dashboards | daily |
| NH PrimeMLS | `data/nh-figures.json` | daily |
| Census ACS | `data/census-latest.json` | monthly (20th) |
| BLS employment | `data/employment-latest.json` | monthly |
| CBP encounters | `data/cbp-encounters-latest.json` | monthly (25th) |
| IRS SOI migration | `data/irs-soi-migration-latest.json` | monthly (1st) |
| CPI / cumulative inflation | `cpi_update_status.txt` | monthly |

For everything else — the hand-verified policy, fiscal and study figures — change it here
FIRST, then update the relevant dashboard.

---

## 🛂 Immigration

### National — Border Encounters (CBP)

| Fiscal Year | SWB Encounters | Source | How it is held up |
|-------------|---------------|--------|----------|
| FY2017 | 415,517 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2018 | 521,090 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2019 | 977,509 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2020 | 458,088 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2021 | 1,734,686 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2022 | 2,378,944 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2023 | 2,475,669 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2024 | 2,136,800 | CBP | 🔒 closed federal fiscal year. These are OHSS total encounters (Border Patrol plus ports of entry); OHSS stopped publishing the ports-of-entry component after FY2024, so this series is complete and cannot be extended or revised. The Border Patrol-only series that does continue is written by update-cbp-encounters.py. |
| FY2025 (full year) | 237,538 | CBP (USBP only) | 🔄 guarded by `scripts/check-consistency.py`, which compares this row with `data/cbp-encounters-latest.json` every run. The FEED is written by `update-cbp-encounters.py`; that script writes immigration-dashboard.html and the feed and never touches this file, so until 2026-11-22 this mark claimed a write that does not happen. The row is hand-copied and machine-compared, which is why it cannot drift — but not because anything writes it. |
| FY2026 (full year) | 98,705 | CBP (USBP only) | 🔄 guarded by `scripts/check-consistency.py`, which compares this row with `data/cbp-encounters-latest.json` every run. The FEED is written by `update-cbp-encounters.py`; that script writes immigration-dashboard.html and the feed and never touches this file, so until 2026-11-22 this mark claimed a write that does not happen. The row is hand-copied and machine-compared, which is why it cannot drift — but not because anything writes it. |
| FY2027 (thru Oct 2026) | 8,288 | CBP (USBP only) | 🔄 partial year, not checked by check-consistency.py: see `data/cbp-encounters-latest.json` |

- **FY2025 pace:** Lowest since 1970
- **FY2021-24 total:** ~10.8M nationwide encounters
- **Source URL:** https://www.cbp.gov/newsroom/stats/southwest-land-border-encounters

> **⚠️ Methodology break at FY2025 — do not compare across it.**
> FY2017–FY2024 are **total** SWB encounters (Border Patrol + Office of Field Operations
> ports of entry), from OHSS/KHSM. CBP stopped publishing the OFO port-of-entry component
> for FY2025+, so FY2025 through FY2027 above are **Border Patrol only** and are therefore not
> like-for-like with the years above them. The immigration dashboard's total series
> deliberately ends at FY2024 for this reason.
> Live figures: `data/cbp-encounters-latest.json` (🔄 refreshed monthly on the 25th).

### National — Net International Migration (Census)

| Year | NIM (persons) | Source | How it is held up |
|------|--------------|--------|----------|
| 2020 | 19,889 | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| 2021 | 376,010 | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| 2022 | 1,672,104 | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| 2023 | 2,264,060 | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| 2024 | 2,734,459 | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| 2025 | 1,256,385 | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| **2026** | **-28,344** | Census Vintage 2026 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |

Read from `NST-EST2026-ALLDATA.csv`, United States row, `INTERNATIONALMIG2020`
through `INTERNATIONALMIG2026`, retrieved 2026-12-17 — the same file and URL
template `update-domestic-migration.py` already uses.

**2026 is the first NEGATIVE net international migration in the series: -28,344.**
Vintage 2026 left 2020-2024 almost untouched (the largest move is -77 on 2023) and
cut 2025 by 5,817, so the reversal is a real turn and not a restatement artefact.
US population still grew, by 507,881, but on natural increase alone (+536,225).

**Every row of this table used to disagree with the vintage it named.** It read
<!--retired-quote-->818,000 / 1,041,000 / 2,020,000 / 2,358,000 / 2,384,000 / 321,000<!--/retired-quote--> for 2020–25,
plus a 2019 row that Vintage 2025 cannot supply at all, since the series begins
at 2020. The issues audit of 2026-10-04 flagged two of those rows; checking the
file showed all of them were wrong. Those values are now in
`data/retired-figures.json` as `nim-invented-series`, which is what was missing
in October: the table was corrected and two charts kept plotting the old series
for ten more weeks, with nothing able to notice.

Those figures were not invented — they look like an earlier vintage, and <!--retired-quote-->321,000<!--/retired-quote-->
appears elsewhere in this project as a Federal Reserve Bank of San Francisco
estimate on a different basis. That is what made it survive: a real number under
the wrong source label reads as plausible on every line, which is harder to
catch than a typo. **Do not mix vintages in one table.** Census revises this
series heavily — 2024 moved from 2,384,000 to 2,734,468, a 15% revision, in one
vintage step.

- **Census methodology revision (Dec 2024):** 69–102% undercount in prior estimates
- **2022-24 revised total:** +6.8M (revised upward)
- **Source URL:** https://www.census.gov/programs-surveys/popest.html

### National — Deportation Math

| Metric | Figure | Source | How it is held up |
|--------|--------|--------|----------|
| Entered (FY2021-24) | ~8M | CBP + Census | ⏳ re-read by 2027-01-31 — CBP plus Census, re-derive |
| Interior removals (Biden admin) | ~600K (~150K/yr) | ICE ERO | ⏳ re-read by 2027-01-31 — ICE ERO annual report |
| Net int'l migration, Obama term | 6,702,811 (924,525/yr) | Census NST-EST2020, United States row, INTERNATIONALMIG2010-2017, downloaded 2026-12-21 | Apr 2010-Jun 2017 only, 7.25 of 8 years; Jan 2009-Mar 2010 is in the 2000s vintage, not published at the reachable national components-of-change paths |
| Net int'l migration, Trump 1.0 term | 2,141,549 (535,387/yr) | Census NST-EST2020 (est. yrs 2018-2020) + NST-EST2026 (est. yr 2021), United States row, downloaded 2026-12-21 | Jul 2017-Jun 2021, full term window; the two vintages abut at 30 Jun 2020 with no gap and no overlap |
| Net int'l migration, Biden term | 7,927,008 (1,981,752/yr) | Census NST-EST2026, United States row, INTERNATIONALMIG2022-2025, verified against the file 2026-12-21 | Jul 2021-Jun 2025, full term window, single vintage. Replaced a derived ~7.4M (10.8M encounters minus 600K removals, which does not subtract to 7.4M) and then a 7,046,633 that used estimate years 2021-24, i.e. Jul 2020-Jun 2024, six months early for the term |
| Net int'l migration, Trump 2.0 to date | -28,344 | Census NST-EST2026, United States row, INTERNATIONALMIG2026, verified 2026-12-21 | Jul 2025-Jun 2026, one year of four; the first net outflow in the series |

### National — Fiscal Impact

| Metric | Figure | Source | How it is held up |
|--------|--------|--------|----------|
| Cato/NASEM cumulative surplus (1994-2023) | $14.5T | Cato White Paper 2025 | 🔒 a published study's finding. Cato White Paper 2025, fixed text. |
| College grad share of surplus | $11.7T (81%) | Cato/NASEM | 🔒 same study, fixed text. |
| Non-college grad share | $2.8T (19%) | Cato/NASEM | 🔒 same study, fixed text. |
| Noncitizen share of surplus | $6.3T | Cato/NASEM | 🔒 same study, fixed text. |
| CBO state/local net cost (2023) | $9.2B | CBO June 2025 | 🔒 CBO June 2025 report, a published document. |
| Undocumented tax contributions (national) | $96.7B | ITEP 2024 | 🔒 ITEP 2024 report, a published document. |
| Incarceration rate vs natives | 44% less likely | Cato/NASEM | 🔒 same study, fixed text. |

- **Key finding:** Legal immigrants net positive at all levels; undocumented net negative at state/local
- **Cato caveat:** Paper does NOT separate legal from illegal; counts US-born children as "US-born"

### Massachusetts — Immigration Costs

| Category | Annual Cost | Source | How it is held up |
|----------|------------|--------|----------|
| Total annual immigration cost | ~$2.35B | Multiple state sources | ⏳ re-read by 2027-01-31 — a compilation of several state sources; re-derive from each |
| Illegal-only cost estimate | $800M–$1.5B | CIS/FAIR/state data | ⏳ re-read by 2027-01-31 — an estimate range from advocacy sources on both sides; re-derive |
| Undocumented tax contributions (MA) | ~$1.4B total ($446M state/local) | ITEP | 🔒 ITEP, a published document. |
| Immigrant-vendor payments file (28 vendors, 8,883 payments) | $228.6M total; **$46.8M (20.5%)** identifiable immigrant/refugee or shelter programs | Computed from `data/payments.json` (tiers 0+1) | ⏳ re-read by 2027-01-31 — superseded in substance by shelter-immigrant-spending.html, which classifies by appropriation; this row describes the older vendor-name file and should be retired or restated |

### Massachusetts — Shelter Crisis

> **Two definitions, one source. Label every figure with the one it uses.**
> **Shelter system** = CTHRU (Comptroller budget-vs-actual, Socrata `kv7m-35wn`, field
> `total_expenses`) summed over EA shelter 7004-0101, HomeBASE 7004-0108, shelter workforce
> 7004-0109, family shelter diversion 7004-0110 (new FY27), and the shelter and immigrant
> reserves 1599-0514, 1599-1213, 1599-2625, 1599-0122, 1599-0924, 1599-0925. **EA line** = 7004-0101 alone.
> Neither includes trust fund 7004-4778, which CTHRU budget-vs-actual does not carry.
> Query: https://cthru.data.socrata.com/resource/kv7m-35wn.json (rows updated 2026-12-08).
> **1599-0924 (Immigration and Refugee Reserve) was missing until 2026-12-13.** It spent
> $3.27M in FY23 and $36.79M in FY24, so FY23 read $343.55M (now $346.82M) and FY24 read
> $803.74M (now $840.53M). FY22, FY25 and FY26 do not change. Added to `SHELTER_SYSTEM` in
> `update-immigrant-spending.py`, so every year carries it.

| Metric | Figure | Source | How it is held up |
|--------|--------|--------|----------|
| Shelter system, FY2022 actual | $228.53M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY2023 actual | $346.82M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY2024 actual | $840.53M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY2025 actual | $1,042.45M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY2026 actual | $360.92M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY2027 to date | $137.05M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY24 + FY25 | $1.88B ($1,882.97M, derived) | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY22–FY25 | $2.46B ($2,458.32M, derived) | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| Shelter system, FY22–FY26 | $2.82B ($2,819.25M, derived) | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| EA line 7004-0101, actual | FY22 $202.56M · FY23 $274.38M · FY24 $643.25M · FY25 $326.07M · FY26 $259.54M · FY27 YTD $73.51M | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| HomeBASE 7004-0108, actual | FY22 $25.97M · FY23 $49.41M · FY24 $37.22M · FY25 $57.32M · FY26 $57.29M · FY27 YTD $62.88M — CTHRU transfer_in into 7004-0108 is $2,575 in FY2026, not a material top-up | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| HomeBASE growth, FY22 → FY26 | +121% (derived, $25.97M → $57.29M) | CTHRU kv7m-35wn | 🔄 written by `update-immigrant-spending.py` |
| EOHLC all-in FY2026 (shelter $286.8M + exits incl. HomeBASE $153.7M) | $440.5M, incl. $83.0M from trust fund 7004-4778 not in CTHRU | A&F/EOHLC biweekly EA report, 8 Sep 2026 (SD.4220) | ⏳ re-read by 2027-01-31 — the next EOHLC all-in report |
| FY2026 **projected** — budget documents, NOT a CTHRU actual | EA 7004-0101 $276,421,903 · HomeBASE $91,386,678. **Do not publish either as spending.** CTHRU actuals for FY2026 are EA $259.54M and HomeBASE $57.29M; see the rows above, which a script writes. The HomeBASE projection exceeds its $57,322,001 appropriation by $34,064,677, and that difference was once published as a transfer into the account. CTHRU's `transfer_in` for 7004-0108 in FY2026 is $2,575. | budget.digital.mass.gov FY27 line-item data | 🔒 the FY27 budget documents' FY2026 projected column. A published document for a year that has since closed. Kept, clearly labelled, because mistaking this projection for a CTHRU actual is exactly what produced the wrong HomeBASE figure. |
| FY2027 GAA | EA 7004-0101 $259,900,648 · HomeBASE 7004-0108 $82,322,001 · 7004-0110 $5,000,000 | budget.digital.mass.gov FY27 line-item data | ⏳ re-read by 2027-07-31 — the FY2028 budget documents, when the FY2027 column becomes final |
| EA caseload, 10 Dec 2026 | 1,428 families in shelter + 42 in priority support sites | Biweekly EA report to House and Senate Ways and Means, memo dated 14 Dec 2026, data as of 10 Dec 2026 (SD.4432), malegislature.gov/Bills/194/SD4432.pdf | ⏳ re-read by 2027-01-31 — the newest biweekly EA report. Read 2026-12-26: SD4422 through SD4442, the highest number on malegislature.gov, were downloaded and text-searched, which found two new EA reports, SD.4431 (data as of 25 Nov 2026: 1,455 + 42) and SD.4432. SD4441 was not available and SD4430 has no text layer. The 42 is from the caseload note, the same place earlier figures were read; a separate line in SD.4432 says 47, and the report does not explain the difference. It replaces 1,467 + 44 as of 12 Nov 2026 (SD.4381). |
| EA caseload, 25 Jul 2024 | 7,367 families in shelters, hotels or motels (Appendix A total) + 340 in overflow | Biweekly EA report, 29 Jul 2024 (SD.3359), malegislature.gov/Bills/193/SD3359.pdf | 🔒 a dated snapshot from the biweekly EA report SD.3359. The report for that date will not be reissued. |
| Caseload change, Jul 2024 to Dec 2026 | -81% (7,367 to 1,428, derived) | SD.3359, SD.4432 | ⏳ re-read by 2027-01-31 — derived from the two caseload rows. It was -80% (7,367 to 1,467) at 12 Nov 2026. |
| Cost per family per week, current | $1,285 (average shelter provider rates, FY27 contracts, effective 1 Nov 2026) | EA report SD.4432, unchanged from SD.4381 | ⏳ re-read by 2027-01-31 — the next biweekly EA report. It was <!--retired-quote-->$1,241<!--/retired-quote--> in SD.4288, before the 1 Nov 2026 rate change. |
| Cost per family per week | $3,496 | State Auditor | ⏳ re-read by 2027-02-28 — the State Auditor's next shelter review |
| $100K fee per shelter family | Proposed | Legislature | 🔒 a filed legislative proposal, not a measurement. |

- **HomeBASE spending is reported.** The 8 Sep 2026 EA report carries FY26 "exits" spending ($153.7M), a category that includes HomeBASE; CTHRU carries 7004-0108.
- **A migrant count was published once, and is not current.** The biweekly EA report of 29 Jul 2024 (SD.3359, malegislature.gov/Bills/193/SD3359.pdf) counted **3,720 families "who entered as migrants, refugees, or asylum seekers"**, an estimate as of 25 Jul 2024. The current reports (SD.4220, SD.4288, SD.4381) no longer carry it, so there is no current official figure. Do not apply the 2024 count to today's caseload. (Corrected 2026-12-13: this line said no official migrant share had ever been published.)
- **The immigration dashboard's $1.88B FY25 estimate** = emergency shelter $1.06B + wraparound $150M + modelled CIS K-12 $575M + healthcare $95M. Its shelter part covers every family in emergency shelter, so it is not a count of people here unlawfully. CTHRU's FY25 shelter-system actual is $1.04B, not $1.06B.

### Massachusetts — H-1B Workers

| Year | H-1B Workers (MA) | Source | How it is held up |
|------|--------------------|--------|----------|
| Peak | 21,834 | USCIS | ⏳ re-read by 2027-01-31 — USCIS parole and humanitarian data |
| Current | ~7,550 | USCIS | ⏳ re-read by 2027-01-31 — USCIS parole and humanitarian data |

### Massachusetts — Concentration Cities

🔄 Live values: `data/census-latest.json` (ACS 5-year, vintage 2024, refreshed monthly on the 20th).
The figures below are that file's current contents; the Feb 2026 column showed an older ACS vintage.

| City | Foreign-Born % | Source | How it is held up |
|------|---------------|--------|----------|
| Chelsea | 46% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Everett | 46% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Lawrence | 45% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Revere | 44% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Malden | 41% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Lynn | 37% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Brockton | 34% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Framingham / Quincy | 33% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Lowell | 30% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Boston | 28% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Waltham | 26% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Worcester | 25% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Methuen / Somerville | 24% | ACS 2024 (5-yr) | 🔄 Jul 2026 |
| Springfield | 10% | ACS 2024 (5-yr) | 🔄 Jul 2026 |

- **60-mile radius of Beacon Hill** — inner-ring cities bearing disproportionate burden
- **Lawrence multilingual population:** 78.1%
- **Chelsea multilingual population:** 70.6%
- **Everett:** 63.4% · **Revere:** 56.3% · **Lynn:** 53.5% · **Malden:** 50.9%
- **MA median household income:** $103,960 (ACS 2024 5-yr)

### Massachusetts — Population & Migration

| Metric | Figure | Source | How it is held up |
|--------|--------|--------|----------|
| IRS returns lost (cumulative 2011–2024) | 203,477 | IRS SOI | ⏳ re-read by 2027-11-30 — IRS SOI is annual with a roughly two-year lag, so the next release extends this window to 2024-25. NOT feed-backed and the glyph here was wrong until 2026-11-22: `data/irs-soi-migration-latest.json` holds ONE year (2023-24), so a 2011–2024 cumulative total is accumulated by hand across thirteen releases and no check can see it. |
| AGI lost (cumulative 2011–2024) | $28.4B | IRS SOI | ⏳ re-read by 2027-11-30 — IRS SOI is annual with a roughly two-year lag, so the next release extends this window to 2024-25. NOT feed-backed and the glyph here was wrong until 2026-11-22: `data/irs-soi-migration-latest.json` holds ONE year (2023-24), so a 2011–2024 cumulative total is accumulated by hand across thirteen releases and no check can see it. |
| Net outflow, latest year (2023-24) | 18,758 returns — **includes moves abroad** | IRS SOI | 🔄 the FEED is written by `update-irs-soi-migration.py`; this row is hand-copied from it and compared with `data/irs-soi-migration-latest.json` by `scripts/check-consistency.py` every run. That script names MASTER_DATA.md only in a notice telling a human to update it, so it has never written this file. |

The 18,758 is outflow 100,573 against inflow 81,815 (returns, 2023-24; data/irs-soi-migration-latest.json), and both totals include the foreign category. It is therefore NOT comparable with a domestic-only net migration count, which is a smaller number. Say which one a card means before putting the two near each other. This is the trap the immigration dashboard sits next to: its 2023-24 and 2024-25 rows are Census Vintage 2025 components of change, counted in **people**, and look newer than this feed only because IRS SoI runs about two years behind.

| Metric | Figure | Source | How it is held up |
|--------|--------|--------|----------|
| Net domestic out-migration, 2020-2026 | 229,442 people | US Census Bureau, Population Estimates (NST-EST2026 components of change, released 2026-12-17) | 🔄 the FEED is written by `update-domestic-migration.py`; this row is hand-copied from it and compared with `data/domestic-migration-latest.json` by `scripts/check-consistency.py` every run, so it cannot drift. The same script stamps the immigration page and the tax page Migration tab, and the check also compares the tax page with the feed. It counts people moving between states; the IRS rows count tax returns and include moves abroad, so the two are never added or compared. Neither that script nor update-census-data.py writes this file — the glyph meant "guarded", not "written", and said so to nobody until 2026-11-22. |
| Net domestic out-migration, latest year (July 2025 to July 2026) | 34,452 people | US Census Bureau, Population Estimates (NST-EST2026 components of change, released 2026-12-17) | 🔄 the FEED is written by `update-domestic-migration.py`, which also stamps this figure on the tax page Migration tab; this row is hand-copied from it and compared with `data/domestic-migration-latest.json` by `scripts/check-consistency.py` every run. |
| Net international migration, 2020-2026 | +313,715 people (2025-26: +18,281; 2024-25: +40,888) | US Census Bureau, Population Estimates (NST-EST2026 components of change, released 2026-12-17) | 🔄 the FEED is written by `update-domestic-migration.py`; this row is hand-copied from it and compared with `data/domestic-migration-latest.json` by `scripts/check-consistency.py` every run, so it cannot drift. Neither that script nor update-census-data.py writes this file — the glyph meant "guarded", not "written", and said so to nobody until 2026-11-22. |
| Net migration, domestic plus international, 2020-2026 | +84,273 people | US Census Bureau, Population Estimates (NST-EST2026 components of change, released 2026-12-17) | 🔄 the FEED is written by `update-domestic-migration.py`; this row is hand-copied from it and compared with `data/domestic-migration-latest.json` by `scripts/check-consistency.py` every run, so it cannot drift. Neither that script nor update-census-data.py writes this file — the glyph meant "guarded", not "written", and said so to nobody until 2026-11-22. |
| Natural change (births less deaths), 2020-2026 | +33,949 people | US Census Bureau, Population Estimates (NST-EST2026 components of change, released 2026-12-17) | 🔄 the FEED is written by `update-domestic-migration.py`; this row is hand-copied from it and compared with `data/domestic-migration-latest.json` by `scripts/check-consistency.py` every run, so it cannot drift. Neither that script nor update-census-data.py writes this file — the glyph meant "guarded", not "written", and said so to nobody until 2026-11-22. |
| Population change, 2020-2026 | **-8,556 in 2025-26** — the first annual fall in the series; +107,378 cumulative (July 2026 population 7,140,516, against 7,149,072 a year earlier) | US Census Bureau, Population Estimates (NST-EST2026 components of change, released 2026-12-17) | 🔄 the FEED is written by `update-domestic-migration.py`; this row is hand-copied from it and compared with `data/domestic-migration-latest.json` by `scripts/check-consistency.py` every run, so it cannot drift. Neither that script nor update-census-data.py writes this file — the glyph meant "guarded", not "written", and said so to nobody until 2026-11-22. |
| Net AGI loss, latest year (2023-24) | $3.64B | IRS SOI | 🔄 the FEED is written by `update-irs-soi-migration.py`; this row is hand-copied from it and compared with `data/irs-soi-migration-latest.json` by `scripts/check-consistency.py` every run. That script names MASTER_DATA.md only in a notice telling a human to update it, so it has never written this file. |
| Average AGI per return, leaving vs arriving (2023-24) | $113,057 leaving (11,370,483K / 100,573) vs $94,458 arriving (7,728,054K / 81,815) — a 20% premium, down from 29% in 2022-23 | IRS SOI State-to-State Migration Data, data/irs-soi-migration-latest.json | 🔄 the FEED is written by `update-irs-soi-migration.py`; this row is hand-copied from it and compared with `data/irs-soi-migration-latest.json` by `scripts/check-consistency.py` every run. That script names MASTER_DATA.md only in a notice telling a human to update it, so it has never written this file. |
| Average AGI per PERSON, leaving vs arriving (2023-24) | $77,452 leaving (11,370,483K / 146,806 individuals) vs $66,955 arriving (7,728,054K / 115,422) — 16%, down from 23% in 2022-23. Individuals = filer, spouse and dependents on the return | IRS SOI `stateoutflow2324.csv`, `stateinflow2324.csv`, MA US-and-Foreign totals, read 2026-12-26 | ⏳ re-read by 2027-11-30 — IRS SOI 2024-25 release, expected about November 2027 |
| Income leaving per $1.00 arriving (2023-24) | $1.47 ($11.37B / $7.73B); $1.54 in 2022-23, peak $1.58 in 2020-21 | Same IRS files for 2023-24; `YYZZinmigall.csv` for the earlier years, read 2026-12-26 | ⏳ re-read by 2027-11-30 — IRS SOI 2024-25 release, expected about November 2027 |
| Share of net AGI loss from returns over $200K | 64% in 2023-24 ($2,322M of $3,652M), 70% in 2022-23 ($2,929M of $4,180M). $200K+ is the top bracket published; it cannot be split at $500K. Net returns over $200K: -3,811 | IRS SOI `2324inmigall.csv`, `2223inmigall.csv`, read 2026-12-26 | ⏳ re-read by 2027-11-30 — IRS SOI 2024-25 release, expected about November 2027 |
| MA returns by filing status, TY2023 | 32% joint (1,167,700), 55% single (1,962,380), 10% head of household (376,860) of 3,595,730 | IRS Historic Table 2, `23in55cmcsv.csv`, read 2026-12-26 | ⏳ re-read by 2027-10-31 — tax year 2024 table |
| MA returns of $1M or more | 27,450 in TY2023 ($86.0B AGI), 27,270 in TY2022 ($92.3B) | IRS Historic Table 2, `23in55cmcsv.csv` and `22in55cmcsv.csv`, read 2026-12-26 | ⏳ re-read by 2027-10-31 — tax year 2024 table |
| 2024 US growth from immigration | 84% | Census Vintage 2026, `NST-EST2026-ALLDATA.csv`, US row: NIM 2,734,459 of 3,249,351 total growth, read 2026-12-17. CONFIRMED unchanged by the new vintage | ⏳ re-read by 2027-12-31 — Census Vintage 2027. The comparable 2026 share is **-6%**: NIM turned negative while population still grew on natural increase |
| MA net international migration, 2024 to 2026 | **75,866 → 40,888 → 18,281** — a 76% fall in two years. This row was "Historic decline (2025 proj)" against Vintage 2025; Vintage 2026 measures it rather than projecting it | Census Vintage 2026, `NST-EST2026-ALLDATA.csv`, Massachusetts row, read 2026-12-17 | ⏳ re-read by 2027-12-31 — Census Vintage 2027, due December |
| MA taxes as a share of family income, seven income groups, lowest to top 1% | All state and local taxes 8.2 / 9.2 / 9.6 / 10.0 / 9.1 / 7.9 / 8.9%. Sales and excise plus property 9.2 / 6.3 / 5.6 / 5.7 / 4.9 / 3.5 / 2.1%; income tax -1.0 / 2.8 / 3.9 / 4.2 / 4.2 / 4.3 / 6.8%. The first set is ITEP's two lines added together | ITEP "Who Pays?" 7th Edition (Jan 2024), itep.org/massachusetts-who-pays-7th-edition | 🔒 ITEP 7th Edition, a published document. |

---

## 🏠 Housing & Real Estate

### Massachusetts — Median Prices (Warren Group)

| Region | Median Price | YoY Change | Source | How it is held up |
|--------|-------------|------------|--------|----------|
| Massachusetts | $638,000 | +3.7% | Warren Group | ⏳ re-read by 2027-06-30 — the publisher's next release |
| Greater Boston | $800,000 | +4.2% | Warren Group | ⏳ re-read by 2027-06-30 — the publisher's next release |
| Essex County | $699,000 | +5.1% | Warren Group | ⏳ re-read by 2027-06-30 — the publisher's next release |

- **Source URL:** https://www.thewarrengroup.com/

### Massachusetts — Average Prices (MLS PIN, 5-Year)

🔄 **Source of truth: `data/mls-history.json`** (closed sales per calendar year), regenerated
by `update-mls-figures.py`. The dashboards read that cache directly — do not hand-edit a
price here or there. Values below are the cache as of its 2026-07-17 generation.

| Year | MA Statewide | Essex County | Boston | Newburyport |
|------|-------------|--------------|--------|-------------|
| 2021 | $662,660 | $713,369 | $1,086,945 | $941,914 |
| 2022 | $720,966 | $766,970 | $1,066,003 | $1,077,707 |
| 2023 | $755,209 | $813,741 | $1,082,495 | $1,113,346 |
| 2024 | $809,407 | $870,718 | $1,132,849 | $1,234,212 |
| 2025 | $853,462 | $896,083 | $1,299,708 | $1,325,883 |
| 2026 | $867,449 | $914,302 | $1,289,674 | $1,351,607 |

- **5-Year Growth (2021→2025):** MA +28.8%, Newburyport +40.8%, Essex +25.6%, Boston +19.6%
- **Note:** These are AVERAGES (skewed by luxury); Warren Group MEDIANS used for affordability analysis

#### Live trailing-12-month window (changes daily — do not transcribe)

The dashboards' last column is **not calendar 2026** — it is a rolling trailing-12-month
window rewritten every day. As of **January 02, 2027**: MA $867,449 · Essex $914,302 ·
Boston $1,289,674. Quote it with its as-of date or not at all.

### Massachusetts — Market Indicators

| Metric | Calendar 2025 | Trailing 12mo (as of 2027-01-02) | Source |
|--------|--------------|----------------------------------|--------|
| Avg DOM | 35.6 days | 39 days | MLS PIN 🔄 — written into this file by `update-mls-figures.py`; the row is matched on the metric name and rewritten with the figure it puts on the page. |
| SP/LP Ratio | 101.18% | 100.81% | MLS PIN 🔄 — written into this file by `update-mls-figures.py`; the row is matched on the metric name and rewritten with the figure it puts on the page. |
| Units Sold | 38,870 | 37,809 | MLS PIN 🔄 — written into this file by `update-mls-figures.py`; the row is matched on the metric name and rewritten with the figure it puts on the page. |
| Median Price | $670,000 | $680,000 | MLS PIN 🔄 — written into this file by `update-mls-figures.py`; the row is matched on the metric name and rewritten with the figure it puts on the page. |

> Earlier revisions listed the trailing-12-month figures under a "2025" heading —
> most recently "Units Sold 39,323 ✅ Feb 2026", which is the live window, not the
> calendar year, and not a February figure. They are separated above.

### Haverhill Specific

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| Median household income | $88,326 | Census ACS 5-year 2020-2024, table B19013, Haverhill city | ⏳ re-read by 2027-01-31 — the ACS 2021-2025 5-year, which Census says it is working toward releasing in January 2027 (statement of 2026-12-04, census.gov/newsroom/press-releases/2026/statement-on-2021-2025-acs-5-year.html). Re-read 2026-12-17 through the Census API: Haverhill city (Essex County, cousub 29405) B19013_001E = $88,326 (±$4,293), still the newest vintage; the 2025 vintage endpoint returns 404. |
| MA median household income | $103,960 | ACS 2024 (5-yr), `data/census-latest.json` | 🔄 Jul 2026 |
| Condo median (Haverhill) | $399,900 | MLS PIN closed sales, trailing 12 months to 2026-12-17 (Bridge Data Output) | ⏳ re-read by 2027-03-31 — MLS PIN quarterly pull. Re-read 2026-12-17: median $399,900 on 206 closed sales, unchanged. |
| SF median (Haverhill) | $600,000 | MLS PIN closed sales, trailing 12 months to 2026-12-17 (Bridge Data Output) | ⏳ re-read by 2027-03-31 — MLS PIN quarterly pull. Re-read 2026-12-17: median $600,000 on 343 closed sales, unchanged. |
| Income needed for condo | ~$87K | Calc: 6.5%, 20% down, 28% DTI, 30-year fixed, principal and interest only | ⏳ re-read by 2027-03-31 — derived from the condo median above and the stated rate assumptions; re-derive when either moves. Re-derived 2026-12-17: $399,900 less 20% down is $319,920, payment $2,022/month, which at 28% of gross is $86,662 a year. The register held <!--retired-quote-->~$86K<!--/retired-quote-->. The term and the principal-and-interest-only basis were never written down, so they are the reconstruction that reproduces the stated medians. |
| Income needed for SF | ~$130K | Calc: 6.5%, 20% down, 28% DTI, 30-year fixed, principal and interest only | ⏳ re-read by 2027-03-31 — derived from the SF median above and the stated rate assumptions; re-derive when either moves. Re-derived 2026-12-17: $600,000 less 20% down is $480,000, payment $3,034/month, which at 28% of gross is $130,025 a year. The register held <!--retired-quote-->~$124K<!--/retired-quote-->, which no median near $600,000 reproduces under these assumptions. |

### New Hampshire — Market Data (PrimeMLS)

🔄 Source of truth: `data/nh-figures.json`, refreshed daily by `update-nh-figures.py`.
Values below are that file as of **2027-01-02**. (Feed is PrimeMLS, not Paragon.)

| Region | Median Price | Avg Sale | Avg DOM | SP/LP |
|--------|-------------|----------|---------|-------|
| NH Statewide | $449,046 | $536,787 | 29 days | 100.27% |

- **Active inventory:** 1,893 listings · median list $575,000 · avg list $800,168
- Also tracked per-market: Portsmouth, Salem, Derry, Windham

### Boston — Commercial Real Estate (CMBS)

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| Office vacancy (C&W) | 19.0% | Cushman & Wakefield Q2 2026 | ⏳ re-read by 2027-01-31 — Cushman & Wakefield Q4 2026 |
| Office vacancy (Colliers) | 23.7% | Colliers Q2 2026 | ⏳ re-read by 2027-01-31 — Colliers Q4 2026 |
| Office vacancy (CBRE) | 18.7% | CBRE Q2 2026 | ⏳ re-read by 2027-01-31 — CBRE Q4 2026 |
| National office vacancy | 20.1% | Cushman & Wakefield Q2 2026 | ⏳ re-read by 2027-01-31 — Cushman & Wakefield Q4 2026 |
| CMBS office delinquency | 11.87% | Trepp, November 2026 (published 2026-12-01), trepp.com/trepptalk/cmbs-delinquency-rate-falls-14-basis-points-to-7.73-in-november-2026 | ⏳ re-read by 2027-01-31 — Trepp monthly delinquency report; the December report lands in early January. Re-read 2026-12-21 from Trepp's own November report (published 2026-12-01): "Office fell 46 basis points to 11.87% as cures outweighed new delinquencies." No December report exists yet; Trepp publishes each month at the start of the next. The dashboards carried September's 12.16% until 2026-12-21, four days after this row was corrected and never pushed through to the pages; commercial-re-dashboard.html and all-things-boston.html now both show 11.87%. The register held <!--retired-quote-->11.57%<!--/retired-quote--> from June 2026. |
| CMBS all-property delinquency | 7.73% | Trepp, November 2026 (published 2026-12-01), same page | ⏳ re-read by 2027-01-31 — Trepp monthly delinquency report. Re-read 2026-12-21 from Trepp's own November report, whose headline is the figure: "CMBS Delinquency Rate Falls 14 Basis Points to 7.73% in November 2026", the second straight monthly decline from September's 8.02% peak. The dashboards carried 8.02% until 2026-12-21. Other November property-type rates from the same report, for cross-reference: industrial 1.07%, lodging 5.94%, retail 7.39%, multifamily 8.25%. The register held <!--retired-quote-->7.35%<!--/retired-quote--> from June 2026. |
| CMBS office delinquency, record high | 12.34% | Trepp, January 2026 (published 2026-02-02): "an all-time high of 12.34%". Still the record: every later month through November 2026 is lower, October closest at 12.33% | ⏳ re-read by 2027-01-31 — with the next Trepp report |
| CMBS office delinquency, year-end history | 2019 1.98% · 2020 2.18% · 2021 2.53% · 2022 1.58% · 2023 5.82% · 2024 11.01% · 2025 11.31% | Trepp December reports for 2019, 2020 and 2022 (the last carries December 2021) and TreppTalk for 2023 to 2025, read 2026-12-24. Both charts had 1.6 for 2019, 3.2 for 2020 and 2.5 for 2022, which match no Trepp year-end | 🔒 closed years |
| Commercial mortgages scheduled to mature | 2025 $957B · 2026 $875B · 2027 $652B | Mortgage Bankers Association, 2025 Commercial Real Estate Survey of Loan Maturity Volumes, release of 9 Feb 2026, read 2026-12-24. Scheduled, not repaid; extended loans can count again the next year, so the years are not summed | ⏳ re-read by 2027-02-28 — MBA releases the next survey each February |
| US bank CRE loans held | $3.18T ($3,175.5B, 9 Dec 2026); +3.7% from 10 Dec 2025 ($3,062.0B), +35% from 26 Feb 2020 ($2,344.8B), nominal | Federal Reserve H.8, all commercial banks, seasonally adjusted, federalreserve.gov/releases/h8/current; same series on FRED, CREACBW027SBOG | ⏳ re-read by 2027-01-31 — H.8 is weekly. Read 2026-12-26 in both places and they match. Loans outstanding, not new lending, and national, not Boston. It replaces a figure of -58% overall and -65% office for new lending at the end of Q2 2024, which rested on one RSM US article naming no dataset. |
| Pre-COVID vacancy | ~7.5% | Multiple sources | ⏳ re-read by 2027-06-30 — a baseline drawn from several sources; re-read when any of them restates it |

> **Vacancy definitions differ by brokerage — these are not competing estimates of one
> number.** C&W 19.0%, CBRE 18.7% and Colliers 23.7% all describe Greater Boston Q2 2026
> on different footprints (submarket set, building class, sublease treatment). Quote the
> brokerage with the figure, and don't mix them in a single time series.
| Major sale discounts (2025) | 31–62% losses | Boston Globe / CommercialEdge | ⏳ re-read by 2027-03-31 — press coverage of individual sales; re-read against the land records |
| Boston property tax dependence | ~73% of $4.8B budget | Boston.gov | ⏳ re-read by 2027-01-31 — Boston's FY2027 adopted budget |
| National avg office value decline | ~37% | Green Street | ⏳ re-read by 2027-01-31 — Green Street CPPI |

---

## 💼 Employment & Labor

### Massachusetts — Current Labor Market

🔄 Source of truth: `data/employment-latest.json`, refreshed monthly from the BLS API.
Values below are that file as of **2027-01-01** (reference month November 2026).

| Metric | Value | Period | Source |
|--------|-------|--------|--------|
| MA unemployment rate | 4.1% | November 2026 | BLS LAUS 🔄 — written into this file by `scripts/fetch-bls-data.js`, which `update-employment.yml` runs as `node fetch-bls-data.js`; it matches on the metric name in column one and rewrites value and period together. Checked by check-consistency.py against `data/employment-latest.json`. |
| MA unemployment level | 160,696 | November 2026 | BLS LAUS 🔄 — written into this file by `scripts/fetch-bls-data.js`, which `update-employment.yml` runs as `node fetch-bls-data.js`; it matches on the metric name in column one and rewrites value and period together. Checked by check-consistency.py against `data/employment-latest.json`. |
| MA labor force | 3,899,748 | November 2026 | BLS LAUS 🔄 — written into this file by `scripts/fetch-bls-data.js`, which `update-employment.yml` runs as `node fetch-bls-data.js`; it matches on the metric name in column one and rewrites value and period together. Checked by check-consistency.py against `data/employment-latest.json`. |
| MA total nonfarm | 3,717,000 | November 2026 | BLS CES 🔄 — written into this file by `scripts/fetch-bls-data.js`, which `update-employment.yml` runs as `node fetch-bls-data.js`; it matches on the metric name in column one and rewrites value and period together. Checked by check-consistency.py against `data/employment-latest.json`. |
| US unemployment rate | 4.0% | November 2026 | BLS 🔄 — written into this file by `scripts/fetch-bls-data.js`, which `update-employment.yml` runs as `node fetch-bls-data.js`; it matches on the metric name in column one and rewrites value and period together. Checked by check-consistency.py against `data/employment-latest.json`. |
| US job openings | 7.739M | October 2026 | BLS JOLTS 🔄 written by `scripts/fetch-bls-data.js`, which `update-employment.yml` runs as `node fetch-bls-data.js`; checked by check-consistency.py. Said update-employment.py (no backticks: that file has never existed) until 2026-11-22, a file that has never existed in this repo — the row was right that a job owns the figure and wrong about which, which is the version of that error that survives a reading |
| MA U-6 underutilisation | 7.8% | 4-quarter average ending Q3 2026 | BLS Alternative Measures of Labor Underutilization for States, via FRED series U6UNEM6MA | ⏳ re-read by 2027-02-28 — BLS publishes the state table quarterly, about six weeks after the quarter. The value lives in `data/u6-latest.json` and is written into employment-dashboard.html by `update-u6.py` at the repo root. CORRECTION 2026-11-22: I first recorded that nothing wrote it, having grepped only `scripts/` — the four `@u6-*` anchors fetch-bls-data.js does not write are written by update-u6.py, which lives beside it in the root. check-consistency.py also compares the page’s array tail against the feed, which is a second guard rather than the only one. |
| MA U-3 (same series) | 4.4% | 4-quarter average ending Q3 2026 | same FRED/BLS state table, U3UNEM3MA | ⏳ re-read by 2027-02-28 — carried so the U-6 gap (+3.4 pts) printed on the card is checkable against both of its terms, not just the headline one. |

> **⚠️ BLS discontinued monthly state-level JOLTS in 2026.** National JOLTS is still monthly;
> state figures are annual now, first annual release July 2026. Any "MA job openings rate"
> quoted monthly is a pre-2026 series and cannot be extended.

### Massachusetts — Public Money vs. Private Jobs

Read 2026-11-22. Shown on tax-budget-dashboard.html (budget tab, `PUBLIC_MONEY`). People, except the two BLS rows, which count jobs. Overlaps removed only where an official record gives the overlap.

| Metric | Value | Source | How it is held up |
|---|---|---|---|
| Social Security (OASDI) beneficiaries, MA | 1,409,032 (retired workers 1,076,890) | SSA, OASDI Beneficiaries by State and County, Dec 2025, table 2 | 🔒 a closed December 2025 count; next edition Dec 2026 |
| SSI recipients, MA | 162,498, of which 49,288 also get OASDI | SSA, SSI Recipients by State and County, Dec 2025, table 1 | 🔒 same |
| Social Security + SSI, unduplicated | 1,522,242 | derived: 1,409,032 + 162,498 − 49,288 | ⏳ re-read by 2027-09-30, when SSA publishes Dec 2026 |
| Public pension retired members, 104 PERAC systems | 245,580 | PERAC 2025 Annual Report (sum of 105 board profiles; Boston City and Teachers separate) | ⏳ re-read by 2027-09-30, the PERAC 2026 report. Counts retirees wherever they live |
| Government jobs, MA (federal 41,800; state 137,800; local 298,200) | 477,800 | BLS CES SMS25000009000000001, Nov 2026, SA, preliminary | ⏳ re-read by 2027-01-31 — BLS publishes MA state employment monthly; the November reference month was released 2026-12-18 (`data/bls-release-schedule.json`); the December month is not yet on that schedule, so the date is a short cycle. Re-read 2026-12-18 against the BLS API: SMS25000009000000001 = 477.8k for Nov 2026 (federal 41.8k, state 137.8k, local 298.2k), and October was revised to 477.4k from <!--retired-quote-->476.9k<!--/retired-quote-->. Preliminary until revised. |
| Private-sector jobs, MA | 3,239,200 | BLS CES SMS25000000500000001, Nov 2026, SA, preliminary | ⏳ re-read by 2027-01-31 — same CES release as the row above. Re-read 2026-12-18 against the BLS API: SMS25000000500000001 = 3,239.2k for Nov 2026 (October revised to 3,237.1k from <!--retired-quote-->3,238.1k<!--/retired-quote-->), and 3,239.2 + 477.8 = 3,717.0k, reconciling to MA total nonfarm SMS25000000000000001. |
| MassHealth members | 1,875,624 (children 0–20: 677,416) | MassHealth Caseload Snapshot and Enrollment Summary, 31 Oct 2026 (xlsx), mass.gov/doc/masshealth-caseload-snapshot-and-enrollment-summary-october-2026/download | ⏳ re-read by 2027-01-31 — monthly snapshot; the publisher's own index (mass.gov/lists/masshealth-enrollment-and-caseload-metrics) listed October 2026 as the newest on 2026-12-17, after September, August and July. The register held 1,866,686 and 673,654 for 31 Jul 2026. Re-read 2026-12-17 from the workbook's Snapshot sheet (October column): total 1,875,624; the workbook's "Children (all)" line, 677,416, is its non-disabled children 0-20 (643,251) plus disabled children 0-20 (34,165), so "children 0–20" is the right label. The July column reproduces 1,866,686 and 673,654 exactly. |
| Medicare–Medicaid dual eligibles, MA | 380,985 (full 289,418; partial 91,567) | CMS Medicare Monthly Enrollment, Aug 2026 (data.cms.gov dataset d7fabe1e-d19b-4333-9eff-e80e0643f2fd, State level, MA) | ⏳ re-read by 2027-01-31 — CMS Medicare Monthly Enrollment. Re-read 2026-12-17 through the data API: August 2026 is the newest month for Massachusetts. The register held 377,930 (287,701 / 90,229) for July; the API now returns 380,983 (290,767 / 90,216) for July, so CMS revised July or the earlier pull differed. |
| Public money, total | 3,740,261 (53.6% of public + private) | derived: 1,522,242 + 245,580 + 477,800 + 1,875,624 − 380,985; 48.6% without MassHealth children | ⏳ re-read by 2027-01-31 — derived; it moves with the rows above and carries the earliest date of its inputs (the jobs, MassHealth and CMS rows). Inputs checked 2026-12-25: MassHealth still lists October 2026 as its newest snapshot, and the CMS API still ends at August 2026 (380,985), so the sum stands. Re-derived 2026-12-18 from the November BLS jobs rows (it was <!--retired-quote-->3,739,361<!--/retired-quote-->); the shares are unchanged at 53.6% and 48.6%. |

Not removable (no official overlap count): public retirees also on Social Security; SSI recipients on MassHealth (up to 113,210 SSI-only); MassHealth members who also hold a job. SNAP (873,457, DTA Sep 2026) left out because it mostly overlaps MassHealth.

### Massachusetts — JOLTS (historical, pre-discontinuation)

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| Job openings rate (peak) | 7.2% (2022 annual average; highest month 8.5%, May 2022) | BLS JOLTS Massachusetts job openings rate, series JTS000000250000000JOR, 2019-2025 read through the BLS API 2026-12-17 | 🔒 closed history. The state series ends at December 2025: the API returns no 2026 observations for Massachusetts as of 2026-12-17, so nothing further will land. The register's earlier <!--retired-quote-->"~5.5%"<!--/retired-quote--> peak could not be reproduced from any year or month of this series (2019-2025 annual averages: 4.3, 4.0, 6.4, 7.2, 6.3, 5.0, 4.2); only 2019 onward was read, so "peak" means within that window. |
| Job openings rate (2025) | ~4.2% (4.22, average of the twelve 2025 monthly rates) | BLS JOLTS, JTS000000250000000JOR, read 2026-12-17 | 🔒 closed calendar year 2025 of a state series that has no 2026 observations. Unchanged on re-read. |
| MA premium over national rate | Nearly gone: 4.22% MA against 4.27% national (2025 average of monthly rates, a 0.05-point gap) | BLS JOLTS, JTS000000250000000JOR and JTS000000000000000JOR, read 2026-12-17 | 🔒 closed calendar year 2025 compared on both series. Unchanged on re-read. |

### National — Labor Market (2025)

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| NFP downward revision (Apr 2024–Mar 2025) | -911,000 jobs | BLS benchmark | 🔒 the BLS annual benchmark revision for a closed period. Final. |
| Healthcare jobs added (2025) | +686,000 (health care and social assistance, December 2024 to December 2025) | BLS CES `CES6562000001`, seasonally adjusted, BLS API read 2026-12-17 | ⏳ re-read by 2027-02-28 — the BLS annual benchmark revision lands in February 2027 and re-states 2025. The register held <!--retired-quote-->+713,000<!--/retired-quote-->; no window of the current series reproduces it (the nearest, November 2024 to November 2025, is +714,000), so the calendar-2025 window is stated outright here. |
| Business/professional services lost | -160,000 (professional and business services, December 2024 to December 2025) | BLS CES `CES6000000001`, seasonally adjusted, BLS API read 2026-12-17 | ⏳ re-read by 2027-02-28 — benchmark revision, as above. The register held <!--retired-quote-->-97,000<!--/retired-quote-->, which matches no professional-and-business-services window of the current series. |
| Manufacturing lost | -113,000 (December 2024 to December 2025) | BLS CES `CES3000000001`, seasonally adjusted, BLS API read 2026-12-17 | ⏳ re-read by 2027-02-28 — benchmark revision, as above. The register held <!--retired-quote-->-68,000<!--/retired-quote-->, which matches no calendar-2025 window of the current series. |
| Federal government jobs lost since peak | -343,000 (-11.4%): 3,013k in October 2024 to 2,670k in November 2026 | BLS CES `CES9091000001`, seasonally adjusted, BLS API read 2026-12-17 | ⏳ re-read by 2027-01-31 — the December jobs report lands in early January. The register held <!--retired-quote-->-277,000 (-9.2%)<!--/retired-quote-->, which was January 2025 (3,010k) against November 2025; the series has fallen further since. |
| Perceived job-finding probability | 46.6% (November 2026); record low 43.1% (December 2025) | NY Fed Survey of Consumer Expectations, November 2026, press release 2026-12-07 (newyorkfed.org/newsevents/news/research/2026/20261207) and the SCE data file, sheet "Job finding expectations" | ⏳ re-read by 2027-01-31 — the December SCE lands in early January. Re-read 2026-12-17: November ticked up 0.1 point from October; the series low of 43.13% set in December 2025 stands. The register's 43.1% was that December 2025 reading. |
| Private sector hiring plans | 678,188 announced through November 2026, up 36% from 497,151 a year earlier; 72% of the 2026 total is seasonal | Challenger, Gray & Christmas, November 2026 report, 2026-12-03 (challengergray.com/blog/challenger-report-november-2026-job-cut-plans-rise-71/) | ⏳ re-read by 2027-01-31 — Challenger's December report, due early January. The register held <!--retired-quote-->"lowest since 2009"<!--/retired-quote-->; the November 2026 report makes no such comparison and says hiring plans are up 36%. |

- **Key finding:** "Hiring recession" — low-hire/low-fire environment, worst since 2009 by multiple measures
- **Healthcare masks weakness:** 686K health care and social assistance jobs (Dec 2024 to Dec 2025) > 116K total nonfarm net gain over the same window, meaning all other sectors flat/negative

### CPS employment by nativity (national)

Added 2026-11-22. Both were published on `employment-dashboard.html` with no register
row. Verified against the BLS API today, not read off the page.

| Metric | Value | Period | Source |
|--------|-------|--------|--------|
| Foreign-born employed, national | **31.71M** (31,705k) | November 2026 | BLS CPS `LNU02073395`, NSA, read 2026-12-17; November 2025 was 30,802k; October 2026 was 32,062k ⏳ re-read by 2027-01-31 — monthly with the Employment Situation; the December report lands in January. |
| Native-born employed, national | **132.29M** (132,288k) | November 2026 | BLS CPS `LNU02073413`, NSA, read 2026-12-17; November 2025 was 133,264k; October 2026 was 132,121k ⏳ re-read by 2027-01-31 — as above. |
| Foreign-born unemployment rate | 3.3% | November 2026 | BLS CPS `LNU04073395`, read 2026-12-17 (native-born 3.9%, `LNU04073413`; November 2025 was 4.4% and 4.3%; October 2026 was 3.2% and 4.1%) ⏳ re-read by 2027-01-31 — as above. |
| No October 2025 comparison | — | — | NOT an omission. The API returns NO value for October 2025 on any of these series, so the cards’ "no Oct 25 comparison published" is literally true and must not be filled in with a neighbouring month. Checked 2026-11-22 🔒 a gap in the published series, not in our reading of it. |

### National — Employment Situation Release Dates

Machine-readable copy lives in [`data/bls-release-schedule.json`](data/bls-release-schedule.json); the employment updater reads it to stamp "Released &lt;date&gt;" on the national block.

| Reference Month | Released | Source | How it is held up |
|-----------------|----------|--------|----------|
| November 2025 | Dec 16, 2025 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| December 2025 | Jan 09, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| January 2026 | Feb 11, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| February 2026 | Mar 06, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| March 2026 | Apr 03, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| April 2026 | May 08, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| May 2026 | Jun 05, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| June 2026 | Jul 02, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| July 2026 | Aug 07, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| August 2026 | Sep 04, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| September 2026 | Oct 02, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| October 2026 | Nov 06, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| November 2026 | Dec 04, 2026 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| December 2026 | Jan 08, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| January 2027 | Feb 05, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| February 2027 | Mar 05, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| March 2027 | Apr 02, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| April 2027 | May 07, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| May 2027 | Jun 04, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| June 2027 | Jul 02, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| July 2027 | Aug 06, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| August 2027 | Sep 03, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| September 2027 | Oct 08, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| October 2027 | Nov 05, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| November 2027 | Dec 03, 2027 | BLS Employment Situation schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |

- **Not a first-Friday rule.** April 2026 went out on the *second* Friday (May 8) and June 2026 on a *Thursday* (Jul 2, moved for July 4). These dates cannot be computed — they must be read from the published schedule.
- **Source URL:** https://www.bls.gov/schedule/news_release/empsit.htm

### Massachusetts — State Employment & Unemployment Release Dates

The MA vintage. Lands ~3 weeks after the national release, which is why the MA blocks on the employment dashboard legitimately sit a month behind the national block. Same JSON file, `state_employment` key.

| Reference Month | Released | Source | How it is held up |
|-----------------|----------|--------|----------|
| November 2025 | Jan 07, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| December 2025 | Jan 27, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| January 2026 | Apr 08, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| February 2026 | Apr 22, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| March 2026 | May 06, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| April 2026 | May 22, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| May 2026 | Jun 23, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| June 2026 | Jul 21, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| July 2026 | Aug 21, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| August 2026 | Sep 18, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| September 2026 | Oct 20, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| October 2026 | Nov 20, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| November 2026 | Dec 18, 2026 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| December 2026 | Jan 26, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| January 2027 | Mar 15, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| February 2027 | Mar 26, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| March 2027 | Apr 20, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| April 2027 | May 21, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| May 2027 | Jun 22, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| June 2027 | Jul 20, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| July 2027 | Aug 20, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| August 2027 | Sep 21, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| September 2027 | Oct 22, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| October 2027 | Nov 19, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |
| November 2027 | Dec 17, 2027 | BLS State Employment and Unemployment schedule | 🔄 written by `scripts/stamp-bls-schedule.py` |

- **Even less regular than the national schedule.** The January 2026 reference month did not appear until **April 8, 2026**.
- **Source URL:** https://www.bls.gov/schedule/news_release/laus.htm
- **Maintenance:** BLS publishes ~13 months ahead. When the newest reference month is missing, the updater logs a `::warning::` in the Actions run and renders an em dash instead of inventing a date — that warning is the cue to top up the table above and the JSON.
- **Note:** bls.gov HTML 403s non-browser clients, so this cannot be scraped from CI (the same block that stalled the CBP feed). `api.bls.gov` serves the figures but carries no release dates.

---

## 🎓 Education

### Statewide Enrollment Shifts (SY2019→SY2026)

| Sector | Change | Source | How it is held up |
|--------|--------|--------|----------|
| K-12 overall | **-7.0%** (SY2019→SY2026) | MA DESE, `rdxw-mfv3` (School Attending Children) via educationtocareer.data.mass.gov, statewide row `town_code=00000000`, retrieved 2026-11-11 | ⏳ re-read by 2027-06-30 — DESE `rdxw-mfv3` statewide row for SY2027. The dataset's rows were last updated 2026-05-26 with SY2026 already in them, so a new school year lands by late spring; this date adds a month of slack. Re-derive the whole set together, not one row. Verified 2026-11-11: All school-attending children reported by municipalities: 1,007,005 (SY2019) → 936,803 (SY2026). Public-only on the same basis is -7.3%. An earlier fix today put -5.6% here from `t8td-gens`, which counts public enrolment only and so cannot be the "overall" above a list that includes private and homeschool; corrected. |
| Local public schools | **-8.7%** (SY2019→SY2026) | MA DESE, `rdxw-mfv3` (School Attending Children) via educationtocareer.data.mass.gov, statewide row `town_code=00000000`, retrieved 2026-11-11 | ⏳ re-read by 2027-06-30 — DESE `rdxw-mfv3` statewide row for SY2027. The dataset's rows were last updated 2026-05-26 with SY2026 already in them, so a new school year lands by late spring; this date adds a month of slack. Re-derive the whole set together, not one row. Verified 2026-11-11: 731,030 → 667,737. Published -6.4% was closer to the SY2019→SY2025 figure of -7.9%, and short of that too. |
| Private schools | **-11.0%** (SY2019→SY2026) | MA DESE, `rdxw-mfv3` (School Attending Children) via educationtocareer.data.mass.gov, statewide row `town_code=00000000`, retrieved 2026-11-11 | ⏳ re-read by 2027-06-30 — DESE `rdxw-mfv3` statewide row for SY2027. The dataset's rows were last updated 2026-05-26 with SY2026 already in them, so a new school year lands by late spring; this date adds a month of slack. Re-derive the whole set together, not one row. Verified 2026-11-11: In-state 72,529 → 64,549; -10.7% including out-of-state placements. Published -1% was wrong by an order of magnitude on any window: the SY2019→SY2025 figure is -6.9%. |
| Vocational/technical | **+20.4%** (SY2019→SY2026) | MA DESE, `rdxw-mfv3` (School Attending Children) via educationtocareer.data.mass.gov, statewide row `town_code=00000000`, retrieved 2026-11-11 | ⏳ re-read by 2027-06-30 — DESE `rdxw-mfv3` statewide row for SY2027. The dataset's rows were last updated 2026-05-26 with SY2026 already in them, so a new school year lands by late spring; this date adds a month of slack. Re-derive the whole set together, not one row. Verified 2026-11-11: Vocational regional 27,187 → 32,742. Published +18% matches the SY2019→SY2025 figure of +17.5%. |
| Charter schools | **+13.5%** (SY2019→SY2026) | MA DESE, `rdxw-mfv3` (School Attending Children) via educationtocareer.data.mass.gov, statewide row `town_code=00000000`, retrieved 2026-11-11 | ⏳ re-read by 2027-06-30 — DESE `rdxw-mfv3` statewide row for SY2027. The dataset's rows were last updated 2026-05-26 with SY2026 already in them, so a new school year lands by late spring; this date adds a month of slack. Re-derive the whole set together, not one row. Verified 2026-11-11: 42,097 → 47,780. Published +11% matches the SY2019→SY2025 figure of +11.7%. |
| Homeschooling | **+66.9%** (SY2019→SY2026) | MA DESE, `rdxw-mfv3` (School Attending Children) via educationtocareer.data.mass.gov, statewide row `town_code=00000000`, retrieved 2026-11-11 | ⏳ re-read by 2027-06-30 — DESE `rdxw-mfv3` statewide row for SY2027. The dataset's rows were last updated 2026-05-26 with SY2026 already in them, so a new school year lands by late spring; this date adds a month of slack. Re-derive the whole set together, not one row. Verified 2026-11-11: 7,624 → 12,721. Published +56% is short of the SY2019→SY2025 figure of +60.1% as well. |

### Statewide public enrollment, 2026-27 (`education-statewide.html`)

Added 2026-12-16. Boston's SY2027 district row in `t8td-gens` (44,520) now includes Horace
Mann charter students and is not comparable with earlier years. DESE's comparable figure is
42,383, which is also what its school rows sum to. The State row is unaffected.

| Figure | Value | Source | How it is held up |
|--------|-------|--------|----------|
| **Public school enrollment, SY2027** | **881,095** | MA DESE via educationtocareer.data.mass.gov, `t8td-gens`, State row, SY2027; dataset updated 2026-12-15, read 2026-12-16. Public only, so NOT the same basis as the `rdxw-mfv3` rows above | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Change on SY2026 | -19,392 (-2.2%) | same; 900,487 → 881,095 | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Change over two years, SY2025 to SY2027 | -34,837 | same; 915,932 → 881,095 | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Lowest since | SY1994 (879,663) | same dataset, every State row 1994 to 2027; SY1995 was 895,886 | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Enrollment trend SY2017 to SY2027 | 953,748; 954,034; 951,631; 948,828; 911,465; 911,529; 913,735; 914,959; 915,932; 900,487; 881,095 | same; matches the table in DESE's board slides | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Kindergarten, SY2025 to SY2027 | -2,751 | same; 61,806 → 59,055 | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| English learners, SY2027 | 108,745 (12.3%), -12,039 on SY2026 | same; 120,784 → 108,745. Includes students reclassified as proficient, so it is not a count of departures | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Selected populations, SY2027 | 54.3% high needs, 39.4% low income, 21.7% disabilities, 12.3% English learners | same | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| New students entering grades 1-12 | 25,300 in SY2027; 41,540 in SY2025 | DESE, "Student Enrollment for the 2026-2027 School Year", BESE item 4 slides, 2026-12-15 (doe.mass.edu/bese/docs/fy2027/2026-12/), read 2026-12-16. SY2026 was 30,784 | ⏳ re-read by 2027-12-31 — DESE posts the October 1 count each December. |
| Sector counts SY2019 to SY2026 | local public -63,293; private -7,980; homeschool +5,097; charter +5,683; regional vocational +5,555; all children -70,202 | MA DESE `rdxw-mfv3`, same rows as the table above, read 2026-12-16 | ⏳ re-read by 2027-06-30 — with the sector table above. |

### Headline figures on `education-statewide.html` (MCAS 2026)

Added 2026-11-22. Every one of these was published on the page with no register row,
so none was documented and none could be aged; they passed only because a `data-field`
attribute was accepted as proof an updater owned them. Each was re-derived from DESE’s
own API today rather than taken from the page.

The method for the district and Gateway rows, which the page did not state: subject
totals use `test_grade = ALL (03-08)`, `stu_grp = All Students`, and BOTH
`Public School District` and `Charter District` org types, which is what gives 351
districts. Gateway averages are ENROLMENT-WEIGHTED from `m_plus_e_cnt / stu_cnt`, not a
mean of district percentages: the unweighted mean gives 25.7% ELA against the page’s
24.8%, so the distinction is the difference between reproducing the figure and missing it.

| Figure | Value | Source | How it is held up |
|--------|-------|--------|----------|
| **Districts below 50% ELA proficiency, 2026** | **246 of 351** (70.1%) | MA DESE via educationtocareer.data.mass.gov, `i9w6-niyt`; counted 2026-11-22, reproduced exactly | ⏳ re-read by 2027-10-31 — DESE releases MCAS each autumn. |
| **Gateway Cities ELA, 2026** | **24.8%** meeting or exceeding (25,904 of 104,590) | same, 26 Gateway Cities per MGL c.23A s.3A, enrolment-weighted; computed 24.77% on 2026-11-22 | ⏳ re-read by 2027-10-31 — with the MCAS release. |
| **Rest of state ELA, 2026** | **45.5%** (131,898 of 289,619) | same, the other 325 districts; computed 45.54% | ⏳ re-read by 2027-10-31 — with the MCAS release. |
| Gateway Cities math, 2026 | 24.2% (25,308 of 104,492) | same; computed 24.22% | ⏳ re-read by 2027-10-31 — with the MCAS release. |
| Rest of state math, 2026 | 47.2% (136,698 of 289,600) | same; computed 47.20%. The page read 47.1% until 2026-11-22 | ⏳ re-read by 2027-10-31 — with the MCAS release. |
| Gateway vs rest gap, 2026 | 21 pts ELA, 23 pts math | derived from the four rows above (45.54−24.77, 47.20−24.22) | ⏳ re-read by 2027-10-31 — moves with them. |
| Not meeting expectations, math grades 3-8, 2026 | 59% | MA DESE via educationtocareer.data.mass.gov, `i9w6-niyt`, state rows for grades 03-08 MATH, enrolment-weighted to 41.0% meeting or exceeding; 100−41. Verified 2026-11-22 | ⏳ re-read by 2027-10-31 — with the MCAS release. |
| **Chronic absence, all students, SY2026** | **17.1%** | MA DESE via educationtocareer.data.mass.gov, `ak6h-9k7x`, State / All Students / **End of Year** / `pct_chron_abs_10` = 0.171, read 2026-11-22. NOT the March cut, which is 16.8%. The page distinguishes the two correctly: the KPI cards carry End of Year and a separate chart carries the SY2026 March partial year (16.8 / 26.5 / 10.0, cited as such). I first read the March citation as applying to the cards; it does not | ⏳ re-read by 2027-10-31 — the End of Year file follows the school year. |
| Chronic absence, Hispanic or Latino, SY2026 | 27.3% | same, End of Year; 0.273 | ⏳ re-read by 2027-10-31 — as above. |
| Chronic absence, Asian, SY2026 | 9.6% | same, End of Year; 0.096. March is 10.0% | ⏳ re-read by 2027-10-31 — as above. |
| Chronic absence gap, Hispanic minus Asian | 17.7 pts | derived: 27.3 − 9.6. On the March cut the gap would be 16.5 pts, which is why the period label mattered | ⏳ re-read by 2027-10-31 — moves with the two rows above. |
| Chronic absence change vs SY2025 | −1.7 pts | same dataset: SY2025 End of Year All Students 0.188 against SY2026 0.171. Verified 2026-11-22 | ⏳ re-read by 2027-10-31 — as above. |
| Absence by group, `ST_ABSENT` + Merrimack Valley `abs` | **SY2026** on both pages | MA DESE via educationtocareer.data.mass.gov, `ak6h-9k7x`, End of Year. State: 17.1, 24.1, 27.3, 25.4, 24.8, 9.6, 19.4, 27.3, 17.3, 12.4 for the ten ST_GROUPS. Districts for the Merrimack Valley matrix pulled the same way (Boston 30.8, Haverhill 26.2, Lawrence 24.8, Methuen 18.3 for All Students). Moved from SY2025 on 2026-11-22. | ⏳ re-read by 2027-10-31 — the End of Year file follows the school year. |
| Absence prior-year series, MV `abs_prev` | **SY2025** | Same dataset. Shifted from SY2024 when `abs` moved, so the "Change from 2024-25 to 2025-26" chart compares adjacent years. Updating `abs` without this would have compared SY2026 against SY2024. | ⏳ re-read by 2027-10-31 — moves one year behind the row above. |
| MV elem/middle vs HS absence, `absA` | SY2024 and SY2025, both labelled | Same dataset, split by school level. NOT moved: its chart axis reads "Elem/Middle 2024, Elem/Middle 2025, High School 2024, High School 2025", so it is a dated two-year comparison rather than a stale current figure. Extending it to 2026 needs school-level rather than district-level absence and a relabel. | 🔒 a labelled historical comparison; the years are on the axis. |
| **4-year graduation rate, Class of 2025** | **89.3%** (cohort 76,414) | MA DESE via educationtocareer.data.mass.gov, `n2xa-p822`, State / 4-Year Graduation Rate / All Students / sy 2025 = 0.893, read 2026-11-22. 2025 is the newest school year in the dataset | ⏳ re-read by 2027-03-31 — DESE publishes a cohort the winter after it graduates. |
| 4-year graduation rate, English Learners, Class of 2025 | 71.1% (cohort 10,182) | same; 0.711 | ⏳ re-read by 2027-03-31 — as above. |
| 4-year graduation rate, Students with Disabilities, Class of 2025 | 78.7% (cohort 15,308) | same; 0.787 | ⏳ re-read by 2027-03-31 — as above. |
| Graduation change vs Class of 2024 | +0.9 pt | same dataset: Class of 2024 All Students 0.884 against 0.893. Verified 2026-11-22 | ⏳ re-read by 2027-03-31 — as above. |
| **Per-pupil expenditure, FY2024** | **$23,165** total ($23,165.11); in-district $22,413.93 | DESE Per Pupil Expenditure state report, profiles.doe.mass.edu; held in `data/mcas-latest.json` as `per_pupil`, checked 2026-09-23, re-checked 2026-12-17. FY2024 is the newest year DESE publishes a STATEWIDE TOTAL for; its district-level file `8szy-v4ed` runs a year further, to FY2025 (row below) | ⏳ re-read by 2027-06-30 — DESE publishes a fiscal year roughly two years after it closes. |
| Per-pupil expenditure, FY2025, total basis | **$24,352** (hub calculation, NOT a DESE total) | Sum of all 319 district rows in MA DESE `8szy-v4ed` via educationtocareer.data.mass.gov, SY2025, read 2026-12-17: `sum(tot_exp)` $22,857,629,510 ÷ `sum(tot_fte)` 938,649.0 FTE. DESE publishes no statewide total for FY2025, so this is ours, on the TOTAL basis — not comparable with the in-district $22,413.93 or the in-district chart on the page. Method checked against the year DESE does publish: the same sum for FY2024 gives $23,181 against DESE's $23,165.11, a $16 difference (0.07%), and in-district gives $22,414.56 against $22,413.93, 63 cents | ⏳ re-read by 2027-06-30 — replace with DESE's own FY2025 statewide total once profiles.doe.mass.edu/statereport/ppx.aspx publishes it; until then re-derive from `8szy-v4ed`. |

### Gateway Cities vs. Wealthy Towns (DESE FY2024 / MCAS 2025)

| Metric | Gateway Cities (7) | Wealthy Towns (7) | Gap |
|--------|-------------------|-------------------|-----|
| Per pupil spending | $22,887 | $26,166 | +$3,278 (+14%) |
| Overall proficiency | 20.9% | 67.6% | +46.6 pts (3.2x) |
| Failure rate | 35.4% | 7.1% | 5x higher failure |
| Teacher salary | $83,140 | $101,150 | +$18,010 (+22%) |

- **Key finding:** Wealthy towns spend only 14% more but achieve 3.2x higher proficiency
- **Sources:** DESE PerPupilExpenditures.xlsx (FY2024), NextGenMCAS.xlsx (Spring 2025), TeacherSalaries.xlsx (2020-21)

---

## 🏗️ Zoning — MBTA Communities Act § 3A


**Feed status:** live. `update-mbta-3a.py` reads three EOHLC tables weekly and
rewrites `mbta-3a-dashboard.html` plus `data/mbta-3a-latest.json`. Do not hand-edit
the figures below or on the page — change the source or the updater.

### What the law requires

| Field | Value | Source | How it is held up |
|-------|-------|--------|----------|
| Communities subject to § 3A | 177 | EOHLC capacity table | 🔄 written by `update-mbta-3a.py` |
| 2020 housing units across them | 1,941,671 | EOHLC capacity table | 🔄 written by `update-mbta-3a.py` |
| Minimum multi-family unit capacity | 297,190 | EOHLC capacity table | 🔄 written by `update-mbta-3a.py` |
| Required capacity as a share of 2020 stock | **15.3%** | derived: 297,190 required capacity ÷ 1,941,671 housing units = 15.306%. Both inputs are feed-backed in `data/mbta-3a-latest.json` and checked by check-consistency.py; this ratio was on the page with no row of its own | ⏳ re-read by 2027-03-31 — moves only when EOHLC reissues either input. |
| Minimum gross density | 15 units/acre | MGL c. 40A § 3A | 🔒 set by MGL c. 40A s 3A. Statute. |
| Distance from a station | 0.5 miles | MGL c. 40A § 3A | 🔒 set by MGL c. 40A s 3A. Statute. |
| Affordability required | none | MGL c. 40A § 3A | 🔒 set by MGL c. 40A s 3A. Statute. |
| Boston | exempt from the Zoning Act | EOHLC | 🔒 Boston is exempt from the Zoning Act by statute. |

Category shares of 2020 stock: rapid transit 25%, commuter rail 15%, adjacent
community 10%, adjacent small town 5%. Counts: 12 / 72 / 58 / 35.

- **Capacity is not construction.** The required figure is zoned capacity under
  EOHLC's compliance model. EOHLC states the model gives "reasonable estimates"
  and does "not provide absolute measures of development potential."
- **For 44 of 177 communities the percentage is not what binds.** Minimum land
  area is 50 acres, and at 15 units/acre that is a floor of about 750 units
  regardless of town size, which lands above the category share in a small town.
  Georgetown is nominally a 10% community and is required to zone for 24%.

### Compliance and what has been built

| Field | Value | Source | How it is held up |
|-------|-------|--------|----------|
| Compliant | 160 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Interim compliance | 10 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Noncompliant | 5 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Conditional compliance | 2 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Developments tracked in 3A districts | 103 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Total units in those developments | 10,022 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Deed-restricted units | 1,852 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |
| Communities with any tracked activity | 42 | EOHLC Compliance Status Sheet (2026-12-21) and 3A Development Tracker (2026-12-10) | 🔄 written by `update-mbta-3a.py` |

- **Tracked is not built.** The tracker mixes completed, permitted and proposed
  developments, and EOHLC says it is compiled from third-party information and
  may not be comprehensive.
- Tracked units are 3.4% of required capacity. Deed-restricted units are 18.1%
  of tracked units — and they come from local inclusionary zoning, 40B and
  deal-level subsidy, **not** from § 3A, which requires no affordability.

### Sources and transport

- Page: <https://www.mass.gov/info-details/multi-family-zoning-requirement-for-mbta-communities>
- Three CSVs are linked from that page and the updater **scrapes the links each
  run**. Two filenames carry the edition date ("as of 8-31-26"), so a hardcoded
  URL would 404 silently the moment EOHLC published the next edition.
- mass.gov returns 403 to a bare request. The filter is **header-based**, not the
  client fingerprinting that defeats cbp.gov — curl with a full browser header
  set (including the `Sec-Fetch-*` trio) gets 200, verified from a GitHub-hosted
  runner. If that ever changes the updater exits 75 and the page keeps its edition.

### ⚠️ The $4.49B cost figure — attributed, and it does not reconcile

The Brensley Cost Impact Report (Dec 2025, prepared for the State Auditor) is
quoted widely at **$4.49B** in designer base fees. The dashboard reproduces it as
her attributed estimate **with the arithmetic shown**, because the published
method does not produce it:

```
273,080 units x 900 sf x $250/sf = $61.44B construction cost
$61.44B x 5.9% DCAMM designer fee =  $3.63B   <- not $4.49B
reaching $4.49B from that base needs a rate of about 7.3%
```

It also uses 273,080 units, which is no longer EOHLC's published total (297,190).
Neither point makes the estimate worthless; both mean it is an order of magnitude
from a stated method, not a precise liability. **Do not restate $4.49B without
the caveat**, and do not recompute it against 297,190 and present the result as
Brensley's — that would be this site's arithmetic wearing her attribution.

### ⚠️ The campaign-finance section is fixed, not live

"Follow the Money" on that page is a carried-over investigation current as of
**February 2026** and is labelled as such on the page. It aggregates roughly
107,900 OCPF contribution records for the four officials who authored,
implemented or enforce § 3A (Sen. Brendan Crighton, Gov. Maura Healey, AG
Andrea Campbell, Rep. Kevin Honan), plus Secretary of the Commonwealth lobbyist
registrations and IRS Form 990 filings via ProPublica. It has **not** been re-run
against OCPF since. Donation patterns establish association, not agreement.

---

## 🏥 Healthcare & Insurance

### 2026 MA Rate Increases (Division of Insurance)

| Carrier | Approved Increase | How it is held up |
|---------|------------------|----------|
| Harvard Pilgrim | 12.2% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |
| Blue Cross Blue Shield | 11.9% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |
| Tufts Health | 11.1% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |
| Health New England | 9.4% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |
| UnitedHealthcare | 9.3% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |
| MGB Health Plan | 7.2% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |
| Fallon Health | 7.1% | 🔒 an approved 2026 plan-year rate increase. Once the Division of Insurance approves the plan year's rates they are set for it; the 2027 filings are a new row, not a revision of this one. |

- **Average increase:** 9.9% (3x inflation rate of ~3%)
- **State benchmark:** 3.6%
- **Consumers affected:** 711,563
- **Saved via negotiations:** $54M

### Premium Comparisons

| Year | MA Family Premium | US Average | MA Premium Gap |
|------|-------------------|------------|----------------|
| 2024 | $28,151 (1st of 50) | $24,540 | +14.7% |
| 2025 | $29,619 (4th of 50; AK $30,132, NY $29,752, NJ $29,666 higher) | $26,281 | +12.7% |

Family premiums: AHRQ MEPS-IC private-sector state estimates, as published in KFF State Health
Facts (kff.org/private-insurance/state-indicator/family-coverage). The state figures are MEPS-IC,
not the KFF Employer Health Benefits Survey, which is national. The $26,993 previously listed as
the 2025 US average is not the MEPS-IC figure. ✅ Oct 2026.

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| Personal health care spending per capita, 2020 | MA $13,319, 3rd of 50 states (NY $14,007, AK $13,642; DC $14,381); US $10,191 | CMS Health Expenditures by State of Residence, US_PER_CAPITA20.CSV (newest state edition, 1991-2020) | ⏳ re-read by 2027-06-30 — CMS Health Expenditures by State of Residence |
| Employer family premium, 2025 | MA $29,619, 4th of 50; US $26,281 | AHRQ MEPS-IC 2025 via KFF | ⏳ re-read by 2027-06-30 — AHRQ MEPS-IC, annual |

### Family premium series (healthcare dashboard trend, contribution and cost-vs-income charts)

AHRQ MEPS-IC state tables, Table II (private sector), downloaded from
meps.ahrq.gov/mepsweb/data_stats/state_tables.jsp (Massachusetts{year}.xlsx, UnitedStates{year}.xlsx).
KFF State Health Facts republishes the same values. ✅ Oct 2026.

| Year | MA family premium (II.D.1) | US family premium | MA employee contribution (II.D.2) | US employee contribution |
|------|---:|---:|---:|---:|
| 2020 | $21,965 | $20,758 | $5,741 | $5,978 |
| 2021 | $22,163 | $21,381 | $5,976 | $6,174 |
| 2022 | $23,348 | $21,931 | $5,875 | $6,492 |
| 2023 | $26,355 | $23,938 | $7,597 | $6,889 |
| 2024 | $28,151 | $24,540 | $7,811 | $7,216 |
| 2025 | $29,619 | $26,281 | $7,501 | $7,314 |

- **MA family premium growth:** +28.2% 2020-2024; +34.8% 2020-2025; +5.2% 2024-2025 (derived).
- **Comparators on the cost-vs-income tab, 2020-2024:** MA median household income +23.2% (ACS
  5-year B19013: $84,385, $89,026, $96,505, $101,341, $103,960); Boston CPI-U +18.3% (BLS
  CUURS11ASA0 annual averages: 284.266, 293.521, 314.356, 326.016, 336.376). ✅ Oct 2026.
- **Premium as a share of median income, 2024:** MA 27.1% ($28,151 / $103,960); US 30.4%
  ($24,540 / $80,734, ACS 2024 5-year). Both on the same income basis. ✅ Oct 2026.

The series these replaced (MA $23,541, $24,805, $25,262, $27,240 for 2020-2023, labelled "KFF
EHBS") matched no MEPS-IC year but 2024. With them the page said premiums "roughly track
inflation" (+19.6%); on MEPS-IC they outran both inflation and income. The old affordability
card put the US premium at 24.2% of income against its own figures' 30.4%, and mixed an ACS
2023 1-year US income ($80,610) with MA 5-year income.

- **Sources:** AHRQ MEPS-IC state tables (premiums); KFF State Health Facts (state rankings, republishing MEPS-IC)

---

## 📊 Cost of Living

### SNAP vs. Poverty

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| MA SNAP persons participating | 873,457 (September 2026, initial) | USDA-FNS SNAP Data Tables, `snap-persons-12.xlsx`, data as of 11 Dec 2026 (fna.usda.gov/pd/supplemental-nutrition-assistance-program-snap); matches the DTA Facts and Figures workbook, 873,457 clients | ⏳ re-read by 2027-01-31 — USDA-FNS SNAP data tables; the October figure follows in January. August 2026 (preliminary) is 883,690. The register held 889,327 for June 2026. |
| MA SNAP persons, a year earlier | 1,064,245 (September 2025) | same file | ⏳ re-read by 2027-01-31 — USDA-FNS SNAP data tables |
| Change over the year | −17.9% (about −190,800 people) | same file | ⏳ re-read by 2027-01-31 — derived from the two SNAP rows above. It was <!--retired-quote-->−17.6%<!--/retired-quote--> from June to June. |
| MA poverty rate | 9.7% | Census ACS 1-year 2024, table S1701 (API, retrieved 4 Oct 2026) | ⏳ re-read by 2027-09-30 — Census ACS 1-year, table S1701 |
| MA residents receiving SNAP | 15.2% of the state population | USDA-FNS FY2025 persons (1,087,752 average of the twelve months, `snap-zip-fy69tocurrent-12.zip`, FY25.xlsx) over 2025 population (7,154,084, Census ACS 1-year 2025, B01003) (derived) | ⏳ re-read by 2027-09-30 — USDA-FNS over Census population; the ACS 1-year 2026 lands in September 2027. Re-derived 2026-12-17: the ACS 1-year 2025 is now on the Census API, so the pair moves from FY2024 over 2024 (1,113,678 over 7,136,171, which reproduces <!--retired-quote-->15.6%<!--/retired-quote-->) to FY2025 over 2025. |

- **The headcount fell hard.** MA SNAP enrolment is down 17.9% year over year (September 2026 on September 2025) on
  USDA's own monthly series. The figure this table carried until 4 Oct 2026 was
  1.11M, which overstated it by roughly 190,000 people.
- **The 15.2% above is not USDA's participation rate, and the earlier <!--retired-quote-->"15.6%"<!--/retired-quote--> was mislabelled as one.** It is the share of
  Massachusetts *residents* on SNAP, derived as FY2025 persons over 2025
  population (it was <!--retired-quote-->15.6%<!--/retired-quote--> on FY2024 over 2024). USDA's own "participation rate" is a different measure entirely —
  the share of *eligible* people who enrol — and for Massachusetts it is reported
  at the 100% cap. The two are not interchangeable and must never be swapped for
  one another. See `E:\Research\MA-SNAP-vs-poverty-2026.md` section 5 for the
  working; the 100% figure is carried from there and has not been re-derived here.
- On the current headcount the share of residents would be about 12.2% (873,457
  over roughly 7.15M), but that pairs a September 2026 count with a 2025 population
  denominator, so it is not published as a figure.
- **The old "gap (SNAP − poverty) 5.2 pp" row is dropped**, because it
  subtracted a participation rate from a poverty rate — two different
  denominators over two different years. It was arithmetic, not a finding.
- ACS 1-year 2025 was not yet on the Census API on 4 Oct 2026; 2024 is the
  newest published year.
- **SNAP covering more people than are in poverty is what the rules produce, not
  a red flag.** Massachusetts uses broad-based categorical eligibility, which
  sets the gross income limit at 200% of the federal poverty line with no asset
  test. In 2024 there were 671,003 people below 100% FPL and 1,395,144 below
  200%; SNAP covered about 1.12M. The caseload sits between those two bounds,
  which is where the eligibility rule puts it. The gap is not, on its face,
  evidence of fraud, and nothing on this site says otherwise — but the fraud
  table directly below invites the inference, so the rule is stated here.
- **The fall has a cause.** The decline from mid-2025 follows P.L. 119-21, whose
  SNAP provisions states had to implement by 1 Nov 2025. The national drop over
  the same period (September 2025 to September 2026) was 13.6% (35,615,259 against 41,211,631 persons) against Massachusetts' 17.9%.
- Fuller workings, including the 2020–2026 series, ACS margins of error and the
  EBT-skimming figures, are in `E:\Research\MA-SNAP-vs-poverty-2026.md`
  (retrieved 2026-09-30). Its June-2026 headcount and year-over-year change were
  derived independently of the 4 Oct 2026 pull above and match it exactly.

### SNAP Fraud Detection

| Metric | Value | Source | How it is held up |
|--------|-------|--------|----------|
| Expected fraud (national model) | ~$50M | USDA-FNS Trafficking Studies | ⏳ re-read by 2027-06-30 — USDA-FNS trafficking studies |
| Detected fraud (MA), BSI Q1 FY2025 | $2,549,325 all programs, of which SNAP $1,528,615 | BSI Q1 FY2025 report, malegislature.gov/Bills/194/SD2676.pdf | ⏳ re-read by 2027-01-31 — the next BSI quarterly |
| Detection rate (SNAP, one quarter) | ~3.1% ($1,528,615 ÷ ~$50M) | Calculated | ⏳ re-read by 2027-01-31 — derived from the two rows above |
| Leading fraud type | Identity fraud (31%) | LexisNexis True Cost of Fraud | 🔒 a published LexisNexis study finding, fixed text. |

- This row previously read $0.69M, which matches no line of the Q1 FY2025 report. It equals the SNAP figure ($690K) in the FY2025 Q4 program breakdown (inference). The detection rate compares one quarter with a model figure, so treat it as a floor.

### BSI — fraud identified, all programs (State Auditor, Bureau of Special Investigations)

Administrative findings, not convictions. BSI cannot collect settlements; the benefit programs do.

| Period | Fraud identified | Source | How it is held up |
|--------|------------------|--------|----------|
| FY2022 | $13,519,349.55 | BSI FY2022 Annual Report (Wayback of mass.gov) | 🔒 a published BSI annual report for a closed fiscal year. |
| FY2023 | $12,322,688.13 | BSI FY2023 Annual Report | 🔒 a published BSI annual report for a closed fiscal year. |
| FY2024 | $10,265,265 | BSI FY2024 Annual Report | 🔒 a published BSI annual report for a closed fiscal year. |
| FY2025 | $11,952,288 ($11.95M), 4,179 investigations | OSA release, 30 Jan 2026 | 🔒 the State Auditor's release of 30 Jan 2026, a published document for a closed fiscal year. |
| FY2026 first half (Q1 + Q2, Jul–Dec 2025) | $4,486,102; civil recoveries $392,713 | malegislature.gov/Bills/194/SD3769.pdf | 🔒 a filed report, SD.3769. Not reissued. |
| FY2025 Q1 | $2,549,325 (SNAP $1,528,615) | malegislature.gov/Bills/194/SD2676.pdf | 🔒 a filed quarterly report, SD.2676. Not reissued. |
| Annual range FY22–FY25 (tax-budget card) | $10.3–13.5M | Derived from the rows above | ⏳ re-read by 2027-01-31 — derived from the BSI annual rows above |
| Detection rate (tax-budget card) | 0.26% = FY25 $11.95M ÷ $4,550M benefit base in the page's own table | Calculated | ⏳ re-read by 2027-01-31 — derived from BSI FY25 over the benefit base |
| Program breakdown on tax-budget-dashboard | MassHealth $3.8M, SNAP $690K, PCA $146K, Childcare $135K, TAFDC $23K, EAEDC $9K — **FY2025 Q4 quarterly (Apr–Jun 2025), not annual**; the table's Detected column sums to $4.66M | BSI FY2025 Q4 report | ⏳ re-read by 2027-01-31 — the next BSI annual |

FY2026 full year not yet published (checked 30 Sep 2026).

---

## 🏦 Gold & Treasury

### Global Central Bank Buying

| Year | Annual Purchases (tonnes) | Source | How it is held up |
|------|--------------------------|--------|----------|
| 2010-2021 avg | ~473t | World Gold Council | ⏳ re-read by 2027-02-28 — World Gold Council annual demand trends |
| 2022 | 1,082t (record) | World Gold Council | ⏳ re-read by 2027-02-28 — World Gold Council annual demand trends |
| 2023 | 1,037t | World Gold Council | ⏳ re-read by 2027-02-28 — World Gold Council annual demand trends |
| 2024 | 1,045t | World Gold Council | ⏳ re-read by 2027-02-28 — World Gold Council annual demand trends |
| H1 2025 | 415t (~830t pace) | World Gold Council | ⏳ re-read by 2027-02-28 — World Gold Council annual demand trends |

- **Unreported purchases (2022):** 741 tonnes (likely China, Russia)
- **Gold price (2026):** Hit $4,889/oz

---

## 🧾 Tax Burden — Federal & Massachusetts

Machine-readable source of truth: [`data/burden-constants.json`](data/burden-constants.json).
`tax-burden-dashboard.html` is generated from it by `update-burden-constants.py` --
that script's TARGETS list holds that page and no other. Change the JSON, not the HTML.
`tax-burden-nh-comparison.html` is NOT generated: it is maintained by hand and carries
its own `data-checked` stamp, which the freshness watchdog ages.


**BEA Regional Price Parities.** The two figures the tax-budget dashboard prints from
them had no register row.

| Figure | Value | Source | How it is held up |
|--------|-------|--------|----------|
| **MA price level, all items, 2025** | **106.7** (US = 100) | BEA Regional Price Parities (SARPP), MA all items = **106.732**; held in `data/cost-of-living-latest.json` as `rpp.MA.all`, and as the last point of `ma_history.all` (2023 107.438, 2024 105.735, 2025 106.732). Written by `update-cost-of-living.py`, retrieved 2026-12-11 from release BEA 26-54 of 10 December 2026. That release also revised the back-history down: 2022 109.431 → 109.279, 2023 107.675 → 107.438, 2024 105.757 → 105.735, so earlier printings of those three figures are superseded, not wrong. | ⏳ re-read by 2027-12-31 — BEA gives 15 December 2027 as the next RPP release on its own regional-price-parities page, read 2026-12-11. |
| **$100 buys** | **$93.69** in real purchasing power | derived: 100 ÷ 1.06732 = 93.693. Computed from the UNROUNDED 106.732, which is why it is $93.69 and not the $93.72 that a rounded 106.7 would give — worth knowing before anyone "corrects" it. Was $94.56 on the 2024 vintage; MA got relatively more expensive, it did not get cheaper | ⏳ re-read by 2027-12-31 — moves with the row above. |

| Figure | Value | Source | URL | How it is held up |
|---|---|---|---|---|
| Federal standard deduction TY2026 | $16,100 single / $32,200 MFJ | IRS Rev. Proc. 2025-32 | irs.gov/pub/irs-drop/rp-25-32.pdf | ⏳ re-read by 2027-11-30 — the IRS revenue procedure for the next tax year, issued each autumn. Re-read 2026-12-17: TY2026 confirmed in Rev. Proc. 2025-32 §4.14. The TY2027 revenue procedure is out (Rev. Proc. 2026-35, IR-2026-133, 5 Nov 2026, irs.gov/newsroom/irs-releases-tax-inflation-adjustments-for-tax-year-2027-taxpayers-continue-to-benefit-from-the-working-families-tax-cuts): $16,600 single and married filing separately, $33,200 MFJ, $24,925 head of household. |
| Social Security wage base 2026 | $184,500 | SSA contribution & benefit base | ssa.gov/oact/cola/cbb.html | ⏳ re-read by 2027-10-31 — the SSA contribution and benefit base, announced each October. Re-read 2026-12-17: 2026 confirmed at $184,500; the 2027 base is already published on the same page at $192,300. |
| MA income tax rate | 5.0% flat | M.G.L. c. 62 §4 | malegislature.gov | 🔒 statutory rate or citation; changes only when the law does |
| MA 4% surtax threshold TY2026 | $1,107,750 | M.G.L. c. 62 §§4(d), 5A; DOR | mass.gov/info-details/massachusetts-4-surtax-on-taxable-income | 🔒 statutory rate or citation; changes only when the law does |
| MA interest, dividends & long-term gains | 5% | M.G.L. c. 62 §4(a),(c) | mass.gov/info-details/massachusetts-income-tax-rates | 🔒 statutory rate or citation; changes only when the law does |
| MA short-term capital gains | 8.5% (cut from 12%, St. 2023 c. 50) | M.G.L. c. 62 §4(c) | same | 🔒 statutory rate or citation; changes only when the law does |
| MA motor fuel excise | **26.5¢/gal** (24¢ + 2.5¢ UST) | M.G.L. c. 64A §1; c. 21J §3 | mass.gov/info-details/motor-fuel-excise-tax | 🔒 statutory rate or citation; changes only when the law does |
| MA avg single-family tax bill FY2026 | $8,104 | DLS Municipal Databank, Average Single-Family Tax Bill, all 351 communities (read 2026-11-08) | dls-gw.dor.state.ma.us/reports/rdPage.aspx?rdReport=AverageSingleTaxBill.SingleFamTaxBill_wRange | ⏳ re-read by 2027-03-31 — DLS City & Town, which publishes the average bill each February |
| MA avg single-family assessed value FY2026 | $742,001 → 1.092% effective | DLS Municipal Databank, all 351 communities (read 2026-11-08) | same | ⏳ re-read by 2027-03-31 — DLS City & Town, which publishes the average bill each February |
| MA corporate & business excise FY2025 | $4.662B (superseded on `tax-burden-dashboard.html` by the FY2026 row below, Nov 2026) | DOR FY2025 close, Aug 2025 | mass.gov/news/fiscal-year-2025-revenue-collections-totaled-43708-billion | ⏳ re-read by 2027-09-30 — the DOR fiscal-year revenue close, published each August |
| MA 4% surtax collections FY2024 | **$2.416B** ($2,416.45M, vs $1.000B benchmark); DOR's July 2024 preliminary was $2.199B | DOR December surtax certification, 15 Dec 2025, appendix (adjusted FY2024 figure); July preliminary certified 24 Jul 2024 | mass.gov/doc/fy25-surtax-december-certification/download | 🔒 a closed fiscal year as adjusted by DOR on 15 Dec 2025. Re-read 2026-12-13. Corrected 2026-12-13: this row carried the July preliminary. |
| MA 4% surtax collections FY2025 | **$3.049B** ($3,048.97M, vs $1.300B benchmark); DOR's July 2025 preliminary was $2.987B | DOR December surtax certification, 15 Dec 2025 (final FY2025 figure); July preliminary certified 21 Jul 2025 | mass.gov/doc/fy25-surtax-december-certification/download | 🔒 a closed fiscal year, DOR's final December report. Re-read 2026-12-13. Corrected 2026-12-13: this row carried the July preliminary. |
| MA 4% surtax collections FY2026 | **$3.380B** ($3,380.32M, vs $2.400B benchmark, +$980M) — **DOR preliminary** | DOR, certified 20 Jul 2026 (period 4); FY2026 close 13 Aug 2026 | mass.gov/doc/fy26-surtax-certification-period-4/download | ⏳ re-read by 2027-01-06 — re-read 2026-12-30, 2026-12-26 and 2026-12-24 against DOR’s certification list (mass.gov/lists/certification-of-surtax-and-capital-gains-tax): FY26 surtax links still stop at period 4, no December letter posted, now 15 days past the §5I deadline of 15 Dec 2026. The period-4 letter itself says the revision “will be reflected in the December 2026 final report”. Note the §5I December letter is itself a PRELIMINARY certification, not a final one — FY25’s was dated 15 Dec 2025 and moved FY25 from $2,987,020,296.39 (period 4) to $3,048,967,824.29, +$62M/+2.1%, so expect this figure to move |
| MA capital gains tax FY2026 | **$3.136B** ($3,135,966,138.95), DOR's final FY2026 certification | DOR, G.L. c.29 §5G letter of 30 Nov 2026, mass.gov/doc/fy26-capital-gains-tax-certification-november-letter/download | ⏳ re-read by 2027-11-30 — the next §5G letter is due each 30 November. Letter downloaded and read in full 2026-12-21, which confirms this figure verbatim: “DOR hereby certifies that the amount of tax revenue estimated to have been collected from capital gain income was $3,135,966,138.95 during fiscal year 2026.” The dashboard table now carries this final figure; before 2026-12-21 it displayed the preliminary. The November letter replaces the preliminary <!--retired-quote-->$3.216B ($3,216,362,109.07, certified 20 Jul 2026)<!--/retired-quote-->, which was $80.4M higher. The letter states no benchmark and no surtax figure, so the $2.327B benchmark and the <!--retired-quote-->+$889M<!--/retired-quote--> gap that sat beside the preliminary are not carried; against that $2.327B the final figure would be about +$809M, which is our arithmetic, not DOR's. The $2.327B is not in the July period-4 letter either (re-read 2026-12-17; that letter gives only the <!--retired-quote-->$3.216B<!--/retired-quote--> total, and separately excludes $1.42B of capital gains revenue collected through the 4% surtax), so it rests on DOR's FY2026 revenue close of 13 Aug 2026 (mass.gov/news/fiscal-year-2026-revenue-collections-totaled-45542-billion), re-read 2026-12-18: footnote 4 there still reads "the full fiscal year 2026 budgeted capital gains tax benchmark equals $2.327 billion", so the benchmark stands. |
| MA total tax revenue FY2026 | **$45.542B**, +$1.928B / +4.4% vs benchmark | DOR FY2026 close, Aug 2026 | same | ⏳ re-read by 2027-09-30 — the DOR fiscal-year revenue close, published each August |
| MA 4% surtax collections FY2027, period 1 | $527,146,317.65 | DOR, §20 of c.28 of the Acts of 2023, certification letter of 19 Oct 2026 (period 1, 1 Jul–30 Sep 2026), mass.gov/doc/fy27-surtax-certification-period-1/download | ⏳ re-read by 2027-02-15 — the letter says this amount “is subject to revision in the Period 2 certification”. Period 1 of 4, not a year. Added 2026-12-21 from the letter. |
| MA capital gains tax FY2027, period 1 | $447,522,337.97 | DOR, G.L. c.29 §5G certification letter of 19 Oct 2026 (period 1, 1 Jul–30 Sep 2026), mass.gov/doc/fy27-capital-gains-tax-certification-period-1/download | ⏳ re-read by 2027-02-15 — subject to revision in the Period 2 certification, and the letter states it excludes capital gains tax collected through the 4% surtax. Period 1 of 4, not a year. Added 2026-12-21 from the letter. |
| **MA FY2026 revenue excluding surtax & capital gains** | **$38.945B, +$58M / +0.1% vs benchmark** | DOR FY2026 close — DOR publishes this subtraction itself | same | ⏳ re-read by 2027-09-30 — the DOR fiscal-year revenue close, published each August |
| MA FY2025 revenue excluding surtax & capital gains | $38.282B, +$52M / +0.1% vs benchmark | DOR FY2025 close, Aug 2025 | mass.gov/news/fiscal-year-2025-revenue-collections-totaled-43708-billion | 🔒 a closed fiscal year. |
| MA corporate & business excise FY2026 | $4.170B, −$580M / −12.2% vs benchmark, −10.7% YoY | DOR FY2026 close, Aug 2026 | same as FY2026 close | ⏳ re-read by 2027-09-30 — the DOR fiscal-year revenue close, published each August |
| MA households | 2,829,804 | Census ACS 2024 1-yr, B11001 | censusreporter.org/profiles/04000US25-massachusetts/ | ⏳ re-read by 2027-06-30 — the publisher's next release |
| MA aggregate household income | $408.376B | Census ACS 2024 1-yr, B19025 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| **MA mean household income** | **$144,312** (B19025 ÷ B11001) | Derived — the allocation divisor | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| MA population | 7,044,056 | Census ACS 2024 5-yr, B01003 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| MA share of national household income | 2.6918% (derived) | ACS B19025 ÷ national B19025 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| MA share of national population | 2.1032% (derived) | ACS B01003 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| US households | 132,737,144 | Census ACS 2024 1-yr, B11001 | censusreporter.org/tables/B11001/ | ⏳ re-read by 2027-06-30 — the publisher's next release |
| US aggregate household income | $15.171T | Census ACS 2024 1-yr, B19025 | censusreporter.org/tables/B19025/ | ⏳ re-read by 2027-06-30 — the publisher's next release |
| **Federal deficit FY2026** | **$1,992,473,224,352** — +12% on FY2025; Layer 5 of `tax-burden-dashboard.html` from Nov 2026 | U.S. Treasury, Final Monthly Treasury Statement Sept 2026, Table 1; CBO Monthly Budget Review, Summary for FY2026 (9 Nov 2026) gives $1,992B | api.fiscaldata.treasury.gov — mts_table_1 | ⏳ re-read by 2027-11-30 — the Final MTS for the federal fiscal year, published about three weeks after the 30 September close |
| Federal deficit FY2025 | $1.8T as CBO rounded it; Treasury final $1,775,369,189,818 (superseded on `tax-burden-dashboard.html` by the FY2026 row above, Nov 2026) | CBO Monthly Budget Review, Oct 2025 | cbo.gov/publication/61307 | 🔒 a closed federal fiscal year's final Treasury figure. Confirmed by the FY2026 call's own prior-year row. |
| **Federal corporate income tax receipts FY2026** | **$381,414,689,058** (net) — −15.6% on FY2025, a second consecutive double-digit fall | U.S. Treasury, Final Monthly Treasury Statement Sept 2026, Table 4 | api.fiscaldata.treasury.gov — mts_table_4 | ⏳ re-read by 2027-11-30 — the Final MTS for the federal fiscal year, published about three weeks after the 30 September close |
| Federal corporate receipts FY2025 | $452,089,303,420 — FY26 is −15.6% | same | same | 🔒 a closed federal fiscal year's final Treasury figure. Confirmed by the FY2026 call's own `prior_fytd_net_rcpt_amt`, to the cent. |
| Federal corporate receipts FY2024 | $529,866,802,638 — FY25 was −14.7% | same | same | 🔒 a closed federal fiscal year's final Treasury figure. |
| MA unfunded pension + OPEB (stock) | $52.7B total ($52,694,159,000) · $40.0B pension-only · $18,634/household (÷ 2,827,794 households, Census ACS 2025 1-yr B11001, the figure data/burden-constants.json and the dashboards use) | Pension: PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026, detail table, $39,973,752K. OPEB: Commonwealth ACFR FY2025, GASB 74 net OPEB liability of the State Retiree Benefits Trust at 30 Jun 2025, $12,720,407K. Two bases, each the newest published for its liability; MBTA excluded. Was $55.8B / $19,719 on the ACFR FY2024 basis until 2026-12-13 | mass.gov/doc/commonwealth-valuation-report-2026/download; macomptroller.org/wp-content/uploads/acfr_fy-2025.pdf | ⏳ re-read by 2027-03-31 — the FY2026 ACFR (OPEB at 30 Jun 2026; not posted when checked 2026-11-23). Re-read 2026-12-13. |
| MA annual pension appropriation FY2026 | $4.9B — ~8% of the state budget, **already in Layer 1** | Commonwealth budget FY2026 | same | 🔒 an enacted appropriation for a closed fiscal year. |
| **MA annual pension transfer FY2027** | **$5,130,518,640** ($5.13B, +4.0% on FY2026's $4,933,190,770) — **already in Layer 1**; the schedule filed January 2026 raises it 4.0% a year to FY2038, final amortization payment FY2039 | FY2027 enacted budget, outside Section 28, amending G.L. c.32 §22C(1); PERAC valuation as of 1 Jan 2026 | budget.digital.mass.gov/summary/fy27/outside-section-all/ | 🔒 an enacted transfer for the current fiscal year, set in statute. Re-read 2026-12-13. |
| **MA residential electricity, all-in** | **30.94¢/kWh** (Oct 2026) | EIA Electric Power Monthly Table 5.6.A via API v2 | api.eia.gov/v2/electricity/retail-sales/data/ | 🔄 written by `update-energy-dashboard.py` |
| **NH residential electricity, all-in** | **29.24¢/kWh** (Oct 2026) | same | same | 🔄 written by `update-energy-dashboard.py` |
| US / New England residential electricity | 18.64¢ (Oct 2026) / 28.14¢ (May 2026 — the newest New England figure in this repo. The MA and US cells are stamped from the EIA fetch by update-energy-dashboard.py; this one is not fetched, so it stays put until a newer New England figure is actually published here) | same | same | 🔄 written by `update-energy-dashboard.py` |
| **MA annual overpayment vs US average** | **$886/household** (Oct 2026) | Derived: (MA rate − US rate) × 7,200 kWh/yr | same | 🔄 written by `update-energy-dashboard.py` |
| **MA premium over the US average** | **+66%** (Oct 2026) | Derived: MA rate ÷ US rate − 1, EIA Table 5.6.A | same | 🔄 written by `update-energy-dashboard.py` |
| FL residential electricity — the dashboard’s low-rate comparison | 15.38¢/kWh (Oct 2026) | EIA Electric Power Monthly Table 5.6.A via API v2 | api.eia.gov/v2/electricity/retail-sales/data/ | 🔄 written by `update-energy-dashboard.py` |
| **MA electric policy charges** | **3.663¢/kWh** — EE 2.292 + NMRS 0.625 + SMART 0.583 + EV 0.104 + RE 0.050 + PSPF 0.008 + ESMP 0.001 (was 3.789 for 1 Jul - 31 Aug 2026) | Eversource MA filed rates, Rate R1, Greater Boston, eff. 1 Sep 2026 | eversource.com/docs/default-source/rates-tariffs/ema-greater-boston-rates.pdf | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| **Eversource R-1 bill at 600 kWh/month** | $225.75: supply 46.0%, distribution 26.1%, transmission 12.4%, **policy line items 9.7%**, customer charge 4.4%, decoupling and transition 1.2% (derived; policy items inside distribution and supply not counted) | Same rate summary; Basic Service fixed 17.323¢ from 1 Aug 2026 (NSTAR summary M.D.P.U. No. 1-26-E) | eversource.com/docs/default-source/rates-tariffs/ma-electric-supply-rate-archive/july-2026-summary-rate-table.pdf | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| **MA gas policy charges** | **60.39¢/therm** — EE 32.99 + GSEP 27.40, from 1 Nov 2026 (was 59.08 = EE 41.70 + GSEP 17.38) | Eversource Summary of NSTAR Gas Rates, R-1/R-3, eff. 1 Nov 2026 | eversource.com/docs/default-source/rates-tariffs/summary-rates-gas.pdf | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| MA gas commodity cost | **83.41¢/therm** (NSTAR GAF, 1 Dec 2026 - 30 Apr 2027; 86.44¢ in Nov) — **more than the policy riders in winter**; was 38.42¢ from 1 May 2026, less than the riders in summer | DPU, Information on Gas Supply and Delivery Charges (docket 13036) | mass.gov/info-details/information-on-gas-supply-and-delivery-charges | ⏳ re-read by 2027-05-31 — the next seasonal cost of gas, 1 May |
| MA electric distribution / transmission | 9.443¢ / 4.673¢ per kWh — excluded as infrastructure | same tariff | same | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| MA pension-only unfunded (stock) | $40.0B ($39,973,752,000) · 69.1% funded · $14,136/household (÷ 2,827,794, ACS 2025 1-yr) — SERS $13.61B (75.2%), MTRS $24.00B (65.2%), Boston Teachers $2.31B (55.5%), local COLA $46M. PERAC's executive-summary table shows $39.65B / 69.2%, $325M lower; the detail table is used. Was $42.1B / $14,877 (ACFR FY2024 sum) until 2026-12-13 | PERAC Commonwealth Actuarial Valuation Report as of 1 Jan 2026 (signed 19 Nov 2026), Section 3 detail table | mass.gov/doc/commonwealth-valuation-report-2026/download | ⏳ re-read by 2027-11-30 — PERAC's next Commonwealth valuation (1 Jan 2027), expected Oct–Nov 2027. Re-read 2026-12-13. |
| MA state/local accrual in the burden model | **$0 — excluded by design**, see note below | Scope decision | — | 🔒 a scope decision this project made and records, not a measurement. It changes only if the model's boundary changes. |

### ⚠️ The two MA median-income figures — do not merge them

| Vintage | Value | Concept | Use |
|---|---|---|---|
| Census **CPS ASEC** via FRED `MEHOINUSMAA646N` | **$118,500** | Median household income **2025** | Context / presets |
| Census **CPS ASEC**, same series | $112,300 | Median household income 2024 | superseded |
| Census **ACS 1-year** B19013 | **$106,539** | Median household income **2025** | Context / presets; `chartIncomeReal` (all states, `data/cost-of-living-latest.json` → `income.household_by_state`) |
| Census **ACS 1-year**, same table | $104,828 | Median household income 2024 | superseded |
| Census **ACS 5-year** B19013 | $103,960 | Median household income 2024 | `data/census-latest.json`, checked by check-consistency |
| Census **ACS 1-year** B19025 ÷ B11001 | **$144,312** | *Mean* household income | **Allocation divisor** |

CPS and ACS disagree by roughly $12K on the same concept (2025: $118,500 vs $106,539). Carry both and cite which one
any given chart uses — this is exactly the kind of thing a hostile reader finds first.

**Updated 2026-10-18.** CPS ASEC 2025 is published, so the dashboard moved to $118,500
(US $87,460, +35.5%). Two things were wrong before that and are worth recording: the
$113,900 this table carried was not the CPS 2024 value either — FRED gives $112,300 —
and the dashboard's US comparator read $83,730 against an actual $83,160.

**This section earned its keep on 2026-10-18.** An audit of the cost-burden table flagged
the income row as contradicting `census-latest.json`, and the first fix swapped it to ACS
5-year. That would have re-broken the defect closed on 2026-08-11. Reading this section is
what caught it. Keep it; it is doing work.

**~~Known defect to fix~~ — FIXED 2026-08-11.** `tax-budget-dashboard.html` labelled
$113,900 as "Census 2024 ACS"; it is the **CPS** figure and is now labelled "Census CPS
ASEC (2024)" in both places, with the $104,828 ACS comparator named inline. The same file
carried an unlabelled "$7,732/year" property tax figure; the hero stat, the prose and the
stat card now read **$8,113 (FY2026)**. The FY2025 county table keeps its own FY2025
source line — it was already labelled correctly and its county figures are FY2025.

**~~Open item~~ — CLOSED 2026-11-08.** `chartIncomeReal` used 113,900 for MA beside
seven other states of undocumented vintage. It is now ACS 2025 1-year B19013 for all
eight, one Census API call, written into `data/cost-of-living-latest.json`
(`income.household_by_state`) by `update-cost-of-living.py` and onto the chart by
`update-tax-budget-dashboard.py`; the real bars divide by BEA RPP 2024 from the same
feed. The cost-burden table stays on CPS, labelled, per the rule above. On ACS 2025,
New Hampshire ($106,759) edges Massachusetts ($106,539) nominally and, after RPP,
leads $102,490 to $100,739. `burden-constants.json` `medianHouseholdIncome_CPS` read
113,900 (no year of the series) and now reads 118,500 (2025).

**Never use a median as an allocation divisor.** Per-household shares must sum back to
the statewide pool, which only works with the mean. The reconciliation panel on the
burden dashboard checks this.

---

## 🏛️ State Budget — the scope reconciliation

> **Read this before quoting any Massachusetts budget total.** Three different numbers
> circulate for the same fiscal year. They are all correct; they are different scopes.
> Quoting one without naming its scope is how the same year ends up with three answers.

The official GAA workbooks split every account into four types. The **headline figure the
press release and the media quote is the first three, and excludes Intragovernmental
Service Spending.**

| Account type | FY24 | FY25 | FY26 GAA | FY26 *proj.* | **FY27 GAA** |
|---|---:|---:|---:|---:|---:|
| Budgetary Direct Appropriations | 53.384 | 54.749 | 57.905 | 61.661 | **60.292** |
| Section 2E Consolidated Transfer | 1.940 | 2.245 | 2.290 | 2.452 | **2.288** |
| Budgetary Retained Revenues | 0.739 | 0.724 | 0.779 | 0.764 | **0.836** |
| Intragovernmental Service Spending | 0.737 | 0.787 | 0.853 | 0.838 | **0.901** |
| **All four types** | 56.800 | 58.505 | 61.826 | 65.715 | **64.317** |
| **HEADLINE SCOPE** (first three) | 56.063 | 57.718 | 60.974 | 64.877 | **63.416** |

$B. Source: official mass.gov GAA export `gaabudgets.xlsx`. ✅ Verified Aug 2026.

**Proof the definition is right, not inferred:** 60.292 + 2.288 + 0.836 = **$63.416B**,
matching `summary-fy-27-enacted-budget-summary.csv`'s Total row of **$63,416,035,478** to
the dollar, and the press release's "$63.42 billion".

### Enacted budgets FY2018–FY2027, headline scope (`GAA_SIGNED` + `FY27_GAA`)

| Fiscal year | Enacted, headline scope ($B) | Source | How it is held up |
|---|---:|---|---|
| FY2018 | 40.197 | `gaabudgets` FY21 workbook; statewide summary TOTAL $40,196,899K (budget.digital.mass.gov/bb/gaa/fy2018) | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2019 | 41.883 | `gaabudgets` FY21 workbook; statewide summary TOTAL $41,883,308K (bb/gaa/fy2019) | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2020 | 43.590 | `gaabudgets` FY21 workbook | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2021 | 46.459 | `gaabudgets` FY24 workbook | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2022 | 48.085 | `gaabudgets` FY25 workbook | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2023 | 52.444 | `gaabudgets` FY26 workbook | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2024 | 56.063 | `gaabudgets` FY27 workbook | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2025 | 57.718 | `gaabudgets` FY27 workbook | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2026 | 60.974 | `gaabudgets` FY27 workbook (after overrides; the FY26 workbook read 60.904 at signing) | 🔒 an enacted General Appropriation Act total. The year is closed and the enacted figure is final. |
| FY2027 | 63.416 | `gaabudgets` FY27 workbook | ⏳ re-read by 2027-07-31 — the enacted FY2027 total can still move on a supplemental; final after the year closes |
| Growth, FY2018 to FY2026 | +51.7% (derived) | above | ⏳ re-read by 2027-07-31 — derived from the GAA rows above |
| Growth, FY2018 to FY2027 | +57.8% (derived) | above | ⏳ re-read by 2027-07-31 — derived from the GAA rows above |

Each year is taken from the newest workbook that carries it (budget.digital.mass.gov,
summary/fyNN/downloads), because a later workbook restates the year after overrides. Every
workbook that carries a year agrees on it to the nearest $1M, except FY26 as noted. The series
this replaced on the dashboard (39.4, 42.7, 44.6, 45.9, 49.7, 52.7, 56.2, 57.8, 60.9) mixed
scopes and was off by up to $1.6B in both directions; it had put FY2018-to-FY2026 growth at
+54.6%.

### FY2027 enacted — key figures

| Figure | Value | Source | How it is held up |
|---|---|---|---|
| FY2025 actual spending (tax-page hero) | **$63.3B** ($63.303B, against $57.567B enacted) | GAA workbook exports gaabudgets.xlsx / gaaspend.xlsx, 913-account like-for-like scope | 🔒 a closed fiscal year. The hero read $64B until 2026-12-24: the Comptroller’s wider scope, on a page that uses $63.303B everywhere else |
| FY2027 GAA, headline scope | **$63.416B** (+4.01% over FY26) | H.5555, signed 9 Jul 2026 | 🔒 H.5555, signed 9 July 2026. A signed act. |
| **Governor's vetoes** | **$0 — none.** Signed the conference report untouched | Globe / CommonWealth Beacon, 9 Jul 2026 | 🔒 a matter of record on a signed act: none were cast. |
| Votes | Senate 39–1, House 142–6 | State House News | 🔒 recorded roll calls. A vote is not re-taken. |
| Chapter 70 | **$7,658,399,506** (+$793.5M, +11.6%) — *final year of the SOA ramp* | `sect3.xlsx` | 🔒 an enacted line in a signed act. |
| — municipal / regional split | $6,695,466,289 / $962,933,217 | same | 🔒 an enacted split in a signed act. |
| Unrestricted General Government Aid | **$1,363,109,516** (+$40M, +3.0%) | same | 🔒 an enacted line in a signed act. |
| SpEd Circuit Breaker | $654.6M (+35.0%); $806.6M incl. Fair Share supp. | `gaabudgets.xlsx` | 🔒 an enacted line in a signed act. |
| Fair Share surtax deployed | ~$2.7B (~64% education / ~36% transportation) | MTF | ⏳ re-read by 2027-01-31 — Mass Taxpayers Foundation analysis. **Superseded in substance by the CTHRU rows below**, which put FY2026 actual spending at $2.281B and the split at ~74/26 once Student Opportunity Act Expansion is read as education. Kept as a cross-reference because MTF reached its split independently and the disagreement is worth seeing. |
| Emergency Assistance family shelter | $259.9M (−6.0%; was $325.3M in FY24) | `gaabudgets.xlsx` | 🔒 the FY2027 enacted line. Actual spending against it is written by update-immigrant-spending.py and is a different measure. |
| State Retiree Benefits Trust (OPEB) deposit | **$400M**, down from $550M in FY24 (−27%) | line 1595-6152 | 🔒 an enacted line (1595-6152) in a signed act. |
| Line items in `tax-budget-dashboard.html` | 860, **all 860 verified against the official GAA** | `gaa1.xlsx` diff | ⏳ re-read by 2027-07-31 — re-diff the dashboard against gaa1.xlsx for FY2028 |

### ⚠️ Enacted ≠ spent — the supplemental gap

Like-for-like (identical 913-account universe, headline scope, inter-fund transfer lines
excluded from both sides):

| FY | Enacted | Actual / projected | Overrun |
|---|---:|---:|---:|
| FY24 | 55.870 | 55.958 | +0.2% |
| FY25 | 57.567 | 63.303 | **+10.0%** |
| FY26 | 60.956 | 64.859 (**projection, not an actual**) | **+6.4%** |
| FY27 | 63.400 | — not begun | — |

Plotted as `h5Outturn` on `tax-budget-dashboard.html`, and from 2026-11-22 as a
separately-labelled projection series on `chartBudget` and `chartBudgetGap` too
(`GAA_FY26_PROJECTED` / `GAA_FY26_ENACTED_LFL`).

> **The FY2026 outturn is a projection and must stay labelled as one.** It is the
> Executive Office for Administration and Finance’s figure, *not* the
> Comptroller’s — budget.digital.mass.gov FY27 financial statements, note 1:
> “Figures represent Executive Office for Administration and Finance revenue and
> spending projections **as of January 28, 2026**.” The FY2026 statement is “based
> on actual expenditures and projected for the remainder of the fiscal year”, so
> it was struck with roughly seven months of FY2026 actuals and five projected.
> ⏳ **Replace with the actual when the Comptroller files the FY2026 Statutory
> Basis Financial Report — due about Jan–Feb 2027.** Do not set that reminder for
> the autumn: every SBFR from FY1997 to FY2021 filed in Oct/Nov, but FY2022 filed
> 23 Dec 2022, FY2023 16 Feb 2024, FY2024 19 Feb 2025 and FY2025 30 Jan 2026.
> macomptroller.org/sbfr, read 2026-11-22.

> **CTHRU is not a drop-in substitute for this series.** Dataset `kv7m-35wn`
> (Comptroller, feed refreshed 2026-11-20) gives FY2026 `total_expenses` of
> **$69.803B** and `supplemental_budget_appropriations` of **$2.046B** over 3,276
> accounts. But its FY2025 total is $67.715B, and dropping the 21 Transfer/XFR
> accounts ($5.725B) leaves $61.99B — neither reproduces this table’s own
> $63.303B, which is a 913-account like-for-like from the GAA workbook exports.
> Different account universes; quote CTHRU figures on their own terms, never
> arithmetically combined with the rows above.

**FY25 gap = $5.736B** (63.303 − 57.567), used everywhere on `tax-budget-dashboard.html`
(constants `GAA_FY25_ACTUAL` / `GAA_FY25_ENACTED_LFL`). Label it **supplemental spending above
the enacted budget, not waste**. It replaced a $6.2B figure computed as a House Ways & Means
outturn ($64.0B) minus the signed headline ($57.8B), two different scopes.

> **Do not compute this by summing `gaaspend.xlsx` raw.** That file contains inter-fund
> transfer accounts — `1595-0029` (GF → Education & Transportation Fund) alone is **$5.3B**
> in FY25 — which were never appropriated and appear on only one side. Summing raw
> overstates the FY25 "overrun" as +25.7% instead of the true +10.0%. Exclude accounts whose
> description begins *Transfer* or *XFR*, and restrict to accounts present in both workbooks.

### Growth since FY2018 — the four bars on `chartGrowth`

| Series | FY2018 | FY2026 | Growth | Source | How it is held up |
|---|---|---|---|---|---|
| **Money actually spent** | $39.879B | $64.196B | **+61.0%** | CTHRU `kv7m-35wn`, `total_expenses` by fiscal year, Transfer/XFR accounts excluded at both ends (read 2026-11-22; feed refreshed 2026-11-20) | ⏳ re-read by 2027-02-28 — CTHRU posts daily but FY2026 is still settling; the Comptroller's SBFR lands Jan–Feb 2027 |
| Signed budgets (GAA) | $40.197B | $60.974B | +51.7% | `gaabudgets` workbooks, headline scope — see the GAA table above | 🔒 enacted totals for closed years |
| Taxpayer income | $472.389B | $719.960B | **+52.4%** | BEA Total Personal Income in Massachusetts via FRED `MAOTOT`, quarterly SAAR, averaged Jul–Jun (read 2026-11-22) | ⏳ re-read by 2027-10-31 — each autumn after BEA's Q2 release, which carries the annual update. Written 2026-11-22 with a date three weeks already past; caught by the lapse check added the same day, which is the whole reason that check now exists |
| Inflation | 248.131 | 327.645 | +32.0% | BLS CPI-U US city average, SA (`CUSR0000SA0` / FRED `CPIAUCSL`), averaged Jul–Jun | ⏳ re-read by 2027-08-31 — the Jul–Jun average needs June CPI, which BLS publishes mid-July, so FY2027 is first computable in August 2027. FY2026 is closed and this figure is final for it. |

> **The income figure moved 3.5 points in November 2026 and reversed a headline.**
> It read +48.9% from a July 2026 retrieval. Re-reading on 2026-11-22 gave +52.4%.
> Two causes, and the **smaller** one was the only one the old code comment had
> anticipated: 2026Q2 posted on 30 Sep 2026 (worth ~0.5 points), but that same BEA
> release carried the **2026 annual update of the National Economic Accounts**, which
> revised quarters already banked (~1.8 points). A reminder phrased "re-check once the
> next quarter posts" does not catch a revision to periods you already hold. Re-read
> the whole fiscal year.
>
> The consequence: against **signed budgets** (+51.7%) income at +52.4% is *ahead*, so
> the alert heading "Spending Outpaces Income and Inflation" no longer held on that
> basis. The comparison was re-based on money actually spent, where the gap is wider
> than the page had ever claimed — 8.6 points against income and 28.9 against
> inflation, where it previously said 2.8 and 19.6.

> **The two spending rows are different measures and must not be mixed.** CTHRU covers
> a wider account universe than the 913-account like-for-like behind `GAA_FY25_ACTUAL`
> and `GAA_FY26_PROJECTED`. Use the CTHRU row for a growth RATE from one consistent
> series; never subtract it from or add it to those levels. Robustness check on the
> transfer exclusion: leaving Transfer/XFR accounts IN gives $43.319B → $69.803B =
> +61.1%, against +61.0% with them out, so the rate does not turn on that choice.

> **FY2026 CPI is an 11-month mean and always will be.** October 2025 was never
> published. That is a permanent hole, not a month still to come, so do not "fix" the
> mean later by looking for it.

### Fair Share surtax — collected against actually spent

Collections are DOR's newest figures: FY2024 and FY2025 as revised in DOR's December
certification of 15 Dec 2025 (mass.gov/doc/fy25-surtax-december-certification/download),
FY2026 the July 2026 **preliminary** (mass.gov/doc/fy26-surtax-certification-period-4/download).
Fund flows are CTHRU (Socrata): spending `kv7m-35wn` (`total_expenses`), appropriation =
`original_enacted_budget` + `supplemental_budget_appropriations`; revenue `kcy7-ivxi`.
Spending, appropriation, transfer and carry-forward columns re-read 2026-12-13 (rows
updated 2026-12-08) in E:/Research/Keller-2026-12-13/shelter-surtax-check.md, Task 2a.

| FY | Collected (DOR) | Into fund 2017 | Appropriated (funds 2017+2019) | Spent (funds 2017+2019) | Transferred out, spent elsewhere | Carried into next FY | Share of collections spent |
|---|---:|---:|---:|---:|---:|---:|---:|
| FY2024 | $2.416B | $2.215B | $1.000B | $0.902B | $0.025B | $0.071B | 37% |
| FY2025 | $3.049B | $3.016B | $2.461B | $1.218B | $0.101B | $1.212B | 40% |
| FY2026 ★ | $3.380B (DOR preliminary) | $2.961B | $2.705B | $2.281B | $0.311B | $1.301B | 67% |
| **FY2024–26** | **$8.846B** | **$8.192B** | **$6.166B** | **$4.401B** | **$0.437B** | **$1.301B** at end of FY2026 | **50%** |

★ FY2026 collections are DOR's July preliminary. ⏳ re-read by 2027-01-06: DOR's
December FY2026 surtax letter was due 15 Dec 2026 (M.G.L. c.29 §5I); it was still not posted on 2026-12-30.
**Corrected 2026-12-13:** this table carried DOR's July preliminaries for FY2024 and
FY2025 ($2.199B, $2.987B; total $8.566B, 51% spent). DOR revised both upward on
15 Dec 2025.

**Where the $8.846B went, FY2024–26** (each leg from the columns above; $M):
- **$6,166.1M appropriated.** Of it, **$4,400.5M spent** from the surtax funds,
  **$436.5M transferred out and spent from other accounts** (MBTA Workforce/Safety
  Reserve 1596-2427 $36.0M + $184.8M; EEC rate increase 1596-2434 $25.0M + $65.0M;
  Child Care Supports 1596-2452 $83.0M; state university formula 1596-2601 $21.7M;
  community college formula 1596-2602 $21.0M), **$1,300.9M carried into FY2027**, and
  $28.2M reverted. 4,400.5 + 436.5 + 1,300.9 + 28.2 = 6,166.1.
- **$2,679.6M never appropriated** by 30 Jun 2026 (8,845.7 − 6,166.1). About
  **$548.8M** of it sits in the Education and Transportation Reserve Fund 2018
  ($517.6M of transfers plus $31.2M of interest), and most of the rest in fund 2019.
- Spent plus transferred-and-spent is $4,837.0M, 54.7% of collections and 78.4% of
  appropriations. The gap is mostly money the Legislature has not appropriated, not
  money appropriated and left unspent.

FY2027 is part-year: $0.841B spent by 2026-11-22 (fund 2017 $0.235B, fund 2019
$0.606B).

**FY2026 split, CTHRU's own `cabinet_secretariat_name`:** Education $1,193.8M
(52.3%), MassDOT $582.3M (25.5%), Administration & Finance $504.4M (22.1%), other
$0.4M. The A&F bucket is almost entirely **Student Opportunity Act Expansion,
$496.9M**, education money booked to A&F because it runs through a 1596-series
transfer account. Reclassifying that one line gives **74% education / 26%
transportation**. Both are published on the page; the reclassification is named
as a judgement rather than folded in silently.

> **Four funds carry surtax money and the fourth is easy to miss.** 2017
> Education and Transportation Fund (the main one); 2018 Education and
> Transportation Reserve Fund — **revenue only, has never appeared in the
> spending dataset at all**, $548.8M over FY2024–26 ($517.6M of transfers plus
> $31.2M of interest) and not a dollar out; 2019 Education and Transportation Innovation and Capital
> Fund; and 2006 Student Opportunity Act Investment Fund, which **predates the
> surtax** (receipts from FY2022) and is excluded.

> **Count the inflow ONCE, at fund 2017.** Funds 2018 and 2019 also receive
> OPERATING TRANSFERS — $1.019B/$1.462B/$0.470B into 2019 and
> $0.180B/$0.255B/$0.083B into 2018 — but those are sweeps of fund 2017's
> unspent balance, not new surtax. Adding them puts FY2025 receipts at $4.5B
> against DOR's $3.049B. The arithmetic confirms the sweep: 2017 took
> in $3.016B and spent $1.218B, leaving $1.798B, against $1.717B swept out.

> **What makes 2017 the surtax fund is evidence, not assumption.** Its inflow
> matched DOR's July certifications to within ~1% two years running ($2.215B vs
> $2.199B; $3.016B vs $2.987B). Against DOR's revised figures of 15 Dec 2025 the
> match is looser: $2.215B vs $2.416B in FY2024 (−8.3%) and $3.016B vs $3.049B in
> FY2025 (−1.1%). The money arrives as OPERATING TRANSFERS, not tax receipts,
> because DOR banks the surtax in the General Fund first. FY2026 is also loose,
> $2.961B against $3.380B certified.

> **Spending is summed across 2017 and 2019 and needs no netting.** Fund 2017's
> only account matching "transfer" is MTTF Transfer for RTA Workforce
> Development, $25M, which is a programme line rather than a fund sweep.

⏳ Re-read by 2027-02-28, with the FY2026 SBFR, and re-run the DOR-vs-fund-2017
match each year — if that match breaks, the attribution behind every figure in
this section breaks with it.

### ⚠️ Local-aid CSV ingestion gotcha

`summary-fy-27-local-aid-aid-to-municipalities.csv` carries a **`Total Municipal Aid`
footer row inside the data body**, plus a blank row before it. A naive `read_csv().sum()`
double-counts it and reports Chapter 70 at **$13.39B instead of $6.70B** — a 100%
overstatement. Filter out any row whose municipality name contains "Total" before
aggregating. The per-town figures themselves are correct.

Note also that the municipal CSV **omits regional school districts** (Triton, Pentucket,
Whittier and the rest). Regional Ch70 flows to the *district*, not the member towns, which
is why Newbury, Rowley, West Newbury and Salisbury show only $13K–$19K of Chapter 70 and
are effectively UGGA-only. Use `sect3.xlsx` when districts matter.

---

## 🗽 Tax Burden — New Hampshire

| Figure | Value | Source | URL | How it is held up |
|---|---|---|---|---|
| NH individual income tax | **0%** — I&D repealed 1 Jan 2025 | NH DRA; HB 2 (2023) ch. 79 §§86-88 | revenue.nh.gov/news-and-media/repeal-nh-interest-and-dividends-tax-now-effect | 🔒 statutory rate or citation; changes only when the law does |
| NH I&D rate history | 5% → 4% (2023) → 3% (2024) → 0% (2025) | NH DRA | revenue.nh.gov/taxes-glance/interest-dividends-tax | 🔒 statutory rate or citation; changes only when the law does |
| NH capital gains tax | **None — never levied** (not a 2025 change) | NH DRA | revenue.nh.gov/taxes-glance | 🔒 statutory rate or citation; changes only when the law does |
| NH general sales tax | None | NH DRA | revenue.nh.gov | 🔒 statutory rate or citation; changes only when the law does |
| NH Meals & Rooms tax | 8.5% | RSA 78-A | revenue.nh.gov/taxes-glance/meals-rentals-tax | 🔒 statutory rate or citation; changes only when the law does |
| NH Business Profits Tax | 7.5% | RSA 77-A | revenue.nh.gov/taxes-glance/business-taxes | 🔒 statutory rate or citation; changes only when the law does |
| NH Business Enterprise Tax | 0.55% on compensation + interest + dividends paid | RSA 77-E | same | 🔒 statutory rate or citation; changes only when the law does |
| NH Real Estate Transfer Tax | $0.75 per $100, **each side** | RSA 78-B | revenue.nh.gov | 🔒 statutory rate or citation; changes only when the law does |
| NH households | 570,689 | Census ACS 2024 1-yr, B11001 | censusreporter.org/profiles/04000US33-new-hampshire/ | ⏳ re-read by 2027-06-30 — the publisher's next release |
| NH aggregate household income | $73.393B | Census ACS 2024 1-yr, B19025 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| **NH mean household income** | **$128,604** (B19025 ÷ B11001) | Derived — allocation divisor | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| NH median household income 2024 | $99,782 | Census ACS 2024 1-yr, B19013 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| NH population | 1,394,868 | Census ACS 2024 5-yr, B01003 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| NH share of national household income | **0.4838%** (derived) | ACS B19025 ÷ national B19025 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| NH share of national population | 0.4165% (derived) | ACS B01003 | same | ⏳ re-read by 2027-06-30 — the publisher's next release |
| **NH average municipal property rate 2025** | **$15.83 per $1,000 → 1.583%** (was $20.96 in 2019) | NH Fiscal Policy Institute | nhfpi.org/resource/property-taxes-in-new-hampshire-how-they-work-and-how-they-compare/ | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| NH per-capita property tax FY2022 | $3,388 — **2nd highest state**, behind NJ $3,617 | NHFPI | same | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| NH property tax reliance | 60% (NHFPI) vs 63–64% (InDepthNH) — **carry both** | NHFPI / InDepthNH | same | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| **NHRS unfunded liability** | **$5.58B**, 68.6% funded (30 Jun 2024) · $9,778/household | NHRS ACFR + GASB 67/74, FY2025 release | nhrs.org/docs/default-source/gasb/ | ⏳ re-read by 2027-03-31 — the annual comprehensive financial report |
| NH municipal rate range | $2.62 – $36.54 per $1,000 | InDepthNH, Apr 2026 | indepthnh.org | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| NH property tax share of state+local revenue | 63–64% | InDepthNH / NHFPI, Apr 2026 | same | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| **NH business taxes FY2025 (BPT+BET)** | **$1,095.6M** FY2025 final (the Annual Comprehensive Financial Report amount); FY2026 preliminary accrual $1,124.9M, Gen $688.0M + Ed $436.9M, +2.7% | NH DAS Monthly Revenue Focus, June FY2026 Preliminary Accrual (its FY2025 comparator column) | das.nh.gov/accounting/FY%2026/FY26_June_Revenue_Focus_Preliminary_Accrual.pdf | ⏳ re-read by 2027-01-31 — NH DAS says audited FY2026 statements follow on or before 31 December 2026, and the preliminary accrual can still change. Re-read 2026-12-17: FY2025 moved from the preliminary accrual <!--retired-quote-->$1,102.6M (Gen $670.5M + Ed $432.1M)<!--/retired-quote--> to the final $1,095.6M. The tax-burden model uses the FY2026 preliminary total, to match Massachusetts' FY2026 vintage. |
| NH business taxes FY2024 | $1,217.9M (FY25 final is −10.0%, and −13.0% vs the $1,259.0M plan; derived, with FY2024 and the plan as read in the FY2025 report. Earlier this said <!--retired-quote-->−9.5% and −12.4%<!--/retired-quote--> against the preliminary) | same | same | 🔒 a closed New Hampshire fiscal year's final revenue figure. |
| NH BPT / BET split | 75% / 25% — **assumed** | DAS publishes them combined; split needs NH DRA | revenue.nh.gov/taxes-glance/business-taxes | ⚠️ Split unverified |
| NH Interest & Dividends revenue FY2025 | $72.7M FY2025 final, down 60.6% from FY2024's $184.3M (derived; FY2024 as read in the FY2025 report); FY2026 preliminary accrual $0.5M, down 99.3%, the tax having been repealed from 1 January 2025 | NH DAS, June FY2026 Preliminary Accrual (its FY2025 comparator column) | same | ⏳ re-read by 2027-01-31 — as the row above. Re-read 2026-12-17: FY2025 moved from the preliminary accrual <!--retired-quote-->$90.8M, down 50.7%<!--/retired-quote--> to the final $72.7M. |
| NH General + Education Fund revenue FY2025 | $3,101.1M FY2025 final total receipts; FY2026 preliminary accrual $3,269.6M, +5.4%, $170.0M (5.5%) above plan, including $103.8M of tax-amnesty receipts (December 2025 to February 2026); without amnesty, subtotal receipts of $3,165.8M, $71.2M above plan | NH DAS, June FY2026 Preliminary Accrual (its FY2025 comparator column) | same | ⏳ re-read by 2027-01-31 — as the row above. Re-read 2026-12-17: FY2025 moved from the preliminary accrual <!--retired-quote-->$3,122.7M, 1.3% below plan<!--/retired-quote--> to the final $3,101.1M; FY2025's plan was not re-read, so no versus-plan figure is carried for it. |
| NH road toll (gas) | **23.75¢** = 22.2¢ toll + ~1.55¢ oil discharge surcharge | RSA 260:32 (base $0.18, +4.2¢ per 2014 SB 367); RSA 146-A | gc.nh.gov/rsa/html/XXI/260/260-32.htm | 🔒 statutory rate or citation; changes only when the law does |
| NH BET share of business taxes | 25.7% (5-yr TY2019–23 avg); TY2023 BET = $253M | NHFPI | nhfpi.org/resource/business-enterprise-tax-rate-decreases-have-lowered-revenue-with-limited-economic-benefit/ | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| NH BET rate history | 0.75% → 0.72% (2016) → 0.675% (2018) → 0.6% (2019) → 0.55% (2022–) | NHFPI | same | ⏳ re-read by 2027-06-30 — the NHFPI/InDepthNH analysis it rests on |
| **NH electric policy charges** | **0.618¢/kWh** — System Benefits Charge, the only mandated rider | Eversource NH filed tariff, Rate R | eversource.com/…/electric-delivery-rates/nh | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| **NH gas policy charges** | **16.30¢/therm** — Liberty EnergyNorth LDAC (a *ceiling*, bundles mechanisms MA excludes) | NHPUC DG 24-098; see also DE 25-071 | new-hampshire.libertyutilities.com | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| NH electric distribution / transmission | 6.727¢ / 4.445¢ per kWh — excluded as infrastructure | Eversource NH Rate R | same | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| NH stranded cost recovery | **−0.148¢/kWh — a credit, not a charge** | Eversource NH Rate R | same | ⏳ re-read by 2027-01-31 — the filed tariff, when the next rate change takes effect |
| NH state/local accrual in the burden model | **$0 — excluded by design**, same rule as MA | Scope decision | — | 🔒 a scope decision this project made and records, not a measurement. It changes only if the model's boundary changes. |

### 🚫 Why pension debt is excluded from the burden calculators

The burden dashboards count what a household **pays**. An unfunded pension liability
isn't billed to anyone — it's a claim on future tax capacity, and the portion collected
today arrives through the appropriation funded by the income and property taxes Layer 1
already counts. Counting it again in Layer 5 double-counts.

It also cannot be sourced symmetrically across the border, in two opposite directions:

| | Massachusetts | New Hampshire |
|---|---|---|
| OPEB (retiree health) | **included** in the $52.7B — $12.7B, only 18.1% funded (ACFR FY2025) | **not sourced** |
| Municipal systems | **mostly excluded** — the $40.0B is MTRS + SERS + Boston Teachers (+ $46M local COLA); PERAC tracks ~104 | **included** — NHRS is one statewide system |

Use **$40.0B MA vs $5.58B NH** for any pension-to-pension read, and carry the caveat.
The stocks are disclosed beside Layer 5 on both dashboards; the full story lives in
`pension-dashboard.html`.

**Removing it improved the analysis.** Layer 5 is now entirely federal and therefore
genuinely identical on both sides of the border, and the compression finding now holds at
$75k — the old asymmetric placeholders (MA $2,000 vs NH $1,600) had been manufacturing a
$400 NH advantage out of pure guesswork.

### ⚡ The Layer 4 inclusion rule

> A charge is a **policy cost** if it exists because of a legislative or regulatory
> mandate, rather than because of the physical cost of generating and delivering energy.

Excluded on both sides as infrastructure or mechanism: distribution, transmission,
revenue decoupling, regulatory reconciliation, stranded cost, customer charge.

Electricity is genuinely like-for-like — both figures are **Eversource**, the same
company on both sides of the border. Gas is not: Eversource doesn't serve NH gas, so
that side is Liberty EnergyNorth.

**Both figures are conservative in the same direction.** MA's is a **floor** — its own
tariff footnote places the Long Term Renewable Contract Adjustment (83C/83D offshore
wind), Solar Program Cost Adjustment and Grid Modernization *inside* the Distribution
charge, unbroken out, and RPS/CES sits inside supply. NH's gas figure is a **ceiling** —
the LDAC bundles mechanisms MA excludes. So the true gap is wider than stated.

**Headline finding: Massachusetts gas policy charges cost more than the gas itself in summer,
not in winter.** May to October 2026 the riders were 59.08¢/therm against 38.42¢ for the gas. From 1 Dec 2026 the gas costs
83.41¢ and the riders 60.39¢. The prior 18¢ placeholder understated the riders by over 3×.

Worth watching separately: **NH electricity rose 13.8% year over year while MA fell
3.6%.** Whatever advantage NH holds on the meter is closing fast.

### ⚠️ NH median property tax bill — sources disagree, carry all three

| Value | Effective rate | Source |
|---|---|---|
| $6,530 | 1.82% | Ownwell |
| $6,707 | 1.46% | SmartAsset |
| $5,680 | — | World Population Review (median across counties) |

The dashboard uses 1.71%, derived from the ~$17.10 per $1,000 statewide average total
rate, which is the cleanest of the four. **Note this is a rate on *assessed* value** —
NH DRA publishes equalization ratios precisely because assessed and market values
diverge, so applying it to a market price overstates the bill.

### The constants-consistency rule

`households × meanHouseholdIncome ÷ incomeShare` **must return the same national
aggregate for every state.** Before this was enforced, MA implied a $14.91T national
total and NH implied $17.50T — a 17.3% disagreement that made the "federal borrowing is
identical across the border" claim false by $2,674 on a line captioned *"Identical
basis"*. `update-burden-constants.py` now fails the build if this breaks.

---

## ⚡ Energy

Figures on `energy-dashboard.html`. Refreshed by `update-energy-dashboard.py` and `update-fuel-prices.py` on the 2nd and 26th, so the rate series carries the feed mark; the legislative analysis beside it does not and is dated to the document it reads.

| Figure | Source | Updated |
|--------|--------|---------|
| Residential Electricity Rates — MA vs. Selected States (¢/kWh) | EIA Electric Power Monthly Table 5.6.A, Oct 2026 | 🔄 Oct 2026 |
| MA Rate Premium Over National Average — Historical | EIA, annual residential average rates | 🔄 |
| MA Electricity Bill Breakdown (Typical Residential) | Eversource/National Grid rate schedules; DPU filings | — |
| MA vs. National Rate Gap Over Time | EIA Electric Power Monthly | 🔄 |
| Annual Impact Per Household | EIA Jun 2026, bill text analysis | Jun 2026 |
| Where the "Savings" Actually Come From | Bill sections analyzed against verified Eversource rate breakdown | — |
| State Comparison — Monthly Bill at 600 kWh | EIA Jun 2026 rates × 600 kWh/month | 🔄 Jun 2026 |
| The $14.9B Claim — Credibility Breakdown | S.3143 fact sheet (June 24, 2026); @DuncanBurnsMA analysis | June 2026 |
| Savings Claims by Category — $M Over 10 Years | S.3143 Senate fact sheet | — |
| Annual Per-Household Reality Check | EIA | 🔄 |
| What S.3143 Doesn't Touch — The Structural Cost Drivers | EIA; RGGI Inc.; DPU rate orders; ISO-NE. These policy-driven costs persist regardless of S.3143 passage | — |
| RGGI Carbon Tax — MA Auction Proceeds by Year ($M) | RGGI Inc | — |
| How RGGI Proceeds Are Spent (All RGGI States) | RGGI Proceeds Report 2023 | 2023 |
| What BCCE Actually Covers vs. Your Full Bill | Eversource rate schedules; BCCE program data; DPU filings | — |
| BCCE "Savings" vs. Mandate Premium — Annual $ | BCCE program ($200/yr avg); EIA rate data ($747/yr overpayment vs US avg at 600 kWh/mo) | — |
| Boston's Emissions by Sector (2023 Inventory) | Boston GHG Inventory 2023; 2030 Climate Action Plan, p.33 | 2023 |
| What $200/yr in BCCE Savings Looks Like Against the Full Mandate Stack | EIA rates; DPU filings; RGGI Inc.; Eversource/NGrid rate schedules; BCCE program data | — |

---

## 🏛️ Pensions

Figures on `pension-dashboard.html`. Maintained by hand against the actuarial reports and the Commonwealth’s own accounts; there is no feed behind it.

| Figure | Source | Updated |
|--------|--------|---------|
| Unfunded Liabilities by Category | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026 (SERS $13.6B, MTRS $24.0B, Boston Teachers $2.3B); Commonwealth ACFR FY2025, GASB 74 (state OPEB $12.7B, 30 June 2025); MBTA pension from the ACFR FY2025 ($1.780B) | 1 Jan 2026 / FY2025 |
| Funded Ratio by System | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026 (SERS 75.2%, MTRS 65.2%, Boston Teachers 55.5%); PERAC Jan 2025 Funded Ratio List (municipal median 75.3%); ACFR FY2025 (state OPEB 18.1%); MBTA FY2024 | 1 Jan 2026 / FY2025 |
| Employer Pension Cost as % of Payroll (SERS), 2001–2024 | Public Plans Database (publicplansdata.org), PPD ID 50 | — |
| Net State Deficit Trend (FY2015–2025) | Commonwealth ACFR FY2025 ten-year schedule (FY2016–FY2025), ACFR FY2024 for FY2015; read 2026-12-24. Corrected then: FY2016, FY2017, FY2019 and FY2021 matched neither audit (FY2021 read 66.8; both print 75.8) | FY2015–FY2025 |
| SERS Funded Ratio vs. National Average, 2001–2024 | Public Plans Database (PPD ID 50) | — |
| SERS Net Assets Growth ($B), 2001–2024 | Public Plans Database | — |
| Actual Returns vs. Assumed Rate (SERS) | Public Plans Database; PRIT ACFR | — |
| Assumption Sensitivity: What If Returns Miss? | ACFR FY2024 sensitivity disclosures (illustrative) | FY2024 |
| PRIT Asset Allocation (FY2024) | Public Plans Database; PRIT ACFR FY2024 | FY2024 |
| Allocation Shift: 2001 → 2024 | PPD — note PE tripled from 5.6% to 17.0% | — |
| Annual Returns vs. 7% Target, 2001–2024 | Public Plans Database (PPD ID 50) | — |
| FY2024 Returns by Asset Class (Net) | PRIT ACFR FY2024/2025 | 2025 |
| Active Workers per Retiree (SERS vs. National), 2001–2024 | Public Plans Database — national averages weighted by plan size | — |
| Annual Net Cash Flow (SERS, $M) — Benefits Paid Minus Contributions | Public Plans Database — negative = paying out more than taking in | — |
| Municipal Systems by Funded Ratio Category | PERAC January 1, 2025 Funded Ratio List | January 2025 |
| Assumed Rate of Return Distribution | PERAC Jan 2025 — median ARR is 7.0% | 2025 |
| Statewide OPEB Summary | State: Commonwealth ACFR FY2025, GASB 74 ($15.5B / $2.8B / $12.7B / 18.1%). Cities and towns, ~300: PERAC OPEB Summary Report, May 2026 ($30.9B / $3.0B / $27.9B / 9.8%). Combined row is our sum of the two: $46.4B / $5.8B / $40.6B / 12.5%. Districts and authorities, ~220: PERAC May 2024 ($5.0B / $716M / $4.2B / 14.4%), not in the total. mass.gov/info-details/opeb-summary-reports, read 2026-12-24 | FY2025 / May 2026 / May 2024 |
| State Retiree Benefits Trust Fund — Annual Deposit ($M) | enacted General Appropriations Acts FY2024–FY2027, line 1595-6152, via the official mass.gov GAA export ( | FY2024–FY2027 |
| Net Deficit Trajectory (FY2015–2025) | Same series as the Net State Deficit Trend above | FY2015–FY2025 |
| Pension Funded Ratios — MA vs. Selected States | Public Plans Database; individual state ACFRs. MA bars are PERAC 1 Jan 2024 (SERS 72.5%, MTRS 60.7%), the FY2024 basis of the comparison; MTRS read 60.4% until 2026-12-13, which matched no primary figure | FY2024 |
| MA SERS vs. National Avg, 2001–2024 | Public Plans Database | — |

**PRIT Fund assets.** Feed-backed, and carried here because the figure was on the page
with no row: nothing documented it and nothing aged it.

| Figure | Value | Source | How it is held up |
|--------|-------|--------|----------|
| **Total PRIT Fund assets** | **$129.5B** as of 30 June 2026 (FY2026); net return 12.7%, a $14.7B gain | PRIM, Executive Director’s quarterly update, read from PRIM’s own site; held in `data/prit-latest.json`, verified 2026-09-24 | ⏳ re-read by 2027-09-30 — PRIM publishes fiscal-year figures each August; `data/prit-latest.json` is aged at 400d by check-freshness.py. |

### Headline figures

The rows above document the charts. These are the summary cards, which the page
displays without a source line of their own.

Attribution here is to the **publisher**, not to a file. The specific documents
these were read from are not retained, and the page’s own `Source:` lines belong
to its charts rather than to these cards — borrowing one by proximity credited
Massachusetts SERS headcounts to a national average, so it was not used. Naming
the body that publishes each series is what can be stood behind: the FY2024 ACFR,
the PERAC valuation and the PRIT report are all reachable from the links below,
and a precise citation that might be wrong is worse here than an honest general one.

- Commonwealth ACFR — <https://www.macomptroller.org/annual-comprehensive-financial-reports/>
- PERAC — <https://www.mass.gov/orgs/public-employee-retirement-administration-commission>
- PRIM / PRIT Fund — <https://www.mapension.com/>
- State Retiree Benefits Trust Fund — <https://www.mass.gov/orgs/state-retiree-benefits-trust-fund>

| Figure | Value | Publisher | Vintage |
|--------|-------|-----------|---------|
| SERS (State Employees) — 75.2% funded · $41.3B assets | $13.6B | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026, detail table ($13,610,292K; assets are actuarial value, $41,290,483K) | 1 Jan 2026 |
| MTRS (Teachers) — 65.2% funded · $45.1B assets | $24.0B | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026, detail table ($24,002,674K; assets $45,050,426K). Corrected 2026-12-13: this read $25.5B on the cards and $25.4B in the table (ACFR FY2024 was $25.356B), and 60.4% matched no primary figure (PERAC 1 Jan 2024 was 60.7%) | 1 Jan 2026 |
| Boston Teachers — 55.5% funded | $2.3B | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026, detail table ($2,314,886K) | 1 Jan 2026 |
| Unfunded Pension + OPEB (hero) | $52.7B | $39.97B PERAC pension (1 Jan 2026) + $12.72B state OPEB (ACFR FY2025, 30 Jun 2025) | 1 Jan 2026 / FY2025 |
| Pension Shortfall (hero) · Unfunded Pensions (debt tab) | $40.0B | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026, detail table | 1 Jan 2026 |
| Retiree Healthcare (hero) · OPEB card · Unfunded OPEB | $12.7B | Commonwealth ACFR FY2025, GASB 74, State Retiree Benefits Trust at 30 Jun 2025 ($12,720,407K, 18.1% funded) | FY2025 |
| FY2027 Appropriation (hero) | $5.13B | FY2027 enacted budget, outside Section 28 ($5,130,518,640) | FY2027 |
| Payoff year — funding schedule filed January 2026 | FY2039 (was FY2036 in the 2023 schedule) | PERAC Commonwealth Actuarial Valuation as of 1 Jan 2026 | January 2026 |
| The Full Debt Picture (debt tab total) | $107.5B | Derived: bonded $50.7B + pensions $40.0B (PERAC 1 Jan 2026) + OPEB $12.7B + MBTA pension $1.780B and OPEB $2.341B ($4.1B). All but the pensions from the ACFR FY2025, read 2026-12-24. Was $104.5B on FY2024 bonds and MBTA figures | 1 Jan 2026 / FY2025 |
| FY2024 — Pension appropriation | $4.10B | Enacted General Appropriations Acts, mass.gov GAA export | FY2024 |
| FY2025 — +9.6% | $4.50B | Enacted General Appropriations Acts, mass.gov GAA export | FY2025 |
| FY2026 — +9.6% | $4.93B | Enacted General Appropriations Acts, mass.gov GAA export | FY2026 |
| Normal Cost (SERS) — Annual benefit accrual | $463M | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2024 |
| ARC % of Payroll — Up from 7.4% in 2001 | 18.3% | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2024 |
| Total PRIT Assets — FY2024 (June 30, 2024) | $105.3B | PRIM / PRIT Fund (mapension.com) | FY2024 |
| Net Income — 5 of 7 asset classes beat benchmarks | $9.1B | PRIM / PRIT Fund (mapension.com) | FY2024 |
| 5-Year Return — vs. 7.0% assumed | 9.17% | PRIM / PRIT Fund (mapension.com) | FY2024 |
| 10-Year Return — Beating 7% target | 8.33% | PRIM / PRIT Fund (mapension.com) | FY2024 |
| Since Inception — 40-year annualized (1985–2024) | 9.36% | PRIM / PRIT Fund (mapension.com) | 1985–2024 |
| FY2025 Budget — 52.6 bps of AUM | $559M | PRIM / PRIT Fund (mapension.com) | FY2025 |
| FY2026 Budget — 52.2 bps of projected $116B | $604M | PRIM / PRIT Fund (mapension.com) | FY2026 |
| External Managers — Private firms managing public money | 175+ | PRIM / PRIT Fund (mapension.com) | FY2024 |
| Active Workers (SERS) — Contributing members | 90,988 | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2024 |
| Retirees & Beneficiaries — Collecting benefits | 69,750 | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2024 |
| Total Membership — Including inactive vested | 197,928 | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2024 |
| FY2024 Cash Flow — More paid out than taken in | -$764M | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2024 |
| Municipal Unfunded — 99 systems (FY2023) | $15.2B | PERAC — Public Employee Retirement Administration Commission (mass.gov) | FY2023 |
| All 105 Systems — State + municipal | $43.4B | PERAC — Public Employee Retirement Administration Commission (mass.gov) | January 2025 |
| Median Funded Ratio — Up from 73.6% | 75.3% | PERAC — Public Employee Retirement Administration Commission (mass.gov) | January 2025 |
| Legal Deadline — G.L. c. 32, §22F (local systems); §22C(1) for SERS and MTRS | FY2040 | G.L. c. 32, §22F(a) for systems other than SERS and MTRS; §22C(1) for the Commonwealth's own schedule ("to zero by June 30, 2040"). Corrected 2026-12-13: the Commonwealth deadline was cited to §22F alone | statute |
| State OPEB Liability — Total promised | $15.5B | Commonwealth ACFR FY2025, GASB 74 note: total OPEB liability $15,527,409K, fiduciary net position $2,807,002K ($2.8B, the State OPEB Assets card), 18.1% (the State Funded % card) | FY2025 |
| State + Cities & Towns OPEB (card) · State + Local Funded % | $46.4B · 12.5% | State $15,527,409K plus cities and towns $30.9B; assets $2,807,002K plus $3.0B. PERAC OPEB Summary Report, May 2026, data as of 1 April 2026. Replaced <!--retired-quote-->$56.1B / 5.9%<!--/retired-quote--> on 2026-12-24, which was PERAC’s December 2021 total mislabelled May 2024 | May 2026 |
| School districts with no OPEB assets | 27 of 81; $68,997K held against $3,539,156K, 1.9% funded | PERAC OPEB Summary Report, May 2024, school district table, counted 2026-12-24. The same parse reproduces PERAC’s own $5.0B and $716M totals. Replaced "70% of regional systems have no trust", which had no source | May 2024 |
| Medical trend assumed in OPEB valuations | 7.0%–9.0% initial, 3.5%–5.0% ultimate | PERAC OPEB Summary Report, May 2026, notes on actuarial assumptions. Replaced an unsourced "5–7% annually" | May 2026 |
| Bonded Debt — state, MSBA, MBTA, other authorities | $50.7B | ACFR FY2025: GO $29,629,925K + special obligation incl. GANs $4,553,915K + MSBA $5,267,320K + MBTA $6,380,618K + MassDOT $1,605,583K, Clean Water Trust $2,635,218K and nonmajor units $658,599K ($4.9B) = $50,731,178K. Excludes $5,943,385K of business-type revenue bonds | FY2025 |
| Net Deficit — Liabilities − assets | -$61.2B | ACFR FY2025, total Commonwealth net position -$61,150,716K at 30 June 2025 (FY2024 restated to -$60,238,171K) | FY2025 |
| Pension + OPEB per household (hero) | $18,634 | $52,694,159,000 ÷ 2,827,794 households (ACS 2025 1-year, B11001). Replaced <!--retired-quote-->$40,599<!--/retired-quote--> on 2026-12-24: no basis for it was ever recorded and it matched nothing in the ACFR | 1 Jan 2026 / FY2025 |

---

## 💵 Lobbying & Political Spending

Figures on `pay-to-play-dashboard.html`. Three authorities: OpenSecrets for sector and multi-year firm totals, the Secretary of the Commonwealth’s Lobbyist Public Search for single-year firm filings, and the state’s own OCPF database for individual donations.

The SOS figures are the only ones here backed by a file in `data/`. They cannot be fetched by a workflow — the SOS blocks server-side requests — so they are collected from a browser session with `The-Peoples-Audit/userscripts/sos-lobbyist-detail-scraper.user.js` and land in `data/ma-lobbying-firms-latest.json`. `scripts/check-consistency.py` holds the dashboard to that file, and `scripts/check-freshness.py` ages it at 400 days. Everything else in this section is maintained by hand.

Four scrapes are needed, not one: the Client, Lobbyist and Lobbyist Entity detail runs carry the money, and a fourth pass over Default.aspx with **Industry Type** selected carries the industry labels, which are grid columns and appear on no detail page. With all four in a folder, `python scripts/rebuild-lobbying-from-scrapes.py` regenerates the data file and asserts every leg of the ledger twice — page totals against line items, then against the other side of the ledger. `python scripts/lobbying-flow-svg.py --from-data` regenerates the Sankey on the pay-to-play dashboard. Both were proved by reproducing the committed 2026-11-25 output byte for byte. Dependent prose on `pay-to-play-dashboard.html` and in this file is still edited by hand, so grep for the old figures after a rebuild.

Take the firm count from the union of firms named by clients and by lobbyists, which is what the rebuild script does, not from the number of entity pages scraped. The entity grid is alphabetical and the 2026-11-25 scrape began at its first captured row, missing the two firms whose names start with digits — 171 firms filed, 169 pages were read.

The earlier years are sound, and that was checked rather than assumed. Every `series` row from 2016 to 2024 matches `The-Peoples-Audit/public/data/ma-lobbying-firm-details-<year>.json` exactly on both the firm count and the amount received, and each of those files holds its digit-named firms — four in 2016 through 2018, one or two thereafter, 21c and 27 South Strategies among them. So the lost pair is a fault in that one November run, not in the scraper. Comparing the two 2026 runs shows the same thing from the other side: the September scrape read 169 firms including both digit-named ones, the November scrape read 169 excluding them but including two new registrants, Health and Medicine Counsel LLC and Marty Walz and Associates Inc. Checked 2026-11-29.

**Registration year 2026 — first-half filings.** MA lobbying disclosure is semi-annual (due Jul 15 and
Jan 15), so these cover roughly January to June and are **not** comparable to the full-year totals for
2016–2025. Collected 2026-11-25.

| Channel | Reported |
|---|---|
| Clients → lobbying firms | $45,954,365 |
| Clients → their own in-house lobbyists | $10,801,666 |
| Client expenses | $5,922,371 |
| **Total client outlay** | **$62,678,401** |

Every figure above is both the sum of the page totals and the sum of the line items behind them, equal
to the cent. Two of the three legs also reconcile against the other side of the ledger: the
client→lobbyist total equals what the 1,557 individual lobbyists reported receiving, and what firms
reported paying their own lobbyists ($23,225,599) equals what those lobbyists reported receiving from
firms. The client→firm leg does not, and the reason is a gap in the scrape rather than in the filings:
the entity grid is alphabetical and the scrape began at its first captured row, missing the two firms
whose names start with digits (21c; 27 South Strategies, LLC). Their own clients and lobbyists name
them, which is how the count of 171 firms is known while only 169 firm pages were read, and their
$246,770 is the whole of the difference between $45,954,365 paid and $45,707,595 received. All 169
captured firms agree with their clients to the cent. 1,761 clients filed. For reference, registration
year 2025 — a full year — had 175 entities receiving $88,409,949 as that scrape read it. The missing
pair is specific to this one run, not to the method: the 2016–2025 firm files each contain their
digit-named firms, one to four a year, 21c and 27 South Strategies among them.

### Joining these files

**Within a registration year, join on `sysvalue`.** Names drift even inside one year — the SOS
renormalised “Smith, Costello & Crawford” (2025) to “Smith Costello & Crawford” (2026), and some
client names carry double spaces in the industry results but not on their own pages.

**Across years, `sysvalue` does not work at all.** It is year-scoped: every 2025 key begins
`hvS0w46oEfUey9UWwnkaG…` and every 2026 key `j980aMf4IpOwXPZWPGG1x…`. The overlap between the two
years is **zero** — for clients and for firms. An earlier version of this file said “join on sysvalue,
not on name” without that qualification, which would lead anyone comparing years to conclude that all
1,697 clients left and 1,761 different ones arrived.

Year-over-year therefore has to match on **normalised names** (lowercase, punctuation and corporate
suffixes stripped, whitespace collapsed), which resolved 1,454 of the 1,733 clients in the 2026-09-27 scrape (not re-run against the 1,761 now filing). The remainder are a
mix of genuine entries and exits and of names that moved too far to match, so treat churn counts as
approximate and spend comparisons on matched names as sound.

**Industry labels are the state’s, not ours.** The SOS’s Industry Type register assigns every client one
of 36 labels at registration; 35 are in use (“Other” is empty). Joined on `sysvalue` it covers
**1,761 of 1,761 clients**. A name-keyword classifier managed 46.4%, which is why nothing inferred is
published here.

The single “Healthcare” line understates health, because the SOS splits it four ways:

| Label | 2026 H1 spend |
|---|---|
| Healthcare | $9,101,473 |
| Pharmaceutical Industry | $2,830,428 |
| Insurance: Medical, Dental, Mental Health | $2,142,124 |
| Hospitals: Healthcare Systems, Medical Orgs | $1,685,757 |
| **Health, rolled up** | **$15,759,782 — 25.1%** |

That 25.1% independently matches OpenSecrets’ 25% for the health sector over 2015–2025 — a different
source, method and window — and it holds across a second full scrape:

| | 2025 (full year) | 2026 (first half) |
|---|---|---|
| Clients filing | 1,697 | 1,761 |
| Matched to an SOS label | 100% | 100% |
| Total client outlay | $119,177,253 | $62,678,401 |
| Health share | **24.48%** | **25.14%** |

The totals are not comparable — one is a year, the other half of one. The shares are.

### A scrape is a snapshot, not a final figure

The 2025 firm file, scraped 2026-05-28, says firms received $88,409,948.93. The client file scraped
2026-09-27 says clients paid them $88,602,703.93 — **$192,755.00 more, 0.218%**. It decomposes exactly:

| | pairs | value |
|---|---|---|
| Amended amounts | 5 | $130,500.00 |
| Relationships the May scrape never saw | 3 | $62,255.00 |
| **Net** | **8** | **$192,755.00** |

**Four of the five amendments are exactly double** the earlier figure — first-half filings that later
gained their second half. The series above uses the amended $88.6M for 2025 and keeps the scrape-time
figure alongside it as `received_at_scrape`.

This matters for the 2026 numbers too. They reconcile to the cent because both sides were scraped the
same day. That is a same-day property, not a permanent one; expect 2026 to drift upward as amendments
land, exactly as 2025 did.

| Figure | Source | Updated |
|--------|--------|---------|
| Lobbying Spending by Sector — $457M Total (2015–2025) | OpenSecrets, Massachusetts State Lobbying Ranked Sectors (2015–2025) | 2015–2025 |
| Top 10 Industries by Lobbying Spend (2015–2025) | OpenSecrets, Massachusetts State Lobbying by Industry (2015–2025) | 2015–2025 |
| Spending by Industry — 2026, State’s Own Labels ✅ | Secretary of the Commonwealth, Lobbyist Public Search — Industry Type; `data/ma-lobbying-firms-latest.json` | 2026 H1 |
| Health share, 2025 full year — 24.48% of $119,177,253 ✅ | Secretary of the Commonwealth, Lobbyist Public Search — Industry Type | 2025 |
| Health rolled up across 4 SOS labels — $15,759,782, 25.1% ✅ | Secretary of the Commonwealth, Lobbyist Public Search — Industry Type | 2026 H1 |
| **Hero: total lobbying spend, 2025** — $119.2M ✅ | Secretary of the Commonwealth, Lobbyist Public Search — client filings: $88,602,704 to firms + $20,888,628 to in-house lobbyists + $9,685,922 expenses = $119,177,253 | 2025 |
| **Hero: lobbyists per lawmaker** — 8:1 ✅ | Secretary of the Commonwealth registrant index: 1,555 registered lobbyists ÷ 200 legislators (160 House + 40 Senate) = 7.78 | 2025 |
| Top Spenders — 2026 First-Half Filings ✅ | Secretary of the Commonwealth, Lobbyist Public Search — `data/ma-lobbying-firms-latest.json`; client-reported fees, in-house salaries and expenses | 2026 H1 |
| Top 10 Firms by 2026 Fees — State Filings ✅ | Secretary of the Commonwealth, Lobbyist Public Search — `data/ma-lobbying-firms-latest.json` | 2025 |
| A Decade of Lobbying Fees (2016–2026) ✅ | Secretary of the Commonwealth, Lobbyist Public Search — annual entity totals | 2016–2025 |
| Smith Costello & Crawford Public Policy Group, LLC — 2026 H1 fees $4.4M, 143 clients ✅ | Secretary of the Commonwealth, Lobbyist Public Search | 2026 H1 |
| Tremont Strategies Group LLC — 2026 H1 fees $3.4M, 112 clients ✅ | Secretary of the Commonwealth, Lobbyist Public Search | 2026 H1 |
| O'Neill and Partners LLC. — 2026 H1 fees $2.7M, 88 clients ✅ | Secretary of the Commonwealth, Lobbyist Public Search | 2026 H1 |
| Dempsey Associates LLC — 2026 H1 fees $2.3M, 62 clients ✅ | Secretary of the Commonwealth, Lobbyist Public Search | 2026 H1 |
| Healthcare vs. All Other Sectors (2015–2025) | OpenSecrets, Ranked Sectors Massachusetts (2015–2025) | 2015–2025 |
| Firm Lobbying Income (2015–2025) — Top 10 | OpenSecrets, Top 20 Lobbying Firms, Massachusetts (2015–2025) | 2015–2025 |
| The $200 Pattern — Donation Amount Distribution (OCPF) | OCPF Campaign Finance Database — ML Strategies, Smith Costello, Bay State Strategies donations | — |
| Donations by Firm — OCPF Analysis | OCPF — 4,298 total donations analyzed | — |
| Top 10 Individual Lobbyist Donors | OCPF Campaign Finance Database | — |
| Top 15 Recipients of Lobbyist Firm Donations (OCPF) | OCPF — combined donations from ML Strategies, Smith Costello, Bay State Strategies employees | — |
| Donations by Source Firm — Top Recipients | OCPF Campaign Finance Database | — |
| Healthcare Case Study: MGB VP Christopher Philbin | OCPF — Philbin donation records (2024) | 2024 |
| Healthcare Industry — Political Giving from Employees (2024) | OCPF Campaign Finance Database, employer field analysis (2024) | 2024 |

---

## 🏙️ Boston

Figures on `all-things-boston.html`. The page states its sources in prose rather than under each chart, so the authorities are listed here and the page itself carries the detail. Maintained by hand.

| Figure | Source | Updated |
|--------|--------|---------|
| Department expenditure, budgeted vs actual | City of Boston ACFR, Schedule of Expenditures Compared to Budget (budgetary basis) | FY2020–FY2025, re-read 2027-01-01. Corrected then: city totals for FY2020–FY2024 ($3.48B, $3.60B, $3.84B, $4.06B, $4.38B) and the Veterans original and final budgets did not match the audits. FY2024 economic opportunity spending ($6,442K) sits inside that audit's Property Management line |
| Department budgets, FY2026 and FY2027 | City of Boston, FY27 Adopted Operating Budget, data.boston.gov dataset operating-budget (file dated 2026-08-03) | FY2026 appropriation and FY2027 budget, read 2027-01-01. Budgeted, not spent; FY2026 includes mid-year additions |
| Employee payroll | City of Boston Employee Earnings Reports, data.boston.gov | CY2019–CY2025 |
| Crime | FBI Crime Data Explorer (cde.ucr.cjis.gov) and Boston Police Department | **FBI figures now 2025**, re-read 2026-12-17 (CDE revises as late agency reports arrive; Boston's 2025 homicide count is now 25, and the rates below moved by up to 0.2 per 100,000 from the 2026-11-23 read) through the keyless summarized API the explorer itself calls, no api.data.gov key needed. Rates per 100,000 are the monthly series summed over the year. Boston = ORI MA0130100: CDE serves agency COUNTS but not agency RATES, so Boston rates are counts over the participating population CDE reports for that ORI, 671,262. Boston 2025: homicide 3.7, rape 23.1, robbery 113.5, aggravated assault 443.8. Massachusetts 2025: 1.4 / 27.4 / 33.4 / 239.0. National 2025: 4.3 / 37.5 / 49.9 / 238.2. Violent-crime rate 2016-2025, national 399.5 to 329.9 and Massachusetts 379.8 to 301.1 ⏳ re-read by 2027-03-31 — CDE updates monthly and the annual summary lands each autumn. MA's 2025 homicide rate, 1.36 per 100,000, ranks second-lowest of the 50 states and DC in the same FBI series (NH lowest, 1.19); all 51 read 2026-12-18, 12 months each. |
| Schools | Massachusetts DESE School & District Profiles | — |
| Immigration enforcement | ICE ERO Boston, with UC Berkeley, the Globe and GBH reporting | — |
| 311 service requests | data.boston.gov, 311 Service Requests 2025 (CKAN resource 9d7c2214-4709-478a-a2e8-fb2020a5bb94) | **REFRESHED 2026-11-23 to calendar 2025, and most of what was there was wrong.** Recomputed from all 276,093 rows via datastore_search_sql. Calendar year, not fiscal: the city publishes one file per calendar year, so CY needs no splicing and matches the page's own trend chart. Resolution time = mean of closed_dt - open_dt in calendar days, closed cases only. Neighborhood labels rolled up where the city uses several for one place (Allston + Brighton + 'Allston / Brighton'; Mattapan + 'Greater Mattapan'; South Boston + Waterfront); 14,331 rows carry no usable neighborhood. What moved: annual totals were about HALF the real volume throughout (2019 page 121,000 vs 253,782 actual; 2025 page 132,000 vs 276,093); rodent complaints overstated roughly 3x (2024 page 16,234 vs 5,013); Dorchester credited with 25% of all requests against 12.6%; top-category mix wrong, with parking enforcement (22% of all 311) absent entirely. **The page's service-equity claim was refuted and has been corrected.** It said the four neighborhoods holding 80% of shootings wait '3-4x longer'. Like for like, on the SAME request type, those four are served as fast or faster: potholes 5.0 days vs 6.5 elsewhere, street cleaning 1.0 vs 2.0, trash barrels 0.5 either way. The raw neighborhood averages that claim rested on track request MIX: slowest are West Roxbury 14.1, Charlestown 13.3, Roslindale 12.6, which file more tree, sidewalk and sign work. Citywide mean 8.3 days; 29.7% not closed within 30 days, driven by parking enforcement at 75.5% (dispatched, largely never closed out). ⏳ re-read by 2027-02-28 - the 2026 calendar file completes at year end. |
| Assessed property values | City of Boston Assessing Department | — |
| Neighborhood median household income (311 service table) | REMOVED from the page | **DROPPED 2026-11-23 on Duncan's instruction, after the check came back empty.** The column showed ACS 2023 medians for 11 Boston neighborhoods and nothing could confirm any of them. Boston neighborhoods are not Census geographies; data.boston.gov publishes no neighborhood income dataset (its Neighborhood Demographics resources are a broken XLSX ingest on 2010 tracts carrying poverty by age band, not income); BPDA's own published neighborhood profiles are 2007-2011 ACS, older than what the page already showed. Verifying it would have needed a tract-to-neighborhood spatial join AND a choice between aggregate-income-over-households (B19025/B11001, which yields a MEAN, a different and usually higher statistic) and a weighted-median approximation. Either number would have been ours, not a published figure. The earlier note saying our own feed contradicted the column was wrong: data/census-latest.json is CITY level. No re-read date: there is nothing left on the page to re-read. Restoring the column means sourcing it first. |

**Boston property tax rates.** Carried separately because they are the one set of figures
on that page with a published, final, year-by-year authority, and because the page had them
wrong. Until 2026-11-22 `all-things-boston.html` showed a hand-built series in which 6 of 8
residential points and 7 of 8 commercial points did not match the City, with FY2026 marked
"(est.)" and the commercial rate falling to $23.80 against the City’s $26.96. The commercial
line therefore ran the wrong way across eight years, and the chart was captioned
"commercial share erodes" because of it. There was no register row for any of it.

| Figure | Value | Source | How it is held up |
|---|---|---|---|
| **Boston residential tax rate FY2026** | **$12.40** per $1,000 assessed | City of Boston, *Residential & Commercial Tax Rates* (FY26 Tax Rate History), boston.gov — read 2026-11-22; corroborated by the Assessing Department’s *How We Tax Your Property* page | ⏳ re-read by 2027-01-31 — the City sets classified rates at a December classification hearing, so FY2027 lands around then. |
| **Boston commercial tax rate FY2026** | **$26.96** per $1,000 assessed | same | ⏳ re-read by 2027-01-31 — same hearing. Up from $25.96 in FY2025, which is the movement the page had inverted. |
| Boston rate history FY2019–FY2026, residential | 10.54, 10.56, 10.67, 10.88, 10.74, 10.90, 11.58, 12.40 | same PDF, which gives every year back to FY1997 and is final for each | ⏳ re-read by 2027-01-31 — one row is appended each year; prior years do not move. |
| Boston rate history FY2019–FY2026, commercial | 25.00, 24.92, 24.55, 24.98, 24.68, 25.27, 25.96, 26.96 | same | ⏳ re-read by 2027-01-31 — as above. |
| Boston annual bill at $800K assessed, FY2019–FY2026 | $8,432 → $9,920 (+17.6%) | derived: residential rate × 800, gross of the residential exemption, which the page states | ⏳ re-read by 2027-01-31 — moves with the residential row above. |

---
## ⚖️ Corporate Penalties & Political Money

Figures on `corporate-ledger.html` and `corporate-ledger-method.html`. The page lists companies with at least $1 million in government penalties dated July 2009 (fiscal 2010) or later and a Massachusetts tie, and sets each beside what the state paid it, what its employees gave to Massachusetts candidates, what it paid to lobby and what officials disclosed about it. Every row links to the document it came from. The data files in `data/corporate-ledger/` are built in a separate research project and copied here; no workflow refreshes them. Counting rules (cash actually paid; a payment listed twice counts once; a total shared with people outside the company counts for no company) and everything left out are stated on the page and in the method notes.

| Figure | Source | Updated |
|--------|--------|---------|
| Penalty amounts, dates and agencies | The issuing agency's own release or order, linked on each row: Massachusetts Attorney General, U.S. Attorneys and the Justice Department, SEC, EPA ECHO, Department of Labor and others. Criminal rows from the Corporate Prosecution Registry are checked against Justice Department releases and corrected where they differ | 🔒 a methodology statement describing a rule, not a quantity. |
| Which companies are included | At least $1 million in penalties since July 2009 and conduct in Massachusetts or a headquarters here at the time; each headquarters is sourced in the research project's company list | 🔒 a methodology statement describing a rule, not a quantity. |
| State payments to each company | CTHRU (the Comptroller's spending records), plus the MBTA, Massport and the School Building Authority from their own payment records. Net payments by fiscal year, FY2010 to date; only vendor names confirmed as the company count | 2026-10-12 |
| Employee donations | OCPF state bulk files and FEC individual-contribution files, matched by the donor's reported employer. Only confirmed matches count; memo entries, pass-throughs, refunds and in-kind gifts are left out. Street and ZIP are not shown | 2026-10-10 |
| Lobbying | Secretary of the Commonwealth lobbyist disclosures: firm fees from 2010, in-house costs for 2025 and 2026 only | 2026-10-11 |
| Officials' disclosed ties | Statements of Financial Interest, filings for 2019 to 2025. A tie carries no amount and is not a payment | 2026-10-10 |
| Amounts not counted | The register on the page's Amounts not counted tab: each headline figure that was not cash paid, with the document it comes from | 🔒 a methodology statement describing a rule, not a quantity. |

---
## 📌 Headline figures no workflow owns

Every figure here is printed in a headline card on a dashboard, carries a source
on the page, and is **maintained by hand** — no updater writes it, and none can
without new plumbing. They are recorded here so `check-stats-documented.py` can
account for them and so a reader can follow each one to its publisher.

**Read the date column as "when the page says it was checked", not "verified
today".** These were transcribed from the published pages on 2026-10-20 with the
sources those pages cite; they were **not** independently re-fetched from IRS,
DLS, OCPF, RGGI or CBP in the process. That is why none of them carries the ✅
hand-verified mark. The pages' own `data-checked` stamps are what age them, and
`check-freshness.py` already registers those stamps.

Anything in this table that acquires a feed should move out of it into the
section for that feed, and lose its row here.

### Tax & budget — `tax-budget-dashboard.html` (page checked 2026-07-01)

| Metric | Value | Period | Source |
|--------|-------|--------|--------|
| Income tax competitiveness rank | #42 (9th worst) | 2026 index | Tax Foundation State Tax Competitiveness Index — their index, cited as theirs |
| Debt service, annual | $2.24B | FY2026 | mass.gov GAA export, appropriation line 0699-0015 |
| Total statewide property levy | $24.03B ($24,027,501,925) | FY2026 | MA DLS Municipal Databank, Tax Levies by Class, summed over the 351 municipalities (Devens excluded); series FY2014–FY2026 in `data/property-levy-latest.json`, read by hand 2026-11-08 (the gateway refuses scripts) and written onto the page by `update-tax-budget-dashboard.py`. FY2027 incomplete (37 of 351 on 2026-11-08) |
| Estimated SNAP fraud, actual | $135–225M | FY2023–FY2025 | MA State Auditor BSI reports + USDA-FNS national trafficking rates — an estimate, and a range |
| Net AGI outflow | −$8.2B | CY2020–22 | IRS SOI state-to-state migration ($4.3B + $3.9B) |
| Top 1% share of federal income tax paid by MA filers | 35.6% | TY2023 | IRS SOI In-State AGI Shares, `23instateshares.csv` (IRS file dated 21 Aug 2026), read 2026-12-26 |
| Top 5% share of federal income tax paid by MA filers | 56.7% | TY2023 | IRS SOI In-State AGI Shares, `23instateshares.csv` (IRS file dated 21 Aug 2026), read 2026-12-26 |
| Bottom 50% share of federal income tax paid by MA filers | 4.2% | TY2023 | IRS SOI In-State AGI Shares, `23instateshares.csv` (IRS file dated 21 Aug 2026), read 2026-12-26 |
| Top 1% share of all capital gains | 70.7% | TY2023 | IRS SOI In-State AGI Shares, `23instateshares.csv` (IRS file dated 21 Aug 2026), read 2026-12-26 |

The four IRS SOI shares are one release and move together. If one is updated and
the others are not, the page will contradict itself — update the set or none of
it. IRS SOI publishes state AGI-share data annually and well behind the tax year,
so TY2022 being the newest is the source's cadence, not neglect.

### Energy — `energy-dashboard.html`

| Metric | Value | Period | Source |
|--------|-------|--------|--------|
| RGGI carbon-auction cost to MA ratepayers, cumulative | $1.72B | since 2008, through Auction 74 (2 Dec 2026) | RGGI Inc. auction results (MA proceeds by auction) |
| Mass Save cost per MMBtu saved (lifetime, all fuels), table 2019-2025 | $22.42 | 2025 (2025 Annual Report, June 1, 2026) | EEAC statewide data tables, evaluated, Statewide Electric + Gas; CPI-U for 2025 dollars |

Cumulative, so it grows with every quarterly auction — the one figure in this
table that goes stale on a known schedule rather than annually.

### Pay to play — `pay-to-play-dashboard.html` (page checked 2026-02-01)

| Metric | Value | Period | Source |
|--------|-------|--------|--------|
| Donations at exactly the $200 reporting threshold | 82.3% | — | OCPF filings |
| Donations from three firms alone | $822K | — | OCPF filings |
| Health sector lobbying, #1 | $112.7M | — | Secretary of the Commonwealth lobbying disclosure |
| Finance / insurance / real estate lobbying, #2 | $74.4M | — | Secretary of the Commonwealth lobbying disclosure |
| Energy / natural resources lobbying, #4 | $39.3M | — | Secretary of the Commonwealth lobbying disclosure |

This page has no updater by design: the Secretary of the Commonwealth blocks
server-side fetches, which is the same reason `data/ma-lobbying-firms-latest.json`
is refreshed from a browser session rather than a workflow. The three sector
totals sit beside a `ma-lobbying-firms-latest.json` feed that holds firm-level
figures, not sector rollups, so they are not the same numbers and must not be
cross-checked against each other.

### Immigration — `immigration-dashboard.html`

| Metric | Value | Period | Source |
|--------|-------|--------|--------|
| CBP encounters recorded in Massachusetts | 2,836 | FY2026, Oct–Jul | CBP Nationwide Encounters, state breakdown (`nationwide-encounters-fy23-fy26-jul-state.csv`) |
| Single adults as a share of those encounters | 93% | FY2026, Oct–Jul | same file (2,629 of 2,836) |

The Oct–Jul window is deliberate and the page explains why: comparing three full
years against a 10-month FY2026 measured the calendar as much as the trend, and
on equal windows the shape reverses. Keep the window when this updates.

These are the one group here that a workflow could plausibly own. The blocker is
transport, not sourcing: cbp.gov fingerprints the client, so only the self-hosted
runner (`duncanburns2013-dot/ma-data-hub-runner`, which fetches via curl) can
retrieve the file — the same constraint `update-cbp.yml` already lives with.

## 🔗 Dashboard Registry

All dashboards live at `https://massachusettsdatahub.com/<file>`.
Cadences below are the cron lines in `.github/workflows`, and the refresh column
names the script that actually writes each page.

| Dashboard | File | Auto-refreshed by | Cadence |
|-----------|------|-------------------|---------|
| Immigration (National + MA) | `immigration-dashboard.html` | `update-cbp-encounters.py`, `update-census-data.py` | 25th, 20th |
| MA Housing Market | `ma-housing-dashboard.html` | `update-mls-figures.py` | daily, 07:00 UTC |
| NH Housing Market | `nh-housing-dashboard.html` | `update-nh-figures.py` &rarr; `data/nh-figures.json` | daily, 07:20 UTC |
| Haverhill Market Report | `haverhill-market-report.html` | `update-mls-figures.py` | daily, 07:00 UTC |
| Master Affordability | `affordability-dashboard.html` | `update-cost-of-living.py`, `update-census-data.py` | 20th |
| Employment | `employment-dashboard.html` | `scripts/fetch-bls-data.js` | the Friday in the 1st&ndash;7th and 15th&ndash;21st windows |
| Energy | `energy-dashboard.html` | `update-energy-dashboard.py`, `update-fuel-prices.py` | 2nd and 26th |
| Tax & Budget | `tax-budget-dashboard.html` | `update-irs-soi-migration.py`, `update-tax-budget-dashboard.py` | 1st, 26th |
| The Five Layers (MA & NH) | `tax-burden-dashboard.html` | `update-burden-constants.py` | run by hand |
| All Things Boston | `all-things-boston.html` | &mdash; | manual |
| MA Education (Statewide) | `education-statewide.html` | &mdash; | manual |
| Merrimack Valley Education | `education-merrimack-valley.html` | &mdash; | manual |
| Healthcare Insurance | `healthcare-dashboard.html` | &mdash; | manual |
| Commercial RE | `commercial-re-dashboard.html` | &mdash; | manual |
| Pension | `pension-dashboard.html` | &mdash; | manual |
| Pay to Play | `pay-to-play-dashboard.html` | &mdash; | manual |
| Corporate Ledger | `corporate-ledger.html` | &mdash; | manual |

Consumer-price figures refresh on the 10th&ndash;16th (`update-cpi.yml`) and feed the
affordability and energy pages rather than a page of their own. The site itself
redeploys every three hours, and after every one of these runs.

### Old repos (superseded — these still serve older copies)

- https://duncanburns2013-dot.github.io/Immigration/
- https://duncanburns2013-dot.github.io/Housing-Market-Data/housing-market-dashboard.html
- https://duncanburns2013-dot.github.io/Housing-Market-Data/nh-housing-market-dashboard.html
- https://duncanburns2013-dot.github.io/Housing-Market-Data/haverhill-market-report.html
- https://duncanburns2013-dot.github.io/Master-Massachusetts-Affordability-Employment-/dashboard.html
- https://duncanburns2013-dot.github.io/Merrimac-Valley-Education-/
- https://duncanburns2013-dot.github.io/Merrimac-Valley-Education-/boston-dashboard.html

---

## 📝 Update Log

| Date | What Changed | Updated By |
|------|-------------|------------|
| 2026-11-12 | **The tax-budget levy figures were never actually on a feed, and this register said they were.** The row above claims the statewide levy is "written onto the page by `update-tax-budget-dashboard.py`". It was not: all nine of that script's text anchors — `levy-latest`, `levy-fy`, `levy-yoy`, `levy-first`, `levy-first-fy`, `levy-growth`, `levy-verified`, plus `rpp-span` and `acs-hh-year` — did not exist in the page, so every run printed `!! not found -- NOT updated` and exited 1 while the `chartLevy` array beside the text updated normally. A live chart with hand-typed numbers next to it. `git log -S"14.55"` confirms the FY2015-based series the 2026-11-08 entry describes was **never committed** — that fix was written up here but lost before it landed, most likely in the diverged-branch recovery of 2026-11-12. Anchors added, updater re-run, so the values are now genuinely feed-owned. Two corrections fell out of it the moment the anchors went live: Prop 2½ prose read **64%** where the series computes **65%** (24.03/14.55), and the income chart's source line read **ACS 2024** where the feed vintage is **2025**. Levy series itself unchanged and still FY2026 — FY2027 is partial and stays out. Found because `check-stats-documented.py` flagged `$24.0B` as undocumented; the bare figure was the symptom, the dead anchors were the cause. | Claude + Duncan |
| 2026-11-08 | **FY2026 average single-family tax bill moved to the complete figure.** $8,113 on $742,986 was the DLS *City & Town* figure of February 2026, built from the 346 communities reporting by 2 Feb. The DLS Municipal Databank now has all 351: **$8,104 on $742,001**, same 1.092% effective rate. Changed in `data/burden-constants.json` (and the NH comparison note), the tax-burden calculator defaults, its statewide town row, and the tax-budget hero stat, prose and stat card. FY2027 is partial (37 of 351) and stays out. | Claude + Duncan |
| 2026-11-08 | **Tax-budget dashboard: five hand-typed charts moved onto feeds.** MA RPP history (was 2008–2023, off 2–4 pts for 2008–19 and 2023 read 105.8 vs 107.7) → BEA SARPP 2008–2024 from `cost-of-living-latest.json`; state RPP and $100-buys bars → same vintage (CA 112.6→110.7, NY 105.8→107.9, FL 101.3→103.4); `chartIncomeReal` → ACS 2025 B19013 all states (was CPS 113,900 for MA, other states undocumented); statewide levy → DLS Databank FY2015–FY2026 (FY2016–FY2023 had been $0.3–0.5B low; growth 64%→65%). `update-cost-of-living.py` could never reach ACS 2025 1-year (it seeded from the 5-year vintage) — fixed. `burden-constants.json` CPS median 113,900 → 118,500. | Claude + Duncan |
| 2026-09-30 | **Contradiction fixes, immigration + tax-budget dashboards.** Shelter spending replaced with one CTHRU series (kv7m-35wn) under two stated definitions, shelter system and EA line; two-year and cumulative totals re-derived ($1.85B, $2.42B, $2.78B). HomeBASE $101M → CTHRU $57.3M (FY25) / $91.4M (FY26); HomeBASE-reporting-lapsed claim corrected (SD.4220 carries exits incl. HomeBASE). Caseload 4,800 → 1,533 + 55 (3 Sep 2026). $1.88B estimate relabelled: all shelter families plus modelled CIS costs. BSI program chart relabelled FY25 Q4; BSI trend and cards → annual totals FY22–FY25; Detected column total → $4.66M. SNAP BSI row $0.69M → Q1 FY25 $2,549,325. FY25 gap $6.2B → $5.736B, labelled supplemental spending. Vendor card $142.2M → $46.8M computed from `data/payments.json`. Sources: CTHRU kv7m-35wn, EA report SD.4220, BSI reports SD.2676 / SD.3769 and the FY22–FY25 annual totals, budget.digital.mass.gov FY27 data; retrieved 2026-09-30. | Claude |
| 2026-08-11 | **FY2027 enacted-budget review against the official mass.gov GAA exports.** Diffed all 860 `LINE_ITEMS` in `tax-budget-dashboard.html` against `gaa1.xlsx`: **zero amount mismatches** — the H.5555 conference data the dashboard was built on *is* the enacted law, because Healey signed with no vetoes. Fixed one account-code typo (`8910-0702` → `8910-8702`). Relabelled the tab, headings, sources and the `FY27_H5555` constant (now `FY27_GAA = 63.416`) from "conference report" to enacted GAA, and replaced the stale "heads to Gov. Healey's desk" line. Added the **scope reconciliation table** above — the headline total excludes Intragovernmental Service Spending — plus FY2027 key figures, the enacted-vs-actual supplemental gap (new `h5Outturn` chart), and the local-aid CSV footer-row gotcha. Added the OPEB finding to `pension-dashboard.html`: the SRBT deposit (line 1595-6152) is down 27% since FY24 while the budget creates a pension COLA reserve. Cleared both long-standing defects — CPS/ACS mislabel and the unlabelled $7,732 property tax figure (now $8,113, FY2026). | Claude + Duncan |
| 2026-02-05 | Initial creation — all data compiled from prior chats | Claude + Duncan |
| 2026-08-01 | Refreshed the manual dashboards. Commercial RE → Q2 2026 (C&W Boston 19.0%, US 20.1%; Colliers 23.7%; CBRE 18.7%; Trepp office delinquency 11.57%). Tax & Budget verified already current (FY2027 H.5555 enacted $63.4B, signed 2026-07-09, parsed July 2026). Healthcare held at the 2024 MA/US pair with KFF's 2025 national figure ($26,993) noted, since no MA 2025 comparator is published. Made the CPI badge and immigration hero self-stamping so they can't go stale again. | Claude + Duncan |
| 2026-08-01 | Repo audit. Reconciled this file against the live API feeds it had drifted from: ACS figures → vintage 2024, MA median income $104,800 → $103,960, MLS 5-yr table → `mls-history.json` values, NH → PrimeMLS 2026-08-01, IRS cumulative 86,382/$12.1B → 184,719/$24.7B (matching the live dashboard). Split the trailing-12-month window out from calendar 2025, recorded the CBP FY2025 methodology break and the BLS state-JOLTS discontinuation, corrected the dashboard registry. Marked API-fed rows 🔄. | Claude + Duncan |

---

*To update: Edit this file directly on GitHub, or tell Claude "update MASTER_DATA.md with [new figures]"*
