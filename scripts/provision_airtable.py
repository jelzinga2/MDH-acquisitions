import argparse
import json
import os
import re
import sys
import urllib.error
import urllib.request

API_ROOT = "https://api.airtable.com/v0/meta"


def _require_env(name: str) -> str:
    v = os.getenv(name, "").strip()
    if not v:
        raise RuntimeError(f"Missing required env var: {name}")
    return v


def _sanitize_workspace_id(raw: str) -> str:
    # Users sometimes copy trailing URL punctuation.
    cleaned = raw.strip().rstrip("?/&")
    m = re.search(r"(wsp[a-zA-Z0-9]+)", cleaned)
    if m:
        return m.group(1)
    return cleaned


def _request(method: str, path: str, pat: str, payload: dict | None = None) -> dict:
    url = f"{API_ROOT}{path}"
    data = None
    headers = {
        "Authorization": f"Bearer {pat}",
        "Content-Type": "application/json",
    }
    if payload is not None:
        data = json.dumps(payload).encode("utf-8")

    req = urllib.request.Request(url=url, data=data, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=60) as resp:
            return json.loads(resp.read().decode("utf-8"))
    except urllib.error.HTTPError as e:
        body = e.read().decode("utf-8", errors="replace")
        raise RuntimeError(f"Airtable API error {e.code} on {method} {path}: {body}") from e


def _single_select(name: str, choices: list[str]) -> dict:
    return {
        "name": name,
        "type": "singleSelect",
        "options": {"choices": [{"name": c} for c in choices]},
    }


def _field(type_name: str, name: str, **options) -> dict:
    f = {"name": name, "type": type_name}
    if options:
        f["options"] = options
    return f


def _date_field(name: str) -> dict:
    return _field("date", name, dateFormat={"name": "local"})


def _datetime_field(name: str) -> dict:
    return _field(
        "dateTime",
        name,
        dateFormat={"name": "local"},
        timeFormat={"name": "24hour"},
        timeZone="client",
    )


def _checkbox_field(name: str) -> dict:
    return _field("checkbox", name, color="greenBright", icon="check")


