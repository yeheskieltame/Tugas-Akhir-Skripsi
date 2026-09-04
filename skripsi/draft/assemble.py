#!/usr/bin/env python3
"""Rakit skripsi utuh: salinan Template Skripsi Baru.docx + isi bab dari pandoc.

Jalankan lewat build.sh. Hanya stdlib (zipfile + regex); tidak mengubah template asli.
Front matter (sampul s.d. abstract) dan lampiran diambil dari template lalu placeholder
diisi; BAB I-V + Daftar Pustaka disisipkan dari _body.docx hasil pandoc.
"""
import re, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
TPL = HERE / "../Template Skripsi Baru.docx"
BODY = HERE / "../build/_body.docx"
OUT = HERE / "../build/Skripsi_71220903.docx"

NAMA, NIM, TAHUN = "Yeheskiel Yunus Tame", "71220903", "2026"
SEMESTER, TA, TANGGAL = "Gasal", "2026/2027", "September 2026"
REPO = "https://github.com/yeheskieltame/Tugas-Akhir-Skripsi"

# ---------- util XML string ----------
def top_level(body_xml):
    """Pecah isi <w:body> menjadi elemen tingkat atas (p/tbl/sdt/sectPr) tanpa parser."""
    out, depth, start = [], 0, None
    for m in re.finditer(r'<(/?)(w:p|w:tbl|w:sdt|w:sectPr)(?=[ >/])([^>]*?)(/?)>', body_xml):
        closing, selfclose = m.group(1) == '/', m.group(4) == '/'
        if not closing and depth == 0:
            start = m.start()
        if selfclose:
            if depth == 0: out.append(body_xml[start:m.end()])
            continue
        depth += -1 if closing else 1
        if depth == 0:
            out.append(body_xml[start:m.end()])
    return out

def ptext(p):
    return ''.join(re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>|<w:(tab)/>', p) and
                   [t or '\t' for t, tab in re.findall(r'<w:t(?: [^>]*)?>([^<]*)</w:t>|<w:(tab)/>', p)])

def ppr(p):
    m = re.search(r'<w:pPr>.*?</w:pPr>', p, re.S); return m.group(0) if m else ''

def first_rpr(p):
    m = re.search(r'<w:r>(?:<w:rPr>.*?</w:rPr>)', p, re.S) or re.search(r'<w:r [^>]*>(?:<w:rPr>.*?</w:rPr>)', p, re.S)
    if not m: return ''
    r = re.search(r'<w:rPr>.*?</w:rPr>', m.group(0), re.S); return r.group(0) if r else ''

def run(text, rpr=''):
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'

def set_text(p, text):
    """Ganti seluruh isi paragraf dengan satu run, pertahankan pPr & rPr run pertama."""
    head = re.match(r'<w:p(?: [^>]*)?>', p).group(0)
    return head + ppr(p) + run(text, first_rpr(p)) + '</w:p>'

def append_text(p, text):
    return p[:-len('</w:p>')] + run(text, first_rpr(p)) + '</w:p>'

def md_inline(text):
    """Parafrase markdown inline minimal: **bold**, *italic*, "quotes" apa adanya."""
    out = []
    for tok in re.split(r'(\*\*[^*]+\*\*|\*[^*]+\*)', text):
        if tok.startswith('**'): out.append(run(tok[2:-2], '<w:rPr><w:b/></w:rPr>'))
        elif tok.startswith('*'): out.append(run(tok[1:-1], '<w:rPr><w:i/></w:rPr>'))
        elif tok: out.append(run(tok))
    return ''.join(out)

def para(text, pPr):
    return f'<w:p>{pPr}{md_inline(text)}</w:p>'

P_BODY = '<w:pPr><w:ind w:firstLine="720"/><w:jc w:val="both"/></w:pPr>'

def md_blocks(path):
    """Blok markdown sederhana: ('h', text) / ('p', text) / ('li', text)."""
    blocks, cur = [], []
    def flush():
        if cur:
            txt = ' '.join(s.strip() for s in cur)
            blocks.append(('li', re.sub(r'^\d+\.\s+', '', txt)) if re.match(r'^\d+\.\s', txt) else ('p', txt))
            cur.clear()
    for line in path.read_text(encoding='utf-8').splitlines():
        if line.startswith('<!--'): continue
        if line.startswith('#'):
            flush(); blocks.append(('h', line.lstrip('#').strip())); continue
        if not line.strip(): flush(); continue
        if re.match(r'^\d+\.\s', line): flush()
        cur.append(line)
    flush(); return blocks

