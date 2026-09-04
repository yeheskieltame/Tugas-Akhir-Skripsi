#!/usr/bin/env bash
# Build skripsi utuh: markdown -> pandoc (isi bab) -> assemble.py (rakit ke dalam template FTI UKDW).
# Jalankan dari mana saja:  bash skripsi/draft/build.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../build
pandoc $(ls bab*.md | sort) 90_daftar_pustaka.md \
  --reference-doc="../Template Skripsi Baru.docx" --resource-path=. \
  -o ../build/_body.docx
python3 assemble.py
