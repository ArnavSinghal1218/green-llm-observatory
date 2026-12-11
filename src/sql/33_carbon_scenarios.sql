WITH per_model AS (
  SELECT
    model,
    COUNTIF(correct) AS strict_usable,
    1000 * SUM(index_wh_low) / COUNTIF(correct) AS wh_low,
    1000 * SUM(index_wh_central) / COUNTIF(correct) AS wh_central,
    1000 * SUM(index_wh_high) / COUNTIF(correct) AS wh_high
  FROM `green-llm-observatory.observatory.energy_index`
  WHERE run_id >= '20261201'
  GROUP BY model
)
SELECT
  p.model,
  g.location,
  g.grid_g_per_kwh,
  ROUND(p.wh_low / 1000 * g.grid_g_per_kwh, 3) AS g_low,
  ROUND(p.wh_central / 1000 * g.grid_g_per_kwh, 3) AS g_central,
  ROUND(p.wh_high / 1000 * g.grid_g_per_kwh, 3) AS g_high
FROM per_model AS p
CROSS JOIN `green-llm-observatory.observatory.grid_intensity` AS g
WHERE g.region IN ('europe-north2', 'europe-west1', 'europe-west3', 'asia-south1')
ORDER BY p.model, g.grid_g_per_kwh;