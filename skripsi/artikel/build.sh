#!/usr/bin/env bash
# Draf artikel Sinkron: markdown -> docx (pandoc) -> dibangun di atas Template_Sinkron.docx (sinkron_docx.py): format template dan artikel terbit Sinkron, TNR 10 pt.
# Jalankan: bash skripsi/artikel/build.sh [en|id]   -> skripsi/artikel/build/sinkron_draft_<en|id>.docx (default: keduanya)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
APA=http://www.zotero.org/styles/apa-6th-edition   # gaya sitasi wajib Sinkron: APA 6th
# file impor Mendeley (Import > BibTeX) dari metadata yang sama dengan sitasi; judul dikunci {{..}} agar
# sentence case APA tidak diubah, field file menunjuk PDF di referensi/
python3 - <<'PY' > referensi/mendeley_import.bib
import json, os, re
T = {'article-journal': 'article', 'paper-conference': 'inproceedings', 'chapter': 'incollection', 'report': 'techreport', 'webpage': 'misc'}
txt = lambda s: re.sub(r'<[^>]+>', '', s).replace('&', r'\&')
names = lambda ns: ' and '.join('{%s}' % n['literal'] if 'literal' in n else f"{n['family']}, {n['given']}" for n in ns)
for it in json.load(open('referensi/referensi.json', encoding='utf-8')):
    f = {'author': names(it['author']), 'editor': names(it.get('editor', [])), 'title': '{%s}' % txt(it['title']),
         ('journal' if it['type'] == 'article-journal' else 'booktitle'): '{%s}' % txt(it.get('container-title', '')),
         'volume': it.get('volume'), 'number': it.get('issue') or it.get('number'), 'type': it.get('genre'),
         'pages': it.get('page'), 'year': it['issued']['date-parts'][0][0], 'publisher': it.get('publisher'),
         # halaman web: tanggal perubahan terakhir halaman (catatan bimbingan 5)
         'month': (it['issued']['date-parts'][0][1:2] or [None])[0], 'day': (it['issued']['date-parts'][0][2:3] or [None])[0],
         'address': it.get('publisher-place'), 'doi': it.get('DOI'), 'url': it.get('URL'),
         'urldate': '-'.join('%02d' % p for p in it['accessed']['date-parts'][0]) if 'accessed' in it else None,
         'abstract': txt(it.get('abstract', '')), 'keywords': it.get('keyword'), 'issn': it.get('ISSN'), 'isbn': it.get('ISBN'),
         'pmid': it.get('PMID'), 'language': it.get('language'),
         'eprint': (re.findall(r'arXiv:\s*(\S+)', it.get('note', '')) or [None])[0],
         'archivePrefix': 'arXiv' if 'arXiv:' in it.get('note', '') else None,
         'file': f":{os.getcwd()}/referensi/{it['id']}.pdf:pdf"}
    print(f"@{T[it['type']]}{{{it['id']},\n" + ',\n'.join(f'  {k} = {{{v}}}' for k, v in f.items() if v not in (None, '', '{}')) + '\n}\n')
PY
for L in ${@:-en id}; do
# sitasi [@kunci] -> citeproc APA 6 -> mendeley.lua membungkusnya jadi field Mendeley; metadata dari referensi/referensi.json
pandoc sinkron_draft_$L.md --resource-path=.:../draft --citeproc --bibliography=referensi/referensi.json \
  --csl=referensi/apa-6th-edition.csl --lua-filter=mendeley.lua -M "Mendeley Document_1=True" \
  -M "Mendeley Citation Style_1=$APA" -M "Mendeley Recent Style Id 0_1=$APA" \
  -M "Mendeley Recent Style Name 0_1=American Psychological Association 6th edition" -o build/_raw.docx
# bangun di atas paket Template_Sinkron.docx (style, header/footer, margin, formulir checklist) -> sinkron_docx.py
python3 sinkron_docx.py build/_raw.docx build/sinkron_draft_$L.docx
rm -f build/_raw.docx
done
