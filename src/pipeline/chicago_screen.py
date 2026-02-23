import csv
from dataclasses import dataclass
from pathlib import Path

BUY_BOX = {
    "city": "Chicago",
    "state": "IL",
    "min_units": 4,
    "max_units": 49,
    "min_price": 300000,
    "max_price": 8000000,
    "max_price_per_unit": 260000,
}


@dataclass
class RowResult:
    raw_listing_id: str
    address: str
    list_price: float
    units: int
    price_per_unit: float
    pass_buy_box: bool
    reason: str


def _to_float(v: str, default: float = 0.0) -> float:
    try:
        return float(str(v).replace("$", "").replace(",", "").strip())
    except Exception:
        return default


def _to_int(v: str, default: int = 0) -> int:
    try:
        return int(float(str(v).strip()))
    except Exception:
        return default


def score_row(r: dict) -> RowResult:
    city = (r.get("city") or "").strip().lower()
    state = (r.get("state") or "").strip().upper()
    price = _to_float(r.get("list_price", 0))
    units = _to_int(r.get("units_raw", 0))
    address = (r.get("address_raw") or "").strip()
    listing_id = (r.get("raw_listing_id") or "").strip()

    if units <= 0:
        return RowResult(listing_id, address, price, units, 0.0, False, "missing_units")

    ppu = price / units if units else 0.0

    checks = [
        (city == BUY_BOX["city"].lower(), "city_mismatch"),
        (state == BUY_BOX["state"], "state_mismatch"),
        (BUY_BOX["min_units"] <= units <= BUY_BOX["max_units"], "units_out_of_range"),
        (BUY_BOX["min_price"] <= price <= BUY_BOX["max_price"], "price_out_of_range"),
        (ppu <= BUY_BOX["max_price_per_unit"], "ppu_too_high"),
    ]

    for ok, reason in checks:
        if not ok:
            return RowResult(listing_id, address, price, units, ppu, False, reason)

    return RowResult(listing_id, address, price, units, ppu, True, "pass")


def run(input_csv: Path, output_csv: Path) -> None:
    rows = []
    with input_csv.open("r", newline="", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for r in reader:
            rows.append(score_row(r))

    rows.sort(key=lambda x: (not x.pass_buy_box, x.price_per_unit))

    with output_csv.open("w", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        writer.writerow([
            "raw_listing_id",
            "address",
            "list_price",
            "units",
            "price_per_unit",
            "pass_buy_box",
            "reason",
        ])
        for rr in rows:
            writer.writerow([
                rr.raw_listing_id,
                rr.address,
                rr.list_price,
                rr.units,
                round(rr.price_per_unit, 2),
                rr.pass_buy_box,
                rr.reason,
            ])


if __name__ == "__main__":
    root = Path(__file__).resolve().parents[2]
    inp = root / "data" / "templates" / "listing_intake_template.csv"
    out = root / "data" / "templates" / "chicago_screen_results.csv"
    run(inp, out)
    print(f"Wrote: {out}")
