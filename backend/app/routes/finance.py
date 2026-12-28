"""
Finance & Split Bill API routes.

Endpoints for shared transactions, split-bill calculation, budgets/Dream Savings,
and Pandas-powered monthly dashboard summaries.
"""

from typing import Optional

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.orm import Session

from backend.app.database import get_db
from backend.app.schemas.finance import (
    BudgetCreate,
    BudgetOut,
    FinanceSummaryResponse,
    SplitBillRequest,
    SplitBillResponse,
    TransactionCreate,
    TransactionOut,
)
from backend.app.services import finance_service, split_bill

router = APIRouter(prefix="/api/finance", tags=["Finance & Split Bill"])


@router.post("/transactions", response_model=TransactionOut, status_code=status.HTTP_201_CREATED)
def create_transaction(payload: TransactionCreate, db: Session = Depends(get_db)):
    """Record a new shared income or expense transaction."""
    return finance_service.create_transaction(db, payload)


@router.get("/transactions", response_model=list[TransactionOut])
def list_transactions(
    category: Optional[str] = Query(default=None),
    transaction_type: Optional[str] = Query(default=None),
    db: Session = Depends(get_db),
):
    """List transactions with optional category and type filters."""
    return finance_service.list_transactions(
        db, category=category, transaction_type=transaction_type
    )


@router.delete("/transactions/{transaction_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_transaction(transaction_id: int, db: Session = Depends(get_db)):
    """Delete a transaction by ID."""
    if not finance_service.delete_transaction(db, transaction_id):
        raise HTTPException(status_code=404, detail="Transaksi tidak ditemukan.")


@router.post("/split-bill", response_model=SplitBillResponse)
def calculate_split_bill(payload: SplitBillRequest):
    """Calculate 50/50 or custom-percentage bill split between partners."""
    return split_bill.calculate_split_bill(payload)


@router.post("/budgets", response_model=BudgetOut, status_code=status.HTTP_201_CREATED)
def create_budget(payload: BudgetCreate, db: Session = Depends(get_db)):
    """Create a monthly budget or Dream Savings (Tabungan Impian) goal."""
    return finance_service.create_budget(db, payload)


@router.get("/budgets", response_model=list[BudgetOut])
def list_budgets(db: Session = Depends(get_db)):
    """List all budgets and Dream Savings goals."""
    return finance_service.list_budgets(db)


@router.get("/summary", response_model=FinanceSummaryResponse)
def get_summary(
    month: Optional[str] = Query(
        default=None,
        pattern=r"^\d{4}-\d{2}$",
        description="Target month in YYYY-MM format (defaults to current month).",
    ),
    db: Session = Depends(get_db),
):
    """Return monthly expense totals, shared balance, and Dream Savings progress via Pandas."""
    return finance_service.get_finance_summary(db, target_month=month)
