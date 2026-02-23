from dataclasses import dataclass


@dataclass
class ListingRaw:
    raw_listing_id: str
    source: str
    address_raw: str
    city: str
    state: str
    zip_code: str
    list_price: float
    units_raw: int


def normalize_listing(raw: ListingRaw) -> dict:
    return {
        "external_id": raw.raw_listing_id,
        "source": raw.source,
        "address": raw.address_raw.strip(),
        "city": raw.city.strip(),
        "state": raw.state.strip().upper(),
        "zip": raw.zip_code.strip(),
        "list_price": float(raw.list_price),
        "units": int(raw.units_raw),
    }
