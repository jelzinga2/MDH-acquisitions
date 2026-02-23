# Pipeline Workflow (Sourcing + Underwriting at Scale)

## Stage 1: Intake
- Pull on-market listings daily from MLS export/search + Zillow/Redfin capture process.
- Store raw records in `Listings Raw`.
- Normalize and dedupe into canonical `Buildings`.

## Stage 2: Rule-Based Screen
- Filter by buy box (market, submarket, units, price/unit, basic condition indicators).
- Compute quick screen metrics and mark pass/watch/fail.
- Only passed deals move to unit-level data collection.

## Stage 3: Preliminary Underwrite
- Populate unit mix + current rents.
- Pull/attach rent comps by unit type.
- Estimate capex from photos/description using condition-rating assumptions.
- Run underwriting engine to produce target/max pricing and risk/complexity scores.

## Stage 4: Pre-Diligence Underwrite
- Replace assumptions with actuals (T12, rent roll, utility details, insurance quotes, tax analysis).
- Re-run underwriting and produce revised scorecard.
- Flag delta vs preliminary and required mitigants.

## Stage 5: IC Output
- Generate per-building summary payload (PPT/PDF-ready).
- Publish portfolio rollup dashboard across active opportunities.

## Stage 6: Feedback Loop
- Track outcomes (offer accepted/rejected, close, post-close variance).
- Use outcomes to recalibrate screening thresholds and scoring weights.
