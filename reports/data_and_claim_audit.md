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
| 1 | Recorded events in the source go from 936 (2015) to 110 (2019); disclosed deals from 654 to 103. **Not a market decline** | `funding_trend_by_year()` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 2 | Disclosed funding in the source goes from $8.67B (2015) to $5.66B (2019). **Not a market decline** | `funding_trend_by_year()` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 3 | ~~"Deal count fell 84% while total funding stayed roughly flat"~~ | — | — | ❌ **Rejected** — total funding declined 33%, not flat; superseded by claim #2 + #4 |
| 4 | YoY changes in captured funding (-56%, +160%, -55%, +26%). **Not evidence of market volatility** | `yoy_funding_pct` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 5 | Median captured deal goes from $1.5M to $12.0M. **May reflect missing small deals** | `deal_size_by_year` | 2015-2019, source records only | ⚠️ Restated after coverage check |
| 6 | E-Commerce leads disclosed funding (~$10.2B, 208 deals) | `top_funded_sectors()` | 2015-2019, disclosed only | ✅ Updated after label fixes |
| 7 | E-Commerce's mean-to-median ratio is 16.3x, highest among sectors with 15+ disclosed deals | `mean_vs_median_by_sector()` | 2015-2019, disclosed only | ✅ Updated after label fixes |
| 8 | Within six Indian regions, Bengaluru has 56% of E-Commerce funding (41% without the largest deal); NCR has 87% of FinTech (18% without it) | sensitivity table | 2015-2019, disclosed only | ✅ Updated after label fixes |
| 9 | Bengaluru has 39.9% of disclosed funding, Delhi NCR 31.5%, Mumbai 11.5% | `city_wise_funding()` | 2015-2019, disclosed only | ✅ Updated after label fixes |
| 10 | ~~"Seed Funding has the most deals (751); Private Equity has far fewer (~1,070) but an ~18x/~200x larger median ticket ($65M)"~~ | — | — | ❌ **Rejected** — Private Equity actually has *more* disclosed deals (1,074) than Seed (751); the $65M median belongs to Series D, not Private Equity; superseded by claim #11 |
| 11 | "Private Equity" is labeled on more disclosed deals than Seed (1,070 vs. 751) and carries ~79% of all disclosed funding (~$25.8B), despite a modest $5.9M median ticket — likely a broad catch-all label in the source data, not literal buyout PE | `funding_by_stage()` | 2015-2019, disclosed only | ✅ Yes |
| 12 | Within the Series A→D progression specifically, median ticket grows from $3.5M (Series A) to $65.0M (Series D), an ~18x gap | `funding_by_stage()` | 2015-2019, disclosed only | ✅ Yes |
| 13 | Ola has the most recorded events (13: `Ola Cabs` 8, `Ola` 4, `Olacabs` 1), ahead of OYO Rooms (9) | `repeat_funding_events()` + `STARTUP_ALIASES` | 2015-2019, all recorded events | ✅ Updated after name fixes |
| 14 | Median time between consecutive recorded events is 288 days (~9-10 months) | `time_between_events()` | 2015-2019, companies with 2+ events | ✅ Updated after name fixes |
| 15 | Sequoia Capital (121 deals, 85 startups) and Accel Partners (96, 68) lead deal participation | `top_investors()` | 2015-2019, recorded events | ✅ Updated after name fixes |
| 16 | Sequoia Capital is the most connected node (0.63), then Kalaari (0.58); Accel and Blume tie (0.53) | `nx.degree_centrality()` | 2015-2019, top 20 investors | ✅ Updated after name fixes |
| 17 | No meaningful calendar-month seasonality, including no March (fiscal year-end) spike | `month_of_year_pattern()` | 2015-2019, **all recorded events** (corrected from an earlier disclosed-only version) | ✅ Yes |
| 18 | "Online Marketplace," "B2B," and other <5-deal sector labels excluded from the sector ranking | `top_funded_sectors(min_deals=5)` | 2015-2019, disclosed only | ✅ Yes, documented as a threshold decision, not a deletion |
| 19 | Swiggy's funding timeline chart spans 2015-2018 (not 2015-2019) | `startup_timeline()` | 2015-2019 window; no disclosed-amount Swiggy event exists in 2019 in this dataset | ✅ Yes, explicitly labeled in the chart title and caption |
| 20 | Investor figures represent "funding across participated deals," not amount invested by that investor | `top_investors()` methodology note | All investor analysis | ✅ Yes — deliberate terminology correction, documented |

## Coverage Check (supersedes earlier trend claims)

Claims 1, 2, 4 and 5 matched the code but not the market. 2019 has only 110 startup
records and none for March. [Tracxn](https://techcrunch.com/?p=1927861) reported $14.5B raised in 2019 (2018: $10.6B), and [Inc42](https://inc42.com/?p=186548) reported $12.7B over 766 deals.
Matching a number to a function does not show that the data is complete.
The replacement wording for claim 3 below is also withdrawn.

## Non-Startup Rows

Five rows (True North, Alteria Capital, pi Ventures, Epiq Capital, Edelweiss)
are investment or established financial firms. They are flagged `is_startup = False`
and excluded. This lowered Mumbai's share from about 15% to 11.5%.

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

## Name-Variant Correction (Ola)

An earlier version reported 9 events for Ola and called it verified. It had
only rechecked its own `startup_key`, which missed 4 rows recorded as `Ola`.
The alias table now gives 13. A check must search for names the key does not
already group.

## Label and City Correction

Earlier versions reported 77% of E-Commerce in Bengaluru and 92% of FinTech in
Noida, and verified both against the CSV. The CSV itself had Paytm rows in the
wrong city and split Flipkart across sectors, and the FinTech figure was one
deal. Claims are now checked with the largest deal removed.

