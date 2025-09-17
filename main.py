from fastapi import FastAPI, UploadFile, File
import pdfplumber
import io
import re

app = FastAPI(title="GSP Certificate Extractor")

# ---- Regex patterns (based on your PDF sample) ----
GSP_PATTERNS = {
    "exporter": r"ABC.*?(?=\n)",
    "consignee": r"Global.*?(?=\nBy Sea|By Air)",
    "transport": r"By\s+.*?(?=\n)",
    "reference_no_1": r"\b\d{10}\b",        # 10-digit number
    "reference_no_2": r"\b\d{15}\b",        # 15-digit number
    "origin_criterion": r"\(Wholly.*?\)",   # Wholly obtained
    "item_number": r"\b\d+\s+(?=\d+\s+Cartons)",
    "marks_packages": r"marked\s+“(.+?)”",
    "description_goods": r"Cartons containing.*?(?=\d+\s*Kgs)",
    "gross_weight": r"(\d+\s*Kgs)",
    "invoice_no": r"Invoice\s*No:\s*([A-Za-z0-9\/]+)",
    "invoice_date": r"dated\s*(\d{2}\.\d{2}\.\d{4})"
}

def extract_gsp_data(pdf_bytes: bytes):
    extracted = {}
    text = ""
    with pdfplumber.open(io.BytesIO(pdf_bytes)) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text() or ""
            text += page_text + "\n"

    for key, pattern in GSP_PATTERNS.items():
        match = re.search(pattern, text, re.DOTALL | re.IGNORECASE)
        extracted[key] = match.group(1) if match and match.lastindex else (match.group(0) if match else None)

    return extracted

@app.post("/extract-gsp")
async def extract_gsp(file: UploadFile = File(...)):
    pdf_bytes = await file.read()
    data = extract_gsp_data(pdf_bytes)
    return {"extracted_data": data}
