"""
Finance service module.

Handles CRUD for transactions and budgets, plus Pandas-based aggregation
for monthly expenses, shared couple balance, and Dream Savings progress.
"""

from datetime import date
from typing import Optional

import pandas as pd
from sqlalchemy.orm import Session

from backend.app.models.budget import Budget
from backend.app.models.transaction import Transaction
from backend.app.schemas.finance import (
    BudgetCreate,
    BudgetOut,
    DreamSavingsProgress,
    FinanceSummaryResponse,
    TransactionCreate,
)


def create_transaction(db: Session, payload: TransactionCreate) -> Transaction:
    """Persist a new shared income or expense transaction."""
    tx = Transaction(**payload.model_dump())
    db.add(tx)
    db.commit()
    db.refresh(tx)
    return tx


def list_transactions(
    db: Session,
    category: Optional[str] = None,
    transaction_type: Optional[str] = None,
) -> list[Transaction]:
    """Return transactions ordered from newest to oldest with optional filters."""
    query = db.query(Transaction)
    if category:
        query = query.filter(Transaction.category == category)
    if transaction_type:
        query = query.filter(Transaction.transaction_type == transaction_type)
    return query.order_by(Transaction.transaction_date.desc(), Transaction.id.desc()).all()


def delete_transaction(db: Session, transaction_id: int) -> bool:
    """Delete a transaction by ID; return True if deleted, False if not found."""
    tx = db.query(Transaction).filter(Transaction.id == transaction_id).first()
    if not tx:
        return False
    db.delete(tx)
    db.commit()
    return True


def create_budget(db: Session, payload: BudgetCreate) -> BudgetOut:
    """Create a new monthly budget or Dream Savings target."""
    budget = Budget(**payload.model_dump())
    db.add(budget)
    db.commit()
    db.refresh(budget)
    return _to_budget_out(budget)


def list_budgets(db: Session) -> list[BudgetOut]:
    """List all budgets and Dream Savings goals with calculated progress."""
    budgets = db.query(Budget).order_by(Budget.id.desc()).all()
    return [_to_budget_out(b) for b in budgets]


def _to_budget_out(budget: Budget) -> BudgetOut:
    """Convert a Budget ORM instance into BudgetOut with progress percentage."""
    progress = (
        round((budget.current_amount / budget.target_amount) * 100.0, 2)
        if budget.target_amount > 0
        else 0.0
    )
    return BudgetOut(
        id=budget.id,
        name=budget.name,
        category=budget.category,
        target_amount=budget.target_amount,
        current_amount=budget.current_amount,
        period=budget.period,
        progress_percentage=min(progress, 100.0),
        created_at=budget.created_at,
    )


def get_finance_summary(db: Session, target_month: Optional[str] = None) -> FinanceSummaryResponse:
    """
    Aggregate financial metrics using Pandas for the requested month (YYYY-MM).

    Computes total income, total monthly expense, shared balance (all-time net),
    expense breakdown by category, and Dream Savings (Tabungan Impian) progress.
    """
    month_str = target_month or date.today().strftime("%Y-%m")
    transactions = db.query(Transaction).all()

    if not transactions:
        total_income = 0.0
        total_monthly_expense = 0.0
        shared_balance = 0.0
        expense_by_category: dict[str, float] = {}
    else:
        df = pd.DataFrame(
            [
                {
                    "amount": float(tx.amount),
                    "transaction_type": tx.transaction_type,
                    "category": tx.category,
                    "month": tx.transaction_date.strftime("%Y-%m"),
                }
                for tx in transactions
            ]
        )

        # All-time shared balance = total income - total expense
        all_income = float(df.loc[df["transaction_type"] == "income", "amount"].sum())
        all_expense = float(df.loc[df["transaction_type"] == "expense", "amount"].sum())
        shared_balance = round(all_income - all_expense, 2)

        # Monthly filter for income & expense breakdown
        df_month = df[df["month"] == month_str]
        total_income = round(
            float(df_month.loc[df_month["transaction_type"] == "income", "amount"].sum()), 2
        )
        df_month_expense = df_month[df_month["transaction_type"] == "expense"]
        total_monthly_expense = round(float(df_month_expense["amount"].sum()), 2)

        if not df_month_expense.empty:
            grouped = df_month_expense.groupby("category")["amount"].sum()
            expense_by_category = {str(k): round(float(v), 2) for k, v in grouped.items()}
        else:
            expense_by_category = {}

    # Dream Savings (Tabungan Impian) progress from budgets table
    # TODO: Automatically sync transactions categorized as "Tabungan Impian" into Budget.current_amount
    goals = db.query(Budget).filter(Budget.category == "Tabungan Impian").all()
    dream_savings = [
        DreamSavingsProgress(
            goal_name=g.name,
            target_amount=g.target_amount,
            current_amount=g.current_amount,
            progress_percentage=min(
                round((g.current_amount / g.target_amount) * 100.0, 2) if g.target_amount > 0 else 0.0,
                100.0,
            ),
        )
        for g in goals
    ]

    return FinanceSummaryResponse(
        month=month_str,
        total_income=total_income,
        total_monthly_expense=total_monthly_expense,
        shared_balance=shared_balance,
        expense_by_category=expense_by_category,
        dream_savings=dream_savings,
    )
