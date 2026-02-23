# Airtable Base Schema (v1)

Base name: `MDH Acquisitions`

## 1) Listings Raw
Purpose: direct capture from MLS/portal/broker exports before normalization.

Fields:
- `Raw Listing ID` (single line text)
- `Source` (single select: MLS, Zillow, Redfin, Broker, Other)
- `Source URL` (url)
- `Address Raw` (long text)
- `City` (single line text)
- `State` (single line text)
- `ZIP` (single line text)
- `List Price` (currency)
- `Property Type Raw` (single line text)
- `Units Raw` (number)
- `Beds Raw` (number)
- `Baths Raw` (number)
- `Sqft Raw` (number)
- `Year Built Raw` (number)
- `Listing Agent` (single line text)
- `Brokerage` (single line text)
- `MLS Notes` (long text)
- `Photos URL` (url)
- `Status` (single select: New, Normalized, Rejected)
- `Ingested At` (created time)

## 2) Buildings
Purpose: canonical property record used in underwriting.

Fields:
- `Building ID` (autonumber or formula key)
- `Address` (single line text)
- `City` (single line text)
- `State` (single select)
- `ZIP` (single line text)
- `Market` (single select)
- `Submarket` (single select)
- `Latitude` (number)
- `Longitude` (number)
- `List Price` (currency)
- `List Date` (date)
- `Status` (single select: Screening, Underwriting, Offer, Diligence, Closed, Dead)
- `Units` (number)
- `Unit Mix Summary` (long text)
- `Total Unit Sqft` (number)
- `Property Taxes Current` (currency)
- `Insurance Current` (currency)
- `Utilities Metering` (single select: Individually Metered, Master Metered, Mixed, Unknown)
- `Parking Spots` (number)
- `Photos/OM` (attachment)
- `Source Listings` (link to `Listings Raw`)
- `Owner/Listing Contact` (single line text)
- `Last Updated` (last modified time)

## 3) Units
Purpose: unit-level inputs for rent and capex analysis.

Fields:
- `Unit ID` (autonumber)
- `Building` (link to `Buildings`)
- `Unit Number` (single line text)
- `Bedrooms` (number)
- `Bathrooms` (number)
- `Sqft` (number)
- `Current Rent` (currency)
- `Occupied` (checkbox)
- `Lease End` (date)
- `Condition Rating` (single select: C1A, C1B, C2A, C2B, C2C, C3A, C3B, C4, C5, C6)
- `Notes` (long text)

## 4) Rent Comps
Purpose: comp evidence for each building/unit type.

Fields:
- `Comp ID` (autonumber)
- `Building` (link to `Buildings`)
- `Unit Type Key` (single line text)
- `Comp Address` (single line text)
- `Source` (single select: MLS, Zillow, Redfin, Apartments, Broker, Other)
- `URL` (url)
- `Distance Miles` (number)
- `Bedrooms` (number)
- `Bathrooms` (number)
- `Sqft` (number)
- `Listed Rent` (currency)
- `Adjusted Rent` (currency)
- `Comp Quality Score` (number)
- `As Of Date` (date)

## 5) Capex Line Items
Purpose: structured capex estimate by component.

Fields:
- `Capex Item ID` (autonumber)
- `Building` (link to `Buildings`)
- `Scope Level` (single select: Unit, Common Area, Exterior, MEP)
- `Component` (single select: Kitchen, Bath, Flooring, Paint, Electrical, Plumbing, Roof, HVAC, Windows, Entry, Lighting, Landscaping, Fire Escape, Other)
- `Condition From` (single select: C1A, C1B, C2A, C2B, C2C, C3A, C3B, C4, C5, C6)
- `Target Condition` (single select)
- `Cost Per Sqft` (currency)
- `Sqft Multiplier` (number)
- `Estimated Cost` (currency)
- `Confidence` (single select: Low, Medium, High)
- `Assumption Note` (long text)

## 6) Underwriting Runs
Purpose: immutable run records with assumptions version.

Fields:
- `Run ID` (autonumber)
- `Building` (link to `Buildings`)
- `Run Timestamp` (created time)
- `Run Type` (single select: Preliminary, Pre-Diligence, Offer, Final IC)
- `Assumptions Version` (single line text)
- `Target Yield` (percent)
- `Minimum Yield` (percent)
- `Target Price` (currency)
- `Maximum Price` (currency)
- `Target Price % of List` (percent)
- `Maximum Price % of List` (percent)
- `Stabilized Gross Yield @Target` (percent)
- `Unlevered Net Yield @Target` (percent)
- `Economic Cap Rate @Target` (percent)
- `DSCR @Target` (number)
- `Unlevered Net Yield @Max` (percent)
- `DSCR @Max` (number)
- `Risk Score` (number)
- `Complexity Score` (number)
- `Composite Investment Score` (number)
- `Pass/Fail` (single select: Pass, Watch, Fail)
- `Run Notes` (long text)

## 7) Building Scorecards
Purpose: latest decision-facing snapshot per property.

Fields:
- `Building` (link to `Buildings`)
- `Latest Run` (link to `Underwriting Runs`)
- `Asset Overview Score` (number)
- `Revenue Quality Score` (number)
- `Submarket Score` (number)
- `Financial Profile Score` (number)
- `Risk & Mitigation Score` (number)
- `Execution Complexity Score` (number)
- `Recommended Action` (single select: Advance, Reprice, Decline)
- `Key Risks` (long text)
- `IC Summary` (long text)

## 8) Pipeline Stages
Purpose: operational workflow + SLA tracking.

Fields:
- `Building` (link to `Buildings`)
- `Current Stage` (single select: New, Screened, Preliminary UW, Pre-Diligence, IC Ready, Offer Submitted, Under Contract, Closed, Dead)
- `Stage Owner` (collaborator)
- `Stage Entered At` (date time)
- `SLA Due` (date time)
- `Blockers` (long text)
- `Next Action` (long text)

## 9) Assumptions Library
Purpose: centralized versioned assumptions.

Fields:
- `Assumption Key` (single line text)
- `Category` (single select)
- `Value` (number/currency/text)
- `Market Override` (single line text)
- `Version` (single line text)
- `Effective Date` (date)
- `Owner` (collaborator)
- `Approved` (checkbox)
