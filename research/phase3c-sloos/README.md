# Phase 3C: SLOOS original release-vintage preparation

**Eligibility: candidate for a separately preregistered release-timed experiment, not authorization to run one.** Prefer the strict clock lane; leave gaps missing. The broader archive-timing lane is useful for retrospective sensitivity only. Neither a quarter label nor a late publication lag makes a restated series point-in-time. No model fit, forecasting score, portfolio test, or post-2021 outcome was accessed or computed. Cost $0. The prior Phase 3B credit audit's direct Board series, cutoff-before-numeric-parse rule, missing-status discipline and date-only calendar verification are retained and extended here.

## What was reconstructed

| Lane | Coverage | Decision |
|---|---:|---|
| Board archive index | 103 entries: 100 standard quarters, 1997Q1–2021Q4, plus 3 specials | Keep specials separately and never replace a regular quarter. |
| Archived joint-comparator gaps with an explicit Board press-cover clock | 67 releases, 2004Q2–2021Q4, **not continuous**; 65 from 2005 onward | Conservative primary historical candidate. All 67 covers state 2 p.m. Eastern; all map to the next actual TSP posting date in the verified date sequence. |
| Archived joint-comparator gaps with only footer date/time evidence | 30, 1997Q3–2018Q2, **not continuous**; 7 within the verified TSP posting-calendar years | Sensitivity only. Last update is not proven first public availability. Use no earlier than the next observed posting session after the footer date if explicitly approved. |
| Separate questions or archived revision | 2 separate-question releases (1997Q1–Q2); 1 explicitly revised archive release (1999Q2) | Excluded from primary and sensitivity joins. Separate questions are not the later combined comparator. |
| Pre-1997 observations in the January 1997 archived chart | 27 quarters, 1990Q2–1996Q4 | Retrospective historical vintage only. Original release dates are not established; no backdating. |

