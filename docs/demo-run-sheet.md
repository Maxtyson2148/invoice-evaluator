# 3–5 minute demo run sheet

Record the screen with synthetic invoices only. Keep the original invoice visible beside the app where possible.

## 0:00–0:30 — Problem and scope
Explain that the council retypes many invoices and a duplicate was paid. This prototype is a triage aid, not a payment system.

## 0:30–1:15 — Clean structured example
Upload `backend/sample_invoice.json`. Show the extracted header fields, line-item table, arithmetic checks and LOW business-risk label. Explain that JSON extraction is NOT_ASSESSED because it is not evidence from the original document. Even this result does not authorize payment.

## 1:15–2:15 — OCR example
Upload the synthetic scan you already tested. Show the supplier, invoice number, date and total that OCR found. Point out missing line items, subtotal and tax and explain why the tool requires review. Show the source evidence and OCR engine score, noting it is not a probability of correctness.

## 2:15–3:00 — Exception handling
Show an arithmetic mismatch or duplicate test. Explain that a duplicate is a possible match, not an automatic rejection, because credit notes and resubmissions exist.

## 3:00–4:00 — Human controls and limitations
Explain the independent checks a clerk still performs: supplier master, bank details, purchase order, goods receipt, tax and budget authority. Explain that the app never approves or pays.

## 4:00–5:00 — Engineering and next steps
Show automated test results and the verification log. State the limits honestly: header-only OCR, no production security controls, no ERP integration and no measured accuracy benchmark.

## Recording checklist

- Use synthetic/anonymized documents only.
- Show the app at a readable browser zoom.
- Keep the upload and result visible; avoid long terminal setup.
- Do not claim deployment, OCR accuracy, load testing or security certification unless independently verified.
- Target 3–5 minutes.
