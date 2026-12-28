"""
Unit and API tests for the OCR Receipt Scanner module.
"""

import io

from PIL import Image, ImageDraw

from backend.app.services.ocr_service import parse_receipt_text


def test_parse_indonesian_receipt_text():
    """Verify parser extracts merchant, date, items, and exact IDR total (70.000)."""
    sample = """
    WARUNG KOPI KITA
    28/12/2026
    2x Kopi Susu 38.000
    Roti Bakar 32.000
    SUBTOTAL 70.000
    TOTAL Rp 70.000
    """
    merchant, tx_date, total, items = parse_receipt_text(sample)
    assert merchant == "WARUNG KOPI KITA"
    assert tx_date == "28/12/2026"
    assert total == 70000.0
    assert len(items) == 2
    assert items[0].name == "Kopi Susu"
    assert items[0].quantity == 2
    assert items[0].price == 38000.0


def test_parse_receipt_ignores_cents_decimal():
    """Verify 70,000.00 is parsed as 70000.0 rather than 7000000.0."""
    sample = "TOKO BAHAGIA\nGRAND TOTAL: Rp 70,000.00"
    _, _, total, _ = parse_receipt_text(sample)
    assert total == 70000.0


def test_scan_receipt_endpoint_with_valid_image(client):
    """Verify POST /api/ocr/scan-receipt accepts a valid PNG image and returns structured JSON."""
    img = Image.new("RGB", (400, 150), color="white")
    draw = ImageDraw.Draw(img)
    draw.text((20, 20), "WARUNG KOPI\nTOTAL Rp 70.000", fill="black")

    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    res = client.post(
        "/api/ocr/scan-receipt",
        files={"file": ("struk_70rb.png", buffer, "image/png")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["filename"] == "struk_70rb.png"
    assert "merchant_name" in data
    assert "total_amount" in data
    assert data["ocr_engine"] in {"pytesseract", "placeholder"}


def test_scan_receipt_rejects_invalid_file(client):
    """Verify non-image uploads return HTTP 400."""
    res = client.post(
        "/api/ocr/scan-receipt",
        files={"file": ("notes.txt", b"bukan gambar", "text/plain")},
    )
    assert res.status_code == 400
