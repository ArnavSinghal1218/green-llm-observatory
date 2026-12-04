SELECT
  model,
  COUNT(*) AS answered,
  COUNTIF(correct) AS strict_usable,
  SUM(total_tokens) AS total_tokens,
  ROUND(SAFE_DIVIDE(SUM(total_tokens), COUNTIF(correct)), 1) AS tokens_per_strict_usable,
  ROUND(SAFE_DIVIDE(SUM(total_tokens), COUNTIF(lenient_correct)), 1) AS tokens_per_lenient_usable,
  ROUND(100 * SUM(thought_tokens) / SUM(total_tokens), 1) AS thought_pct
FROM `green-llm-observatory.observatory.token_footprint`
WHERE run_id >= '20261201'
GROUP BY model
ORDER BY tokens_per_strict_usable;