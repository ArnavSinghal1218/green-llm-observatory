CREATE OR REPLACE TABLE `green-llm-observatory.observatory.grid_intensity` (
  region STRING,
  location STRING,
  cfe_pct FLOAT64,
  grid_g_per_kwh FLOAT64,
  data_year INT64,
  retrieved_on DATE,
  source_url STRING
);

INSERT INTO `green-llm-observatory.observatory.grid_intensity` VALUES
  ('europe-north2', 'Stockholm', 100, 19, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('europe-west9', 'Paris', 96, 16, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('europe-west1', 'Belgium', 79, 126, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('europe-west4', 'Eemshaven', 82, 194, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('europe-west3', 'Frankfurt', 70, 276, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('europe-central2', 'Warsaw', 81, 499, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('asia-south1', 'Mumbai', 20, 598, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon'),
  ('africa-south1', 'Johannesburg', 15, 641, 2025, DATE '2026-12-09', 'https://cloud.google.com/sustainability/region-carbon');