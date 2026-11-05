#!/usr/bin/env python3
"""Rapikan docx skripsi atau artikel Sinkron setelah Mendeley Cite melakukan Refresh.

Mendeley Cite menulis ulang Daftar Pustaka dengan format bawaannya (spasi 1,5, tanpa jarak antarentri,
indentasi gantung 480). Skrip ini mengembalikan gaya Pustaka template (spasi 1, jarak 12 pt, gantung
1,27 cm, rata kiri) tanpa menyentuh content control Mendeley, sehingga dokumen tetap bisa di-Refresh.
Artikel Sinkron (tanpa gaya Pustaka) dikembalikan ke format referensi sinkron_docx.py: TNR 10 pt hitam,
jarak sesudah 7,5 pt, gantung 300, rata kanan-kiri.

    python3 skripsi/draft/rapikan_mendeley.py <masuk.docx> <keluar.docx>
"""
import re, sys, zipfile

src, dst = sys.argv[1], sys.argv[2]
assert src != dst, 'tulis ke file baru, jangan menimpa file yang sedang dibuka di Word'
zi = zipfile.ZipFile(src)
doc = zi.read('word/document.xml').decode('utf-8')
styles = zi.read('word/styles.xml').decode('utf-8')
skripsi = 'w:styleId="Pustaka"' in styles

m = re.search(r'<w:sdt>(?:(?!<w:sdt>).)*?<w:tag w:val="MENDELEY_BIBLIOGRAPHY"/>.*?</w:sdt>', doc, re.S)
assert m, 'Daftar Pustaka Mendeley (MENDELEY_BIBLIOGRAPHY) tidak ditemukan'
bib = m.group(0)
# pPr tiap entri diganti gaya Pustaka; run (isi dan miring) dibiarkan apa adanya
PPR = ('<w:pPr><w:pStyle w:val="Pustaka"/></w:pPr>' if skripsi else   # artikel: sama dengan kind 'ref' di sinkron_docx.py
       '<w:pPr><w:spacing w:before="0" w:after="150" w:line="240" w:lineRule="auto"/><w:ind w:left="300" w:hanging="300"/><w:jc w:val="both"/></w:pPr>')
fixed, n = re.subn(r'<w:pPr>.*?</w:pPr>', PPR, bib, flags=re.S)
if not skripsi:   # run artikel: 10 pt, hitam, tanpa garis bawah (urutan elemen rPr mengikuti skema OOXML)
    ORDER = 'rStyle rFonts b bCs i iCs caps smallCaps strike noProof vanish color spacing sz szCs highlight u vertAlign rtl lang'.split()
    SET = {'color': '<w:color w:val="000000"/>', 'sz': '<w:sz w:val="20"/>', 'szCs': '<w:szCs w:val="20"/>', 'u': '<w:u w:val="none"/>'}
    def run(m):
        el = {x.group(1) or x.group(2): x.group(0) for x in re.finditer(r'<w:(\w+)(?:\s[^>]*)?/>|<w:(\w+)(?:\s[^>]*)?>.*?</w:\2>', m.group(2) or '')}
        el.update(SET)
        return m.group(1) + '<w:rPr>' + ''.join(el[k] for k in sorted(el, key=lambda k: ORDER.index(k) if k in ORDER else 99)) + '</w:rPr>' + m.group(3)
    fixed = re.sub(r'(<w:r(?:\s[^>]*)?>)(?:<w:rPr>(.*?)</w:rPr>)?(.*?</w:r>)', run, fixed, flags=re.S)
# citeproc-js (mesin Mendeley) tidak mengenali halaman "9:1-9:25" (LIPIcs) sebagai rentang -> "p."; APA 6: "pp. 9:1–9:25"
fixed = re.sub(r'\(p\. (\d+:\d+)-(\d+:\d+)\)', r'(pp. \1–\2)', fixed)
doc = doc[:m.start()] + fixed + doc[m.end():]

with zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED) as zo:
    for it in zi.infolist():
        data = doc.encode('utf-8') if it.filename == 'word/document.xml' else zi.read(it.filename)
        zo.writestr(it.filename, data)
print(f'{n} entri Daftar Pustaka dirapikan -> {dst}')
