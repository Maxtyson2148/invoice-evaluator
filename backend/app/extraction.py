import json
from pathlib import Path
from .models import Invoice

def extract_invoice(filename: str, content: bytes) -> Invoice:
    suffix = Path(filename).suffix.lower()
    if suffix == ".json":
        try:
            return Invoice.model_validate(json.loads(content.decode("utf-8")))
        except Exception as exc:
            raise ValueError(f"Could not parse invoice JSON: {exc}") from exc
    if suffix not in {".pdf", ".png", ".jpg", ".jpeg"}:
        raise ValueError("Upload PDF, PNG, JPG, JPEG, or JSON.")
    raise NotImplementedError(
        "OCR is not configured. The document was not interpreted. "
        "Connect an approved OCR/document AI provider before evaluating scans."
    )
