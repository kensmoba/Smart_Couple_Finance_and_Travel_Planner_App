"""
Unit and API tests for the OCR Receipt Scanner module.
"""

import io

from PIL import Image


def test_scan_receipt_endpoint_with_valid_image(client):
    """Verify POST /api/ocr/scan-receipt accepts a valid PNG image and returns structured JSON."""
    img = Image.new("RGB", (200, 100), color="white")
    buffer = io.BytesIO()
    img.save(buffer, format="PNG")
    buffer.seek(0)

    res = client.post(
        "/api/ocr/scan-receipt",
        files={"file": ("struk_kopi.png", buffer, "image/png")},
    )
    assert res.status_code == 200
    data = res.json()
    assert data["filename"] == "struk_kopi.png"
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
