"""
Transaction ORM model for shared income and expenses.
"""

from datetime import date, datetime, timezone

from sqlalchemy import Boolean, Column, Date, DateTime, Float, ForeignKey, Integer, String

from backend.app.database import Base


class Transaction(Base):
    """Represents a shared income or expense entry with optional split-bill ratio."""

    __tablename__ = "transactions"

    id = Column(Integer, primary_key=True, index=True)
    title = Column(String(150), nullable=False)
    amount = Column(Float, nullable=False)
    transaction_type = Column(String(20), nullable=False, default="expense")  # "income" | "expense"
    category = Column(String(50), nullable=False, default="Makan")  # Makan, Transport, Hiburan, Tabungan Impian, Lainnya
    paid_by = Column(String(100), nullable=False, default="Partner A")
    is_shared = Column(Boolean, default=True, nullable=False)
    partner_a_ratio = Column(Float, default=50.0, nullable=False)  # Percentage (0-100)
    transaction_date = Column(Date, default=date.today, nullable=False)
    notes = Column(String(300), nullable=True)
    user_id = Column(Integer, ForeignKey("users.id"), nullable=True)
    created_at = Column(DateTime, default=lambda: datetime.now(timezone.utc), nullable=False)
    # TODO: Add receipt_image_path column to link scanned OCR receipts to transactions
