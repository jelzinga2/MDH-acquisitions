import argparse
import csv
import os
from pathlib import Path

from airtable_records import AirtableClient


def _to_float(v: str) -> float:
    try:
        return float(str(v).replace("$", "").replace(",", "").strip())
    except Exception:
        return 0.0


def _to_int(v: str) -> int:
    try:
        return int(float(str(v).strip()))
    except Exception:
        return 0


def _screen(row: dict) -> tuple[bool, str, float]:
    city = (row.get("City") or "").strip().lower()
    state = (row.get("State") or "").strip().upper()
    units = _to_int(row.get("Units Raw", "0"))
    price = _to_float(row.get("List Price", "0"))
    if units <= 0:
        return False, "missing_units", 0.0
    ppu = price / units

    if city != "chicago":
        return False, "city_mismatch", ppu
    if state != "IL":
        return False, "state_mismatch", ppu
    if not (4 <= units <= 49):
        return False, "units_out_of_range", ppu
    if not (300000 <= price <= 8000000):
        return False, "price_out_of_range", ppu
    if ppu > 260000:
        return False, "ppu_too_high", ppu
    return True, "pass", ppu


def pull_listings_raw(client: AirtableClient) -> list[dict]:
    records = client.list_records("Listings Raw")
    out = []
    for r in records:
        f = r.get("fields", {})
        out.append(
            {
                "record_id": r.get("id", ""),
                "Raw Listing ID": f.get("Raw Listing ID", ""),
                "Address Raw": f.get("Address Raw", ""),
                "City": f.get("City", ""),
                "State": f.get("State", ""),
                "ZIP": f.get("ZIP", ""),
                "List Price": f.get("List Price", 0),
                "Property Type Raw": f.get("Property Type Raw", ""),
                "Units Raw": f.get("Units Raw", 0),
                "Beds Raw": f.get("Beds Raw", 0),
                "Baths Raw": f.get("Baths Raw", 0),
                "Sqft Raw": f.get("Sqft Raw", 0),
                "Year Built Raw": f.get("Year Built Raw", 0),
                "Listing Agent": f.get("Listing Agent", ""),
                "Brokerage": f.get("Brokerage", ""),
            }
        )
    return out


def push_buildings(client: AirtableClient, rows: list[dict]) -> int:
    existing_ids = set()
    for r in client.list_records("Buildings", fields=["Building ID"]):
        bid = r.get("fields", {}).get("Building ID")
        if isinstance(bid, str) and bid.strip():
            existing_ids.add(bid.strip())

    to_create = []
    for r in rows:
        building_id = f"MLS-{r['Raw Listing ID']}"
        if building_id in existing_ids:
            continue
        to_create.append(
            {
                "Building ID": building_id,
                "Address": r["Address Raw"],
                "City": r["City"],
                "State": r["State"],
                "ZIP": str(r["ZIP"]),
                "Market": "Chicago",
                "List Price": _to_float(str(r["List Price"])),
                "Status": "Screening",
                "Units": _to_int(str(r["Units Raw"])),
                "Owner/Listing Contact": r.get("Listing Agent", ""),
            }
        )

    return client.create_records("Buildings", to_create) if to_create else 0


def write_screen_csv(path: Path, rows: list[dict]) -> None:
    cols = ["Raw Listing ID", "Address Raw", "City", "State", "ZIP", "List Price", "Units Raw", "price_per_unit", "pass_buy_box", "reason"]
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, fieldnames=cols)
        w.writeheader()
        for r in rows:
            w.writerow({k: r.get(k, "") for k in cols})


def main() -> int:
    parser = argparse.ArgumentParser(description="Screen Listings Raw and promote pass list to Buildings")
    parser.add_argument("--out", default="data/inbox/chicago_screen_results.csv")
    parser.add_argument("--dry-run", action="store_true")
    args = parser.parse_args()

    pat = os.getenv("AIRTABLE_PAT", "").strip()
    base_id = os.getenv("AIRTABLE_BASE_ID", "").strip()
    if not pat or not base_id:
        raise RuntimeError("Missing AIRTABLE_PAT or AIRTABLE_BASE_ID")

    client = AirtableClient(pat, base_id)
    rows = pull_listings_raw(client)

    screened = []
    passed = []
    for r in rows:
        ok, reason, ppu = _screen(r)
        s = dict(r)
        s["pass_buy_box"] = ok
        s["reason"] = reason
        s["price_per_unit"] = round(ppu, 2)
        screened.append(s)
        if ok:
            passed.append(s)

    out_path = Path(args.out)
    out_path.parent.mkdir(parents=True, exist_ok=True)
    write_screen_csv(out_path, screened)

    if args.dry_run:
        print(f"Listings pulled: {len(rows)}")
        print(f"Passed buy box: {len(passed)}")
        print(f"Screen file: {out_path}")
        return 0

    created = push_buildings(client, passed)
    print(f"Listings pulled: {len(rows)}")
    print(f"Passed buy box: {len(passed)}")
    print(f"Buildings created: {created}")
    print(f"Screen file: {out_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
