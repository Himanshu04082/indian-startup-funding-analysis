# Executive Summary — Indian Startup Funding Analysis (2015–2019)

**Prepared for:** Investment / strategy stakeholders
**Data source:** [Indian Startup Funding Dataset, Kaggle](https://www.kaggle.com/datasets/sudalairajkumar/indian-startup-funding) (3,044 records, 2015–2020; analysis scoped to 2015–2019)

**Note on this version:** every finding below was checked against a formal
[claim audit](data_and_claim_audit.md) before being included here. Two findings
from an earlier draft — "deal count fell 84% while total funding stayed
roughly flat" and "Seed Funding has the most deals; Private Equity has far
fewer but an 18x larger median ticket" — failed that audit and have been
replaced with the numerically accurate versions below.

## Context

This analysis answers where India's startup capital actually went between
2015 and 2019, how concentrated that flow was, and how the market's behavior
changed — using a dataset that required real data-quality and methodology
correction before its numbers could be trusted, including corrections to this
project's own earlier conclusions.

## Key Findings

**1. This data cannot show whether the market grew or shrank.** Records fall
from 936 (2015) to 110 (2019), with none for March 2019. [Tracxn](https://techcrunch.com/?p=1927861) reported $14.5B raised in 2019 (2018: $10.6B), and [Inc42](https://inc42.com/?p=186548) reported $12.7B over 766 deals.
The drop reflects uneven source coverage, not the market. Yearly figures
in this project describe the captured records only.

**2. E-Commerce's #1 ranking by total funding is concentrated, not broad.**
It has the highest disclosed total (~$10.2B) and mean-to-median ratio (16.3x,
among sectors with 15+ disclosed deals). Its top 5 deals make up about 66%.

**3. Bengaluru leads, but Delhi NCR is close.** Bengaluru has 39.9% of
disclosed funding, Delhi NCR 31.5% and Mumbai 11.5%. For E-Commerce (six Indian
regions) Bengaluru has 56%, or 41% without the largest deal. FinTech's 87% in
NCR falls to 18% without one $1B Paytm round.

**4. "Private Equity" dominates disclosed capital in a way that contradicts
the usual funding-stage narrative.** Records labeled "Private Equity" have
*more* disclosed deals than Seed Funding (1,070 vs. 751) and account for
roughly 79% of all disclosed funding in this window (~$25.8B) — yet carry a
modest $5.9M median ticket, well below Series C ($50.0M) or Series D ($65.0M).
This is a strong signal that "Private Equity" functions as a broad catch-all
label in the source data for late-stage or growth rounds, rather than a
literal buyout-style PE classification, and should be read with that caveat.
The clearer early-to-late-stage funnel is visible within the Series A→D
progression specifically: median ticket grows from $3.5M to $65.0M, an ~18x gap.

**5. Ola raised more often than any other company in this window.** It has 13
recorded funding events, ahead of OYO Rooms (9) and Aye Finance, Paytm and
Swiggy (8 each). The source spells it `Ola Cabs`, `Ola` and `Olacabs`; an alias
table merges them. The median time between a company's consecutive recorded
events is about 9-10 months.

**6. Sequoia Capital and Accel Partners lead deal participation.** Sequoia is on
121 recorded deals across 85 startups and Accel on 96 across 68. In the
co-investment network, Sequoia is the most connected, followed by Kalaari
Capital. (This reflects co-appearances in this dataset only.)

**7. No meaningful seasonality exists in deal timing.** Recorded events
(using all valid dated records, not just disclosed-amount ones) are fairly
even across calendar months, including March — India's fiscal year-end.

**8. Data-quality and methodology issues, if left unaddressed, would have
changed several of the above conclusions.** Beyond the encoding-artifact and
outlier issues addressed in cleaning, a silent "deal count" definition bug —
counting only disclosed-funding deals when a chart claimed to count all
recorded events — affected six different analyses. Fixing it changed the #1
most-active-fundraiser ranking (Insight #5) and corrected the
yearly event counts. A later coverage check showed that no market trend can
be claimed from this source (Insight #1).

## Business Recommendations

*(Framed cautiously — these indicate directions the data supports, not guarantees.)*

- Consumer Internet shows a broader funding-event base than E-Commerce, which
  is more concentrated around large rounds — a relevant distinction when
  weighing pipeline diversification against chasing headline deal sizes.
- Bengaluru and Delhi NCR are where most captured funding sits.
- Sequoia Capital and Accel Partners' deal-participation
  breadth suggest they may be useful repeat co-investors.
- Records labeled "Private Equity" in similar datasets should be treated with
  caution and cross-checked — the label may not mean what it usually implies.
- Diligence depth and check-writing capacity should scale with stage, using
  the Series A→D progression (not the Seed-vs-PE comparison) as the clearer
  benchmark for ticket-size growth.
- A ~9-10 month benchmark may be reasonable for anticipating a portfolio
  company's next fundraise, based on the observed median gap.

## Limitations

- True North, Alteria Capital, pi Ventures, Epiq Capital and Edelweiss appear
  in the source but are not startups; they are excluded from the analysis.
- Source coverage is very uneven across years. All-period shares lean towards
  2015-2017, and years cannot be compared as market totals.
- Funding amount is missing for ~32% of records after cleaning; sector,
  city, and stage *totals* reflect only disclosed-amount deals — event counts
  do not have this restriction and are reported separately throughout.
- "Private Equity" likely functions as a catch-all label in the source data
  rather than a strict classification (see Finding 4).
- Individual investor contribution amounts are not available for
  multi-investor deals.
- Investor name normalization covers only seven major investor
  families and is not full entity resolution.
- The long tail of rare, one-off raw sector labels was not standardized.
- 2020 records (7 total) are excluded from all primary 2015-2019 analysis.
- "Recorded funding events" reflect what this source captured, not
  necessarily a startup's complete fundraising history.
- The $2.5B outlier-review threshold and the 5-deal sector-ranking threshold
  are both judgment calls, documented in the methodology.

## Methodology Note

Every finding above passed a formal claim audit — see
[`reports/data_and_claim_audit.md`](data_and_claim_audit.md) for the complete table,
including the two claims from an earlier draft that were rejected and why.
Data cleaning and analysis code is in `src/cleaning.py` and
`src/analysis.py`, reproducible end-to-end via `notebooks/analysis.ipynb`.
