#!/usr/bin/env python3
import sqlite3
import sys
from pathlib import Path

def main():
    if len(sys.argv) < 2:
        print("Usage: python src/search_demo.py 'query'")
        return

    query = sys.argv[1]

    base = Path(__file__).resolve().parents[1]
    db_path = base / "out" / "fti.sqlite"

    if not db_path.exists():
        print("Database not found. Run load_to_sqlite.py first.")
        return

    conn = sqlite3.connect(db_path)
    cur = conn.cursor()

    cur.execute("""
        SELECT filename, rel_path
        FROM documents_fts
        WHERE documents_fts MATCH ?
    """, (query,))

    rows = cur.fetchall()

    if not rows:
        print("No results.")
    else:
        for filename, rel_path in rows:
            print(f"Found in: {filename} ({rel_path})")

    conn.close()

if __name__ == "__main__":
    main()
