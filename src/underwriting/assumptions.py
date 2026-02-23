from dataclasses import dataclass


@dataclass
class UnderwritingAssumptions:
    target_unlevered_yield: float = 0.075
    minimum_unlevered_yield: float = 0.07
    closing_cost_pct: float = 0.01
    vacancy_pct: float = 0.04
    concessions_pct: float = 0.001
    bad_debt_pct: float = 0.015
    other_income_pct: float = 0.025
    property_tax_pct: float = 0.016
    insurance_pct: float = 0.003
    pm_pct: float = 0.05
    repairs_maint_pct: float = 0.035
    capex_reserve_pct_stabilized: float = 0.02
    debt_ltc: float = 0.60
    debt_rate: float = 0.065
    amort_years: int = 30
