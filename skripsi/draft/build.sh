#!/usr/bin/env bash
# Build draf skripsi (markdown) -> .docx dengan gaya template resmi FTI UKDW.
# Jalankan dari folder skripsi/draft:  bash build.sh
set -euo pipefail
cd "$(dirname "$0")"

mkdir -p ../build
# urutan bab: semua file bab*.md terurut nama, ditutup daftar pustaka
pandoc 00_kata_pengantar.md 00_intisari_abstract.md $(ls bab*.md 2>/dev/null | sort) 90_daftar_pustaka.md \
  --reference-doc="../Template Skripsi Baru.docx" \
  --resource-path=. \
  -o ../build/skripsi_draft.docx
echo "OK -> skripsi/build/skripsi_draft.docx"
