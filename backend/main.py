
import io
import unicodedata

import pymupdf
from docx import Document
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from openpyxl import load_workbook
from pydantic import BaseModel

from db import get_conn
from search import find_relevant_chunks

app = FastAPI(title="Document Q&A")

# Allow the Angular app (localhost:4200) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    documentId: int
    prompt: str


# Characters that PDF extraction can produce incorrectly, mapped to their correct text
REPLACEMENTS = {
    "\u019f": "ti",   # Ɵ, the "ti" ligature
    "\ufb01": "fi",   # ﬁ, the "fi" ligature
    "\ufb02": "fl",   # ﬂ, the "fl" ligature
}


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for bad, good in REPLACEMENTS.items():
        text = text.replace(bad, good)
    return text


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()

    if name.endswith(".pdf"):
        doc = pymupdf.open(stream=data, filetype="pdf")
        text = "\n\n".join(page.get_text() for page in doc)

    elif name.endswith(".docx"):
        document = Document(io.BytesIO(data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        text = "\n".join(parts)

    elif name.endswith(".xlsx"):
        workbook = load_workbook(io.BytesIO(data), read_only=True, data_only=True)
        lines = []
        for sheet in workbook.worksheets:
            lines.append(f"Sheet: {sheet.title}")
            for row in sheet.iter_rows(values_only=True):
                values = [str(v) for v in row if v is not None]
                if values:
                    lines.append(" | ".join(values))
        text = "\n".join(lines)

    else:
        text = data.decode("utf-8", errors="ignore")

    return clean_text(text)


@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...)):
    data = await file.read()

    try:
        text = extract_text(file.filename, data)
    except Exception:
        raise HTTPException(status_code=400, detail="Could not read this file. Check that it is not corrupted.")

    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in this file.")

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Documents (FileName, Content) OUTPUT INSERTED.Id VALUES (?, ?)",
        file.filename, text,
    )
    doc_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return {"id": doc_id, "fileName": file.filename}


@app.get("/api/documents")
def list_documents():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT Id, FileName, UploadedAt FROM Documents ORDER BY UploadedAt DESC")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "fileName": r[1], "uploadedAt": str(r[2])} for r in rows]


@app.post("/api/query")
def query_document(req: QueryRequest):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT Content FROM Documents WHERE Id = ?", req.documentId)
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Document not found.")

    answers = find_relevant_chunks(row[0], req.prompt)
    return {"answers": answers}

""" import io
import unicodedata
import pymupdf 
from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
#from pypdf import PdfReader
from docx import Document
from db import get_conn
from search import find_relevant_chunks

app = FastAPI(title="Document Q&A")

# Allow the Angular app (localhost:4200) to call this API
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:4200"],
    allow_methods=["*"],
    allow_headers=["*"],
)


class QueryRequest(BaseModel):
    documentId: int
    prompt: str


# Characters that pypdf extracts incorrectly, mapped to their correct text
REPLACEMENTS = {
    "\u019f": "ti",   # Ɵ, the "ti" ligature
    "\ufb01": "fi",   # ﬁ, the "fi" ligature
    "\ufb02": "fl",   # ﬂ, the "fl" ligature
}


def clean_text(text: str) -> str:
    text = unicodedata.normalize("NFKC", text)
    for bad, good in REPLACEMENTS.items():
        text = text.replace(bad, good)
    return text


def extract_text(filename: str, data: bytes) -> str:
    name = filename.lower()
    if name.endswith(".pdf"):
        doc = pymupdf.open(stream=data, filetype="pdf")
        text = "\n\n".join(page.get_text() for page in doc)
    elif name.endswith(".docx"):
        document = Document(io.BytesIO(data))
        parts = [p.text for p in document.paragraphs]
        for table in document.tables:
            for row in table.rows:
                parts.append(" | ".join(cell.text for cell in row.cells))
        text = "\n".join(parts)
    else:
        text = data.decode("utf-8", errors="ignore")
    return clean_text(text)

@app.post("/api/documents")
async def upload_document(file: UploadFile = File(...)):
    data = await file.read()
    text = extract_text(file.filename, data)
    if not text.strip():
        raise HTTPException(status_code=400, detail="No readable text found in this file.")

    conn = get_conn()
    cur = conn.cursor()
    cur.execute(
        "INSERT INTO Documents (FileName, Content) OUTPUT INSERTED.Id VALUES (?, ?)",
        file.filename, text,
    )
    doc_id = cur.fetchone()[0]
    conn.commit()
    conn.close()
    return {"id": doc_id, "fileName": file.filename}


@app.get("/api/documents")
def list_documents():
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT Id, FileName, UploadedAt FROM Documents ORDER BY UploadedAt DESC")
    rows = cur.fetchall()
    conn.close()
    return [{"id": r[0], "fileName": r[1], "uploadedAt": str(r[2])} for r in rows]


@app.post("/api/query")
def query_document(req: QueryRequest):
    conn = get_conn()
    cur = conn.cursor()
    cur.execute("SELECT Content FROM Documents WHERE Id = ?", req.documentId)
    row = cur.fetchone()
    conn.close()

    if not row:
        raise HTTPException(status_code=404, detail="Document not found.")

    answers = find_relevant_chunks(row[0], req.prompt)
    return {"answers": answers} """