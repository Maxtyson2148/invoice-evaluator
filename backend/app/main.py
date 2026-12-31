from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import HTMLResponse
from .extraction import extract_invoice
from .evaluator import evaluate

app = FastAPI(title="Invoice Evaluator", version="0.1.0")

@app.get("/", response_class=HTMLResponse)
def home():
    return '''<!doctype html><html><head><meta charset="utf-8"><title>Invoice Evaluator</title>
    <style>body{font:16px system-ui;max-width:850px;margin:50px auto;padding:0 20px;color:#18212f}
    .panel{border:1px solid #d8dee8;border-radius:12px;padding:24px}button{padding:10px 16px;background:#18212f;color:white;border:0;border-radius:7px}
    pre{white-space:pre-wrap;background:#f3f5f8;padding:16px;border-radius:8px}small{color:#596579}</style></head>
    <body><h1>Invoice Evaluator</h1><p>Upload an invoice to extract fields and run validation checks.</p>
    <div class="panel"><form id="f"><input type="file" id="file" accept=".json,.pdf,.png,.jpg,.jpeg" required>
    <button>Evaluate invoice</button></form><pre id="result">Results will appear here.</pre>
    <small>Prototype only. Low risk is not proof of authenticity or payment approval.</small></div>
    <script>document.getElementById('f').onsubmit=async e=>{e.preventDefault();let d=new FormData();
    d.append('file',document.getElementById('file').files[0]);let r=await fetch('/evaluate',{method:'POST',body:d});
    document.getElementById('result').textContent=JSON.stringify(await r.json(),null,2);};</script></body></html>'''

@app.post("/evaluate")
async def evaluate_upload(file: UploadFile = File(...)):
    try:
        invoice = extract_invoice(file.filename or "invoice", await file.read())
        return {"invoice": invoice.model_dump(mode="json"), "evaluation": evaluate(invoice), "extraction_note": "PDF/image OCR runs locally. Field mapping is conservative and incomplete; verify every field against the original. Line items are not yet extracted and require manual review."}
    except NotImplementedError as exc:
        raise HTTPException(status_code=501, detail=str(exc))
    except ValueError as exc:
        raise HTTPException(status_code=400, detail=str(exc))
