from dataclasses import dataclass


@dataclass
class ScoreInput:
    financial_profile: float
    revenue_quality: float
    operational_complexity: float
    submarket_strength: float


def composite_score(inp: ScoreInput) -> float:
    # Inputs should be normalized to 0-100.
    return (
        0.45 * inp.financial_profile
        + 0.20 * inp.revenue_quality
        + 0.20 * inp.operational_complexity
        + 0.15 * inp.submarket_strength
    )


def recommendation(score: float) -> str:
    if score >= 80:
        return "Advance"
    if score >= 65:
        return "Advance with mitigants"
    return "Decline"
