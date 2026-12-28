"""
Split bill service module.

Calculates 50/50 or custom-percentage bill splits between partners
and determines who owes whom based on who paid upfront.
"""

from backend.app.schemas.finance import SplitBillRequest, SplitBillResponse


def calculate_split_bill(payload: SplitBillRequest) -> SplitBillResponse:
    """Compute each partner's share and generate a clear settlement summary."""
    pct_a = 50.0 if payload.split_mode == "equal" else payload.partner_a_percentage
    pct_b = round(100.0 - pct_a, 2)

    share_a = round(payload.total_amount * (pct_a / 100.0), 2)
    share_b = round(payload.total_amount - share_a, 2)

    if payload.paid_by.strip().lower() == payload.partner_a_name.strip().lower():
        settlement = (
            f"{payload.partner_b_name} perlu membayar {share_b:,.0f} "
            f"ke {payload.partner_a_name}."
        )
    elif payload.paid_by.strip().lower() == payload.partner_b_name.strip().lower():
        settlement = (
            f"{payload.partner_a_name} perlu membayar {share_a:,.0f} "
            f"ke {payload.partner_b_name}."
        )
    else:
        settlement = (
            f"Dibayar oleh {payload.paid_by}. "
            f"Porsi {payload.partner_a_name}: {share_a:,.0f}, "
            f"Porsi {payload.partner_b_name}: {share_b:,.0f}."
        )

    return SplitBillResponse(
        total_amount=payload.total_amount,
        partner_a_name=payload.partner_a_name,
        partner_b_name=payload.partner_b_name,
        partner_a_percentage=pct_a,
        partner_b_percentage=pct_b,
        partner_a_share=share_a,
        partner_b_share=share_b,
        settlement_summary=settlement,
    )
