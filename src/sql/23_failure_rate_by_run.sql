SELECT
  run_id,
  model,
  COUNT(*) AS calls,
  COUNTIF(error IS NOT NULL) AS failed,
  ROUND(100 * COUNTIF(error IS NOT NULL) / COUNT(*), 1) AS failed_pct,
  TIMESTAMP_DIFF(MAX(timestamp), MIN(timestamp), MINUTE) AS minutes
FROM `green-llm-observatory.observatory.responses`
WHERE harness_version = '1.8'
GROUP BY run_id, model
ORDER BY run_id, model;