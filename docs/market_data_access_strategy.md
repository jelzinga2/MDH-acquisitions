# Market Data Access Strategy (Chicago-first)

## Objective
Reliable, compliant listing intake for on-market sourcing at scale.

## Recommended order of operations
1. MLS-first ingestion (highest reliability for acquisition workflow)
2. Zillow/Redfin as enrichment or discovery channels, subject to approved access and terms
3. Broker/manual fallback while APIs are being provisioned

## MLS path (recommended immediate path)
- Use your Chicago broker MLS search feed/export now.
- Stand up a recurring CSV export drop and ingest daily.
- In parallel, apply for direct data access via your MLS/provider and/or approved vendor integration.

Why: MLS data is closest to transaction workflow and usually strongest for status/timing/agent fields.

## Zillow API status (confirmed from Zillow Data & APIs pages)
- Zillow publishes API programs including MLS Listings (Bridge Listing Output), Performance Reporting, and other products.
- MLS listing access is available through Bridge Listing Output and is invite/access controlled by MLS partners.
- Access is request-based and subject to terms/licensing.

Implication: possible, but you should not depend on immediate approval for v1 launch.

## Redfin API status (practical view)
- No broadly documented public listings API was identified on Redfin official help/news pages.
- Redfin does offer downloadable search results in many markets with caps and MLS-dependent availability.

Implication: use Redfin as analyst-assist/manual enrichment unless you secure a direct commercial data agreement.

## Compliance guardrails
- Do not scrape sources that disallow scraping in their terms.
- Keep source attribution and usage logs per listing record.
- Use licensed feeds for production underwriting and decisioning.

## v1 decision
- Build pipeline to accept multiple source adapters.
- Launch with broker MLS export + manual Zillow/Redfin link capture.
- Add API adapters as each feed is legally and technically approved.
