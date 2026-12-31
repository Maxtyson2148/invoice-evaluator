# Invoice Evaluator

A human-in-the-loop prototype for reviewing supplier invoices before payment.

## Features
- Upload PDF, PNG, JPG, JPEG, or JSON invoices.
- Parse JSON demo invoices through a pluggable extraction layer.
- Validate required fields, line-item arithmetic, subtotal, tax, and total.
- Flag repeated vendor + invoice number combinations using SQLite.
- Return explainable LOW, MEDIUM, or HIGH risk results.
- Never authorize payment automatically.

## Run locally
```bash
cd backend
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```
Open http://127.0.0.1:8000. On Windows, activate with `.venv\\Scripts\\activate`.

## Important limitation
PDF and image OCR is not configured. Such files receive an explicit review response rather than fabricated data. Add an approved OCR/document-AI provider in `app/extraction.py` before real use.

## Assumptions and questions for the council
1. Which finance/payment system must this integrate with?
2. What approval rules apply (purchase order, goods receipt, budget code, supplier status, tax)?
3. Is there an approved supplier master database?
4. What duplicate lookback period and matching policy are required?
5. Which currencies, tax regimes, date formats, and languages are supported?
6. What are the data residency, retention, audit, and access-control requirements?
7. Which OCR/AI providers are approved, and may invoice data leave council infrastructure?
8. What should happen when extraction confidence is low?

## Verification
Run `pytest` from `backend/`. Tests cover a clean invoice, total mismatch, missing vendor, line-item arithmetic mismatch, and duplicate submission. Before submission, add at least five messy test invoices and document what extraction got wrong and how each result was checked.

## AI use
ChatGPT helped plan the architecture and scaffold documentation/code. Validation rules are deterministic and require developer review. AI output is not proof of invoice legitimacy.

## Known limits / next steps
- Integrate OCR and field-level confidence/provenance.
- Add editable extracted fields and purchase-order matching.
- Add authentication, roles, audit logging, retention controls, and deployment hardening.
- Expand testing with anonymized or synthetic scans.