# ---------- muat template & body ----------
ztpl = zipfile.ZipFile(TPL); zbody = zipfile.ZipFile(BODY)
doc = ztpl.read('word/document.xml').decode()
bdoc = zbody.read('word/document.xml').decode()
head_t, body_t, tail_t = re.match(r'(.*<w:body>)(.*)(</w:body>.*)', doc, re.S).groups()
els = top_level(body_t)
bels = [e for e in top_level(re.search(r'<w:body>(.*)</w:body>', bdoc, re.S).group(1)) if not e.startswith('<w:sectPr')]

# ---------- metadata dari draf ----------
intisari = (HERE / '00_intisari_abstract.md').read_text(encoding='utf-8')
def title_after(marker):
    seg = intisari.split(marker, 1)[1]
    return ' '.join(re.search(r'\*\*(.+?)\*\*', seg, re.S).group(1).split())
JUDUL_ID, JUDUL_EN = title_after('# INTISARI'), title_after('# ABSTRACT')
JUDUL_TC = 'Penerapan Model LSTM untuk Optimalisasi Strategi Yield Farming pada Decentralized Finance'

def abstract_parts(marker):
    seg = intisari.split(marker, 1)[1].split('\n# ')[0]
    blocks = [b for k, b in md_blocks_text(seg)]
    paras = [b for b in blocks if not b.startswith('**') and not re.match(r'^(Oleh|By):', b) and not re.match(r'^(Kata-kata kunci|Keywords)', b)]
    kw = next(b for b in blocks if re.match(r'^(Kata-kata kunci|Keywords)', b)).split(':', 1)[1].strip()
    return paras, kw

def md_blocks_text(text):
    tmp = HERE / '../build/_tmp.md'; tmp.write_text(text, encoding='utf-8'); return md_blocks(tmp)

INT_PARAS, INT_KW = abstract_parts('# INTISARI')
ABS_PARAS, ABS_KW = abstract_parts('# ABSTRACT')

NUM0 = '<w:numPr><w:ilvl w:val="0"/><w:numId w:val="0"/></w:numPr>'

def idx_text(pred, start=0):
    for i in range(start, len(els)):
        if els[i].startswith('<w:p') and pred(ptext(els[i]).strip()): return i
    raise LookupError(pred)

# ---------- 1. isi placeholder front matter ----------
exact = {
    'JUDUL TUGAS AKHIR': JUDUL_ID, 'JUDUL DALAM INGGRIS': JUDUL_EN,
    'NAMA LENGKAP': NAMA.upper(), 'NAMA LENGKAP MAHASISWA': NAMA.upper(),
    'NIM': NIM, 'TAHUN': TAHUN,
    'Oleh: NAMA LENGKAP / NIM': f'Oleh: {NAMA.upper()} / {NIM}',
    '(…Tulis NIM – Nama Lengkap…)': f'({NIM} – {NAMA})',
    'Yogyakarta, ----------------': f'Yogyakarta, {TANGGAL}',
    'Yogyakarta, ----------': f'Yogyakarta, {TANGGAL}',
    'Yogyakarta, --------------': f'Yogyakarta, {TANGGAL}',
    'Yogyakarta, _________________': f'Yogyakarta, {TANGGAL}',
}
label_append = {  # baris "Label<tab>: " → tambahkan nilai
    'Judul Tugas Akhir': JUDUL_TC, 'Nama Mahasiswa': NAMA, 'NIM': NIM, 'Nama': NAMA,
}
new = []
for e in els:
    if not e.startswith('<w:p'):
        new.append(e); continue
    t = ptext(e); s = t.strip()
    if s in exact:
        e = set_text(e, exact[s])
    elif re.match(r'^(Judul Tugas Akhir|Nama Mahasiswa|NIM|Nama)\t+: ?\t?$', t):
        lbl = re.match(r'^(\w[\w ]*)', t).group(1)
        if lbl == 'Judul Tugas Akhir':   # indent gantung agar baris lanjutan rapi di bawah judul
            e = re.sub(r'<w:ind [^>]*/>', '<w:ind w:left="2880" w:hanging="2160"/>', e)
            e = set_text(e, 'Judul Tugas Akhir').replace('</w:t></w:r></w:p>', '</w:t><w:tab/><w:t xml:space="preserve">: </w:t></w:r></w:p>')
            e = append_text(e, JUDUL_TC)  # ': ' sudah ada
        else:
            e = append_text(e, ' ' + label_append[lbl])
    elif s == 'Semester: Gasal / Genap' or t.replace('\t', '') == 'Semester: Gasal / Genap':
        e = e.replace('Gasal / Genap', SEMESTER)
    elif 'Tahun Akademik' in t and '20..' in t:
        e = e.replace('20../20…', TA)
    elif s == 'Silahkan diganti bagian ini, disesuaikan':
        continue
    new.append(e)
