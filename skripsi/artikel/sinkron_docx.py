# Docx pandoc -> naskah Sinkron yang dibangun DI ATAS paket Template_Sinkron.docx.
# Style, settings (compat Word 2013+), font, tema, header/footer, ukuran & margin halaman diambil utuh dari template;
# formulir "Authors Submission Checklist" template disalin ke depan naskah dan kolom Authors Claim diisi.
# Isi artikel diberi format langsung (direct formatting) seperti template: TNR 10 pt (default template), judul 24 pt,
# heading = Heading1 template (tebal, rata tengah), paragraf justify inden 360 tanpa spasi antarparagraf; isi tabel 9 pt.
# Bila template dan semua artikel terbit Sinkron (Vol 10 No 4, Okt 2026) konsisten berbeda, ikut artikel terbit:
# nama penulis tebal, email hitam, keterangan gambar/tabel rata tengah, daftar pustaka 10 pt.
# usage: python3 sinkron_docx.py build/_raw.docx build/sinkron_draft_en.docx
import re, sys, zipfile

RAW, OUT = sys.argv[1], sys.argv[2]
TW = 9070                       # lebar teks: A4 11906 - margin 1418*2 (twips)
EMU = int(TW * 635 * 0.85)      # gambar maks 85% lebar teks
HMAX = 2_520_000                # tinggi gambar maks 7 cm (EMU)

# kolom "Authors Claim & Comment"; (teks, terpenuhi). Butir yang belum terpenuhi diberi highlight sesuai petunjuk template.
CLAIMS = {
    '1.1': ('OK', 1), '1.2': ('OK', 1), '1.3': ('OK', 1), '1.4': ('OK', 1),
    '2.1': ('OK', 1), '2.2': ('OK', 1), '2.3': ('OK', 1),
    '2.4': ('Affiliation in 1 line; no full address line, as in published SinkrOn articles', 0),
    '2.5': ('OK', 1), '2.6': ('OK', 1),
    '3.1': ('OK', 1), '3.2': ('OK', 1), '3.3': ('OK', 1), '3.4': ('OK', 1), '3.5': ('OK', 1), '3.6': ('OK', 1), '3.7': ('OK', 1),
    '4.1': ('OK', 1), '4.2': ('OK', 1), '4.3': ('OK', 1), '4.4': ('OK', 1), '4.5': ('OK', 1), '5.1': ('OK', 1),
    '6.1': ('OK', 1), '6.2': ('OK', 1), '6.3': ('OK', 1), '6.4': ('OK', 1), '7.1': ('OK', 1), '7.2': ('OK', 1),
    '8.1': ('OK', 1), '8.2': ('OK', 1), '8.3': ('OK', 1), '9.1': ('OK', 1), '10.1': ('OK', 1),
    '11.1': ('OK', 1), '11.2': ('OK', 1), '11.3': ('OK', 1), '11.4': ('OK', 1),
    '12.1': ('OK', 1), '12.2': ('OK', 1), '12.3': ('OK', 1), '12.4': ('OK', 1), '12.5': ('OK', 1), '12.6': ('OK', 1),
    # bagian Languages memakai nomor 12.1/12.2 lagi (salah nomor di template)
    'L12.1': ('Not yet checked with a grammar checker', 0), 'L12.2': ('Not yet checked with a grammar checker', 0),
}
if len(sys.argv) > 3: CLAIMS['1.4'] = (sys.argv[3], 0)   # alasan jumlah halaman bila > 12

T, P = zipfile.ZipFile('Template_Sinkron.docx'), zipfile.ZipFile(RAW)
tdoc, pdoc = T.read('word/document.xml').decode(), P.read('word/document.xml').decode()
text = lambda s: ''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>', s))

# ---------- pPr / rPr ----------
def ppr(style=None, keep=False, tabs=(), before=0, after=0, ind='w:firstLine="0"', jc='both', rpr='', newpage=False):
    t = ''.join(f'<w:tab w:val="{v}" w:leader="none" w:pos="{p}"/>' for v, p in tabs)
    return ('<w:pPr>' + (f'<w:pStyle w:val="{style}"/>' if style else '') + ('<w:keepNext/>' if keep else '') + ('<w:pageBreakBefore/>' if newpage else '')
            + (f'<w:tabs>{t}</w:tabs>' if t else '') + f'<w:spacing w:before="{before}" w:after="{after}" w:line="240" w:lineRule="auto"/>'
            + f'<w:ind {ind}/>' + (f'<w:jc w:val="{jc}"/>' if jc else '') + (f'<w:rPr>{rpr}</w:rPr>' if rpr else '') + '</w:pPr>')