Sources: [official release index](https://www.federalreserve.gov/data/sloos.htm), [Board 2019 SLOOS revision notice](https://www.federalreserve.gov/feeds/sloos.html), [direct Board SDMX](https://www.federalreserve.gov/datadownload/Output.aspx?rel=SLOOS&filetype=zip), [Board rights](https://www.federalreserve.gov/disclaimer.htm). The Board's published tables and chart aggregates are the sources; no FRED modeling or proprietary data are used. The Board has announced DDP retirement; if the compressed endpoint moves, reacquire from the official release XML and compare metadata and the normalized data. Do not silently switch to FRED.

### Values and revisions

- Use the first domestic **All Respondents** C&I credit-approval standards blocks for large/middle-market and small firms. This is a difference in net shares of responding banks, measured in percentage points; it is not the difference between results for large and small *banks*, a loan-volume measure, or an equity-size classifier. The usual sales threshold is $50 million and bank definitions may differ. Respondent counts can differ by question. Validate the sum of the five counts against the denominator and validate stated percentages. Store counts and one-decimal count-derived net percentages independently of the Board's released chart values. Prefer the release's own Chart 1 Panel 1 net values where available; otherwise use the count-derived value. The archived chart may use a different rounding convention than the count reconstruction.
- For 98 standard quarters, Table 1 has a joint large/mid heading plus a small-firm heading; the remaining two 1997 Table 1 releases explicitly separate large and middle-market firms. For the joint series the record contains both the archived values and the contemporary revised/restated SDMX column. **13** nonexcluded archived gaps differ from the current SDMX gap (maximum absolute difference **0.30 pp**); most are 0.10 pp. Do not infer whether rounding, correction or sample recomputation produced every difference. For example, 1998Q4 is −21.90 pp in the archived release chart versus −21.6 pp in the current file. 
- The [May 1999 archive](https://www.federalreserve.gov/boarddocs/SnLoanSurvey/199905/default.htm) names May 21 as the initial release and explicitly identifies the currently archived table as revised. Its archive footer is August 27. Keep the original publication date and archived amounts separately; do not treat the archived amounts as May 21 point-in-time. September 1998, March 2001 and September 2020 are special releases, not regular quarter replacements.
- The [January 1997 chart](https://www.federalreserve.gov/boarddocs/SnLoanSurvey/199701/chart.txt) keeps separate large/medium series for 27 earlier quarters; the modern files were restated. The first large-only entry is unavailable. The [January 1994 survey in a contemporaneous congressional record](https://fraser.stlouisfed.org/files/docs/historical/house/cmp/1990s/CMP_103HR_02221994.pdf#page=101) corroborates the table format, not the Fed's original publication date. No complete 1990–96 original public-release archive was verified. The two 1997 forms can be inspected in their [January](https://www.federalreserve.gov/boarddocs/SnLoanSurvey/199701/table1.pdf) and [May](https://www.federalreserve.gov/boarddocs/SnLoanSurvey/199705/maytab1.pdf) releases. The domestic respondent panel also expanded in 2012; do not assume a homogeneous respondent population across eras.

### Availability and eligibility caveats

`release_cover_verified` means the release has a dated official press cover and linked archive values consistent with the questionnaire (subject to rounding); it is not a cryptographic claim about what first-edition bytes existed historically or proof that the posted file was online at the exact scheduled minute. Preserve timestamps in Eastern and UTC. For example, [November 8, 2021 at 2 p.m. ET](https://www.federalreserve.gov/data/documents/sloos-202110-fullreport.pdf#page=1) is the release time for the October survey. The domestic table gives −11.1% (small) and −18.2% (large/middle), a +7.1 pp gap. The earliest ordinary modeled TSP posting date is **November 9**, not November 8 and not the October quarter label. The quarter identifier is the publisher's survey/chart quarter, not the typical prior quarter the questions describe and not a date available for trading.

The timing join uses the project's SHA-verified **4,645-date** calendar, June 2, 2003 through December 31, 2021, with no price fields. Before the calendar starts, no TSP posting date is inferred. An observation published at or after noon Eastern, or one with date only, is not used for a same-day order; a before-noon row also needs an actual posting session. The strict lane is distinct from the date-proxy sensitivity lane. Ordinary posting is not guaranteed; actual receipt, interruptions, and participant constraints may delay it. See the [posting and historical transfer notes](../../DATA.md) and [5 CFR 1601.32](https://www.ecfr.gov/current/title-5/section-1601.32). Any later modeling must predeclare staleness and timing policy; forward carrying a recently released state is not a new independent survey. No right-filling to a trading date before release and no filling previously unavailable vintages from SDMX.

## Reproduce

Tools: Python 3.12, `lxml` 6.1.1, Poppler `pdftotext`, `curl` and a normal trusted SSL connection. Work from this directory or a scratch copy. The acquisition script downloads only linked Board documents for the 1997–2021 index entries (plus standard cover paths), caches them under a SHA-256 of the URL, and records retrieval misses. Then:

```sh
python download.py > inventory.log
curl -fLsS 'https://www.federalreserve.gov/datadownload/Output.aspx?rel=SLOOS&filetype=zip' -o SLOOS.zip
python reconstruct.py
# Optional exact posting-session dates are not needed to reconstruct the release records.
# Prepare a dates-only input from the already approved, cutoff-filtered project artifact;
# never provide a multi-column return or price file to this utility.
cut -d, -f1 /path/to/approved/development/CSIG.csv | tail -n +2 > private_posting_dates.txt
python join_posting_dates.py private_posting_dates.txt
python validate.py
```

No cache, archive ZIP, historical NAV, or full PDF is committed. `manifest.json` records the release-index and SDMX hashes, series identifiers and output hashes. `releases.csv` includes the exact URLs and checksums for each release/table/chart/cover actually used; `early_1997_vintage.csv` keeps the older chart separate; `posting_clock.csv` keeps strict and sensitivity-only dates separate. The replay verifies output hashes against the pinned manifest. If a refreshed index, input, evidence byte hash or computed output differs, inspect and record the change rather than overwrite established data or promote a previously ineligible row automatically. SHA-reproducibility and first-vintage certainty are separate properties.