els = new
PBB_HEAD = {'DAFTAR ISI', 'DAFTAR TABEL', 'DAFTAR GAMBAR', 'INTISARI', 'ABSTRACT'}
# template mengisi sisa halaman setelah tiap TOC dengan paragraf kosong -> buang, ganti page break di judul berikutnya
i = 0
while i < len(els):
    if els[i].startswith('<w:sdt'):
        while i + 1 < len(els) and els[i + 1].startswith('<w:p') and not ptext(els[i + 1]).strip() and 'sectPr' not in els[i + 1]:
            del els[i + 1]
    i += 1
for i, e in enumerate(els):
    if e.startswith('<w:p') and '<w:pStyle w:val="Heading1"/>' in e:
        pbb = '<w:pageBreakBefore/>' if ptext(e).strip() in PBB_HEAD and 'w:type="page"' not in els[i - 1] else ''
        els[i] = e.replace('<w:pStyle w:val="Heading1"/>', '<w:pStyle w:val="Heading1"/>' + pbb + NUM0, 1)
# sampul & halaman judul: judul 3 baris (template 1 baris) -> buang 3 paragraf kosong tiap halaman agar tetap 1 halaman
def drop_empty_after(anchor_text, n, start=0):
    i = idx_text(lambda s: s == anchor_text, start)
    j = i + 1
    while n and j < len(els):
        if els[j].startswith('<w:p') and not ptext(els[j]).strip() and 'graphic' not in els[j] and 'sectPr' not in els[j]:
            del els[j]; n -= 1
        else: j += 1

# ---------- 2. kata pengantar, intisari, abstract ----------
_c = idx_text(lambda s: s == JUDUL_ID)
drop_empty_after(JUDUL_ID, 2); drop_empty_after('Tugas Akhir Skripsi', 1)
drop_empty_after(JUDUL_ID, 2, _c + 1); drop_empty_after('Tugas Akhir Skripsi', 1, _c + 1)

kp = md_blocks(HERE / '00_kata_pengantar.md')
i0 = idx_text(lambda s: s.startswith('Segala puji dan syukur'))
i1 = idx_text(lambda s: s.startswith('Laporan proposal/tugas akhir'))
li_ppr = ppr(els[idx_text(lambda s: s == 'Tuhan yang maha kasih,')])
kp_x = []
for kind, txt in kp:
    if kind == 'h' or re.match(r'^(Yogyakarta,|Penulis$)', txt): continue
    kp_x.append(para(txt, li_ppr if kind == 'li' else P_BODY))
els[i0:i1 + 1] = kp_x

def replace_abstract(start_pred, paras, kw, kw_label):
    a = idx_text(start_pred)
    b = a
    while not ptext(els[b]).strip().startswith(kw_label): b += 1
    p_ppr = '<w:pPr><w:spacing w:line="240" w:lineRule="auto" w:after="120"/><w:ind w:firstLine="720"/><w:jc w:val="both"/></w:pPr>'; kwp = els[b]
    kwp = re.sub(r'(<w:t xml:space="preserve">) ?: [^<]*(</w:t>)', rf'\1 : {escape(kw)}\2', kwp)
    sect = re.search(r'<w:sectPr>.*?</w:sectPr>', kwp, re.S); sect = sect.group(0) if sect else ''   # paragraf Keywords memuat section break
    kwp = re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:spacing w:line="240" w:lineRule="auto" w:before="120"/><w:ind w:firstLine="720"/><w:jc w:val="both"/>' + sect + '</w:pPr>', kwp, flags=re.S)
    els[a:b + 1] = [para(t, p_ppr) for t in paras] + [kwp]
    h = a - 1
    while not (els[h].startswith('<w:p') and '<w:pStyle w:val="Heading1"/>' in els[h]): h -= 1
    if not ptext(els[h + 1]).strip(): del els[h + 1]   # buang 1 paragraf kosong di bawah judul bagian

