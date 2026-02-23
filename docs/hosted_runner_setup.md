# Hosted Runner Setup (GitHub Actions)

## Goal
Run MLS intake + Chicago screening + Airtable updates daily without manual steps.

## What this runner does
1. Pulls MLS CSV from `MLS_SOURCE_CSV_URL` (if configured)
2. Loads new rows into `Listings Raw`
3. Screens rows by Chicago buy box
4. Promotes passed deals into `Buildings`
5. Uploads screen CSV artifact in GitHub Actions run

## Files
- `.github/workflows/mdh_daily_pipeline.yml`
- `scripts/run_hosted_pipeline.py`
- `scripts/sync_mls_to_airtable.py`
- `scripts/screen_and_promote.py`
- `scripts/airtable_records.py`

## GitHub secrets to set
- `AIRTABLE_PAT`
- `AIRTABLE_BASE_ID`
- `MLS_SOURCE_CSV_URL` (optional but recommended)

## First run
1. Push this repo to GitHub.
2. Add the three secrets in repo settings.
3. Trigger workflow manually with `dry_run=true`.
4. Review artifact `chicago-screen-results`.
5. Trigger again with `dry_run=false`.

## Schedule
- Current cron: `0 12 * * *` (12:00 UTC daily).
- Adjust in workflow file as needed.

## Notes on MLS source
Until direct MLS API feed is enabled, use a secure URL for broker export (S3 signed URL or managed file endpoint) and rotate regularly.
