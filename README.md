# The Invoice That Almost Got Paid: Invoice Review Desk

**Challenge prototype | Human-in-the-loop invoice triage**

## The problem, in my words

A council accounts team processes a large volume of supplier invoices. Retyping invoice details creates avoidable data-entry errors, and duplicate invoices can lead to duplicate payments. The tool should reduce manual transcription while making uncertainty visible, not replace the clerk's judgement.

This prototype accepts a PDF, image or structured demo file, extracts a limited set of fields, runs explainable validation rules and shows what needs human review. It never approves or pays an invoice.

## Questions I asked (and the answers), and questions I'd still ask

I asked the hiring team which finance system the council uses, what determines invoice approval and which invoice fields are mandatory, and requested a more detailed brief. No substantive council-specific answers were available in the challenge material at build time.

The remaining questions and the temporary assumptions are documented separately in [Questions & Assumptions](docs/questions-and-assumptions.md).

## Assumptions I made

- The prototype is standalone and does not post to a finance system.
- English-language PDFs and common raster scans are the initial OCR scope.
- OCR extracts only clearly labelled header fields. It does not yet extract line-item tables or due dates reliably.
- JSON upload is for deterministic demonstration and testing, not a substitute for source-document verification.
- Missing or ambiguous data must be shown for review, never silently guessed.
- Duplicate supplier + invoice number is a possible duplicate warning, not an automatic rejection.
- Low business risk means only that no implemented rule triggered. It does not mean genuine, safe to pay or approved.
- Extraction reliability and invoice business risk are different questions and are shown separately.
- The clerk independently checks supplier identity, approved bank details, purchase order, goods receipt, tax, budget and delegated authority.

## What I built and how to run it

**Stack:** Python, FastAPI, Pydantic, SQLite, Tesseract OCR, Pillow, pypdfium2 and a lightweight HTML/CSS/JavaScript interface.

### Clerk workflow

1. Upload a PDF, PNG, JPG, JPEG or JSON demo file (maximum 10 MB).
2. Review supplier, invoice number, dates, currency, totals and line items.
3. Compare every extracted value with the original document.
4. Read the business-risk flags and separate extraction-reliability assessment.
5. Resolve exceptions and complete the council's independent checks.
6. Make any approval decision only in the authorized finance process.

### Run locally on Ubuntu / Pop!_OS

    sudo apt update
    sudo apt install python3-venv python3-pip tesseract-ocr
    git clone https://github.com/Maxtyson2148/invoice-evaluator.git
    cd invoice-evaluator/backend
    python3 -m venv .venv
    source .venv/bin/activate
    python -m pip install --upgrade pip
    python -m pip install -r requirements.txt
    uvicorn app.main:app --reload

Open http://127.0.0.1:8000.

Run automated tests in a second terminal:

    cd invoice-evaluator/backend
    source .venv/bin/activate
    pytest -v

### Design choices

- **Local OCR:** Tesseract processes document images locally instead of sending invoice content to a generative AI service.
- **Conservative parsing:** Only labelled header lines are mapped. No guessed line items.
- **Deterministic checks:** Required fields, line-item arithmetic, subtotal reconciliation, tax-plus-subtotal reconciliation and local duplicate history.
- **Separate risk dimensions:** Business validation and OCR/extraction uncertainty are not collapsed into one misleading confidence number.
- **Human-readable reasons:** The clerk sees the rule that triggered review and the source text line matched by OCR.

## How I checked it works

- Developer's Pop!_OS environment: Python 3.14.4 and Tesseract 5.5.0; dependencies installed.
- Five original evaluator tests passed locally before later changes.
- A synthetic PNG OCR smoke test read supplier, invoice number, invoice date and total, but did not extract subtotal, tax or line items. The app flagged the missing information and required manual review.
- GitHub Actions ran 12 automated tests on Ubuntu / Python 3.12.16 successfully after a SQLite test-isolation fix. The run reported one non-blocking Starlette/httpx deprecation warning. This CI result does not replace a fresh local run or manual document verification.
- No real-world accuracy percentage, false-safe rate, load-test result or security certification is claimed.

See the detailed [verification log](docs/verification-log.md) for observed results and pending checks. Five synthetic JSON cases are available in the [synthetic invoice test pack](docs/synthetic-invoice-test-pack.md); these test business-rule handling, not OCR accuracy. The [demo run sheet](docs/demo-run-sheet.md) describes a 3–5 minute recording.

## Known limits

- OCR is header-only and layout-sensitive. Line items and due dates are not extracted from PDFs/images.
- OCR engine scores are not calibrated probabilities and do not prove that a field is correct.
- No supplier-master, purchase-order, goods-received-note, tax, budget, bank-account or payment-system integration.
- Duplicate history is local to one SQLite database and is not a shared council ledger.
- No authentication, role-based access, multi-user controls, CSRF protection, formal audit trail, encryption/key management, retention/deletion workflow or malware scanning.
- The local development server is not an internet-facing deployment.
- File allowlists, signatures and size limits are only basic safeguards. They do not make untrusted PDFs or images safe.

OWASP recommends layered file-upload controls including extension allowlists, content validation, size limits, generated filenames, access control and malware scanning where available: [OWASP File Upload Cheat Sheet](https://cheatsheetseries.owasp.org/cheatsheets/File_Upload_Cheat_Sheet.html). This prototype does not implement the full set.

## What I'd do next with more time

1. Build a manually labelled benchmark of diverse clear, skewed, low-resolution and multi-page invoices.
2. Add field-level extraction with bounding-box evidence and human correction.
3. Extract line items and support locale-aware decimal and tax rules.
4. Integrate supplier master, PO and goods receipt data from authoritative council systems.
5. Add authentication, roles, audit trail, retention controls, malware scanning, sandboxed processing and security review.
6. Measure field accuracy, exact-document accuracy, false-safe rate, review rate and performance under an agreed test plan.

## How I used AI tools

ChatGPT assisted with planning, code scaffolding, test ideas, documentation and review of the challenge requirements. OCR is performed by Tesseract and validation rules are deterministic Python code. No generative AI model decides whether an invoice is genuine or whether payment should be made. I reviewed the generated changes and remain responsible for the submitted code.

## Demo: 3–5 minute screen recording

**Recording not yet published.** Follow [the demo run sheet](docs/demo-run-sheet.md), record with synthetic documents only, and add the video link here before submission.
