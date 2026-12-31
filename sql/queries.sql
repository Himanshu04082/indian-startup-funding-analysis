-- SQLite queries on the cleaned data (tables: funding, deal_investors).
-- amount_usd is NULL when undisclosed or flagged. Scope: 2015-2019.

-- title: 1. Source coverage by year
SELECT year,
       COUNT(*)                          AS records,
       COUNT(amount_usd)                 AS disclosed_deals,
       COUNT(DISTINCT month_num)         AS months_present,
       ROUND(100.0 * COUNT(amount_usd) / COUNT(*), 1) AS disclosure_pct
FROM funding
WHERE year BETWEEN 2015 AND 2019
GROUP BY year
ORDER BY year;

-- title: 2. Share of disclosed funding by region
SELECT COALESCE(region, 'Unknown') AS region,
       ROUND(SUM(amount_usd) / 1e9, 2) AS funding_bn,
       ROUND(100.0 * SUM(amount_usd) / SUM(SUM(amount_usd)) OVER (), 1) AS share_pct
FROM funding
WHERE year BETWEEN 2015 AND 2019 AND amount_usd IS NOT NULL
GROUP BY region
ORDER BY funding_bn DESC
LIMIT 5;

-- title: 3. How much of each major sector comes from its 5 largest deals
WITH ranked AS (
    SELECT industry_vertical,
           amount_usd,
           ROW_NUMBER() OVER (PARTITION BY industry_vertical ORDER BY amount_usd DESC) AS rn,
           SUM(amount_usd) OVER (PARTITION BY industry_vertical) AS sector_total,
           COUNT(*)        OVER (PARTITION BY industry_vertical) AS deals
    FROM funding
    WHERE year BETWEEN 2015 AND 2019 AND amount_usd IS NOT NULL
      AND industry_vertical IS NOT NULL
)
SELECT industry_vertical,
       deals,
       ROUND(sector_total / 1e9, 2) AS funding_bn,
       ROUND(100.0 * SUM(amount_usd) / sector_total, 1) AS top5_share_pct
FROM ranked
WHERE rn <= 5 AND deals >= 15
GROUP BY industry_vertical, deals, sector_total
ORDER BY sector_total DESC;

-- title: 4. Median disclosed deal by year
WITH ordered AS (
    SELECT year, amount_usd,
           ROW_NUMBER() OVER (PARTITION BY year ORDER BY amount_usd) AS rn,
           COUNT(*)     OVER (PARTITION BY year) AS n
    FROM funding
    WHERE year BETWEEN 2015 AND 2019 AND amount_usd IS NOT NULL
)
SELECT year, n AS disclosed_deals, AVG(amount_usd) AS median_usd
FROM ordered
WHERE rn IN ((n + 1) / 2, (n + 2) / 2)
GROUP BY year, n
ORDER BY year;

-- title: 5. Top 3 funded startups in each of the three largest regions
WITH totals AS (
    SELECT region, startup_key, MIN(startup_name) AS startup, SUM(amount_usd) AS total
    FROM funding
    WHERE year BETWEEN 2015 AND 2019 AND amount_usd IS NOT NULL
      AND region IN ('Bengaluru', 'Delhi NCR', 'Mumbai')
    GROUP BY region, startup_key
),
ranked AS (
    SELECT *, DENSE_RANK() OVER (PARTITION BY region ORDER BY total DESC) AS rnk
    FROM totals
)
SELECT region, rnk, startup, ROUND(total / 1e6, 1) AS funding_mn
FROM ranked
WHERE rnk <= 3
ORDER BY region, rnk;

-- title: 6. Days between a company's consecutive funding events
WITH events AS (
    SELECT startup_key, date,
           LAG(date) OVER (PARTITION BY startup_key ORDER BY date) AS previous_date
    FROM funding
    WHERE year BETWEEN 2015 AND 2019
),
gaps AS (
    SELECT julianday(date) - julianday(previous_date) AS gap_days
    FROM events
    WHERE previous_date IS NOT NULL
),
ordered AS (
    SELECT gap_days,
           ROW_NUMBER() OVER (ORDER BY gap_days) AS rn,
           COUNT(*)     OVER () AS n
    FROM gaps
)
SELECT MAX(n) AS gaps_measured, AVG(gap_days) AS median_gap_days
FROM ordered
WHERE rn IN ((n + 1) / 2, (n + 2) / 2);

-- title: 7. Most active investors
SELECT i.investor,
       COUNT(*)                      AS deals,
       COUNT(DISTINCT f.startup_key) AS startups
FROM deal_investors AS i
JOIN funding AS f ON f.deal_id = i.deal_id
WHERE f.year BETWEEN 2015 AND 2019
GROUP BY i.investor
ORDER BY deals DESC
LIMIT 10;

-- title: 8. Investor pairs that appear together most often
SELECT a.investor AS investor_a, b.investor AS investor_b, COUNT(*) AS shared_deals
FROM deal_investors AS a
JOIN deal_investors AS b ON a.deal_id = b.deal_id AND a.investor < b.investor
JOIN funding AS f ON f.deal_id = a.deal_id
WHERE f.year BETWEEN 2015 AND 2019
GROUP BY a.investor, b.investor
ORDER BY shared_deals DESC, investor_a
LIMIT 8;
