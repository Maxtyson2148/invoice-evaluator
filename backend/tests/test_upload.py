from fastapi.testclient import TestClient
from app.main import app
import app.evaluator as evaluator


def test_home_page_has_clerk_review_interface():
    response = TestClient(app).get("/")
    assert response.status_code == 200
    assert "Invoice Review Desk" in response.text
    assert "Extraction reliability" in response.text
    assert "3. Line items" in response.text
    assert "Final clerk checks" in response.text


def test_json_upload_returns_separate_extraction_report(tmp_path, monkeypatch):
    monkeypatch.setattr(evaluator, "DB_PATH", tmp_path / "invoices.sqlite")
    payload = b"""{
      "vendor": "Upload Test Vendor",
      "invoice_number": "UPLOAD-TEST-001",
      "invoice_date": "2026-12-31",
      "line_items": [{"description":"Paper","quantity":"2","unit_price":"50","amount":"100"}],
      "subtotal": "100",
      "tax": "18",
      "total": "118"
    }"""
    response = TestClient(app).post(
        "/evaluate",
        files={"file": ("upload_test.json", payload, "application/json")},
    )
    assert response.status_code == 200
    body = response.json()
    assert body["invoice"]["vendor"] == "Upload Test Vendor"
    assert body["evaluation"]["risk"] == "LOW"
    assert body["extraction_report"]["extraction_risk"] == "NOT_ASSESSED"


def test_upload_rejects_unsupported_extension():
    response = TestClient(app).post(
        "/evaluate",
        files={"file": ("bad.exe", b"not an invoice", "application/octet-stream")},
    )
    assert response.status_code == 400
