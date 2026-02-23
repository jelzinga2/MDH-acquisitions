from __future__ import annotations

from math import isfinite

from .assumptions import UnderwritingAssumptions
from .models import BuildingInput, UnderwritingResult


def _annual_debt_service(principal: float, annual_rate: float, years: int) -> float:
    if principal <= 0:
        return 0.0
    r = annual_rate / 12.0
    n = years * 12
    if r == 0:
        return principal / years
    monthly = principal * (r * (1 + r) ** n) / ((1 + r) ** n - 1)
    return monthly * 12


def run_preliminary_underwrite(building: BuildingInput, a: UnderwritingAssumptions) -> UnderwritingResult:
    stabilized_noi = building.annual_revenue_stabilized - building.annual_operating_expenses

    target_cost_basis = stabilized_noi / a.target_unlevered_yield
    max_cost_basis = stabilized_noi / a.minimum_unlevered_yield

    target_purchase_price = target_cost_basis / (1 + a.closing_cost_pct)
    max_purchase_price = max_cost_basis / (1 + a.closing_cost_pct)

    target_price_pct_of_list = target_purchase_price / building.list_price if building.list_price else 0.0
    max_price_pct_of_list = max_purchase_price / building.list_price if building.list_price else 0.0

    target_debt = target_cost_basis * a.debt_ltc
    max_debt = max_cost_basis * a.debt_ltc

    target_dscr = stabilized_noi / _annual_debt_service(target_debt, a.debt_rate, a.amort_years)
    max_dscr = stabilized_noi / _annual_debt_service(max_debt, a.debt_rate, a.amort_years)

    result = UnderwritingResult(
        target_price=target_purchase_price,
        max_price=max_purchase_price,
        target_price_pct_of_list=target_price_pct_of_list,
        max_price_pct_of_list=max_price_pct_of_list,
        unlevered_yield_at_target=a.target_unlevered_yield,
        unlevered_yield_at_max=a.minimum_unlevered_yield,
        dscr_at_target=target_dscr,
        dscr_at_max=max_dscr,
    )

    for v in result.__dict__.values():
        if isinstance(v, float) and not isfinite(v):
            raise ValueError("Non-finite underwriting output. Check inputs.")

    return result
