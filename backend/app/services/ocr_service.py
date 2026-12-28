"""
OCR Receipt Scanner service module.

Provides an isolated interface for receipt image preprocessing and text extraction
using Pillow and pytesseract (with a safe fallback/placeholder when Tesseract OCR
binary is not installed on the host machine).
"""

import io
import os
import re
from datetime import date

from PIL import Image, UnidentifiedImageError

from backend.app.schemas.ocr import ReceiptItem, ReceiptScanResponse

try:
    import pytesseract
except ImportError:  # pragma: no cover
    pytesseract = None


def parse_receipt_text(raw_text: str) -> tuple[str, str, float, list[ReceiptItem]]:
    """
    Extract merchant name, date, total amount, and line items from raw OCR text.

    TODO: Improve regex patterns and add OpenCV preprocessing (grayscale,
    adaptive thresholding, deskew) for noisy Indonesian thermal receipts.
    """
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    merchant_name = lines[0] if lines else "Merchant Tidak Diketahui"

    date_match = re.search(r"(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{2,4})", raw_text)
    tx_date = date_match.group(1) if date_match else date.today().isoformat()

    total_match = re.search(
        r"(?:TOTAL|GRAND\s*TOTAL|JUMLAH)\s*[:Rp.\s]*([\d.,]+)",
        raw_text,
        re.IGNORECASE,
    )
    total_amount = 0.0
    if total_match:
        cleaned = total_match.group(1).replace(".", "").replace(",", "")
        if cleaned.isdigit():
            total_amount = float(cleaned)

    # TODO: Parse individual line items with quantity & unit price
    items: list[ReceiptItem] = []
    return merchant_name, tx_date, total_amount, items


def scan_receipt_image(file_bytes: bytes, filename: str) -> ReceiptScanResponse:
    """
    Validate an uploaded receipt image and run OCR extraction.

    Falls back to a structured dummy response if the Tesseract binary is
    unavailable, so frontend & integration work can proceed smoothly.
    """
    try:
        image = Image.open(io.BytesIO(file_bytes))
        image.verify()
        # Re-open after verify() because verify() closes/exhausts the image pointer
        image = Image.open(io.BytesIO(file_bytes)).convert("RGB")
    except UnidentifiedImageError as exc:
        raise ValueError("File yang diunggah bukan gambar yang valid.") from exc

    tesseract_cmd = os.getenv("TESSERACT_CMD")
    if pytesseract and tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    if pytesseract is not None:
        try:
            # TODO: Add OpenCV preprocessing (cv2.cvtColor, cv2.threshold) before OCR
            raw_text = pytesseract.image_to_string(image)
            merchant, tx_date, total, items = parse_receipt_text(raw_text)
            if total > 0 or raw_text.strip():
                return ReceiptScanResponse(
                    filename=filename,
                    merchant_name=merchant,
                    transaction_date=tx_date,
                    total_amount=total,
                    items=items,
                    raw_text=raw_text.strip(),
                    ocr_engine="pytesseract",
                    note="Ekstraksi berhasil menggunakan Tesseract OCR.",
                )
        except Exception:
            # Tesseract binary not installed or failed; fall through to placeholder
            pass

    # Placeholder response when Tesseract binary is not configured
    return ReceiptScanResponse(
        filename=filename,
        merchant_name="Kopi Kenangan Bersama",
        transaction_date=date.today().isoformat(),
        total_amount=85000.0,
        items=[
            ReceiptItem(name="Kopi Susu Mantan", quantity=2, price=38000.0),
            ReceiptItem(name="Croissant Butter", quantity=1, price=47000.0),
        ],
        raw_text="[PLACEHOLDER] Tesseract binary belum terpasang; mengembalikan data simulasi.",
        ocr_engine="placeholder",
        note="Mode simulasi aktif. Pasang Tesseract-OCR dan set TESSERACT_CMD di .env untuk OCR asli.",
    )
