#!/usr/bin/env bash
# Build skripsi utuh: markdown -> pandoc (isi bab) -> assemble.py (rakit ke dalam template FTI UKDW).
# Sitasi [@kunci] -> citeproc APA 6 (English, sama dengan Mendeley Cite "English (US)") -> mendeley.lua membungkusnya jadi field Mendeley Cite,
# daftar pustaka disusun otomatis dari artikel/referensi/referensi.json (sumber yang sama dengan artikel).
# Jalankan dari mana saja:  bash skripsi/draft/build.sh
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p ../build
APA=http://www.zotero.org/styles/apa-6th-edition
pandoc $(ls bab*.md | sort) 90_daftar_pustaka.md \
  --reference-doc="../Template Skripsi Baru.docx" --resource-path=. \
  --citeproc --bibliography=../artikel/referensi/referensi.json --csl=../artikel/referensi/apa-6th-edition.csl -M lang=en-US \
  --lua-filter=../artikel/mendeley.lua -M "Mendeley Document_1=True" \
  -M "Mendeley Citation Style_1=$APA" -M "Mendeley Recent Style Id 0_1=$APA" \
  -M "Mendeley Recent Style Name 0_1=American Psychological Association 6th edition" \
  -o ../build/_body.docx
python3 assemble.py
