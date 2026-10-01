#!/usr/bin/env bash
# Draf artikel Sinkron: markdown -> docx (pandoc) -> rapikan ke layout Sinkron (A4, margin template, TNR 10 pt seperti artikel terbit, tabel 9 pt).
# Jalankan: bash skripsi/artikel/build.sh [en|id]   -> skripsi/artikel/build/sinkron_draft_<en|id>.docx (default: keduanya)
set -euo pipefail
cd "$(dirname "$0")"; mkdir -p build
for L in ${@:-en id}; do
pandoc sinkron_draft_$L.md --resource-path=.:../draft -o build/_raw.docx
L=$L python3 - <<'PY'
import re, zipfile, shutil, os
src, dst = 'build/_raw.docx', f"build/sinkron_draft_{os.environ['L']}.docx"
zin = zipfile.ZipFile(src); zout = zipfile.ZipFile(dst, 'w', zipfile.ZIP_DEFLATED)
TW = 9070          # lebar teks A4 - margin template Sinkron (twips)
HMAX = 2_520_000  # 7 cm dalam EMU
EMU = int(TW * 635 * 0.85)   # 1 twip = 635 EMU; gambar maks 85% lebar teks
for item in zin.infolist():
    data = zin.read(item.filename)
    if item.filename == 'word/document.xml':
        x = data.decode()
        x = re.sub(r'<w:pgSz [^>]*/>', '<w:pgSz w:w="11906" w:h="16838" w:orient="portrait"/>', x)
        x = re.sub(r'<w:pgMar [^>]*/>', '<w:pgMar w:top="1701" w:right="1418" w:bottom="1560" w:left="1418" w:header="567" w:footer="284" w:gutter="0"/>', x)
        def shrink(m):   # gambar lebih lebar dari teks -> skala ke lebar teks
            cx, cy = int(m.group(1)), int(m.group(2))
            if cx > EMU: cy = int(cy * EMU / cx); cx = EMU
            if cy > HMAX: cx = int(cx * HMAX / cy); cy = HMAX   # ponytail: tinggi maks 7 cm agar muat 12 halaman
            return f'cx="{cx}" cy="{cy}"'
        x = re.sub(r'cx="(\d+)" cy="(\d+)"', shrink, x)
        # judul tabel (paragraf yang diawali 'Table N.'/'Tabel N.') selalu satu halaman dengan tabelnya
        def keep(m):
            p = m.group(0)
            t = ''.join(re.findall(r'<w:t[^>]*>([^<]*)</w:t>', p))
            subjudul = len(t) < 80 and re.search(r'<w:b ?/>', p) and t.strip() and not re.search(r'[.:]$', t.strip())
            if (re.match(r'(Table|Tabel) \d+\.', t) or subjudul) and '<w:keepNext' not in p:
                p = p.replace('<w:pPr>', '<w:pPr><w:keepNext/>', 1) if '<w:pPr>' in p else p.replace('<w:p>', '<w:p><w:pPr><w:keepNext/></w:pPr>', 1)
            return p
        x = ''.join(seg if seg.startswith('<w:tbl>') else re.sub(r'<w:p[ >].*?</w:p>', keep, seg, flags=re.S)
                    for seg in re.split(r'(<w:tbl>.*?</w:tbl>)', x, flags=re.S))   # sel tabel tidak dikunci
        data = x.encode()
    elif item.filename == 'word/styles.xml':
        x = data.decode()
        x = re.sub(r'<w:rPrDefault>.*?</w:rPrDefault>',
                   '<w:rPrDefault><w:rPr><w:rFonts w:ascii="Times New Roman" w:hAnsi="Times New Roman" w:cs="Times New Roman" w:eastAsia="Times New Roman"/><w:sz w:val="20"/><w:szCs w:val="20"/><w:lang w:val="en-US"/></w:rPr></w:rPrDefault>', x, flags=re.S)
        x = re.sub(r'<w:pPrDefault>.*?</w:pPrDefault>', '<w:pPrDefault><w:pPr><w:spacing w:after="120" w:line="240" w:lineRule="auto"/><w:jc w:val="both"/></w:pPr></w:pPrDefault>', x, flags=re.S)
        x = re.sub(r'(<w:style [^>]*w:styleId="(?:Heading1|Heading2|Title)"[^>]*>.*?<w:rPr>)(.*?)(</w:rPr>)',
                   lambda m: m.group(1) + re.sub(r'<w:rFonts[^>]*/>|<w:color[^>]*/>', '', m.group(2)) + m.group(3), x, flags=re.S)
        x = re.sub(r'(<w:style [^>]*w:styleId="Compact"[^>]*>)(.*?)(</w:style>)',
                   lambda m: m.group(1) + re.sub(r'<w:rPr>.*?</w:rPr>', '', m.group(2), flags=re.S).replace('</w:pPr>', '<w:jc w:val="left"/></w:pPr><w:rPr><w:sz w:val="18"/><w:szCs w:val="18"/></w:rPr>', 1) + m.group(3), x, flags=re.S)
        data = x.encode()
    zout.writestr(item, data)
zout.close()
print('OK ->', dst)
PY
rm -f build/_raw.docx
done
