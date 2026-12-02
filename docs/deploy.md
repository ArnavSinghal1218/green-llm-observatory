# Deployment guide

How the Green LLM Observatory runs daily on Google Cloud.

## Architecture
Cloud Scheduler (daily, 09:00 UTC) -> Cloud Run job (container built from
this repo) -> LLM APIs -> BigQuery (`observatory.responses`).
The API key lives in Secret Manager and is never stored in the repo or image.

## One-time setup (project: green-llm-observatory, region: europe-west1)

1. Enable services
```
gcloud services enable run.googleapis.com cloudbuild.googleapis.com artifactregistry.googleapis.com secretmanager.googleapis.com cloudscheduler.googleapis.com
```

2. Store the API key (value comes from a local .env file, never committed)
```
gcloud secrets create gemini-api-key --replication-policy="automatic"
gcloud secrets versions add gemini-api-key --data-file=<file containing the key>
```

3. Job identity with least privilege
```
gcloud iam service-accounts create observatory-runner
gcloud projects add-iam-policy-binding green-llm-observatory --member="serviceAccount:observatory-runner@green-llm-observatory.iam.gserviceaccount.com" --role="roles/bigquery.jobUser"
gcloud projects add-iam-policy-binding green-llm-observatory --member="serviceAccount:observatory-runner@green-llm-observatory.iam.gserviceaccount.com" --role="roles/bigquery.dataEditor"
gcloud secrets add-iam-policy-binding gemini-api-key --member="serviceAccount:observatory-runner@green-llm-observatory.iam.gserviceaccount.com" --role="roles/secretmanager.secretAccessor"
```

4. Allow source builds (default compute account needs the Cloud Run Builder role)
```
gcloud projects add-iam-policy-binding green-llm-observatory --member=serviceAccount:<PROJECT_NUMBER>-compute@developer.gserviceaccount.com --role=roles/run.builder
```

5. Deploy the job
```
gcloud run jobs deploy observatory-job --source . --region europe-west1 --service-account observatory-runner@green-llm-observatory.iam.gserviceaccount.com --set-secrets GEMINI_API_KEY=gemini-api-key:latest --set-env-vars REPEATS=1 --max-retries 0 --task-timeout 7200s
```
`--max-retries 0` matters: a restart would create a new run id and duplicate data.

6. Daily schedule with its own limited identity
```
gcloud iam service-accounts create observatory-scheduler
gcloud run jobs add-iam-policy-binding observatory-job --region europe-west1 --member="serviceAccount:observatory-scheduler@green-llm-observatory.iam.gserviceaccount.com" --role="roles/run.invoker"
gcloud scheduler jobs create http observatory-daily --location europe-west1 --schedule "0 9 * * *" --time-zone "UTC" --uri "https://run.googleapis.com/v2/projects/green-llm-observatory/locations/europe-west1/jobs/observatory-job:run" --http-method POST --oauth-service-account-email "observatory-scheduler@green-llm-observatory.iam.gserviceaccount.com"
```

## Operating it
- Run now: `gcloud run jobs execute observatory-job --region europe-west1 --wait`
- Pause/resume: `gcloud scheduler jobs pause|resume observatory-daily --location europe-west1`
- Test settings: set PROMPT_LIMIT, REPEATS and BQ_TABLE (a staging table) so test runs don't touch real data.

## Lessons learned
- Source deploys failed until the default compute account got `roles/run.builder`.
- Cloud Run lets one run take minutes to hours, and individual API calls can fail or take over a minute, so every failure is recorded as a row, not as a crash.