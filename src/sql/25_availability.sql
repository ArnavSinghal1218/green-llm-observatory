SELECT
  run_id,
  model,
  COUNT(*) AS calls,
  ROUND(100 * COUNTIF(attempts = 1 AND error IS NULL) / COUNT(*), 1) AS first_try_ok_pct,
  ROUND(100 * COUNTIF(error IS NULL) / COUNT(*), 1) AS final_ok_pct,
  ROUND(AVG(IF(error IS NULL, attempts, NULL)), 2) AS avg_attempts_when_ok
FROM `green-llm-observatory.observatory.responses`
WHERE harness_version = '1.8'
GROUP BY run_id, model
ORDER BY run_id, model;