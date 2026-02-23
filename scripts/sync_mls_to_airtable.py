import argparse
import csv
import os
from pathlib import Path

from airtable_records import AirtableClient


def _pick(row: dict, keys: list[str], default: str = "") -> str:
    for k in keys:
        if k in row and str(row[k]).strip():
            return str(row[k]).strip()
    return default


def _to_num(text: str) -> float:
    t = text.replace("$", "").replace(",", "").strip()
    try:
        return float(t)
    except Exception:
        return 0.0


def load_rows(csv_path: Path) -> list[dict]:
    with csv_path.open("r", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def existing_ids(client: AirtableClient) -> set[str]:
    ids = set()
    for r in client.list_records("Listings Raw", fields=["Raw Listing ID"]):
        v = r.get("fields", {}).get("Raw Listing ID")
        if isinstance(v, str) and v.strip():
            ids.add(v.strip())
    return ids


def map_row(row: dict) -> dict:
    raw_id = _pick(row, ["raw_listing_id", "Listing ID", "MLS #", "MLS", "ID"])
    source_url = _pick(row, ["source_url", "URL", "Link", "Listing URL"])
    address = _pick(row, ["address_raw", "Address", "Street Address"])
    city = _pick(row, ["city", "City"])
    state = _pick(row, ["state", "State"], "IL")
    zip_code = _pick(row, ["zip", "ZIP", "Postal Code"])
    property_type = _pick(row, ["property_type_raw", "Property Type", "Type"])
    list_price = _to_num(_pick(row, ["list_price", "List Price", "Price"]))
    units = int(_to_num(_pick(row, ["units_raw", "Units", "# Units", "Total Units"])))
    beds = int(_to_num(_pick(row, ["beds_raw", "Beds", "Bedrooms"])))
    baths = _to_num(_pick(row, ["baths_raw", "Baths", "Bathrooms"]))
    sqft = int(_to_num(_pick(row, ["sqft_raw", "Sqft", "Square Feet"])))
    year_built = int(_to_num(_pick(row, ["year_built_raw", "Year Built"])))
    listing_agent = _pick(row, ["listing_agent", "Listing Agent", "Agent"])
    brokerage = _pick(row, ["brokerage", "Brokerage", "Office"])
    notes = _pick(row, ["mls_notes", "Remarks", "Public Remarks"])
    photos = _pick(row, ["photos_url", "Photo URL", "Photos"])

    return {
        "Raw Listing ID": raw_id,
        "Source": "MLS",
        "Source URL": source_url,
        "Address Raw": address,
        "City": city,
        "State": state,
        "ZIP": zip_code,
        "List Price": list_price,
        "Property Type Raw": property_type,
        "Units Raw": units,
        "Beds Raw": beds,
        "Baths Raw": baths,
        "Sqft Raw": sqft,
        "Year Built Raw": year_built,
        "Listing Agent": listing_agent,
        "Brokerage": brokerage,
        "MLS Notes": notes,
        "Photos URL": photos,
        "Status": "New",
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sync MLS CSV rows into Airtable Listings Raw")
    parser.add_argument("--csv", required=True)
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    csv_path = Path(args.csv)
    if not csv_path.exists():
        raise FileNotFoundError(f"Input CSV not found: {csv_path}")

    rows = load_rows(csv_path)
    mapped = [map_row(r) for r in rows]

    # Filter invalid IDs early
    mapped = [m for m in mapped if m.get("Raw Listing ID")]

    if args.dry_run:
        print(f"Rows read: {len(rows)}")
        print(f"Rows mappable with IDs: {len(mapped)}")
        return 0

    pat = os.getenv("AIRTABLE_PAT", "").strip()
    base_id = os.getenv("AIRTABLE_BASE_ID", "").strip()
    if not pat or not base_id:
        raise RuntimeError("Missing AIRTABLE_PAT or AIRTABLE_BASE_ID")

    client = AirtableClient(pat, base_id)
    existing = existing_ids(client)
    new_records = [m for m in mapped if m["Raw Listing ID"] not in existing]

    created = client.create_records("Listings Raw", new_records) if new_records else 0

    print(f"Rows read: {len(rows)}")
    print(f"Existing listing IDs: {len(existing)}")
    print(f"New records to create: {len(new_records)}")
    print(f"Created: {created}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
