#!/usr/bin/env bash
set -euo pipefail

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt

python src/generate_storage.py
python src/crawl.py
python src/load_to_sqlite.py

echo
echo "Try search:"
echo "python src/search_demo.py 'Уникальный_маркер_002'"
