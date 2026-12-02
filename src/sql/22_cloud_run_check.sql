SELECT
  model,
  COUNT(*) AS calls,
  COUNTIF(error IS NOT NULL) AS failed,
  COUNTIF(error IS NULL AND correct) AS strict_correct,
  MIN(timestamp) AS first_call,
  MAX(timestamp) AS last_call,
  TIMESTAMP_DIFF(MAX(timestamp), MIN(timestamp), MINUTE) AS minutes
FROM `green-llm-observatory.observatory.responses`
WHERE run_id = '20261201T124714Z'
GROUP BY model
ORDER BY model;