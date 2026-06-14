#!/usr/bin/env python3
from __future__ import annotations

import random
import shutil
import zipfile
from pathlib import Path

from docx import Document
from openpyxl import Workbook

from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


def rand_text(seed: int) -> str:
    random.seed(seed)
    words = [
        "инвестиции", "клиент", "транзакция", "портфель", "доходность",
        "риски", "акции", "облигации", "валюта", "аналитика", "данные",
    ]
    s = []
    for _ in range(6):
        s.append((" ".join(random.choice(words) for _ in range(random.randint(6, 12)))).capitalize() + ".")
    s.append(f"Уникальный_маркер_{seed:03d}.")
    return " ".join(s)


def make_docx(p: Path, t: str) -> None:
    d = Document()
    d.add_heading("Тестовый документ", 1)
    d.add_paragraph(t)
    d.save(p)


def make_xlsx(p: Path, seed: int) -> None:
    wb = Workbook()
    ws = wb.active
    ws.append(["metric", "value", "note"])
    random.seed(seed)
    for _ in range(10):
        ws.append(
            [
                random.choice(["revenue", "risk", "aum"]),
                round(random.random() * 1000, 2),
                f"Уникальный_маркер_{seed:03d}",
            ]
        )
    wb.save(p)


def make_pdf(p: Path, t: str) -> None:
    base = Path(__file__).resolve().parents[1]
    font_path = base / "assets" / "fonts" / "Arial.ttf"

    if not font_path.exists():
        raise FileNotFoundError(
            f"Font not found: {font_path}\n"
            f"Copy a Cyrillic TTF to assets/fonts/Arial.ttf (or change the path in code)."
        )

    # Регистрируем шрифт с кириллицей
    pdfmetrics.registerFont(TTFont("Arial", str(font_path)))

    # Создаём PDF и ставим шрифт
    c = canvas.Canvas(str(p), pagesize=A4)
    w, h = A4
    y = h - 60
    c.setFont("Arial", 12)

    # Пишем текст построчно
    for line in t.split(". "):
        line = line.strip()
        if not line:
            continue
        c.drawString(50, y, line)
        y -= 16
        if y < 60:
            c.showPage()
            c.setFont("Arial", 12)
            y = h - 60

    c.save()


def main() -> None:
    base = Path(__file__).resolve().parents[1]
    storage = base / "storage"
    if storage.exists():
        shutil.rmtree(storage)
    (storage / "docs").mkdir(parents=True)

    for i in range(1, 4):
        t = rand_text(i)
        make_docx(storage / "docs" / f"doc_{i}.docx", t)
        make_xlsx(storage / "docs" / f"sheet_{i}.xlsx", i)
        make_pdf(storage / "docs" / f"pdf_{i}.pdf", t)

    zip_path = storage / "archive.zip"
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as z:
        z.write(storage / "docs" / "doc_1.docx", arcname="doc_1.docx")
        z.write(storage / "docs" / "pdf_2.pdf", arcname="pdf_2.pdf")

    print(f"[OK] Generated storage at {storage}")


if __name__ == "__main__":
    main()
