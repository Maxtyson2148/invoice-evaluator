import io
import json
import re
from pathlib import Path
from decimal import Decimal

import pytesseract
from PIL import Image, ImageOps
import pypdfium2 as pdfium

from .models import Invoice


def _ocr_image(image: Image.Image) -> str:
    image = ImageOps.exif_transpose(image).convert("RGB")
    return pytesseract.image_to_string(image, config="--psm 6")


def _read_document(filename: str, content: bytes) -> str:
    suffix = Path(filename).suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg"}:
        try:
            with Image.open(io.BytesIO(content)) as image:
                return _ocr_image(image)
        except Exception as exc:
            raise ValueError(f"Could not open image: {exc}") from exc
    if suffix == ".pdf":
        try:
            document = pdfium.PdfDocument(content)
            pages = []
            for page_number in range(len(document)):
                page = document[page_number]
                pages.append(_ocr_image(page.render(scale=2).to_pil()))
                page.close()
            document.close()
            return "\n".join(pages)
        except Exception as exc:
            raise ValueError(f"Could not read PDF for OCR: {exc}") from exc
    raise ValueError("Upload PDF, PNG, JPG, JPEG, or JSON.")


def _label_value(text: str, labels: str) -> str:
    match = re.search(rf"(?im)^\s*(?:{labels})\s*[:#-]\s*(.+?)\s*$", text)
    return match.group(1).strip() if match else ""


def _money(text: str):
    raw = _label_value(text, r"(?:grand\s+)?total\s+due|invoice\s+total|total")
    if not raw:
        return None
    cleaned = re.sub(r"[^0-9,.-]", "", raw).replace(",", "")
    try:
        value = Decimal(cleaned)
        return value if value.is_finite() else None
    except Exception:
        return None


def _invoice_from_ocr(text: str) -> Invoice:
    return Invoice(
        vendor=_label_value(text, r"vendor|supplier|from"),
        invoice_number=_label_value(text, r"invoice\s*(?:number|no\.?|#)"),
        invoice_date=_label_value(text, r"invoice\s*date|date"),
        total=_money(text),
        line_items=[],
    )


def extract_invoice(filename: str, content: bytes) -> Invoice:
    suffix = Path(filename).suffix.lower()
    if suffix == ".json":
        try:
            return Invoice.model_validate(json.loads(content.decode("utf-8")))
        except Exception as exc:
            raise ValueError(f"Could not parse invoice JSON: {exc}") from exc
    if suffix not in {".pdf", ".png", ".jpg", ".jpeg"}:
        raise ValueError("Upload PDF, PNG, JPG, JPEG, or JSON.")
    text = _read_document(filename, content)
    if not text.strip():
        raise ValueError("OCR found no readable text. Human review is required.")
    invoice = _invoice_from_ocr(text)
    if not any((invoice.vendor, invoice.invoice_number, invoice.invoice_date, invoice.total is not None)):
        raise ValueError("OCR found text but no clearly labelled invoice fields. Human review is required.")
    return invoice
