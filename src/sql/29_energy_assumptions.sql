CREATE OR REPLACE TABLE `green-llm-observatory.observatory.energy_assumptions` (
  name STRING,
  input_wh_per_1k_low FLOAT64,
  input_wh_per_1k_central FLOAT64,
  input_wh_per_1k_high FLOAT64,
  generated_wh_per_1k_low FLOAT64,
  generated_wh_per_1k_central FLOAT64,
  generated_wh_per_1k_high FLOAT64,
  basis STRING,
  measured_on DATE,
  caveats STRING
);

INSERT INTO `green-llm-observatory.observatory.energy_assumptions` VALUES (
  'laptop_gemma3_1b_cpu',
  0.035, 0.037, 0.039,
  0.110, 0.140, 0.150,
  'Measured: whole-laptop power above idle on battery, Ollama gemma3:1b on laptop CPU, 2 sessions x 3 workloads, lag-compensated, least-squares fit',
  DATE '2026-12-06',
  'One small model on one laptop CPU. Not an energy figure for any API model. Ranges cover baseline choice and session differences only.'
);