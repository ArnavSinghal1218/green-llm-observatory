CREATE OR REPLACE VIEW `green-llm-observatory.observatory.energy_index` AS
SELECT
  t.*,
  (t.input_tokens * e.input_wh_per_1k_low + t.generated_tokens * e.generated_wh_per_1k_low) / 1000 AS index_wh_low,
  (t.input_tokens * e.input_wh_per_1k_central + t.generated_tokens * e.generated_wh_per_1k_central) / 1000 AS index_wh_central,
  (t.input_tokens * e.input_wh_per_1k_high + t.generated_tokens * e.generated_wh_per_1k_high) / 1000 AS index_wh_high
FROM `green-llm-observatory.observatory.token_footprint` AS t
CROSS JOIN `green-llm-observatory.observatory.energy_assumptions` AS e
WHERE e.name = 'laptop_gemma3_1b_cpu';