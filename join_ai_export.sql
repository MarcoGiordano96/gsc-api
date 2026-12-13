-- Join the monthly generativeAi page rows (loaded by load_to_bigquery.py) to the Search Console bulk export.
-- Replace the two table names. The export dataset is `searchconsole` by default.
-- Checked as a BigQuery dry run and executed on test data, see README.
WITH ai AS (
  -- one row per page for the month, pulled from the API with scope=generativeAi
  SELECT page, ai_impressions, ai_clicks
  FROM `your-project.gsc_api.ai_page_monthly`
  WHERE month = '2026-11'
),
export AS (
  SELECT url AS page,
    SUM(impressions) AS all_impressions,
    SUM(clicks) AS all_clicks
  FROM `your-project.searchconsole.searchdata_url_impression`
  WHERE data_date BETWEEN '2026-11-01' AND '2026-11-30'
    AND search_type = 'WEB'
  GROUP BY page
)
SELECT page,
  ai_impressions,
  all_impressions,
  ROUND(SAFE_DIVIDE(ai_impressions, all_impressions), 3) AS ai_impression_share,
  ROUND(SAFE_DIVIDE(ai_clicks, all_clicks), 3) AS ai_click_share
FROM ai
LEFT JOIN export USING (page)
ORDER BY ai_impressions DESC