replace_abstract(lambda s: s.startswith('Tuliskan intisari'), INT_PARAS, INT_KW, 'Kata-kata kunci')
replace_abstract(lambda s: s.startswith('Abstract written in English'), ABS_PARAS, ABS_KW, 'Keywords')

# ---------- 3. konversi isi pandoc ----------
# 3a. relasi gambar
brels = zbody.read('word/_rels/document.xml.rels').decode()
trels = ztpl.read('word/_rels/document.xml.rels').decode()
media, relmap, add_rels = {}, {}, []
for rel in re.findall(r'<Relationship [^>]*/image"[^>]*>|<Relationship [^>]*/image" [^>]*>', brels):
    rid, tgt = re.search(r'Id="(rId\d+)"', rel).group(1), re.search(r'Target="(media/[^"]+)"', rel).group(1)
    if 'word/' + tgt not in zbody.namelist(): continue
    newid, newtgt = f'rIdB{rid[3:]}', f'media/body_{Path(tgt).name}'
    relmap[rid] = newid; media['word/' + newtgt] = zbody.read('word/' + tgt)
    add_rels.append(f'<Relationship Id="{newid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/image" Target="{newtgt}"/>')
trels = trels.replace('</Relationships>', ''.join(add_rels) + '</Relationships>')

def heading(level, text, page_break=False):
    if level == 1:
        return (f'<w:p><w:pPr><w:pStyle w:val="Heading1"/>{"<w:pageBreakBefore/>" if page_break else ""}'
                f'{NUM0}<w:ind w:left="0" w:firstLine="0"/></w:pPr>{run(text)}</w:p>')
    m = re.match(r'^(\d+(?:\.\d+)+)\s+(.*)$', text)
    num, title = (m.group(1), m.group(2)) if m else ('', text)
    rpr = '<w:rPr><w:rFonts w:asciiTheme="minorHAnsi" w:hAnsiTheme="minorHAnsi" w:cstheme="minorBidi"/><w:b/><w:sz w:val="24"/><w:szCs w:val="24"/></w:rPr>' if level == 3 else ''
    return (f'<w:p><w:pPr><w:pStyle w:val="Heading{level}"/><w:keepNext/>{NUM0}'
            f'<w:ind w:left="720" w:hanging="720"/></w:pPr>{run(num, rpr)}<w:r>{rpr}<w:tab/></w:r>{run(title, rpr)}</w:p>')

def eq_table(mathp, num):
    mathp = re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:spacing w:before="120" w:after="120"/></w:pPr>', mathp, flags=re.S)
    nb = ''.join(f'<w:{s} w:val="nil"/>' for s in ['top', 'left', 'bottom', 'right', 'insideH', 'insideV'])
    return (f'<w:tbl><w:tblPr><w:tblW w:w="7938" w:type="dxa"/><w:tblBorders>{nb}</w:tblBorders>'
            f'<w:tblLook w:val="0000"/></w:tblPr><w:tblGrid><w:gridCol w:w="6800"/><w:gridCol w:w="1138"/></w:tblGrid>'
            f'<w:tr><w:tc><w:tcPr><w:tcW w:w="6800" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>{mathp}</w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="1138" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:jc w:val="right"/></w:pPr>{run(num)}</w:p></w:tc></w:tr></w:tbl>')

def fix_table(t):
    t = t.replace('<w:tblStyle w:val="Table" />', '<w:tblStyle w:val="TableGrid" />')
    t = t.replace('<w:tblPr>', '<w:tblPr><w:jc w:val="center"/>', 1) if '<w:jc' not in t.split('</w:tblPr>')[0] else t
    t = t.replace('w:val="Compact"', 'w:val="TabelIsi"')
    def bold_header(m):
        row = m.group(0)
        row = re.sub(r'<w:r><w:t ', '<w:r><w:rPr><w:b/></w:rPr><w:t ', row)
        return row.replace('<w:rPr><w:i /><w:iCs /></w:rPr>', '<w:rPr><w:b/><w:i/></w:rPr>')
    return re.sub(r'<w:tr><w:trPr><w:tblHeader[^>]*/></w:trPr>.*?</w:tr>', bold_header, t, flags=re.S)

