# Verification log

This log distinguishes tests actually observed from tests still required. Do not change a pending item to passed without recording the command/output and checking the original source document.

## Environment

- OS reported by developer: Pop!_OS (Ubuntu-based)
- Python observed: 3.14.4
- Tesseract observed: 5.5.0
- Dependencies: installed successfully in a Python virtual environment

## Observed checks before the latest code revision

| ID | Input | Observed result | Status |
|---|---|---|---|
| V-01 | Structured JSON: Northwind Supplies, NW-1001, subtotal 100, tax 18, total 118 | Extracted JSON fields matched the supplied sample; business risk LOW; arithmetic checks passed | Passed |
| V-02 | Synthetic PNG: Northwind Supplies, NW-OCR-001, date 2026-12-31, total 118.00 | OCR read vendor, invoice number, date and total. Subtotal, tax and line items were not extracted. Business risk MEDIUM and manual review required | Passed as an OCR smoke test; incomplete extraction correctly flagged |
| V-03 | Original evaluator unit tests | 5 tests passed in 0.12 seconds | Passed before latest revision |

## Required rerun after the latest code revision

| ID | Input / scenario | Expected safe behaviour | Status |
|---|---|---|---|
| V-04 | Clean structured JSON invoice | Fields parse; arithmetic checks run; JSON extraction reliability remains NOT_ASSESSED | Pending local rerun |
| V-05 | Scanned invoice with labelled header fields but no line-item extraction | Separate extraction report; missing line items/subtotal/tax trigger review | Pending local rerun |
| V-06 | Missing vendor or invoice number | HIGH business risk and manual review | Pending local rerun |
| V-07 | Arithmetic mismatch | HIGH business risk and explicit mismatch reason | Pending local rerun |
| V-08 | Same supplier and invoice number uploaded twice | Second submission flagged as possible duplicate | Pending local rerun |
| V-09 | Unsupported extension or file larger than 10 MB | Request rejected with a clear error | Pending local rerun |
| V-10 | Unclear, skewed or low-quality scan | Human review; never infer missing values | Pending manual test |

## Clerk verification record

For each real or synthetic invoice used in evaluation, record:
- Test ID and synthetic/anonymized source description.
- Ground-truth supplier, invoice number, date, subtotal, tax and total.
- Values extracted by the application.
- Every field mismatch and whether it was flagged.
- Business-risk label and extraction-risk label.
- Clerk decision and reason.
- Reviewer initials and date, where appropriate.

Do not use real confidential council invoices in this prototype until the council approves the processing environment, access controls, retention policy and security design.

## Current conclusion

The observed OCR smoke test demonstrates basic labelled-field extraction, not reliable invoice understanding. No accuracy percentage, false-safe rate, production readiness, load-test result or guarantee of hallucination-risk classification has been established. A representative, manually labelled test set and independent clerk review are required before operational use.
