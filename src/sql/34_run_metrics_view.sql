CREATE OR REPLACE VIEW `green-llm-observatory.observatory.run_metrics` AS
SELECT
  r.run_id,
  MIN(r.timestamp) AS run_started,
  EXTRACT(HOUR FROM MIN(r.timestamp)) AS run_hour_utc,
  r.model,
  COUNT(*) AS calls,
  COUNTIF(r.error IS NULL) AS answered,
  COUNTIF(r.error IS NULL AND r.attempts = 1) AS first_try_ok,
  COUNTIF(r.error IS NULL AND r.correct) AS usable_answers,
  COUNTIF(r.error IS NULL AND r.lenient_correct AND NOT r.correct) AS format_failures,
  SUM(IF(r.error IS NULL, r.total_tokens, 0)) AS answered_tokens,
  SUM(IF(r.error IS NULL, r.thought_tokens, 0)) AS thought_tokens,
  ROUND(APPROX_QUANTILES(IF(r.error IS NULL, r.total_latency_s, NULL), 100)[OFFSET(50)], 2) AS median_latency_s,
  SUM(IF(r.error IS NULL,
    (r.input_tokens * e.input_wh_per_1k_low + (r.output_tokens + r.thought_tokens) * e.generated_wh_per_1k_low) / 1000, 0)) AS index_wh_low,
  SUM(IF(r.error IS NULL,
    (r.input_tokens * e.input_wh_per_1k_central + (r.output_tokens + r.thought_tokens) * e.generated_wh_per_1k_central) / 1000, 0)) AS index_wh_central,
  SUM(IF(r.error IS NULL,
    (r.input_tokens * e.input_wh_per_1k_high + (r.output_tokens + r.thought_tokens) * e.generated_wh_per_1k_high) / 1000, 0)) AS index_wh_high
FROM `green-llm-observatory.observatory.responses` AS r
CROSS JOIN `green-llm-observatory.observatory.energy_assumptions` AS e
WHERE r.harness_version = '1.8'
  AND e.name = 'laptop_gemma3_1b_cpu'
GROUP BY r.run_id, r.model;