def table_defs() -> list[dict]:
    return [
        {
            "name": "Listings Raw",
            "fields": [
                _field("singleLineText", "Raw Listing ID"),
                _single_select("Source", ["MLS", "Zillow", "Redfin", "Broker", "Other"]),
                _field("url", "Source URL"),
                _field("multilineText", "Address Raw"),
                _field("singleLineText", "City"),
                _field("singleLineText", "State"),
                _field("singleLineText", "ZIP"),
                _field("currency", "List Price", precision=0, symbol="$"),
                _field("singleLineText", "Property Type Raw"),
                _field("number", "Units Raw", precision=0),
                _field("number", "Beds Raw", precision=0),
                _field("number", "Baths Raw", precision=1),
                _field("number", "Sqft Raw", precision=0),
                _field("number", "Year Built Raw", precision=0),
                _field("singleLineText", "Listing Agent"),
                _field("singleLineText", "Brokerage"),
                _field("multilineText", "MLS Notes"),
                _field("url", "Photos URL"),
                _single_select("Status", ["New", "Normalized", "Rejected"]),
            ],
        },
        {
            "name": "Buildings",
            "fields": [
                _field("singleLineText", "Building ID"),
                _field("singleLineText", "Address"),
                _field("singleLineText", "City"),
                _field("singleLineText", "State"),
                _field("singleLineText", "ZIP"),
                _field("singleLineText", "Market"),
                _field("singleLineText", "Submarket"),
                _field("number", "Latitude", precision=6),
                _field("number", "Longitude", precision=6),
                _field("currency", "List Price", precision=0, symbol="$"),
                _date_field("List Date"),
                _single_select("Status", ["Screening", "Underwriting", "Offer", "Diligence", "Closed", "Dead"]),
                _field("number", "Units", precision=0),
                _field("multilineText", "Unit Mix Summary"),
                _field("number", "Total Unit Sqft", precision=0),
                _field("currency", "Property Taxes Current", precision=0, symbol="$"),
                _field("currency", "Insurance Current", precision=0, symbol="$"),
                _single_select("Utilities Metering", ["Individually Metered", "Master Metered", "Mixed", "Unknown"]),
                _field("number", "Parking Spots", precision=0),
                _field("multipleAttachments", "Photos/OM"),
                _field("singleLineText", "Owner/Listing Contact"),
            ],
        },
        {
            "name": "Units",
            "fields": [
                _field("singleLineText", "Unit ID"),
                _field("singleLineText", "Unit Number"),
                _field("number", "Bedrooms", precision=0),
                _field("number", "Bathrooms", precision=1),
                _field("number", "Sqft", precision=0),
                _field("currency", "Current Rent", precision=0, symbol="$"),
                _checkbox_field("Occupied"),
                _date_field("Lease End"),
                _single_select("Condition Rating", ["C1A", "C1B", "C2A", "C2B", "C2C", "C3A", "C3B", "C4", "C5", "C6"]),
                _field("multilineText", "Notes"),
            ],
        },
        {
            "name": "Rent Comps",
            "fields": [
                _field("singleLineText", "Comp ID"),
                _field("singleLineText", "Unit Type Key"),
                _field("singleLineText", "Comp Address"),
                _single_select("Source", ["MLS", "Zillow", "Redfin", "Apartments", "Broker", "Other"]),
                _field("url", "URL"),
                _field("number", "Distance Miles", precision=2),
                _field("number", "Bedrooms", precision=0),
                _field("number", "Bathrooms", precision=1),
                _field("number", "Sqft", precision=0),
                _field("currency", "Listed Rent", precision=0, symbol="$"),
                _field("currency", "Adjusted Rent", precision=0, symbol="$"),
                _field("number", "Comp Quality Score", precision=1),
                _date_field("As Of Date"),
            ],
        },
        {
            "name": "Capex Line Items",
            "fields": [
                _field("singleLineText", "Capex Item ID"),
                _single_select("Scope Level", ["Unit", "Common Area", "Exterior", "MEP"]),
                _single_select("Component", ["Kitchen", "Bath", "Flooring", "Paint", "Electrical", "Plumbing", "Roof", "HVAC", "Windows", "Entry", "Lighting", "Landscaping", "Fire Escape", "Other"]),
                _single_select("Condition From", ["C1A", "C1B", "C2A", "C2B", "C2C", "C3A", "C3B", "C4", "C5", "C6"]),
                _single_select("Target Condition", ["C1A", "C1B", "C2A", "C2B", "C2C", "C3A", "C3B", "C4", "C5", "C6"]),
                _field("currency", "Cost Per Sqft", precision=2, symbol="$"),
                _field("number", "Sqft Multiplier", precision=2),
                _field("currency", "Estimated Cost", precision=0, symbol="$"),
                _single_select("Confidence", ["Low", "Medium", "High"]),
                _field("multilineText", "Assumption Note"),
            ],
        },
        {
            "name": "Underwriting Runs",
            "fields": [
                _field("singleLineText", "Run ID"),
                _datetime_field("Run Timestamp"),
                _single_select("Run Type", ["Preliminary", "Pre-Diligence", "Offer", "Final IC"]),
                _field("singleLineText", "Assumptions Version"),
                _field("percent", "Target Yield", precision=3),
                _field("percent", "Minimum Yield", precision=3),
                _field("currency", "Target Price", precision=0, symbol="$"),
                _field("currency", "Maximum Price", precision=0, symbol="$"),
                _field("percent", "Target Price % of List", precision=3),
                _field("percent", "Maximum Price % of List", precision=3),
                _field("percent", "Stabilized Gross Yield @Target", precision=3),
                _field("percent", "Unlevered Net Yield @Target", precision=3),
                _field("percent", "Economic Cap Rate @Target", precision=3),
                _field("number", "DSCR @Target", precision=2),
                _field("percent", "Unlevered Net Yield @Max", precision=3),
                _field("number", "DSCR @Max", precision=2),
                _field("number", "Risk Score", precision=1),
                _field("number", "Complexity Score", precision=1),
                _field("number", "Composite Investment Score", precision=1),
                _single_select("Pass/Fail", ["Pass", "Watch", "Fail"]),
                _field("multilineText", "Run Notes"),
            ],
        },
        {
            "name": "Building Scorecards",
            "fields": [
                _field("number", "Asset Overview Score", precision=1),
                _field("number", "Revenue Quality Score", precision=1),
                _field("number", "Submarket Score", precision=1),
                _field("number", "Financial Profile Score", precision=1),
                _field("number", "Risk & Mitigation Score", precision=1),
                _field("number", "Execution Complexity Score", precision=1),
                _single_select("Recommended Action", ["Advance", "Reprice", "Decline"]),
                _field("multilineText", "Key Risks"),
                _field("multilineText", "IC Summary"),
            ],
        },
        {
            "name": "Pipeline Stages",
            "fields": [
                _field("singleLineText", "Pipeline Record ID"),
                _single_select("Current Stage", ["New", "Screened", "Preliminary UW", "Pre-Diligence", "IC Ready", "Offer Submitted", "Under Contract", "Closed", "Dead"]),
                _field("singleCollaborator", "Stage Owner"),
                _datetime_field("Stage Entered At"),
                _datetime_field("SLA Due"),
                _field("multilineText", "Blockers"),
                _field("multilineText", "Next Action"),
            ],
        },
        {
            "name": "Assumptions Library",
            "fields": [
                _field("singleLineText", "Assumption Key"),
                _field("singleLineText", "Category"),
                _field("singleLineText", "Value"),
                _field("singleLineText", "Market Override"),
                _field("singleLineText", "Version"),
                _date_field("Effective Date"),
                _field("singleCollaborator", "Owner"),
                _checkbox_field("Approved"),
            ],
        },
    ]


