"""
OCR Receipt Scanner service module.

Provides receipt image preprocessing (Pillow) and text extraction using
pytesseract, with automatic Windows Tesseract binary discovery and a safe
fallback placeholder only when Tesseract is unavailable.
"""

import io
import os
import re
import shutil
from datetime import date
from pathlib import Path
from typing import Optional

from PIL import Image, ImageEnhance, ImageOps, UnidentifiedImageError

from backend.app.schemas.ocr import ReceiptItem, ReceiptScanResponse

try:
    import pytesseract
except ImportError:  # pragma: no cover
    pytesseract = None

COMMON_TESSERACT_PATHS = [
    r"C:\Program Files\Tesseract-OCR\tesseract.exe",
    r"C:\Program Files (x86)\Tesseract-OCR\tesseract.exe",
]


def _resolve_tesseract_cmd() -> Optional[str]:
    """Locate the Tesseract executable from env var, PATH, or standard Windows paths."""
    env_cmd = os.getenv("TESSERACT_CMD")
    if env_cmd and Path(env_cmd).exists():
        return env_cmd

    which_cmd = shutil.which("tesseract")
    if which_cmd:
        return which_cmd

    for candidate in COMMON_TESSERACT_PATHS:
        if Path(candidate).exists():
            return candidate
    return None


def _preprocess_receipt_image(image: Image.Image) -> Image.Image:
    """
    Enhance receipt readability for Tesseract OCR using Pillow.

    Converts to grayscale, normalizes orientation/contrast, and upscales
    small images so small thermal receipt fonts are easier to recognize.
    """
    img = ImageOps.exif_transpose(image).convert("L")
    img = ImageOps.autocontrast(img, cutoff=1)
    img = ImageEnhance.Contrast(img).enhance(1.6)

    width, height = img.size
    if width < 1000:
        scale = 2
        img = img.resize((width * scale, height * scale), Image.Resampling.LANCZOS)
    return img


def _parse_idr_number(raw_num: str) -> float:
    """
    Parse Indonesian/international receipt number strings into float.

    Examples:
        "70.000" -> 70000.0
        "70,000" -> 70000.0
        "70.000,00" -> 70000.0
        "70,000.00" -> 70000.0
        "70.000,-" -> 70000.0
    """
    cleaned = raw_num.strip().rstrip(",-")
    # Strip trailing 2-digit decimal cents (e.g., .00 or ,00)
    cleaned = re.sub(r"[.,]\d{2}$", "", cleaned)
    digits_only = re.sub(r"[^\d]", "", cleaned)
    return float(digits_only) if digits_only else 0.0


def parse_receipt_text(raw_text: str) -> tuple[str, str, float, list[ReceiptItem]]:
    """
    Extract merchant name, date, total amount, and line items from raw OCR text.
    """
    lines = [line.strip() for line in raw_text.splitlines() if line.strip()]
    merchant_name = lines[0] if lines else "Merchant Tidak Diketahui"

    date_match = re.search(r"(\d{4}-\d{2}-\d{2}|\d{2}[/-]\d{2}[/-]\d{2,4})", raw_text)
    tx_date = date_match.group(1) if date_match else date.today().isoformat()

    # Prioritize explicit Grand Total / Total Bayar / Total lines (ignoring Subtotal)
    total_patterns = [
        r"(?:GRAND\s*TOTAL|TOTAL\s*BAYAR|TOTAL\s*BELANJA|NET\s*TOTAL|TOTAL\s*TAGIHAN)\s*[:=\s]*(?:Rp\.?\s*)?([\d.,\s]+(?:/-)?)",
        r"(?<!SUB)(?<!SUB\s)(?<!SUB-)\bTOTAL\b\s*[:=\s]*(?:Rp\.?\s*)?([\d.,\s]+(?:/-)?)",
        r"\b(?:JUMLAH|AMOUNT|BAYAR|QRIS|TUNAI)\b\s*[:=\s]*(?:Rp\.?\s*)?([\d.,\s]+(?:/-)?)",
    ]

    total_amount = 0.0
    for pattern in total_patterns:
        matches = re.findall(pattern, raw_text, re.IGNORECASE)
        if matches:
            # Use the last matching total line (usually at the bottom of the receipt)
            parsed = _parse_idr_number(matches[-1])
            if parsed > 0:
                total_amount = parsed
                break

    # Extract simple line items like "Kopi Susu   35.000" or "2x Ayam Bakar 70.000"
    items: list[ReceiptItem] = []
    skip_keywords = ("total", "subtotal", "tunai", "cash", "kembali", "change", "ppn", "tax", "diskon")
    for line in lines[1:]:
        if any(kw in line.lower() for kw in skip_keywords):
            continue
        item_match = re.match(
            r"^(?:(\d+)\s*[xX*]\s*)?([A-Za-z0-9\s\-&/().]{2,}?)\s+(?:Rp\.?\s*)?(\d{1,3}(?:[.,]\d{3})+(?:[.,]\d{2})?)$",
            line,
        )
        if item_match:
            qty = int(item_match.group(1)) if item_match.group(1) else 1
            name = item_match.group(2).strip()
            price = _parse_idr_number(item_match.group(3))
            if price > 0:
                items.append(ReceiptItem(name=name, quantity=qty, price=price))

    return merchant_name, tx_date, total_amount, items


def scan_receipt_image(file_bytes: bytes, filename: str) -> ReceiptScanResponse:
    """
    Validate an uploaded receipt image and run OCR extraction.

    Automatically detects Tesseract on Windows/Linux/macOS. Falls back to
    a structured placeholder only if Tesseract binary is not installed.
    """
    try:
        image = Image.open(io.BytesIO(file_bytes))
        image.verify()
        image = Image.open(io.BytesIO(file_bytes))
    except UnidentifiedImageError as exc:
        raise ValueError("File yang diunggah bukan gambar yang valid.") from exc

    tesseract_cmd = _resolve_tesseract_cmd()
    if pytesseract is not None and tesseract_cmd:
        pytesseract.pytesseract.tesseract_cmd = tesseract_cmd
        processed = _preprocess_receipt_image(image)
        # PSM 6 (uniform block of text) works well for structured receipts
        raw_text = pytesseract.image_to_string(processed, config="--psm 6")
        merchant, tx_date, total, items = parse_receipt_text(raw_text)
        note = (
            "Ekstraksi berhasil menggunakan Tesseract OCR."
            if total > 0
            else "Teks struk terbaca, namun nominal total tidak terdeteksi otomatis. Silakan cek raw_text."
        )
        return ReceiptScanResponse(
            filename=filename,
            merchant_name=merchant,
            transaction_date=tx_date,
            total_amount=total,
            items=items,
            raw_text=raw_text.strip(),
            ocr_engine="pytesseract",
            note=note,
        )

    # Fallback placeholder when Tesseract binary is not installed
    return ReceiptScanResponse(
        filename=filename,
        merchant_name="Kopi Kenangan Bersama",
        transaction_date=date.today().isoformat(),
        total_amount=85000.0,
        items=[
            ReceiptItem(name="Kopi Susu Mantan", quantity=2, price=38000.0),
            ReceiptItem(name="Croissant Butter", quantity=1, price=47000.0),
        ],
        raw_text="[PLACEHOLDER] Tesseract binary tidak ditemukan; mengembalikan data simulasi.",
        ocr_engine="placeholder",
        note="Mode simulasi aktif. Pasang Tesseract-OCR atau atur TESSERACT_CMD di .env untuk OCR asli.",
    )
