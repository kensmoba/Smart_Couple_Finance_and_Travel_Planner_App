"""
Pydantic schemas for Finance, Budgets, Split Bill, and Summary endpoints.
"""

from datetime import date, datetime
from typing import Literal, Optional

from pydantic import BaseModel, ConfigDict, Field


class TransactionBase(BaseModel):
    """Shared attributes for couple financial transactions."""

    title: str = Field(..., min_length=1, max_length=150, examples=["Makan Malam Romantis"])
    amount: float = Field(..., gt=0, examples=[250000.0])
    transaction_type: Literal["income", "expense"] = "expense"
    category: Literal["Makan", "Transport", "Hiburan", "Tabungan Impian", "Lainnya"] = "Makan"
    paid_by: str = Field(default="Partner A", min_length=1, max_length=100)
    is_shared: bool = True
    partner_a_ratio: float = Field(default=50.0, ge=0.0, le=100.0)
    transaction_date: date = Field(default_factory=date.today)
    notes: Optional[str] = Field(default=None, max_length=300)


class TransactionCreate(TransactionBase):
    """Payload for creating a new transaction."""


class TransactionOut(TransactionBase):
    """Serialized transaction returned by the API."""

    id: int
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class SplitBillRequest(BaseModel):
    """Payload for calculating a 50/50 or custom-percentage split bill."""

    total_amount: float = Field(..., gt=0, examples=[300000.0])
    partner_a_name: str = Field(default="Partner A", min_length=1, max_length=100)
    partner_b_name: str = Field(default="Partner B", min_length=1, max_length=100)
    split_mode: Literal["equal", "custom"] = "equal"
    partner_a_percentage: float = Field(default=50.0, ge=0.0, le=100.0)
    paid_by: str = Field(default="Partner A", min_length=1, max_length=100)


class SplitBillResponse(BaseModel):
    """Result of split bill calculation including who owes whom."""

    total_amount: float
    partner_a_name: str
    partner_b_name: str
    partner_a_percentage: float
    partner_b_percentage: float
    partner_a_share: float
    partner_b_share: float
    settlement_summary: str


class BudgetCreate(BaseModel):
    """Payload for creating a budget or Dream Savings target."""

    name: str = Field(..., min_length=1, max_length=120, examples=["Liburan ke Jepang"])
    category: str = Field(default="Tabungan Impian", max_length=50)
    target_amount: float = Field(..., gt=0)
    current_amount: float = Field(default=0.0, ge=0.0)
    period: Literal["monthly", "goal"] = "goal"


class BudgetOut(BudgetCreate):
    """Serialized budget/goal with computed progress percentage."""

    id: int
    progress_percentage: float = 0.0
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)


class DreamSavingsProgress(BaseModel):
    """Aggregated progress for Dream Savings (Tabungan Impian)."""

    goal_name: str
    target_amount: float
    current_amount: float
    progress_percentage: float


class FinanceSummaryResponse(BaseModel):
    """Dashboard summary computed with Pandas."""

    month: str
    total_income: float
    total_monthly_expense: float
    shared_balance: float
    expense_by_category: dict[str, float]
    dream_savings: list[DreamSavingsProgress]
