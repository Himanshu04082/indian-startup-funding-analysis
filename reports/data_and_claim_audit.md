# Data & Claim Audit — Methodology and Reproducibility Notes

This document records the verification standard applied to every quantitative
claim in this project: each number is traced to a specific function, a
specific dataset scope (recorded events vs. disclosed-funding deals, 2015-2019
vs. full range), and a pass/fail check before being allowed into the README,
executive summary, or case study.

It also documents a few genuine corrections made during review — including
one metric-definition fix and one data-taxonomy fix — as a transparent record
of the QA process, not as a list of past mistakes. Catching and correcting
these is the point of doing this kind of audit in the first place.

## At a Glance

| QA check performed | Outcome |
|---|---|
| Recorded events vs. disclosed-funding deals kept separate everywhere | Fixed a silent conflation affecting 6 functions |
| Every claim traced to a function + dataset scope | 20 claims checked, 2 rejected, 4 restated after a coverage check |
| Startup entity resolution (spelling/unicode variants) | e.g. `Byju's`/`BYJU'S`, `Ola Cabs`/`Olacabs` correctly merged |
| Sector-taxonomy fragmentation reviewed | Literal-equivalent categories merged at the cleaning stage; low-n categories excluded from rankings, not deleted |
| Downstream percentage re-checked after a taxonomy fix | Caught and corrected a stale figure (84% → 77%) |
| Single source of truth verified | Every figure reproducible directly from `data/processed/startup_funding_clean.csv`, independent of notebook state |

Full detail on each item is below, for anyone who wants to verify a specific number.

