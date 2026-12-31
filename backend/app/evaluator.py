import sqlite3
from decimal import Decimal
from pathlib import Path
from .models import Invoice

DB_PATH = Path(__file__).resolve().parents[1] / "invoices.db"

def money(value):
    return Decimal(str(value)) if value is not None else None

def evaluate(invoice: Invoice, db_path: Path = DB_PATH) -> dict:
    issues, checks = [], []
    required = {"vendor": invoice.vendor.strip(),
                "invoice_number": invoice.invoice_number.strip(),
                "invoice_date": invoice.invoice_date.strip(),
                "total": invoice.total}
    missing = [key for key, value in required.items() if value in ("", None)]
    if missing:
        issues.append({"severity": "high", "code": "MISSING_REQUIRED_FIELDS",
                       "message": "Missing required fields: " + ", ".join(missing)})
    else:
        checks.append("Required header fields are present.")

    line_sum = Decimal("0")
    for n, item in enumerate(invoice.line_items, 1):
        expected = money(item.quantity) * money(item.unit_price)
        actual = money(item.amount) if item.amount is not None else expected
        if actual != expected:
            issues.append({"severity": "medium", "code": "LINE_ITEM_MISMATCH",
                           "message": f"Line {n}: expected {expected}, extracted {actual}."})
        line_sum += actual

    if not invoice.line_items:
        issues.append({"severity": "medium", "code": "NO_LINE_ITEMS",
                       "message": "No line items extracted; verify manually."})
    elif invoice.subtotal is not None and money(invoice.subtotal) != line_sum:
        issues.append({"severity": "high", "code": "SUBTOTAL_MISMATCH",
                       "message": f"Line items sum to {line_sum}, subtotal is {invoice.subtotal}."})
    elif invoice.subtotal is not None:
        checks.append("Line items agree with subtotal.")

    if invoice.subtotal is not None and invoice.tax is not None and invoice.total is not None:
        expected_total = money(invoice.subtotal) + money(invoice.tax)
        if expected_total != money(invoice.total):
            issues.append({"severity": "high", "code": "TOTAL_MISMATCH",
                           "message": f"Subtotal + tax is {expected_total}, total is {invoice.total}."})
        else:
            checks.append("Subtotal + tax agrees with total.")

    duplicate = False
    if invoice.vendor.strip() and invoice.invoice_number.strip():
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db_path) as conn:
            conn.execute("CREATE TABLE IF NOT EXISTS invoices (vendor TEXT NOT NULL, invoice_number TEXT NOT NULL, created_at TEXT DEFAULT CURRENT_TIMESTAMP, UNIQUE(vendor, invoice_number))")
            duplicate = conn.execute(
                "SELECT 1 FROM invoices WHERE lower(vendor)=lower(?) AND lower(invoice_number)=lower(?)",
                (invoice.vendor.strip(), invoice.invoice_number.strip())).fetchone() is not None
            if duplicate:
                issues.append({"severity": "high", "code": "POSSIBLE_DUPLICATE",
                               "message": "This vendor and invoice number were previously submitted."})
            else:
                conn.execute("INSERT INTO invoices(vendor, invoice_number) VALUES (?, ?)",
                             (invoice.vendor.strip(), invoice.invoice_number.strip()))
    severity = {x["severity"] for x in issues}
    risk = "HIGH" if "high" in severity else "MEDIUM" if severity else "LOW"
    return {"risk": risk,
            "decision": "MANUAL_REVIEW_REQUIRED" if risk != "LOW" else "NO_RULES_TRIGGERED_REVIEW_STILL_REQUIRED",
            "issues": issues, "checks_passed": checks,
            "disclaimer": "Not proof of authenticity and does not authorize payment."}
