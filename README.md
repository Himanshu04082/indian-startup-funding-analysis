# Indian Startup Funding Analysis (2015–2019)

This project analyzes 3,044 Indian startup funding records to determine where venture capital actually flowed between 2015 and 2019, how concentrated that flow was across sectors, cities, and stages, and how the market's behavior changed over time. The source's coverage is very uneven across years, so this project does **not** claim that the market grew or shrank. It describes how funding is distributed within the records the source captured.

## 📊 Project at a Glance

| | |
|---|---|
| **Analysis period** | 2015–2019 (source data spans 2015–2020; 2020 excluded from primary analysis) |
| **Dataset size** | 3,044 records ([Kaggle: Indian Startup Funding Dataset](https://www.kaggle.com/datasets/sudalairajkumar/indian-startup-funding)) |
| **Primary tools** | Python, Pandas, NumPy, Matplotlib, Seaborn, NetworkX, Jupyter Notebook, SQL (SQLite), Power BI |
| **Main analytical areas** | Funding trends, sector analysis, city analysis, stage analysis, investor analysis, repeat-funding analysis, data-quality validation |
| **Key deliverable** | [Case-study report (PDF)](Indian_Startup_Funding_Analysis_Case_Study.pdf) + [Executive Summary](reports/executive_summary.md) + [Data & Claim Audit](reports/data_and_claim_audit.md) |

## 📺 Power BI Dashboard

A two-page dashboard ([`startup_funding.pbix`](dashboard/startup_funding.pbix), opens in Power BI Desktop).

**Funding Overview:** total and median funding, top regions, sectors and investors, with year, region and sector filters.

![Funding Overview](dashboard/dashboard.png)

**Data Quality:** records per month, share of deals with a disclosed amount, and the largest deals. It shows why years should not be compared as market trends.

![Data Quality](dashboard/dashboard_quality.png)

---

## 🎯 Business Problem

The analysis is built around concrete questions a stakeholder would actually ask before acting on this kind of dataset:

- Is the source complete enough to compare funding across years?
- Which sectors attracted the most disclosed funding, and is that broad-based or driven by a handful of mega-deals?
- Which cities dominated startup funding, and how does that vary by sector?
- How did funding vary across investment stages, from Seed to Private Equity?
- Which startups raised repeatedly, and how much time typically passes between rounds?
- Which investors appeared most frequently across deals?
- How concentrated was funding overall — among sectors, cities, and investors?
- What data-quality limitations affect how these findings should be interpreted?

## 🛠️ Tech Stack

| Category | Tools |
|---|---|
| Language | Python |
| Data manipulation | Pandas, NumPy |
| Visualization | Matplotlib, Seaborn |
| SQL | SQLite |
| Dashboard | Power BI |
| Network analysis | NetworkX (co-investment network, appendix) |
| Environment | Jupyter Notebook |

## 🔄 Analytical Workflow

```
Raw Data
   → Data Quality Audit
   → Cleaning & Standardization
   → Entity Resolution
   → Validation
   → Exploratory Data Analysis
   → Business Insights
   → Executive Summary
```

- **Data Quality Audit** — profiled the raw dataset for missing values, encoding artifacts, and inconsistent categories before any cleaning began.
- **Cleaning & Standardization** — a single generic text-cleaning function applied to every column, plus date/amount parsing and sector/stage/city standardization.
- **Entity Resolution** — normalized startup name variants (spelling, unicode, spacing) into a consistent `startup_key` so repeat-funding and investor analysis count each company once.
- **Validation** — post-cleaning assertions confirm the cleaned dataset behaves as expected before analysis begins.
- **Exploratory Data Analysis** — trend, sector, city, stage, investor, and repeat-funding analysis, run on the validated dataset.
- **Business Insights** — findings translated into stakeholder-relevant language.
- **Executive Summary** — every quantitative claim checked against a formal [claim audit](reports/data_and_claim_audit.md) before being included.

## 🧹 Data Cleaning & Quality

Real-world funding data doesn't arrive analysis-ready. This project treats cleaning as a first-class part of the analysis rather than a preliminary step to skip past:

- **Missing funding amounts** — ~32% of records have no disclosed amount after cleaning. Rather than dropping these rows outright, the project keeps them for event counts and excludes them only from *disclosed-funding* totals — a distinction that turned out to change a headline finding (see Insights below).
- **Date/amount cleaning** — inconsistent date formats and amount strings (including stray encoding artifacts that had silently corrupted values) were parsed and normalized.
- **Encoding issues** — artifacts such as `\xc2\xa0` prefixes were corrupting startup names and, in some cases, silently nulling adjacent date and amount fields. A single generic text cleaner was applied across every column to fix this at the source rather than patching it downstream.
- **Sector standardization** — literally-equivalent category variants (e.g., `E-Commerce` and `E-Commerce & M-Commerce platform`) were merged; low-count sector labels were excluded from "top sector" rankings (not deleted) below a documented 5-deal threshold, to avoid a 2-deal category distorting a ranking.
- **Stage standardization** — funding-stage labels were cleaned to support a consistent Seed → Private Equity comparison.
- **City standardization** — city labels are cleaned, Paytm is set to its Noida headquarters, and a `region` column combines Delhi NCR. Raw values are kept.
- **Startup name / entity resolution** — spelling variants (e.g., `Byju's` / `BYJU'S`) are normalized into a `startup_key`, plus an explicit alias table for cases such as `Ola` / `Ola Cabs`.
- **Investor normalization** — spelling variants for seven major investor families were grouped to avoid splitting one firm's activity across multiple labels.
- **Outlier review** — every record above a documented $2.5B threshold was individually investigated; flagged, original values were preserved rather than silently altered.

These steps matter because several early conclusions in this project turned out to be wrong *specifically because of* an uncaught data-definition issue — not a coding error. A silent mismatch between "disclosed-funding deal count" and "recorded event count" affected six different functions and changed both the funding-trend interpretation and the #1 most-active-fundraiser ranking. Every metric in this project now explicitly states which of the two it's using.

## 📈 Key Insights

*(Every figure below is traced to a specific function and dataset scope in the [claim audit](reports/data_and_claim_audit.md).)*

**1. The data cannot support a market-trend claim.**
Records fall from 936 (2015) to 110 (2019), and 2019 has no March records at all. Outside sources show no such collapse: [Tracxn](https://techcrunch.com/?p=1927861) reported $14.5B raised in 2019 (2018: $10.6B), and [Inc42](https://inc42.com/?p=186548) reported $12.7B over 766 deals. The drop reflects what this source captured.

![Source coverage by month](reports/figures/source_coverage_by_month.png)

**2. E-Commerce's #1 sector ranking is concentrated, not broad.**
E-Commerce has the highest disclosed total (~$10.2B) and the highest mean-to-median ratio (16.3x) among sectors with 15+ disclosed deals. Its top 5 deals make up about 66% of the total.

**3. Bengaluru leads, but Delhi NCR is close.**
Bengaluru has 39.9% of disclosed funding, Delhi NCR 31.5% and Mumbai 11.5%. For E-Commerce (six Indian regions), Bengaluru has 56% and NCR 42%; without the largest deal Bengaluru's share is 41%. FinTech's 87% in NCR falls to 18% without one $1B Paytm round, so it is not a regional pattern.

**4. "Private Equity" dominates disclosed capital in a way that contradicts the usual funding-stage narrative.**
Records labeled "Private Equity" have *more* disclosed deals than Seed Funding (1,070 vs. 751) and account for roughly 79% of all disclosed funding (~$25.8B) — yet carry a modest $5.9M median ticket, well below Series C ($50.0M) or Series D ($65.0M). This suggests "Private Equity" functions as a broad catch-all label in the source data rather than a strict industry classification. The clearer early-to-late-stage funnel shows up within Series A → D specifically: median ticket grows from $3.5M to $65.0M, an ~18x gap.

**5. Ola raised more often than any other company.**
Ola has 13 recorded funding events (2015–2019), ahead of OYO Rooms (9) and Aye Finance, Paytm and Swiggy (8 each). The source records Ola three ways (`Ola Cabs`, `Ola`, `Olacabs`), merged through an alias table. Across companies with multiple events, the median time between consecutive raises is about 9–10 months.

**6. Sequoia Capital and Accel Partners lead deal participation.**
Sequoia participated in 121 recorded deals across 85 startups and Accel in 96 across 68. Sequoia is the most connected firm in the co-investment network (appendix), followed by Kalaari Capital.

## 🔍 Investor Analysis

Investor figures in this project represent **deal participation** — how many recorded deals and distinct startups an investor's name appears against — not the investor's actual monetary contribution, since the source data doesn't disclose individual contribution amounts in multi-investor deals. By that measure, Sequoia Capital and Accel Partners are the most active participants in the 2015–2019 window within a NetworkX-built co-investment graph of investors who co-appear on the same recorded deals. This network view is included as supporting, appendix-level analysis — it reflects co-appearances within this dataset only, not a claim about the complete real-world VC ecosystem.

## 📊 Visualizations

![Funding Trend 2015–2019](reports/figures/funding_trend_three_panel.png)
*What the source captured each year. Coverage is uneven, so these are not market trends.*

![Top Funded Sectors](reports/figures/top_sectors.png)
*Sectors ranked by total disclosed funding, above the 5-deal ranking threshold.*

![Sector–City Concentration](reports/figures/sector_city_heatmap_normalized.png)
*Normalized view of where each sector's funding is concentrated by city.*

![Funding by Stage](reports/figures/funding_by_stage.png)
*Deal counts and median ticket size across funding stages, Seed → Private Equity.*

![Mean vs. Median by Sector](reports/figures/mean_vs_median_by_sector.png)
*Outlier sensitivity check — sectors where a few mega-deals skew the average.*

![City-wise Funding](reports/figures/city_wise_funding.png)
*Total disclosed funding by city.*

![Top Investors](reports/figures/top_investors.png)
*Investors ranked by deal participation, 2015–2019.*

![Repeat Funding Events](reports/figures/repeat_funding_events.png)
*Startups with the most recorded funding events in the window.*

## 💡 Business Takeaways

- **Funding concentration:** Capital did not spread evenly across the market — "Private Equity"-labeled deals alone account for ~79% of disclosed funding, indicating a small share of deal types drives the majority of capital deployed.
- **Data coverage:** check how complete a source is before reading a trend from it.
- **Sector concentration:** E-Commerce's ranking is driven by its largest deals, so check totals with and without them.
- **Geographic concentration:** Bengaluru and Delhi NCR hold about two thirds of disclosed funding in this dataset.
- **Deal-size distribution:** The Series A → D progression, not the Seed-vs-PE comparison, is the cleaner benchmark for how ticket sizes actually grow with stage.
- **Repeat fundraising:** A ~9–10 month median gap between a startup's consecutive raises is a reasonable planning benchmark for anticipating a portfolio company's next round.
- **Investor ecosystem:** Sequoia Capital and Accel Partners' breadth of participation suggest they function as recurring, well-connected co-investors in this market.

## ⚠️ Limitations

- **Missing funding amounts:** ~32% of records have no disclosed amount after cleaning; sector, city, and stage *totals* reflect disclosed-amount deals only — event *counts* are reported separately and don't share this restriction.
- **Non-startup rows:** five investment or financial firms in the source are flagged and excluded from the analysis.
- **Uneven coverage:** later years are far less complete, so years cannot be compared as market totals. All-period shares also lean towards 2015–2017.
- **Source-data quality:** The raw dataset required substantial correction (encoding artifacts, inconsistent categories, entity fragmentation) before its numbers could be trusted; some limitations, like a long tail of rare one-off sector labels, were not fully standardized.
- **2020 exclusion:** 2020 records are retained in the cleaned dataset but excluded from all primary 2015–2019 analysis.
- **Investor contribution ambiguity:** Individual investor contribution amounts are not available for multi-investor deals, so investor figures reflect participation, not capital deployed.
- **Recorded events vs. disclosed-funding deals:** These two counts are never used interchangeably in this project, but the underlying "recorded funding events" reflect what the source dataset captured — not necessarily a startup's complete fundraising history.
- **Investor normalization scope:** Name normalization covers only seven major investor families, not full entity resolution across all investors.
- **Judgment thresholds:** The $2.5B outlier-review threshold and the 5-deal sector-ranking threshold are both documented judgment calls, not derived statistically.

## 📁 Repository Structure

```
indian-startup-funding-analysis/
├── README.md
├── requirements.txt
├── data/
│   ├── raw/
│   │   └── startup_funding.csv
│   └── processed/
│       └── startup_funding_clean.csv
├── notebooks/
│   └── analysis.ipynb                 # Full pipeline: audit → cleaning → validation → analysis → findings
├── dashboard/
│   ├── startup_funding.pbix           # Two-page Power BI dashboard
│   ├── funding.csv, deal_investors.csv  # Tables it loads (python -m src.export_powerbi)
│   └── dashboard.png, dashboard_quality.png
├── tests/
│   └── test_cleaning.py               # Checks for the data problems found in review (python -m pytest)
├── sql/
│   └── queries.sql                    # 8 analysis queries (CTEs, window functions, joins)
├── src/
│   ├── load_sqlite.py                 # Loads the clean data into SQLite and runs the queries
│   ├── cleaning.py                    # Cleaning pipeline (python -m src.cleaning)
│   └── analysis.py                    # Analysis functions used by the notebook
├── reports/
│   ├── figures/                       # Saved chart images (.png); appendix charts prefixed appendix_
│   ├── executive_summary.md           # Business-language findings & recommendations
│   └── data_and_claim_audit.md        # Every claim, checked, before publishing
└── Indian_Startup_Funding_Analysis_Case_Study.pdf
```

## 🚀 How to Run

1. **Clone the repository**
   ```bash
   git clone https://github.com/Himanshu04082/indian-startup-funding-analysis
   cd indian-startup-funding-analysis
   ```

2. **Create a virtual environment**
   ```bash
   # macOS / Linux
   python3 -m venv venv
   source venv/bin/activate

   # Windows
   python -m venv venv
   venv\Scripts\activate
   ```

3. **Install requirements** (Python 3.12 or newer)
   ```bash
   pip install -r requirements.txt
   ```

4. **Rebuild the cleaned dataset** (from the project root)
   ```bash
   python -m src.cleaning
   ```

5. **Open and run the notebook**
   ```bash
   jupyter notebook notebooks/analysis.ipynb
   ```

## ✅ Tests

```bash
python -m pytest
```

## 🗄️ SQL Analysis

[`sql/queries.sql`](sql/queries.sql) answers eight questions in SQLite using CTEs, window functions (`ROW_NUMBER`, `DENSE_RANK`, `LAG`) and joins: source coverage, regional share, top-deal concentration, median deal size, top startups per region, time between raises, active investors and investor pairs.

```bash
python -m src.load_sqlite
```

## 📄 Project Report

- **Case study (PDF):** [`Indian_Startup_Funding_Analysis_Case_Study.pdf`](Indian_Startup_Funding_Analysis_Case_Study.pdf)
- **Executive Summary:** [`reports/executive_summary.md`](reports/executive_summary.md)
- **Data & Claim Audit:** [`reports/data_and_claim_audit.md`](reports/data_and_claim_audit.md)

## 🎓 What I Learned

- Writing cleaning logic that's applied consistently across every column, rather than patched in ad hoc per field.
- Validating a dataset with explicit assertions before treating it as analysis-ready.
- Distinguishing between two related but different metrics (recorded events vs. disclosed-funding deals) and tracking which one each chart actually uses.
- Applying entity resolution to messy, real-world name variants so repeat-funding and investor counts aren't silently wrong.
- Auditing my own prior findings with the same scrutiny applied to the raw data — and being willing to revise a headline conclusion when the numbers didn't support it.
- Translating statistical findings (concentration ratios, mean-vs-median gaps) into business-relevant language for a non-technical stakeholder.
- Building reproducible analysis where every figure in this README traces back to a specific function and dataset scope.

## 🔮 Future Improvements

- Extend investor entity resolution beyond the current handful of top-tier firms.
- Investigate whether "Private Equity" can be further disambiguated using an external cross-reference.

## 👨‍💻 About

I'm Himanshu, a Data Science student passionate about Data Analytics, Data Science & Business Intelligence. I work with Python, SQL, Power BI, Excel & Machine Learning to turn data into actionable insights.

🚀 Currently building real-world projects and looking for Data Analyst / Data Science opportunities.
