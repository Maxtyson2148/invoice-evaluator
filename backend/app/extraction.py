import io
import json
import re
from pathlib import Path
from decimal import Decimal, InvalidOperation

import pytesseract
from pytesseract import Output
from PIL import Image, ImageOps
import pypdfium2 as pdfium

from .models import Invoice

MAX_UPLOAD_BYTES = 10 * 1024 * 1024
MAX_PDF_PAGES = 10


def _ocr_image(image: Image.Image):
    image = ImageOps.exif_transpose(image).convert("RGB")
    text = pytesseract.image_to_string(image, config="--psm 6")
    data = pytesseract.image_to_data(image, config="--psm 6", output_type=Output.DICT)
    confidences = []
    for raw in data.get("conf", []):
        try:
            value = float(raw)
            if value >= 0:
                confidences.append(value)
        except (TypeError, ValueError):
            pass
    # OCR engine score only; not a probability that a value is correct.
    mean_confidence = round(sum(confidences) / len(confidences), 1) if confidences else None
    return text, mean_confidence


def _read_document(filename: str, content: bytes):
    suffix = Path(filename).suffix.lower()
    if suffix in {".png", ".jpg", ".jpeg"}:
        try:
            with Image.open(io.BytesIO(content)) as image:
                image.verify()
            with Image.open(io.BytesIO(content)) as image:
                return [_ocr_image(image)]
        except Exception as exc:
            raise ValueError("The uploaded image is invalid or unreadable.") from exc
    if suffix == ".pdf":
        try:
            document = pdfium.PdfDocument(content)
            if len(document) == 0 or len(document) > MAX_PDF_PAGES:
                document.close()
                raise ValueError(f"PDF must contain between 1 and {MAX_PDF_PAGES} pages.")
            pages = []
            for page_number in range(len(document)):
                page = document[page_number]
                pages.append(_ocr_image(page.render(scale=2).to_pil()))
                page.close()
            document.close()
            return pages
        except ValueError:
            raise
        except Exception as exc:
            raise ValueError("The uploaded PDF is invalid or unreadable.") from exc
    raise ValueError("Upload a PDF, PNG, JPG, JPEG, or JSON file.")


def _find(text: str, labels: str):
    pattern = re.compile(rf"(?im)^\s*(?:{labels})\s*[:#-]\s*(.*?)\s*$")
    match = pattern.search(text)
    if not match:
        return "", ""
    line = text.splitlines()[text[:match.start()].count("\n")]
    return match.group(1).strip(), line.strip()


def _parse_money(raw: str):
    if not raw:
        return None
    cleaned = re.sub(r"[^0-9,.-]", "", raw).replace(",", "")
    try:
        value = Decimal(cleaned)
        return value if value.is_finite() and value >= 0 else None
    except (InvalidOperation, ValueError):
        return None


def extract_invoice_with_report(filename: str, content: bytes):
    if len(content) > MAX_UPLOAD_BYTES:
        raise ValueError("File is too large. Maximum upload size is 10 MB.")
    suffix = Path(filename).suffix.lower()
    if suffix == ".json":
        try:
            invoice = Invoice.model_validate(json.loads(content.decode("utf-8")))
        except Exception as exc:
            raise ValueError("Could not parse invoice JSON. Check its structure and numeric fields.") from exc
        fields = {}
        for name in ("vendor", "invoice_number", "invoice_date", "subtotal", "tax", "total"):
            value = getattr(invoice, name)
            fields[name] = {
                "status": "PRESENT_IN_JSON" if value not in ("", None) else "MISSING",
                "evidence": "Value supplied in uploaded JSON; not independently verified against an original invoice.",
                "ocr_confidence": None,
            }
        return invoice, {
            "method": "JSON parsing",
            "extraction_risk": "NOT_ASSESSED",
            "risk_reason": "Structured input is parsed, not verified against the original document.",
            "fields": fields,
            "limitations": ["JSON values are not source-document evidence.", "Human comparison with the original invoice is still required."],
        }
    if suffix not in {".pdf", ".png", ".jpg", ".jpeg"}:
        raise ValueError("Unsupported file type. Upload PDF, PNG, JPG, JPEG, or JSON.")
    if suffix == ".pdf" and not content.startswith(b"%PDF"):
        raise ValueError("The file extension says PDF, but its contents do not have a PDF signature.")
    if suffix in {".png", ".jpg", ".jpeg"}:
        valid_signature = content.startswith(b"\x89PNG\r\n\x1a\n") or content.startswith(b"\xff\xd8\xff")
        if not valid_signature:
            raise ValueError("The file extension says image, but its contents are not a supported image.")
    pages = _read_document(filename, content)
    text = "\n".join(page[0] for page in pages)
    if not text.strip():
        raise ValueError("OCR found no readable text. Human review is required.")

    patterns = {
        "vendor": r"vendor|supplier|from",
        "invoice_number": r"invoice\s*(?:number|no\.?|#)",
        "invoice_date": r"invoice\s*date|date",
        "subtotal": r"sub\s*total|subtotal",
        "tax": r"tax|gst|vat",
        "total": r"(?:grand\s+)?total\s+due|invoice\s+total|total",
    }
    values, evidence = {}, {}
    for field, labels in patterns.items():
        raw, source_line = _find(text, labels)
        values[field] = raw
        evidence[field] = {
            "status": "FOUND_LABELLED_TEXT" if raw else "NOT_FOUND",
            "evidence": source_line or "No clearly labelled source line found.",
            "ocr_confidence": None,
        }
    scores = [score for _, score in pages if score is not None]
    mean_confidence = round(sum(scores) / len(scores), 1) if scores else None
    for item in evidence.values():
        item["ocr_confidence"] = mean_confidence
    invoice = Invoice(
        vendor=values["vendor"],
        invoice_number=values["invoice_number"],
        invoice_date=values["invoice_date"],
        subtotal=_parse_money(values["subtotal"]),
        tax=_parse_money(values["tax"]),
        total=_parse_money(values["total"]),
        line_items=[],
    )
    missing = [key for key in ("vendor", "invoice_number", "invoice_date", "total") if not values[key]]
    if missing:
        extraction_risk = "HIGH"
        reason = "Critical fields were not found: " + ", ".join(missing)
    elif mean_confidence is None or mean_confidence < 60:
        extraction_risk = "HIGH"
        reason = "OCR confidence is unavailable or very low; extracted values need direct comparison."
    elif mean_confidence < 85:
        extraction_risk = "MEDIUM"
        reason = "OCR confidence is not strong enough to reduce review; compare every field with the source."
    else:
        extraction_risk = "MEDIUM"
        reason = "Required labels were found, but OCR scores are not calibrated proof of correctness and field-level verification is unavailable."
    return invoice, {
        "method": "Local Tesseract OCR",
        "extraction_risk": extraction_risk,
        "risk_reason": reason,
        "document_ocr_score": mean_confidence,
        "fields": evidence,
        "limitations": [
            "The OCR score is not a probability of correctness.",
            "Line items and due date are not extracted.",
            "Compare all extracted values with the original document.",
            "OCR cannot establish supplier legitimacy, invoice authenticity, or payment authorization.",
        ],
    }


def extract_invoice(filename: str, content: bytes) -> Invoice:
    invoice, _ = extract_invoice_with_report(filename, content)
    return invoice
