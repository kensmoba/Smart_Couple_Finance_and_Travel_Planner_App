"""
Pydantic schemas for the OCR Receipt Scanner module.
"""

from typing import Optional

from pydantic import BaseModel, Field


class ReceiptItem(BaseModel):
    """Single line item extracted from a receipt image."""

    name: str
    quantity: int = Field(default=1, ge=1)
    price: float = Field(default=0.0, ge=0.0)


class ReceiptScanResponse(BaseModel):
    """Structured response returned after scanning a receipt image."""

    filename: str
    merchant_name: str
    transaction_date: Optional[str] = None
    total_amount: float
    currency: str = "IDR"
    items: list[ReceiptItem] = []
    raw_text: str = ""
    ocr_engine: str = "placeholder"
    note: str = ""
