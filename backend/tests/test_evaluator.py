from app.models import Invoice, LineItem
from app.evaluator import evaluate


def invoice(**changes):
    data = dict(vendor="Northwind Supplies", invoice_number="NW-1001",
                invoice_date="2026-01-01",
                line_items=[LineItem(description="Paper", quantity=2, unit_price=50, amount=100)],
                subtotal=100, tax=18, total=118)
    data.update(changes)
    return Invoice(**data)


def test_valid_invoice_no_programmed_issue(tmp_path):
    assert evaluate(invoice(), tmp_path / "db.sqlite")["risk"] == "LOW"


def test_total_mismatch_high_risk(tmp_path):
    result = evaluate(invoice(total=119), tmp_path / "db.sqlite")
    assert result["risk"] == "HIGH"
    assert any(i["code"] == "TOTAL_MISMATCH" for i in result["issues"])


def test_missing_vendor_high_risk(tmp_path):
    result = evaluate(invoice(vendor=""), tmp_path / "db.sqlite")
    assert result["risk"] == "HIGH"


def test_line_item_arithmetic_error_high_risk(tmp_path):
    bad = LineItem(description="Paper", quantity=2, unit_price=50, amount=90)
    result = evaluate(invoice(line_items=[bad], subtotal=90), tmp_path / "db.sqlite")
    assert result["risk"] == "HIGH"
    assert any(i["code"] == "LINE_ITEM_MISMATCH" for i in result["issues"])


def test_duplicate_submission_high_risk(tmp_path):
    db = tmp_path / "db.sqlite"
    evaluate(invoice(), db)
    result = evaluate(invoice(), db)
    assert result["risk"] == "HIGH"
    assert any(i["code"] == "POSSIBLE_DUPLICATE" for i in result["issues"])


def test_missing_line_amount_is_not_silently_calculated(tmp_path):
    item = LineItem(description="Paper", quantity=2, unit_price=50, amount=None)
    result = evaluate(invoice(line_items=[item]), tmp_path / "db.sqlite")
    assert result["risk"] == "HIGH"
    assert any(i["code"] == "MISSING_LINE_AMOUNT" for i in result["issues"])


def test_missing_tax_and_subtotal_require_review(tmp_path):
    result = evaluate(invoice(subtotal=None, tax=None), tmp_path / "db.sqlite")
    assert result["risk"] == "MEDIUM"
    codes = {i["code"] for i in result["issues"]}
    assert {"MISSING_SUBTOTAL", "MISSING_TAX"} <= codes


def test_empty_line_items_require_review(tmp_path):
    result = evaluate(invoice(line_items=[]), tmp_path / "db.sqlite")
    assert result["risk"] == "MEDIUM"
    assert any(i["code"] == "NO_LINE_ITEMS" for i in result["issues"])