body_out, i, in_pustaka, after_tbl = [], 0, False, False
while i < len(bels):
    e = bels[i]; nxt = bels[i + 1] if i + 1 < len(bels) else ''
    if e.startswith('<w:tbl'):
        body_out.append(fix_table(e)); i += 1; after_tbl = True; continue
    if after_tbl and e.startswith('<w:p'):
        e = re.sub(r'(<w:pStyle [^>]*/>)', r'\1<w:spacing w:before="240"/>', e, count=1); after_tbl = False
    st = re.search(r'<w:pStyle w:val="([^"]+)"', e); st = st.group(1) if st else ''
    t = ptext(e).strip()
    if st == 'Heading1':
        m = re.match(r'^(BAB [IVX]+)\s+(.+)$', t)
        if m: body_out += [heading(1, m.group(1), True), heading(1, m.group(2))]
        else: body_out.append(heading(1, t, True))
        in_pustaka = t.startswith('DAFTAR PUSTAKA')
    elif st in ('Heading2', 'Heading3'):
        body_out.append(heading(int(st[-1]), t))
    elif '<m:oMathPara' in e and not t and re.match(r'^\(\d+\.\d+\)$', ptext(nxt).strip()):
        body_out.append(eq_table(e, ptext(nxt).strip())); i += 1
    elif '<w:drawing' in e:
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr>', e, flags=re.S))
    elif re.match(r'^Gambar \d+\.\d+:', t):
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:pStyle w:val="CaptionGambar"/></w:pPr>', e, flags=re.S))
    elif re.match(r'^Tabel \d+\.\d+:', t):
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:pStyle w:val="CaptionTabel"/></w:pPr>', e, flags=re.S))
    elif in_pustaka and st in ('BodyText', 'FirstParagraph'):
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:pStyle w:val="Pustaka"/></w:pPr>', e, flags=re.S))
    else:
        body_out.append(e)
    i += 1
body_xml = ''.join(body_out)
for old, newid in relmap.items():
    body_xml = body_xml.replace(f'r:embed="{old}"', f'r:embed="{newid}"')
n = iter(range(9000, 99999))
body_xml = re.sub(r'(<wp:docPr [^>]*?id=")\d+(")', lambda m: f'{m.group(1)}{next(n)}{m.group(2)}', body_xml)
body_xml = re.sub(r'(<w:bookmark(?:Start|End) [^>]*?w:id=")(\d+)', lambda m: f'{m.group(1)}{int(m.group(2)) + 5000}', body_xml)

# ---------- 4. sisipkan body, isi lampiran A ----------
a = idx_text(lambda s: s == 'BAB I')
b = idx_text(lambda s: s == 'LAMPIRAN A')
while '<w:br w:type="page"' not in els[b - 1]: b -= 1   # sisakan paragraf page-break sebelum LAMPIRAN A
els[a:b - 1] = [body_xml]

la = idx_text(lambda s: s.startswith('Masukkan kode sumber program'))
lb = la + 1
while '<w:br w:type="page"' not in els[lb]: lb += 1
els[la:lb] = [
    para(f'Kode sumber lengkap penelitian ini tersedia secara terbuka pada repositori GitHub {REPO} '
         f'dan disusun sebagai berikut.', P_BODY),
    para('data/fetch_defillama.py: skrip pengumpulan data historis APY dan TVL dari DefiLlama beserta data makro, '
         'dijalankan sekali dan disimpan sebagai berkas lokal.', P_BODY),
    para('notebooks/01_data_analysis.ipynb: audit kualitas data, pembersihan, dan analisis eksploratif.', P_BODY),
    para('notebooks/02_lstm_model.ipynb: rekayasa fitur, pelatihan LSTM per protokol dengan pencarian kisi, '
         'ensemble tiga seed, dan evaluasi prediksi.', P_BODY),
    para('notebooks/03_backtest.ipynb: simulasi backtesting seluruh strategi, pemilihan parameter pada periode '
         'validasi, metrik kinerja, dan analisis sensitivitas.', P_BODY),
    para('models/: 15 berkas model terlatih (5 protokol × 3 seed), konfigurasi pelatihan, metrik, dan prediksi.', P_BODY),
]

body_t = ''.join(els)

# ---------- 5. nomor halaman, TOC ----------
secs = list(re.finditer(r'<w:sectPr>.*?</w:sectPr>', body_t, re.S))
assert len(secs) == 4, len(secs)
def fix_sect(s, k):
    if k == 0: return s.replace('<w:pgNumType w:start="1"/>', '<w:pgNumType w:fmt="lowerRoman" w:start="1"/>')
    if k in (1, 2): return re.sub(r'(<w:pgMar [^>]*/>)', r'\1<w:pgNumType w:fmt="lowerRoman"/>', s)
    return s
