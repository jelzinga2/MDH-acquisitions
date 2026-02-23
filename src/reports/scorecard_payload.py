from dataclasses import asdict

from underwriting.assumptions import UnderwritingAssumptions
from underwriting.engine import run_preliminary_underwrite
from underwriting.models import BuildingInput


def build_scorecard_payload(building: BuildingInput) -> dict:
    assumptions = UnderwritingAssumptions()
    uw = run_preliminary_underwrite(building, assumptions)
    return {
        "building_id": building.building_id,
        "underwriting": asdict(uw),
        "assumptions": asdict(assumptions),
    }
