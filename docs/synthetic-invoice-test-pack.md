# Synthetic invoice review pack

These five JSON documents are synthetic test fixtures, not real supplier invoices. They provide known inputs for exercising the review rules. They do not count as OCR accuracy tests because JSON parsing is not OCR.

Run the app locally, then upload each file from `backend/demo_invoices/` through the browser.

| File | Scenario | Expected result |
|---|---|---|
| `01_clean_invoice.json` | Complete fields and consistent arithmetic | LOW business risk on its first submission; extraction reliability is NOT_ASSESSED |
| `02_missing_line_items.json` | No line items, subtotal or tax | MEDIUM business risk and manual review |
| `03_missing_supplier.json` | Required supplier missing | HIGH business risk and manual review |
| `04_total_mismatch.json` | Subtotal + tax does not equal total | HIGH business risk and explicit TOTAL_MISMATCH |
| `05_duplicate_candidate.json` | Duplicate scenario | Upload this same file twice; the second submission should show POSSIBLE_DUPLICATE |

The first upload of each file records its supplier and invoice number in the local SQLite database. For a clean repeatable run, use a fresh local demo database or use unique invoice numbers. Do not delete a database that contains data you need.

## How to record each check

For each file, compare the displayed values with the JSON source, record the risk and issue codes, and note whether the expected behaviour occurred. For the duplicate case, record both first and second upload results.

These fixtures exercise validation and interface behaviour only. A separate set of at least five varied PDF/image scans, manually checked against their original documents, is still needed to demonstrate OCR performance on messy invoices.