def set_ppr(p, new):
    p = re.sub(r'<w:pPr>.*?</w:pPr>|<w:pPr ?/>', '', p, count=1, flags=re.S)
    return re.sub(r'^<w:p(\s[^>]*)?>', lambda m: m.group(0) + new, p, count=1)

ORDER = 'rStyle rFonts b bCs i iCs caps smallCaps strike noProof vanish color spacing sz szCs highlight u vertAlign rtl lang'.split()
def set_rpr(p, **kv):   # kv: tag=xml|None untuk setiap run w:r (bukan m:r)
    def fix(m):
        head, rp, rest = m.group(1), m.group(2) or '', m.group(3)
        els = re.findall(r'<w:(\w+)(?:\s[^>]*)?/>|<w:(\w+)(?:\s[^>]*)?>.*?</w:\2>', rp)
        parts = dict((a or b, x.group(0)) for (a, b), x in zip(els, re.finditer(r'<w:(\w+)(?:\s[^>]*)?/>|<w:(\w+)(?:\s[^>]*)?>.*?</w:\2>', rp)))
        for k, v in kv.items():
            parts.pop(k, None)
            if v: parts[k] = v
        new = ''.join(parts[k] for k in sorted(parts, key=lambda k: ORDER.index(k) if k in ORDER else 99))
        return head + (f'<w:rPr>{new}</w:rPr>' if new else '') + rest
    return re.sub(r'(<w:r(?:\s[^>]*)?>)(?:<w:rPr>(.*?)</w:rPr>)?(.*?</w:r>)', fix, p, flags=re.S)

BOLD, NOBOLD = '<w:b/>', '<w:b w:val="0"/>'
BLACK = '<w:color w:val="000000"/>'

# ---------- persamaan: (n) di sisi kanan halaman, rumus di tengah ----------
NUM = re.compile(r'(?:<m:r>(?:<m:rPr>(?:(?!</m:rPr>).)*</m:rPr>)?<m:t>[\s\u2000-\u200b]*</m:t></m:r>)*'
                 r'<m:r>(?:<m:rPr>(?:(?!</m:rPr>).)*</m:rPr>)?<m:t>\(</m:t></m:r><m:r>(?:<m:rPr>(?:(?!</m:rPr>).)*</m:rPr>)?<m:t>(\d+)</m:t></m:r>'
                 r'<m:r>(?:<m:rPr>(?:(?!</m:rPr>).)*</m:rPr>)?<m:t>\)</m:t></m:r>$', re.S)
