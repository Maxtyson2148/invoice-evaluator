# Questions & Assumptions

This note records the questions I would ask the council and the temporary assumptions used for this prototype. The challenge brief says to continue where answers are unavailable, rather than block the build.

| Question for the council | Temporary assumption in this prototype | Why it matters |
|---|---|---|
| Which finance / ERP system receives invoices? | No integration; this is a standalone review aid. | Prevents accidental posting or payment. |
| What invoice fields are mandatory by policy? | Supplier, invoice number, invoice date and total are critical; line items, subtotal and tax are required for a complete reconciliation. | Rules vary by jurisdiction and contract. |
| How are purchase orders and goods receipts checked? | Clerk must check them outside this tool. | An invoice can be arithmetically correct but goods may not have been received. |
| What is the authoritative supplier master and bank-change process? | Clerk checks supplier and bank details in an independently trusted system. | Invoice text cannot establish supplier legitimacy or bank ownership. |
| What duplicate rules and lookback period apply? | Local prototype flags repeated supplier + invoice number in its SQLite history. | Similar numbers, credit notes and resubmissions need policy-aware handling. |
| Which currencies, tax rules, languages and formats are in scope? | Demo uses simple decimal arithmetic and English labelled fields; currency is displayed but not converted. | Tax and locale conventions affect parsing and arithmetic. |
| What access controls, audit records and retention periods are required? | No real confidential data; local demo only, no accounts or formal audit trail. | Public-sector financial documents require approved controls. |
| What are the hosting and data-residency constraints? | OCR runs locally; no public deployment of real invoices. | Avoids sending confidential documents to unapproved services. |
| Who can approve, reject or escalate? | The app never approves; authorized council staff make the decision in the official finance system. | Segregation of duties and delegated authority. |

## Assumptions carried into the prototype

- PDFs and common raster images are the source formats; JSON exists only for repeatable demo/testing.
- OCR extracts only clearly labelled header values. It does not reliably parse tables, line items or due dates.
- A missing or ambiguous critical value must be reviewed, never guessed.
- Deterministic arithmetic checks are explainable but do not prove authenticity.
- Duplicate detection is a warning, not an automatic rejection.
- Low business risk means only that implemented rules did not trigger. It is not an approval recommendation.
- Extraction reliability and business risk are separate assessments.
- No generative AI model makes invoice or payment decisions.

## Decisions needed before any pilot

The council must define the invoice schema, tax and rounding rules, duplicate matching policy, supplier/PO/receipt integrations, approval workflow, access model, audit and retention requirements, threat model, benchmark dataset and acceptable false-safe rate.
