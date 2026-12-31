import sqlite3
from decimal import Decimal
from pathlib import Path
from .models import Invoice

DB_PATH = Path(__file__).resolve().parents[1] / "invoices.db"


def money(value):
    return Decimal(str(value)) if value is not None else None


def evaluate(invoice: Invoice, db_path: Path | None = None) -> dict:
    # Resolve at call time so tests and deployments can safely configure the DB path.
    if db_path is None:
        db_path = DB_PATH
    issues, checks = [], []
    required = {
        "vendor": invoice.vendor.strip(),
        "invoice_number": invoice.invoice_number.strip(),
        "invoice_date": invoice.invoice_date.strip(),
        "total": invoice.total,
    }
    missing = [key for key, value in required.items() if value in ("", None)]
    if missing:
        issues.append({"severity": "high", "code": "MISSING_REQUIRED_FIELDS",
                       "message": "Missing required fields: " + ", ".join(missing)})
    else:
        checks.append("Required header fields are present.")

    line_sum = Decimal("0")
    if not invoice.line_items:
        issues.append({"severity": "medium", "code": "NO_LINE_ITEMS",
                       "message": "No line items were extracted. Verify descriptions, quantities, unit prices and amounts manually."})
    else:
        for n, item in enumerate(invoice.line_items, 1):
            if item.amount is None:
                issues.append({"severity": "high", "code": "MISSING_LINE_AMOUNT",
                               "message": f"Line {n} has no source amount. The system will not infer it from quantity × unit price."})
                continue
            expected = money(item.quantity) * money(item.unit_price)
            actual = money(item.amount)
            if actual != expected:
                issues.append({"severity": "high", "code": "LINE_ITEM_MISMATCH",
                               "message": f"Line {n}: quantity × unit price is {expected}, extracted amount is {actual}."})
            line_sum += actual
        if invoice.subtotal is None:
            issues.append({"severity": "medium", "code": "MISSING_SUBTOTAL",
                           "message": "Subtotal is missing; line-item total cannot be reconciled."})
        elif all(item.amount is not None for item in invoice.line_items):
            if money(invoice.subtotal) != line_sum:
                issues.append({"severity": "high", "code": "SUBTOTAL_MISMATCH",
                               "message": f"Line items sum to {line_sum}, subtotal is {invoice.subtotal}."})
            else:
                checks.append("Line items agree with subtotal.")

    if invoice.tax is None:
        issues.append({"severity": "medium", "code": "MISSING_TAX",
                       "message": "Tax value is missing; verify tax treatment and amount manually."})
    if invoice.subtotal is not None and invoice.tax is not None and invoice.total is not None:
        expected_total = money(invoice.subtotal) + money(invoice.tax)
        if expected_total != money(invoice.total):
            issues.append({"severity": "high", "code": "TOTAL_MISMATCH",
                           "message": f"Subtotal + tax is {expected_total}, total is {invoice.total}."})
        else:
            checks.append("Subtotal + tax agrees with total.")

    if invoice.vendor.strip() and invoice.invoice_number.strip():
        db_path.parent.mkdir(parents=True, exist_ok=True)
        with sqlite3.connect(db_path) as conn:
            conn.execute("""CREATE TABLE IF NOT EXISTS invoices (
                vendor TEXT NOT NULL, invoice_number TEXT NOT NULL,
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                UNIQUE(vendor, invoice_number))""")
            duplicate = conn.execute(
                """SELECT 1 FROM invoices
                   WHERE lower(trim(vendor))=lower(trim(?))
                   AND lower(trim(invoice_number))=lower(trim(?))""",
                (invoice.vendor, invoice.invoice_number)).fetchone() is not None
            if duplicate:
                issues.append({"severity": "high", "code": "POSSIBLE_DUPLICATE",
                               "message": "This vendor and invoice number were previously submitted. Confirm whether this is a duplicate, credit note, or legitimate resubmission."})
            else:
                conn.execute("INSERT INTO invoices(vendor, invoice_number) VALUES (?, ?)",
                             (invoice.vendor.strip(), invoice.invoice_number.strip()))

    severities = {issue["severity"] for issue in issues}
    risk = "HIGH" if "high" in severities else "MEDIUM" if severities else "LOW"
    return {
        "risk": risk,
        "decision": "MANUAL_REVIEW_REQUIRED" if risk != "LOW" else "NO_RULES_TRIGGERED_REVIEW_STILL_REQUIRED",
        "issues": issues,
        "checks_passed": checks,
        "disclaimer": "This is a triage aid only. It does not verify authenticity, supplier legitimacy, purchase-order receipt, budget authority, bank details, or authorize payment.",
    }
