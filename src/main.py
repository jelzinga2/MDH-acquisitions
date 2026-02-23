from underwriting.assumptions import UnderwritingAssumptions
from underwriting.engine import run_preliminary_underwrite
from underwriting.models import BuildingInput


def main() -> None:
    b = BuildingInput(
        building_id="CHI-4834-S-INDIANA",
        list_price=4_240_000,
        units=23,
        annual_gpr_stabilized=488_896.10,
        annual_revenue_stabilized=473_740.32,
        annual_operating_expenses=185_593.10,
        capex_initial=155_875.13,
    )
    res = run_preliminary_underwrite(b, UnderwritingAssumptions())
    print(res)


if __name__ == "__main__":
    main()