def link_defs() -> list[tuple[str, str, str]]:
    return [
        ("Buildings", "Source Listings", "Listings Raw"),
        ("Units", "Building", "Buildings"),
        ("Rent Comps", "Building", "Buildings"),
        ("Capex Line Items", "Building", "Buildings"),
        ("Underwriting Runs", "Building", "Buildings"),
        ("Building Scorecards", "Building", "Buildings"),
        ("Building Scorecards", "Latest Run", "Underwriting Runs"),
        ("Pipeline Stages", "Building", "Buildings"),
    ]


def create_base(pat: str, workspace_id: str, base_name: str, dry_run: bool) -> str:
    payload = {
        "name": base_name,
        "workspaceId": workspace_id,
        # Airtable expects at least one table at base creation.
        "tables": [
            {
                "name": "_Seed",
                "fields": [{"name": "Name", "type": "singleLineText"}],
            }
        ],
    }
    if dry_run:
        print("[DRY RUN] Would create base:")
        print(json.dumps(payload, indent=2))
        return "dryrun_base"
    res = _request("POST", "/bases", pat, payload)
    return res["id"]


def create_tables(pat: str, base_id: str, dry_run: bool) -> dict[str, str]:
    mapping: dict[str, str] = {}
    for t in table_defs():
        payload = {"name": t["name"], "fields": t["fields"]}
        if dry_run:
            print(f"[DRY RUN] Would create table: {t['name']} with {len(t['fields'])} fields")
            mapping[t["name"]] = f"dry_{t['name'].replace(' ', '_')}"
            continue
        res = _request("POST", f"/bases/{base_id}/tables", pat, payload)
        mapping[t["name"]] = res["id"]
        print(f"Created table: {t['name']} ({res['id']})")
    return mapping


def create_links(pat: str, base_id: str, table_id_by_name: dict[str, str], dry_run: bool) -> None:
    for src_table, field_name, dst_table in link_defs():
        src_id = table_id_by_name[src_table]
        dst_id = table_id_by_name[dst_table]
        payload = {
            "name": field_name,
            "type": "multipleRecordLinks",
            "options": {
                "linkedTableId": dst_id,
            },
        }
        if dry_run:
            print(f"[DRY RUN] Would create link field: {src_table}.{field_name} -> {dst_table}")
            continue
        _request("POST", f"/bases/{base_id}/tables/{src_id}/fields", pat, payload)
        print(f"Created link field: {src_table}.{field_name} -> {dst_table}")


def main() -> int:
    parser = argparse.ArgumentParser(description="Provision MDH Airtable base schema")
    parser.add_argument("--apply", action="store_true", help="Execute against Airtable API")
    args = parser.parse_args()

    dry_run = not args.apply

    pat = _require_env("AIRTABLE_PAT")
    workspace_id = _sanitize_workspace_id(_require_env("AIRTABLE_WORKSPACE_ID"))
    if not workspace_id.startswith("wsp"):
        print("ERROR: AIRTABLE_WORKSPACE_ID must look like 'wsp...'.")
        return 1
    base_name = os.getenv("AIRTABLE_BASE_NAME", "MDH Acquisitions").strip() or "MDH Acquisitions"

    try:
        base_id = create_base(pat, workspace_id, base_name, dry_run=dry_run)
        table_ids = create_tables(pat, base_id, dry_run=dry_run)
        create_links(pat, base_id, table_ids, dry_run=dry_run)
    except Exception as e:
        print(f"ERROR: {e}")
        return 1

    if dry_run:
        print("\nDry run complete. Re-run with --apply to create the base.")
    else:
        print(f"\nProvision complete. Base ID: {base_id}")
    return 0


if __name__ == "__main__":
    sys.exit(main())
