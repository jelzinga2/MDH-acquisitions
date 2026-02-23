from dataclasses import dataclass


@dataclass
class BuildingInput:
    building_id: str
    list_price: float
    units: int
    annual_gpr_stabilized: float
    annual_revenue_stabilized: float
    annual_operating_expenses: float
    capex_initial: float


@dataclass
class UnderwritingResult:
    target_price: float
    max_price: float
    target_price_pct_of_list: float
    max_price_pct_of_list: float
    unlevered_yield_at_target: float
    unlevered_yield_at_max: float
    dscr_at_target: float
    dscr_at_max: float
