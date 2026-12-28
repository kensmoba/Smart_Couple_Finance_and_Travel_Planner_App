"""
Unit and API tests for the Finance, Split Bill, and Pandas Summary module.
"""

from datetime import date


def test_create_and_list_transactions(client):
    """Verify creating income/expense transactions and filtering by category."""
    res = client.post(
        "/api/finance/transactions",
        json={
            "title": "Gaji Bulanan Bersama",
            "amount": 10000000,
            "transaction_type": "income",
            "category": "Lainnya",
            "paid_by": "Partner A",
        },
    )
    assert res.status_code == 201
    assert res.json()["title"] == "Gaji Bulanan Bersama"

    res_exp = client.post(
        "/api/finance/transactions",
        json={
            "title": "Dinner Ramen",
            "amount": 200000,
            "transaction_type": "expense",
            "category": "Makan",
            "paid_by": "Partner B",
        },
    )
    assert res_exp.status_code == 201

    list_res = client.get("/api/finance/transactions?category=Makan")
    assert list_res.status_code == 200
    items = list_res.json()
    assert len(items) == 1
    assert items[0]["title"] == "Dinner Ramen"


def test_split_bill_equal_and_custom(client):
    """Verify 50/50 equal split and custom percentage split calculations."""
    equal_res = client.post(
        "/api/finance/split-bill",
        json={
            "total_amount": 300000,
            "partner_a_name": "Andi",
            "partner_b_name": "Budi",
            "split_mode": "equal",
            "paid_by": "Andi",
        },
    )
    assert equal_res.status_code == 200
    data = equal_res.json()
    assert data["partner_a_share"] == 150000.0
    assert data["partner_b_share"] == 150000.0
    assert "Budi perlu membayar" in data["settlement_summary"]

    custom_res = client.post(
        "/api/finance/split-bill",
        json={
            "total_amount": 500000,
            "partner_a_name": "Andi",
            "partner_b_name": "Budi",
            "split_mode": "custom",
            "partner_a_percentage": 70,
            "paid_by": "Budi",
        },
    )
    assert custom_res.status_code == 200
    custom_data = custom_res.json()
    assert custom_data["partner_a_share"] == 350000.0
    assert custom_data["partner_b_share"] == 150000.0
    assert "Andi perlu membayar" in custom_data["settlement_summary"]


def test_finance_summary_with_pandas(client):
    """Verify Pandas aggregation for monthly totals, shared balance, and Dream Savings."""
    today = date.today().isoformat()
    month_str = date.today().strftime("%Y-%m")

    client.post(
        "/api/finance/transactions",
        json={
            "title": "Setoran Bersama",
            "amount": 5000000,
            "transaction_type": "income",
            "category": "Lainnya",
            "transaction_date": today,
        },
    )
    client.post(
        "/api/finance/transactions",
        json={
            "title": "Nonton Bioskop",
            "amount": 150000,
            "transaction_type": "expense",
            "category": "Hiburan",
            "transaction_date": today,
        },
    )
    client.post(
        "/api/finance/budgets",
        json={
            "name": "Dana Nikah",
            "category": "Tabungan Impian",
            "target_amount": 10000000,
            "current_amount": 2500000,
            "period": "goal",
        },
    )

    res = client.get(f"/api/finance/summary?month={month_str}")
    assert res.status_code == 200
    summary = res.json()
    assert summary["total_income"] == 5000000.0
    assert summary["total_monthly_expense"] == 150000.0
    assert summary["shared_balance"] == 4850000.0
    assert summary["expense_by_category"]["Hiburan"] == 150000.0
    assert summary["dream_savings"][0]["progress_percentage"] == 25.0
