SELECT
  run_id,
  REGEXP_EXTRACT(error, r'^(\d{3} [A-Z_]+)') AS error_type,
  COUNT(*) AS n,
  ROUND(AVG(total_latency_s), 0) AS avg_latency_s
FROM `green-llm-observatory.observatory.responses`
WHERE model = 'gemma-4-26b-a4b-it' AND error IS NOT NULL AND harness_version = '1.8'
GROUP BY run_id, error_type
ORDER BY run_id, n DESC;