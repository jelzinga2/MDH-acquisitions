# Middle Door Homes Acquisitions Pipeline (v1 Scaffold)

This repository contains the initial scaffolding for sourcing and underwriting small multifamily deals at scale, starting in Chicago.

## What is included

- Airtable-first operating model for sourcing and deal workflow
- Structured underwriting inputs/outputs aligned to your existing Excel model
- Building scoring framework (yield + operational risk/complexity)
- CSV templates for listing intake and rent comps
- Python starter modules for normalization, underwriting, scoring, and report payloads
- Chicago-first buy box config and operating assumptions

## v1 Architecture

1. Data intake:
- Sources: MLS export/search feed, Zillow/Redfin links/data capture, broker OM/rent roll docs
- Land in Airtable `Listings Raw` + `Buildings`

2. Underwriting engine:
- Python service reads normalized building + unit + comp + capex inputs
- Produces target/max pricing, stabilized metrics, and risk scores
- Writes results back to Airtable `Underwriting Runs` + `Building Scorecards`

3. IC outputs:
- Generate JSON payload for slide/pdf templates
- Portfolio summary rollup for all active opportunities

## Suggested system of record

- Airtable: workflow, user-facing editing, collaboration
- Python + lightweight API/cron: repeatable calculations and automation
- Optional Postgres/Supabase (phase 2): history, analytics, model versioning, and speed

## Project layout

- `docs/` design docs and operating decisions
- `airtable/` Airtable schema + field definitions
- `data/templates/` CSV import templates
- `src/` underwriting/scoring/reporting starter code

## Next implementation steps

1. Create Airtable base using `airtable/base_schema.md`
2. Import sample Chicago listings into `data/templates/listing_intake_template.csv`
3. Implement MLS and portal ingestion adapters in `src/pipeline/`
4. Port key Excel logic into `src/underwriting/engine.py`
5. Wire automated scorecard + IC summary generation
