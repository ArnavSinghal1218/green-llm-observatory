CREATE OR REPLACE VIEW `green-llm-observatory.observatory.token_footprint` AS
SELECT
  run_id,
  model,
  COALESCE(language, 'en') AS language,
  category,
  prompt_id,
  input_tokens,
  output_tokens,
  thought_tokens,
  output_tokens + thought_tokens AS generated_tokens,
  total_tokens,
  correct,
  lenient_correct
FROM `green-llm-observatory.observatory.responses`
WHERE error IS NULL;