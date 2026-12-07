WITH per_model AS (
  SELECT
    model,
    COUNTIF(correct) AS strict_usable,
    1000 * SUM(index_wh_low) / COUNTIF(correct) AS low_wh,
    1000 * SUM(index_wh_central) / COUNTIF(correct) AS central_wh,
    1000 * SUM(index_wh_high) / COUNTIF(correct) AS high_wh
  FROM `green-llm-observatory.observatory.energy_index`
  WHERE run_id >= '20261201'
  GROUP BY model
)
SELECT
  model,
  strict_usable,
  ROUND(low_wh, 1) AS low,
  ROUND(central_wh, 1) AS central,
  ROUND(high_wh, 1) AS high,
  ROUND(central_wh / MIN(central_wh) OVER (), 1) AS vs_cheapest
FROM per_model
ORDER BY central_wh;