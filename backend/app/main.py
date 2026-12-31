from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from .extraction import extract_invoice_with_report, MAX_UPLOAD_BYTES
from .evaluator import evaluate

app = FastAPI(title="Invoice Evaluator", version="0.2.0")

PAGE = r"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Invoice Review Desk</title>
<style>
:root{font-family:Inter,ui-sans-serif,system-ui,sans-serif;color:#172235;background:#f4f6fa}
*{box-sizing:border-box}body{margin:0}.top{background:#14243a;color:#fff;padding:22px max(24px,calc((100% - 1180px)/2))}
.top small{color:#c5d0df}.wrap{max-width:1180px;margin:30px auto;padding:0 22px}
h1{font-size:25px;margin:0 0 5px}.top p{margin:0;color:#d6dfeb}.intro{display:flex;justify-content:space-between;gap:20px;align-items:end;margin-bottom:22px}
.grid{display:grid;grid-template-columns:minmax(280px,360px) 1fr;gap:20px;align-items:start}
.card{background:white;border:1px solid #dfe5ee;border-radius:14px;padding:22px;box-shadow:0 3px 12px #14243a0a}
h2{font-size:17px;margin:0 0 14px}.muted{color:#64748b;font-size:13px;line-height:1.5}
.drop{border:1.5px dashed #aab8ca;border-radius:11px;padding:22px;text-align:center;background:#f9fbfd}
input[type=file]{max-width:100%;margin:12px 0}button{background:#1d4ed8;color:white;border:0;border-radius:9px;padding:12px 16px;font-weight:650;cursor:pointer;width:100%}
button:disabled{opacity:.55;cursor:wait}.hint{font-size:12px;color:#64748b;margin-top:12px}
.notice{padding:13px;border-radius:10px;background:#eff6ff;color:#1e40af;font-size:13px;line-height:1.5;margin-top:16px}
.empty{color:#64748b;text-align:center;padding:60px 20px}.hidden{display:none}
.risk{display:inline-block;border-radius:999px;padding:6px 11px;font-weight:750;font-size:12px;letter-spacing:.03em}
.HIGH{background:#fee2e2;color:#991b1b}.MEDIUM{background:#fef3c7;color:#92400e}.LOW{background:#dcfce7;color:#166534}
.summary{display:flex;justify-content:space-between;align-items:center;gap:12px;margin-bottom:16px}
.fields{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:10px}
.field{border:1px solid #e3e8f0;border-radius:10px;padding:12px;min-width:0}.field label{display:block;color:#64748b;font-size:12px;margin-bottom:5px}
.field strong{font-size:15px;overflow-wrap:anywhere}.section{margin-top:22px}.issue{padding:12px;border-left:4px solid #d97706;background:#fffbeb;border-radius:7px;margin:9px 0;font-size:13px;line-height:1.5}
.issue.high{border-color:#dc2626;background:#fff5f5}.pass{padding:9px 0;color:#166534;font-size:13px}
table{width:100%;border-collapse:collapse;font-size:13px}td,th{text-align:left;padding:9px;border-bottom:1px solid #e5eaf1;vertical-align:top}th{color:#64748b;font-weight:600}
details{margin-top:15px}summary{cursor:pointer;color:#1d4ed8;font-weight:600;font-size:13px}
pre{white-space:pre-wrap;overflow-wrap:anywhere;background:#f5f7fa;padding:12px;border-radius:8px;font-size:12px}
.footer{margin:20px 0;color:#64748b;font-size:12px;line-height:1.6}
@media(max-width:760px){.grid{grid-template-columns:1fr}.fields{grid-template-columns:1fr}.intro{display:block}}
</style></head>
<body><header class="top"><h1>Invoice Review Desk</h1><p>Supplier invoice triage for human review</p></header>
<main class="wrap"><div class="intro"><div><h2>Review an invoice</h2><div class="muted">Upload a PDF, image or structured demo file. Check every extracted value against the original.</div></div></div>
<div class="grid"><section class="card"><h2>1. Upload document</h2><form id="form"><div class="drop"><strong>Select invoice file</strong><br><input id="file" type="file" accept=".pdf,.png,.jpg,.jpeg,.json" required><div class="muted">PDF, PNG, JPG or JSON · Maximum 10 MB</div></div><button id="submit" type="submit">Extract and review</button></form>
<div class="notice"><strong>Privacy note</strong><br>OCR runs locally on this server. This prototype does not intentionally send invoice contents to an external AI service. Do not use real confidential invoices until access control, secure hosting, retention and audit requirements are approved.</div>
<div class="footer">This tool never approves or pays an invoice. A low result only means the programmed checks did not find a problem.</div></section>
<section class="card" aria-live="polite"><div id="empty" class="empty">Your review will appear here after upload.</div><div id="result" class="hidden"></div></section></div></main>
<script>
const form=document.getElementById('form'),file=document.getElementById('file'),submit=document.getElementById('submit');
const empty=document.getElementById('empty'),result=document.getElementById('result');
function el(tag,cls,text){const n=document.createElement(tag);if(cls)n.className=cls;if(text!==undefined)n.textContent=text;return n}
function field(label,value){const box=el('div','field');box.append(el('label','',label),el('strong','',value===null||value===''?'Not extracted':String(value)));return box}
function render(data){
 empty.classList.add('hidden');result.classList.remove('hidden');result.replaceChildren();
 const ev=data.evaluation,inv=data.invoice;
 const head=el('div','summary');head.append(el('h2','','2. Review outcome'));
 head.append(el('span','risk '+ev.risk,ev.risk+' BUSINESS RISK'));result.append(head);
 result.append(el('p','muted',ev.decision==='MANUAL_REVIEW_REQUIRED'?'Human review required before any further processing.':'No programmed rule triggered. Human approval is still required.'));
 const fields=el('div','fields');
 [['Supplier',inv.vendor],['Invoice number',inv.invoice_number],['Invoice date',inv.invoice_date],['Due date',inv.due_date],['Currency',inv.currency],['Subtotal',inv.subtotal],['Tax',inv.tax],['Total',inv.total]].forEach(x=>fields.append(field(x[0],x[1])));
 result.append(fields);
 const lines=el('div','section');lines.append(el('h2','','3. Line items'));
 if(Array.isArray(inv.line_items)&&inv.line_items.length){
   const t=el('table'),hr=el('tr');['Description','Quantity','Unit price','Amount'].forEach(x=>hr.append(el('th','',x)));t.append(hr);
   inv.line_items.forEach(item=>{const tr=el('tr');[item.description,item.quantity,item.unit_price,item.amount].forEach(x=>tr.append(el('td','',x===null||x===undefined||x===''?'Not extracted':String(x))));t.append(tr)});
   lines.append(t);
 }else{
   lines.append(el('p','muted','No line items were extracted. Check every line in the source invoice manually.'));
 }
 result.append(lines);
 const issues=el('div','section');issues.append(el('h2','','4. Items requiring attention'));
 if(ev.issues.length){ev.issues.forEach(i=>issues.append(el('div','issue '+i.severity,i.code+': '+i.message)))}else{issues.append(el('div','pass','No programmed validation issue found.'))}
 result.append(issues);
 const ext=data.extraction_report;
 const ex=el('div','section');ex.append(el('h2','','Extraction reliability'));
 ex.append(el('span','risk '+(ext.extraction_risk==='NOT_ASSESSED'?'MEDIUM':ext.extraction_risk),ext.extraction_risk==='NOT_ASSESSED'?'NOT ASSESSED':ext.extraction_risk+' EXTRACTION RISK'));
 ex.append(el('p','muted',ext.risk_reason||''));
 if(ext.document_ocr_score!==undefined)ex.append(el('p','muted','Document OCR engine score: '+ext.document_ocr_score+' / 100. This is not a probability of correctness.'));
 const table=el('table'),thead=el('tr');['Field','Extraction status','Source evidence'].forEach(x=>thead.append(el('th','',x)));table.append(thead);
 Object.entries(ext.fields||{}).forEach(([name,v])=>{const tr=el('tr');tr.append(el('td','',name.replaceAll('_',' ')),el('td','',v.status),el('td','',v.evidence));table.append(tr)});
 ex.append(table);(ext.limitations||[]).forEach(x=>ex.append(el('p','muted','• '+x)));result.append(ex);
 if(ev.checks_passed.length){const checks=el('div','section');checks.append(el('h2','','Checks passed'));ev.checks_passed.forEach(x=>checks.append(el('div','pass','✓ '+x)));result.append(checks)}
 result.append(el('div','notice','Final clerk checks: verify the original document, supplier identity, purchase order, goods receipt, tax, budget code and approved bank details. Escalate any change or mismatch. This application does not decide payment legitimacy.'));
 const raw=el('details'),summary=el('summary','','Show technical response (for debugging)');raw.append(summary,el('pre','',JSON.stringify(data,null,2)));result.append(raw);
}
form.addEventListener('submit',async e=>{e.preventDefault();if(!file.files.length)return;submit.disabled=true;submit.textContent='Processing…';empty.classList.add('hidden');result.classList.remove('hidden');result.replaceChildren(el('p','muted','Reading document and running validation checks…'));
 try{const body=new FormData();body.append('file',file.files[0]);const response=await fetch('/evaluate',{method:'POST',body});const data=await response.json();if(!response.ok)throw new Error(data.detail||'Upload failed');render(data)}
 catch(err){result.replaceChildren(el('div','issue high','Could not evaluate invoice: '+err.message))}
 finally{submit.disabled=false;submit.textContent='Extract and review'}
});
</script></body></html>"""

@app.get("/", response_class=HTMLResponse)
def home():
    return PAGE


@app.post("/evaluate")
async def evaluate_upload(file: UploadFile = File(...)):
    filename = file.filename or ""
    try:
        content = await file.read(MAX_UPLOAD_BYTES + 1)
        if len(content) > MAX_UPLOAD_BYTES:
            raise HTTPException(status_code=413, detail="File too large. Maximum size is 10 MB.")
        invoice, extraction_report = extract_invoice_with_report(filename, content)
        evaluation = evaluate(invoice)
        return {
            "invoice": invoice.model_dump(mode="json"),
            "evaluation": evaluation,
            "extraction_report": extraction_report,
        }
    except HTTPException:
        raise
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc)) from exc
    finally:
        await file.close()
