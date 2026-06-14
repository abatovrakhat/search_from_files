#!/usr/bin/env python3
import sqlite3
import csv
from pathlib import Path

def main():
    base = Path(__file__).resolve().parents[1]
    csv_path = base / "out" / "crawl.csv"
    db_path = base / "out" / "fti.sqlite"

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    # Обычная таблица
    cur.execute("""
    CREATE TABLE IF NOT EXISTS documents (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        rel_path TEXT,
        filename TEXT,
        ext TEXT,
        sha256 TEXT,
        content TEXT
    )
    """)

    # FTS таблица
    cur.execute("""
    CREATE VIRTUAL TABLE IF NOT EXISTS documents_fts
    USING fts5(content, filename, rel_path)
    """)

    with csv_path.open("r", encoding="utf-8") as f:
        reader = csv.DictReader(f)
        for row in reader:
            cur.execute(
                "INSERT INTO documents(rel_path, filename, ext, sha256, content) VALUES (?, ?, ?, ?, ?)",
                (row["rel_path"], row["filename"], row["ext"], row["sha256"], row["content"])
            )
            cur.execute(
                "INSERT INTO documents_fts(content, filename, rel_path) VALUES (?, ?, ?)",
                (row["content"], row["filename"], row["rel_path"])
            )

    conn.commit()
    conn.close()

    print(f"[OK] SQLite DB created at {db_path}")

if __name__ == "__main__":
    main()
