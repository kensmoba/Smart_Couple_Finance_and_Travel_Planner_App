"""
OCR Receipt Scanner API routes.

Isolated module for uploading receipt images and returning extracted merchant,
date, and total amount data.
"""

from fastapi import APIRouter, File, HTTPException, UploadFile, status

from backend.app.schemas.ocr import ReceiptScanResponse
from backend.app.services import ocr_service

router = APIRouter(prefix="/api/ocr", tags=["OCR Receipt Scanner"])

ALLOWED_CONTENT_TYPES = {"image/jpeg", "image/png", "image/webp", "image/bmp"}


@router.post("/scan-receipt", response_model=ReceiptScanResponse)
async def scan_receipt(file: UploadFile = File(...)):
    """
    Accept a receipt image upload and return parsed merchant, date, and total.

    TODO: Add max file size validation (e.g. 5 MB) and optional auto-save to transactions.
    """
    if file.content_type and file.content_type not in ALLOWED_CONTENT_TYPES:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=f"Format file tidak didukung: {file.content_type}. Gunakan JPEG/PNG/WEBP.",
        )

    file_bytes = await file.read()
    if not file_bytes:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail="File kosong.",
        )

    try:
        return ocr_service.scan_receipt_image(file_bytes, filename=file.filename or "receipt.png")
    except ValueError as exc:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(exc),
        ) from exc
