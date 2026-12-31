# Invoice Review Desk

A human-in-the-loop prototype for triaging supplier invoices before payment. It extracts a limited set of labelled fields, checks deterministic consistency rules, explains missing evidence and flags cases for a clerk. It never approves or pays an invoice.

## Clerk workflow

1. Upload a PDF, PNG, JPG or JSON demo file (maximum 10 MB).
2. Review supplier, invoice number, date, subtotal, tax and total against the original document.
3. Read the separate business-risk and extraction-reliability assessments.
4. Resolve every issue and independently verify supplier identity, purchase order, goods receipt, tax, budget code and approved bank details.
5. Record approval in the council's authorized finance process, not in this prototype.

## What the prototype checks

- Required supplier, invoice number, invoice date and total.
- Missing line items, subtotal and tax.
- Line-item arithmetic where a source amount is supplied. It never silently invents a missing line amount.
- Subtotal + tax against total when all values are available.
- Repeated supplier + invoice number in a local SQLite history.

The duplicate history is local to this prototype, not a council-wide payment ledger. It is not proof that two invoices are the same legal obligation.

## Extraction and risk labels

Business risk is based on deterministic invoice checks:
- HIGH: a critical field is missing, arithmetic conflicts, a line amount is absent, or a possible duplicate is found.
- MEDIUM: information needed for reconciliation is missing, such as line items, subtotal or tax.
- LOW: no implemented rule triggered. This does not mean the invoice is genuine or payable.

Extraction reliability is separate:
- OCR-required fields not found, unreadable documents or very weak OCR scores are HIGH extraction risk.
- Other OCR cases remain MEDIUM because the available OCR score is not calibrated as a probability and field-level verification is not implemented.
- JSON parsing is marked NOT_ASSESSED because structured input is not verified against an original invoice.

The document OCR score is an engine output, not a confidence probability. Evidence lines show text matched by the parser; they do not prove the OCR reading is correct. Current OCR extracts labelled header values only. It does not extract line items or due dates.

## Run locally on Ubuntu / Pop!_OS

    sudo apt update
    sudo apt install python3-venv python3-pip tesseract-ocr
    cd backend
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000. Run tests from backend with pytest -v.

## Verification status

Previously observed on the developer's Pop!_OS machine:
- Python dependencies installed successfully.
- Tesseract 5.5.0 was installed.
- Original evaluator tests: 5 passed.
- A synthetic PNG OCR smoke test read vendor Northwind Supplies, invoice NW-OCR-001, date 2026-12-31 and total 118.00. It did not extract subtotal, tax or line items; the application returned MEDIUM business risk and required manual review.

After the latest code changes, run pytest -v again and repeat synthetic PNG and JSON uploads. The expanded tests have not yet been executed on the developer's machine. Do not report them as passing until the command output confirms it.

## Security and deployment limits

This is a local demonstration, not a production council finance system:
- No authentication, role-based access, multi-user controls, CSRF protection, audit trail, encryption/key management, retention/deletion workflow, malware scanning, or secure deployment configuration.
- Upload checks include an allowlist, file-size limit, basic file signatures and document parsing checks. These do not make hostile files safe.
- OCR is local; do not upload confidential invoices to a public demo or unapproved hosting.
- SQLite duplicate tracking is local to this instance and is not shared across clerks or payment systems.
- No purchase-order, goods-received-note, supplier-master, tax-registration, budget, bank-account or payment-system integration.
- PDF and image processing libraries handle untrusted documents and need patching, resource limits and deployment isolation.
- The local development server is not an internet-facing deployment.

OWASP recommends allowlisted file types, content validation, size limits, access controls and layered scanning for upload workflows: https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html

FastAPI documents automated endpoint testing with its TestClient: https://fastapi.tiangolo.com/tutorial/testing/

## Human decisions required before real use

A council finance and security owner must approve:
1. Applicable procurement, tax, budget and delegation rules.
2. Supplier identity and approved bank details through trusted systems.
3. Purchase-order and goods-receipt matching.
4. Duplicate resolution, including credit notes and resubmissions.
5. Access control, audit evidence, data residency, retention and incident response.
6. Approved OCR processing environment and threat model.
7. Representative benchmark invoices and acceptance thresholds.

## Questions and assumptions

- Which finance system and supplier master are authoritative?
- Which purchase-order and receipt rules apply?
- Which currencies, tax rules, languages and invoice layouts must be supported?
- What duplicate lookback and matching rules are required?
- What are the council's data protection, residency, retention and audit obligations?
- Who is authorized to approve, reject or escalate an invoice?

## AI use

ChatGPT assisted with planning, code scaffolding and documentation. Extraction is OCR plus conservative label matching; risk rules are deterministic. No generative AI determines payment eligibility. All results require human verification.