for k, m in reversed(list(enumerate(secs))):
    body_t = body_t[:m.start()] + fix_sect(m.group(0), k) + body_t[m.end():]

sdts = list(re.finditer(r'<w:sdt>.*?</w:sdt>', body_t, re.S))
instr = {1: r'TOC \h \z \t "Caption Tabel,1"', 2: r'TOC \h \z \t "Caption Gambar,1"'}
for k, m in reversed(list(enumerate(sdts))):
    s = m.group(0).replace('<w:fldChar w:fldCharType="begin"/>', '<w:fldChar w:fldCharType="begin" w:dirty="true"/>')
    if k in instr:
        done = [False]
        def rep(mm):
            if done[0]: return mm.group(1) + mm.group(3)
            done[0] = True; return mm.group(1) + escape(instr[k]) + mm.group(3)
        s = re.sub(r'(<w:instrText[^>]*>)([^<]*)(</w:instrText>)', rep, s)
    body_t = body_t[:m.start()] + s + body_t[m.end():]

doc = head_t + body_t + tail_t

# ---------- 6. styles, settings, numbering, content types ----------
styles = ztpl.read('word/styles.xml').decode()
BASE = '<w:basedOn w:val="Normal"/><w:qFormat/>'
extra = f'''
<w:style w:type="paragraph" w:styleId="BodyText"><w:name w:val="Body Text"/>{BASE}<w:pPr><w:ind w:firstLine="720"/><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="FirstParagraph"><w:name w:val="First Paragraph"/>{BASE}<w:pPr><w:ind w:firstLine="720"/><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Compact"><w:name w:val="Compact"/>{BASE}<w:pPr><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TabelIsi"><w:name w:val="Tabel Isi"/>{BASE}<w:pPr><w:spacing w:line="240" w:lineRule="auto" w:before="20" w:after="20"/></w:pPr><w:rPr><w:sz w:val="20"/><w:szCs w:val="20"/></w:rPr></w:style>
<w:style w:type="paragraph" w:styleId="CaptionGambar"><w:name w:val="Caption Gambar"/>{BASE}<w:pPr><w:keepLines/><w:spacing w:line="240" w:lineRule="auto" w:before="120" w:after="240"/><w:jc w:val="center"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="CaptionTabel"><w:name w:val="Caption Tabel"/>{BASE}<w:pPr><w:keepNext/><w:keepLines/><w:spacing w:line="240" w:lineRule="auto" w:before="240" w:after="120"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="Pustaka"><w:name w:val="Pustaka"/>{BASE}<w:pPr><w:spacing w:line="240" w:lineRule="auto" w:after="240"/><w:ind w:left="720" w:hanging="720"/><w:jc w:val="both"/></w:pPr></w:style>
<w:style w:type="character" w:styleId="VerbatimChar"><w:name w:val="Verbatim Char"/><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="20"/></w:rPr></w:style>
'''
styles = styles.replace('</w:styles>', extra + '</w:styles>')

settings = ztpl.read('word/settings.xml').decode()
if 'updateFields' not in settings:
    m = re.search(r'<w:(hdrShapeDefaults|footnotePr|endnotePr|compat|docVars|rsids|mathPr|themeFontLang|clrSchemeMapping|shapeDefaults)\b', settings)
    pos = m.start() if m else settings.rfind('</w:settings>')
    settings = settings[:pos] + '<w:updateFields w:val="true"/>' + settings[pos:]

numbering = zbody.read('word/numbering.xml').decode()
ctypes = ztpl.read('[Content_Types].xml').decode()
for ext in {Path(k).suffix[1:] for k in media}:
    if f'Extension="{ext}"' not in ctypes:
        ctypes = ctypes.replace('<Default ', f'<Default ContentType="image/{ext}" Extension="{ext}"/><Default ', 1)

replace = {'word/document.xml': doc, 'word/_rels/document.xml.rels': trels, 'word/styles.xml': styles,
           'word/settings.xml': settings, 'word/numbering.xml': numbering, '[Content_Types].xml': ctypes}
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for item in ztpl.infolist():
        data = replace[item.filename].encode() if item.filename in replace else ztpl.read(item.filename)
        z.writestr(item.filename, data)
    for name, data in media.items(): z.writestr(name, data)
print(f'OK -> {OUT.resolve().relative_to(HERE.resolve().parent.parent)}  ({len(bels)} elemen isi, {len(media)} gambar)')