def equation(p):
    om = re.search(r'<m:oMath>(.*)</m:oMath>', p, re.S).group(1)
    m = NUM.search(om); n = m.group(1); om = om[:m.start()]
    return ('<w:p>' + ppr(tabs=(('center', TW // 2), ('right', TW)), before=120, after=120, jc='left')
            + f'<w:r><w:tab/></w:r><m:oMath>{om}</m:oMath><w:r><w:tab/><w:t>({n})</w:t></w:r></w:p>')

# ---------- tabel: hanya garis horizontal (atas, bawah kepala, bawah), tidak terpotong antarhalaman ----------
def table(t):
    old = re.search(r'<w:tblPr>(.*?)</w:tblPr>', t, re.S).group(1)
    tw = re.search(r'<w:tblW [^>]*/>', old); look = re.search(r'<w:tblLook [^>]*/>', old)
    line = lambda side, sz: f'<w:{side} w:val="single" w:sz="{sz}" w:space="0" w:color="000000"/>'
    nil = lambda side: f'<w:{side} w:val="nil"/>'
    # lebar tabel dan kolom mengikuti isi (autofit); lebar sel bawaan pandoc dibuang agar judul kolom tidak terpecah
    t = re.sub(r'<w:tcW [^>]*/>', '', t)
    tp = ('<w:tblPr><w:tblW w:w="0" w:type="auto"/><w:jc w:val="center"/>'
          + '<w:tblBorders>' + line('top', 8) + nil('left') + line('bottom', 8) + nil('right') + nil('insideH') + nil('insideV') + '</w:tblBorders>'
          + (look.group(0) if look else '') + '</w:tblPr>')
    t = t.replace(f'<w:tblPr>{old}</w:tblPr>', tp, 1)
    rows = re.split(r'(<w:tr(?:\s[^>]*)?>.*?</w:tr>)', t, flags=re.S)
    idx = [i for i, r in enumerate(rows) if r.startswith('<w:tr')]
    for n, i in enumerate(idx):
        r = rows[i]
        cells = []
        for c in re.split(r'(<w:tc>.*?</w:tc>)', r, flags=re.S):
            if c.startswith('<w:tc>'):
                if n == 0:   # kepala tabel: tebal + garis bawah
                    bd = '<w:tcBorders>' + line('bottom', 4) + '</w:tcBorders>'
                    c = re.sub(r'<w:tcPr>(.*?)</w:tcPr>', lambda m: '<w:tcPr>' + re.sub(r'<w:tcBorders>.*?</w:tcBorders>', '', m.group(1)) + bd + '</w:tcPr>', c, count=1, flags=re.S) \
                        if '<w:tcPr>' in c else c.replace('<w:tc>', f'<w:tc><w:tcPr>{bd}</w:tcPr>', 1)
                def cellp(m):
                    jc = re.search(r'<w:jc w:val="(\w+)"/>', m.group(0))
                    q = set_ppr(m.group(0), ppr(keep=n < len(idx) - 1, ind='w:firstLine="0"', jc=jc.group(1) if jc else 'left'))
                    return set_rpr(q, b=BOLD, color=BLACK) if n == 0 else set_rpr(q, color=BLACK)   # tebal di badan tabel (mis. nilai terpilih) dipertahankan
                c = re.sub(r'<w:p(?:\s[^>]*)?>.*?</w:p>', cellp, c, flags=re.S)
            cells.append(c)
        rows[i] = ''.join(cells)
    # semua tabel 9 pt (seragam): tabel 10 kolom tidak muat di 10 pt; sebagian artikel terbit Sinkron juga memakai 9 pt
    return widths(set_rpr(''.join(rows), sz='<w:sz w:val="18"/>', szCs='<w:szCs w:val="18"/>'), 0.9)

PAD = 200   # padding sel: margin kiri+kanan 72+72 twips + cadangan
def wlen(s, bold):   # perkiraan lebar teks TNR 10 pt (twips): huruf kapital lebih lebar, tanda baca lebih sempit
    w = sum(145 if ch.isupper() else 60 if ch in '.,:;()-/ ' else 103 for ch in s)
    return int(w * (1.12 if bold else 1.0))
def widths(t, scale=1.0):
    """Lebar kolom dihitung dari isi: selebar teks terpanjang bila muat, minimal selebar kata terpanjang bila tidak.
    Baris subjudul (hanya sel pertama berisi, tebal) dibentangkan ke semua kolom."""
    rows = re.findall(r'<w:tr(?:\s[^>]*)?>.*?</w:tr>', t, re.S)
    cells = [re.findall(r'<w:tc>.*?</w:tc>', r, re.S) for r in rows]
    ncol = max(len(c) for c in cells)
    def clen(c):   # teks sel + isi rumus
        return text(c).strip() + ''.join(re.findall(r'<m:t>([^<]*)</m:t>', c))
    nat, mn = [0] * ncol, [0] * ncol
    for i, (r, cs) in enumerate(zip(rows, cells)):
        if len(cs) == ncol and text(cs[0]).strip() and not any(text(c).strip() for c in cs[1:]) and re.search(r'<w:b ?/>', cs[0]):
            continue   # baris subjudul
        for j, c in enumerate(cs):
            bold = bool(re.search(r'<w:b ?/>', c))
            s_ = clen(c)
            if i > 0: nat[j] = max(nat[j], int(wlen(s_, bold) * scale) + PAD)   # kepala tabel boleh turun baris, isi sel jangan
            mn[j] = max(mn[j], int(max([wlen(x, bold) for x in s_.split()] or [0]) * scale) + PAD)
    nat = [max(n, m) for n, m in zip(nat, mn)]
    if sum(nat) <= TW: w = nat
    else:
        extra, span = TW - sum(mn), sum(n - m for n, m in zip(nat, mn)) or 1
        w = [m + int(max(extra, 0) * (n - m) / span) for n, m in zip(nat, mn)]
        if sum(w) > TW: w = [int(x * TW / sum(w)) for x in w]
    def tcw(c, wd, span=None):   # sisipkan lebar (dan bentang) sel
        add = f'<w:tcW w:w="{wd}" w:type="dxa"/>' + (f'<w:gridSpan w:val="{span}"/>' if span else '')
        return c.replace('<w:tcPr>', '<w:tcPr>' + add, 1) if '<w:tcPr>' in c else c.replace('<w:tc>', f'<w:tc><w:tcPr>{add}</w:tcPr>', 1)
    def fixrow(r):   # disusun ulang menurut posisi sel (sel kosong yang identik tidak boleh tertukar)
        seg = re.split(r'(<w:tc>.*?</w:tc>)', r, flags=re.S)
        pos = [i for i, x in enumerate(seg) if x.startswith('<w:tc>')]
        cs = [seg[i] for i in pos]
        if len(cs) == ncol and text(cs[0]).strip() and not any(text(c).strip() for c in cs[1:]) and re.search(r'<w:b ?/>', cs[0]):
            seg[pos[0]] = tcw(cs[0], sum(w), ncol)
            for i in pos[1:]: seg[i] = ''
        else:
            for j, i in enumerate(pos): seg[i] = tcw(seg[i], w[j])
        return ''.join(seg)
    t = re.sub(r'<w:tr(?:\s[^>]*)?>.*?</w:tr>', lambda m: fixrow(m.group(0)), t, flags=re.S)
    t = re.sub(r'<w:tblGrid>.*?</w:tblGrid>', '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{x}"/>' for x in w) + '</w:tblGrid>', t, count=1, flags=re.S)
    return t.replace('<w:tblW w:w="0" w:type="auto"/>', f'<w:tblW w:w="{sum(w)}" w:type="dxa"/>', 1).replace('</w:tblBorders>', '</w:tblBorders><w:tblLayout w:type="fixed"/><w:tblCellMar><w:left w:w="72" w:type="dxa"/><w:right w:w="72" w:type="dxa"/></w:tblCellMar>', 1)

# ---------- isi artikel ----------
b0, b1 = pdoc.index('<w:body>') + 8, pdoc.rindex('<w:sectPr')
body = re.sub(r'r:(id|embed)="(rId\d+)"', r'r:\1="P\2"', pdoc[b0:b1])
body = re.sub(r'<w:bookmark(?:Start|End) [^>]*/>', '', body)   # bookmark navigasi pandoc: tidak dipakai, Id bisa bentrok dengan template
def shrink(m):
    cx, cy = int(m.group(1)), int(m.group(2))
    if cx > EMU: cy = int(cy * EMU / cx); cx = EMU
    if cy > HMAX: cx = int(cx * HMAX / cy); cy = HMAX
    return f'cx="{cx}" cy="{cy}"'
body = re.sub(r'cx="(\d+)" cy="(\d+)"', shrink, body)

out, front, prev = [], None, ''
BLOCK = r'<w:tbl>.*?</w:tbl>|<w:p(?:\s[^>]*)?>.*?</w:p>|<w:p ?/>'
assert not re.sub(BLOCK, '', body, flags=re.S).strip(), 'ada elemen badan yang tidak ditangani'
for tok in re.finditer(BLOCK, body, re.S):
    p = tok.group(0)
    if p.startswith('<w:p') and p.endswith('/>'): out.append(p); continue
    if p.startswith('<w:tbl>'):
        out.append(table(p)); prev = 'tbl'; continue
    st = (re.search(r'<w:pStyle w:val="([^"]+)"', p) or [None, ''])[1]
    t = text(p).strip()
    p = re.sub(r'<w:rStyle w:val="Hyperlink"\s*/>', '', p)
    kind = 'body'
    if st == 'Title': kind, front = 'title', 0
    elif front is not None and front < 4 and not re.match(r'(Abstract|Abstrak):', t): kind = 'front'
    elif re.match(r'(Abstract|Abstrak):', t): kind, front = 'abstract', 99
    elif re.match(r'(Keywords|Kata kunci):', t): kind = 'keywords'
    elif st.startswith('Heading'): kind = 'heading'
    elif st == 'CaptionedFigure': kind = 'figure'
    elif st == 'ImageCaption': kind = 'figcap'
    elif st == 'Bibliography': kind = 'ref'
    elif '<m:oMathPara' in p: kind = 'eq'
    elif re.match(r'(Table|Tabel) \d+\. ', t): kind = 'tabcap'
    else:
        runs = [r for r in re.findall(r'<w:r(?:\s[^>]*)?>.*?</w:r>', p, re.S) if '<w:t' in r]
        if runs and len(t) < 80 and all('<w:b/>' in r or '<w:b />' in r for r in runs) and not t.endswith('.'): kind = 'sub'

    if kind == 'title':
        p = set_rpr(set_ppr(p, ppr(jc='center', newpage=True)), b=NOBOLD, color=BLACK, sz='<w:sz w:val="48"/>', szCs='<w:szCs w:val="48"/>')
    elif kind == 'front':   # penulis, afiliasi, email, Submitted (spasi satu baris sebelum penulis dan Submitted)
        p = set_rpr(set_ppr(p, ppr(before=240 if front in (0, 3) else 0, jc='center')), color=BLACK); front += 1
    elif kind in ('abstract', 'keywords'):
        p = set_rpr(set_ppr(p, ppr(before=240, ind='w:left="1276" w:right="1085" w:firstLine="0"')), color=BLACK)
    elif kind == 'heading':   # seperti INTRODUCTION di template: Heading1 + tebal, tanpa small caps; baris kosong sebelumnya
        p = set_rpr(set_ppr(p, '<w:pPr><w:pStyle w:val="Heading1"/><w:tabs><w:tab w:val="left" w:leader="none" w:pos="216"/></w:tabs>'
                            '<w:spacing w:before="240" w:after="0" w:lineRule="auto"/><w:rPr><w:b/><w:smallCaps w:val="0"/></w:rPr></w:pPr>'),
                    b=BOLD, smallCaps='<w:smallCaps w:val="0"/>', color=BLACK, sz=None, szCs=None)
    elif kind == 'sub':      # subjudul seperti "Figure"/"Table"/"Equations" di template: tebal, rata kiri, tanpa inden
        p = set_rpr(set_ppr(p, ppr(keep=True, tabs=(('left', 288),), before=240)), color=BLACK)
    elif kind == 'figure':
        p = set_ppr(p, ppr(keep=True, before=240, jc='center'))
    elif kind == 'figcap':
        p = set_rpr(set_ppr(p, ppr(after=240, jc='center')), i='<w:i w:val="0"/>', iCs='<w:iCs w:val="0"/>', color=BLACK)
    elif kind == 'tabcap':
        p = set_rpr(set_ppr(p, ppr(keep=True, before=240, jc='center')), color=BLACK)
    elif kind == 'eq':
        p = equation(p)
    elif kind == 'ref':
        p = set_rpr(set_ppr(p, ppr(after=150, ind='w:left="300" w:hanging="300"')), color=BLACK, u='<w:u w:val="none"/>',
                    sz='<w:sz w:val="20"/>', szCs='<w:szCs w:val="20"/>')
    else:                    # paragraf badan; "where ..." setelah rumus tanpa inden; jarak satu baris setelah tabel
        ind = 'w:firstLine="0"' if prev == 'eq' and re.match(r'(where|dengan)\b', t) else 'w:firstLine="360"'
        p = set_rpr(set_ppr(p, ppr(before=240 if prev == 'tbl' else 0, ind=ind)), color=BLACK)
    out.append(p); prev = kind
body = ''.join(out)
assert not re.search(r'<w:(footnoteReference|commentReference)', body)

# ---------- formulir template + isi checklist ----------
tb0 = tdoc.index('<w:body>') + 8
# formulir sampai tabel terakhirnya; 6 paragraf kosong bergaya Title (36 pt) + page break sesudahnya dibuang karena
# meluber jadi satu halaman kosong. Judul artikel diberi pageBreakBefore.
form = tdoc[tb0:tdoc.rindex('</w:tbl>', 0, tdoc.index('w:type="page"')) + 8]
seen, used_keys = set(), set()
def claim_row(m):
    r = m.group(0); cells = re.findall(r'<w:tc>.*?</w:tc>', r, re.S)
    if len(cells) < 3: return r
    k = text(cells[0]).strip()
    if not re.fullmatch(r'\d+\.\d+', k): return r
    key = 'L' + k if k in seen else k; seen.add(k); used_keys.add(key)
    val, ok = CLAIMS[key]
    rp = '<w:rPr><w:color w:val="000000"/>' + ('' if ok else '<w:highlight w:val="yellow"/>') + '</w:rPr>'
    cp = re.sub(r'(<w:tc>(?:<w:tcPr>.*?</w:tcPr>)?).*(</w:tc>)', lambda x: x.group(1) + '<w:p><w:pPr><w:spacing w:before="0" w:after="0"/><w:jc w:val="center"/></w:pPr>'
                f'<w:r>{rp}<w:t xml:space="preserve">{val}</w:t></w:r></w:p>' + x.group(2), cells[2], count=1, flags=re.S)
    return r.replace(cells[2], cp, 1)
first = re.search(r'<w:tbl>.*?</w:tbl>', form, re.S)
form = form[:first.start()] + re.sub(r'<w:tr(?:\s[^>]*)?>.*?</w:tr>', claim_row, first.group(0), flags=re.S) + form[first.end():]
assert used_keys == set(CLAIMS), set(CLAIMS) - used_keys

sect = re.search(r'<w:sectPr>.*?</w:sectPr>', tdoc, re.S).group(0)   # A4, margin, header/footer, nomor halaman mulai 1
doc = tdoc[:tb0] + form + body + sect + '</w:body></w:document>'

# ---------- relasi: template + gambar/tautan pandoc (Id diberi awalan P) ----------
prels = P.read('word/_rels/document.xml.rels').decode()
extra = ''.join(m.group(0).replace(f'Id="{m.group(1)}"', f'Id="P{m.group(1)}"')
                for m in re.finditer(r'<Relationship [^>]*Id="(rId\d+)"[^>]*/>', prels) if '/image"' in m.group(0) or '/hyperlink"' in m.group(0))
used = set(re.findall(r'r:(?:id|embed)="(P?rId\d+)"', body))
assert used <= set(re.findall(r'Id="(P?rId\d+)"', extra)), used - set(re.findall(r'Id="(P?rId\d+)"', extra))
rels = T.read('word/_rels/document.xml.rels').decode().replace('</Relationships>', extra + '</Relationships>')
ct = T.read('[Content_Types].xml').decode().replace('</Types>', '<Override PartName="/docProps/custom.xml" ContentType="application/vnd.openxmlformats-officedocument.custom-properties+xml"/></Types>')
R = 'http://schemas.openxmlformats.org'
top = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="{R}/package/2006/relationships">'
       f'<Relationship Id="rId1" Type="{R}/package/2006/relationships/metadata/core-properties" Target="docProps/core.xml"/>'
       f'<Relationship Id="rId2" Type="{R}/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
       f'<Relationship Id="rId3" Type="{R}/officeDocument/2006/relationships/custom-properties" Target="docProps/custom.xml"/></Relationships>')

z = zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED)
for it in T.infolist():
    n = it.filename
    data = {'word/document.xml': doc, 'word/_rels/document.xml.rels': rels, '[Content_Types].xml': ct, '_rels/.rels': top}.get(n)
    if n == 'docProps/core.xml': data = P.read(n).decode()
    if n == 'word/styles.xml':   # style tabel template (Table1..6, a, a0) tanpa w:name: saat Word menyimpan, rujukan tblStyle ke situ
        # dibuang -> margin sel 15 jadi 108 dan kolom nomor formulir checklist pecah ("1 . 1"); beri nama = styleId
        data = re.sub(r'(<w:style [^>]*w:styleId="([^"]+)"[^>]*>)(?!<w:name )', r'\1<w:name w:val="Sinkron \2"/>', T.read(n).decode())
    z.writestr(n, data if data is not None else T.read(n))
z.writestr('docProps/custom.xml', P.read('docProps/custom.xml'))   # properti Mendeley (gaya APA 6th)
for n in P.namelist():
    if n.startswith('word/media/'): z.writestr(n, P.read(n))
z.close()
print('OK ->', OUT)
