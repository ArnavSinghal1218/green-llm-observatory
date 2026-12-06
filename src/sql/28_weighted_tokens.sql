SELECT
  model,
  COUNTIF(correct) AS strict_usable,
  ROUND(SAFE_DIVIDE(SUM(input_tokens) + 1 * SUM(generated_tokens), COUNTIF(correct)), 1) AS weighted_w1,
  ROUND(SAFE_DIVIDE(SUM(input_tokens) + 3 * SUM(generated_tokens), COUNTIF(correct)), 1) AS weighted_w3,
  ROUND(SAFE_DIVIDE(SUM(input_tokens) + 5 * SUM(generated_tokens), COUNTIF(correct)), 1) AS weighted_w5
FROM `green-llm-observatory.observatory.token_footprint`
WHERE run_id >= '20261201'
GROUP BY model
ORDER BY model;