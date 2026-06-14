#!/usr/bin/env python3
from __future__ import annotations
import csv, io, hashlib, zipfile
from pathlib import Path
from docx import Document
from openpyxl import load_workbook
from pypdf import PdfReader

def sha256_bytes(b: bytes) -> str:
    h = hashlib.sha256(); h.update(b); return h.hexdigest()

def extract_docx(b: bytes) -> str:
    doc = Document(io.BytesIO(b))
    return "\n".join([p.text for p in doc.paragraphs if p.text])

def extract_xlsx(b: bytes) -> str:
    wb = load_workbook(io.BytesIO(b), data_only=True, read_only=True)
    out = []
    for ws in wb.worksheets:
        for row in ws.iter_rows(values_only=True):
            vals = ["" if v is None else str(v) for v in row]
            if any(x.strip() for x in vals):
                out.append("\t".join(vals))
    return "\n".join(out)

def extract_pdf(b: bytes) -> str:
    r = PdfReader(io.BytesIO(b))
    return "\n".join([(p.extract_text() or "") for p in r.pages]).strip()

def parse_by_ext(ext: str, b: bytes) -> str:
    ext = ext.lower()
    if ext == ".docx": return extract_docx(b)
    if ext == ".xlsx": return extract_xlsx(b)
    if ext == ".pdf":  return extract_pdf(b)
    return ""

def main():
    base = Path(__file__).resolve().parents[1]
    storage = base/"storage"
    out_csv = base/"out"/"crawl.csv"
    out_csv.parent.mkdir(parents=True, exist_ok=True)

    rows = []

    for p in storage.rglob("*"):
        if not p.is_file():
            continue

        ext = p.suffix.lower()

        # zip: читаем файлы внутри
        if ext == ".zip":
            with zipfile.ZipFile(p) as z:
                for info in z.infolist():
                    inner_ext = Path(info.filename).suffix.lower()
                    if inner_ext not in (".docx",".xlsx",".pdf"):
                        continue
                    data = z.read(info.filename)
                    text = parse_by_ext(inner_ext, data)
                    rows.append([f"{p.relative_to(storage)}::{info.filename}", Path(info.filename).name, inner_ext, sha256_bytes(data), text])
            continue

        # обычные файлы
        if ext in (".docx",".xlsx",".pdf"):
            data = p.read_bytes()
            text = parse_by_ext(ext, data)
            rows.append([str(p.relative_to(storage)), p.name, ext, sha256_bytes(data), text])

    with out_csv.open("w", newline="", encoding="utf-8") as f:
        w = csv.writer(f)
        w.writerow(["rel_path","filename","ext","sha256","content"])
        w.writerows(rows)

    print(f"[OK] Wrote {len(rows)} rows to {out_csv}")

if __name__ == "__main__":
    main()