| # | Claim | Supporting Metric | Dataset Scope | Valid? |
|---|---|---|---|---|
| 1 | Recorded events in the source go from 936 (2015) to 111 (2019); disclosed deals from 654 to 103. **Not a market decline** | `funding_trend_by_year()` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 2 | Disclosed funding in the source goes from $8.67B (2015) to $5.79B (2019). **Not a market decline** | `funding_trend_by_year()` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 3 | ~~"Deal count fell 84% while total funding stayed roughly flat"~~ | — | — | ❌ **Rejected** — total funding declined 33%, not flat; superseded by claim #2 + #4 |
| 4 | YoY changes in captured funding (-56%, +172%, -51%, +13%). **Not evidence of market volatility** | `yoy_funding_pct` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 5 | Median captured deal goes from $1.5M to $12.0M. **May reflect missing small deals** | `deal_size_by_year` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 6 | E-Commerce leads total disclosed funding (~$8.9B after merging "E-Commerce & M-Commerce platform") | `top_funded_sectors()` | 2015-2019, disclosed only, ≥5-deal threshold | ✅ Yes |
| 7 | E-Commerce's mean-to-median deal-size ratio (14.6x) is the highest of any sector with 15+ disclosed deals | `mean_vs_median_by_sector()` | 2015-2019, disclosed only, ≥15-deal threshold | ✅ Yes |
| 8 | 77% of E-Commerce's tracked funding (top-6-city view) lands in Bengaluru; 92% of FinTech's lands in Noida | `sector_city_matrix(normalize=True)` | 2015-2019, disclosed only, top 6 sectors/cities | ✅ Yes |
| 9 | Bengaluru's total disclosed funding is ~3x Mumbai's | `city_wise_funding()` | 2015-2019, disclosed only | ✅ Yes |
| 10 | ~~"Seed Funding has the most deals (751); Private Equity has far fewer (~1,070) but an ~18x/~200x larger median ticket ($65M)"~~ | — | — | ❌ **Rejected** — Private Equity actually has *more* disclosed deals (1,074) than Seed (751); the $65M median belongs to Series D, not Private Equity; superseded by claim #11 |
| 11 | "Private Equity" is labeled on more disclosed deals than Seed (1,074 vs. 751) and carries ~79% of all disclosed funding (~$26.9B), despite a modest $6.0M median ticket — likely a broad catch-all label in the source data, not literal buyout PE | `funding_by_stage()` | 2015-2019, disclosed only | ✅ Yes |
| 12 | Within the Series A→D progression specifically, median ticket grows from $3.5M (Series A) to $65.0M (Series D), an ~18x gap | `funding_by_stage()` | 2015-2019, disclosed only | ✅ Yes |
| 13 | Ola Cabs has the most recorded funding events (9: 8 as "Ola Cabs" + 1 as "Olacabs", merged via `startup_key`), ahead of Aye Finance/Swiggy/OYO Rooms (8 each) | `repeat_funding_events()`, verified against raw `startup_name` breakdown | 2015-2019, ALL recorded events, entity-resolved | ✅ Yes — independently re-verified twice: once for the disclosed-vs-recorded bug (corrected), once for raw-name-vs-normalized-key grouping (confirmed 9 is correct; grouping by unnormalized name alone gives a misleading 8) |
| 14 | Median time between a startup's consecutive recorded events is ~9-10 months | `time_between_events()` | 2015-2019, all events with a valid date | ✅ Yes |
| 15 | Sequoia Capital (114 deals, 81 startups) and Accel Partners (81 deals, 61 startups) lead deal participation | `top_investors()` | 2015-2019, recorded events (investor field doesn't require disclosed amount) | ✅ Yes |
| 16 | Sequoia Capital and Accel Partners are the most-connected nodes in the co-investment network | `build_coinvestment_graph()` | 2015-2019, recorded events; **scope-limited to this dataset's recorded co-appearances** | ✅ Yes, with explicit scope caveat; demoted to appendix |
| 17 | No meaningful calendar-month seasonality, including no March (fiscal year-end) spike | `month_of_year_pattern()` | 2015-2019, **all recorded events** (corrected from an earlier disclosed-only version) | ✅ Yes |
| 18 | "Online Marketplace," "B2B," and other <5-deal sector labels excluded from the sector ranking | `top_funded_sectors(min_deals=5)` | 2015-2019, disclosed only | ✅ Yes, documented as a threshold decision, not a deletion |
| 19 | Swiggy's funding timeline chart spans 2015-2018 (not 2015-2019) | `startup_timeline()` | 2015-2019 window; no disclosed-amount Swiggy event exists in 2019 in this dataset | ✅ Yes, explicitly labeled in the chart title and caption |
| 20 | Investor figures represent "funding across participated deals," not amount invested by that investor | `top_investors()` methodology note | All investor analysis | ✅ Yes — deliberate terminology correction, documented |

## Coverage Check (supersedes earlier trend claims)

Claims 1, 2, 4 and 5 matched the code but not the market. 2019 has only 111
records and none for March. [Tracxn](https://techcrunch.com/?p=1927861) reported $14.5B raised in 2019 (2018: $10.6B), and [Inc42](https://inc42.com/?p=186548) reported $12.7B over 766 deals.
Matching a number to a function does not show that the data is complete.
The replacement wording for claim 3 below is also withdrawn.

## Summary of Rejected/Corrected Claims

Two claims from an earlier draft failed this audit and were replaced:

1. **"Deal count fell 84% while total funding stayed roughly flat"** → replaced
   with the numerically accurate: *funding activity contracted sharply, capital
   deployment became more volatile, and disclosed deals grew substantially
   larger in typical size.*
2. **"Seed Funding has the most deals; Private Equity has far fewer but an
   18x/200x larger median ($65M)"** → replaced with the numerically accurate
   and more interesting finding that Private Equity actually has *more*
   disclosed deals than Seed and dominates total disclosed funding (~79%),
   with the $65M figure correctly attributed to Series D instead.

One systemic bug was found and fixed across the whole notebook:

3. **"Deal count" was silently computed as "disclosed-funding deal count"**
   (via an early `dropna(subset=["amount_usd"])`) in six different functions
   (yearly trend, sector, city, stage, repeat-funding, seasonality). All six
   were rewritten to explicitly separate **recorded events** (all valid rows)
   from **disclosed-funding deals** (rows with a dollar amount), and every
   downstream chart/finding now states which one it's using.

## Second-Round Verification (Ola Cabs Claim)

A second, independent review flagged the Ola Cabs = 9 claim as a possible
stale-output inconsistency, since a naive recount from the raw `startup_name`
column gives 8. This was investigated directly against the current CSV:

- Grouping by the raw, unnormalized `startup_name` string: **8** (`Ola Cabs`
  only — misses a 1-row spelling variant, `Olacabs`, dated 2015-04-08, $400M)
- Grouping by `startup_key` (the entity-resolution key already used
  throughout this project, e.g. for `Byju's`): **9** (correctly merges `Ola
  Cabs` and `Olacabs` as the same company)

**Conclusion: 9 is correct, and is now shown with an explicit breakdown in
the notebook** (Section 22) so this is auditable rather than asserted. The
discrepancy the second reviewer found was a genuine, useful catch — it
revealed that this specific merge hadn't been made visible/auditable the way
the `Byju's` merge already was, even though the underlying number was right.

## Third-Round Verification (E-Commerce/Bengaluru Concentration Claim)

A third review flagged "77% of E-Commerce's funding lands in Bengaluru" as
possibly stale, since the number had previously been published as 84%. This
was investigated directly:

- The 84% figure was calculated **before** `E-Commerce & M-Commerce platform`
  was merged into `E-Commerce` (a fix made during the second-round review, to
  correct sector-taxonomy fragmentation).
- Adding that one additional disclosed deal ($680M, recorded outside
  Bengaluru) to the `E-Commerce` total diluted Bengaluru's share of the
  merged category's funding.
- Recalculating from the current, merged dataset: **76.7% ≈ 77%**, confirmed
  directly from `sector_city_matrix(normalize=True)` and matching what the
  chart itself displays.

**Conclusion: this was a genuine stale claim, not a data problem.** The
sector-taxonomy fix (correct) and the concentration percentage (previously
stated) were made at different points in the review process and the
downstream percentage was never recalculated after the taxonomy change. Every
occurrence has been corrected to 77% (README, executive summary, this audit,
notebook finding text, PDF, and DOCX), and this file now documents the root
cause so the same class of error — a correct code fix whose *narrative
consequences* elsewhere weren't propagated — can be checked for on any future
change.

## Fourth-Round Verification (Pipeline Consistency — Merge Location)

A fourth review found that although the 77% figure itself was numerically
correct, it depended on a merge (`E-Commerce & M-Commerce platform` →
`E-Commerce`) applied as an **in-memory patch inside the analysis notebook**,
not inside the cleaning pipeline. This meant `data/processed/startup_funding_clean.csv`
— the file a reader would actually load independently — still contained the
unmerged category (1 record: Paytm, 2015-09-29, Delhi, $680M), and
recalculating straight from that CSV gave **83.5%**, not 77%.

This was a genuine architectural inconsistency: the project had two slightly
different definitions of "the cleaned dataset" — one on disk, one in the
notebook's memory. **Fixed by moving the merge into `SECTOR_MAP` in both
`src/data_cleaning.ipynb` and the main notebook's own embedded cleaning
pipeline** (the main notebook is self-contained and writes its own copy of
the CSV, so both needed the fix, not just one), removing the now-redundant
in-memory patch, and regenerating the CSV from scratch.

**Verified independently, directly from the regenerated CSV, with no
notebook functions involved** — reproducing exactly what an interviewer
loading the file fresh would see:

```python
import pandas as pd
df = pd.read_csv("data/processed/startup_funding_clean.csv", parse_dates=["date"])
print("E-Commerce & M-Commerce platform" in df["industry_vertical"].values)  # False
# ... recompute the sector-city matrix from scratch ...
# E-Commerce % by city: Bengaluru 76.7, Delhi 15.0, Gurugram 5.4, Mumbai 2.3, Noida 0.3, Pune 0.3
```

**Result: 76.7% ≈ 77%, confirmed from the file on disk.** There is now one
source of truth: `data/processed/startup_funding_clean.csv` already reflects
every cleaning decision (including this merge), and neither the main
notebook nor `src/analysis.ipynb` patches categories after loading it.
