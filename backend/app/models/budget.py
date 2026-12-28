"""
Budget and Dream Savings (Tabungan Impian) ORM model.
"""

from datetime import datetime, timezone

from sqlalchemy import Column, DateTime, Float, Integer, String

from backend.app.database import Base


class Budget(Base):
    """Represents a monthly category budget or a couple's Dream Savings goal."""

    __tablename__ = "budgets"

    id = Column(Integer, primary_key=True, index=True)
    name = Column(String(120), nullable=False)
    category = Column(String(50), nullable=False, default="Tabungan Impian")
    target_amount = Column(Float, nullable=False)
    current_amount = Column(Float, nullable=False, default=0.0)
    period = Column(String(20), nullable=False, default="monthly")  # "monthly" | "goal"
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    # TODO: Add target_date column for Dream Savings countdown tracking
