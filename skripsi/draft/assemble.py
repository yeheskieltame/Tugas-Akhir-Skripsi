#!/usr/bin/env python3
"""Rakit skripsi utuh: salinan Template Skripsi Baru.docx + isi bab dari pandoc.

Jalankan lewat build.sh. Hanya stdlib (zipfile + regex); tidak mengubah template asli.
Front matter (sampul s.d. abstract) dan lampiran diambil dari template lalu placeholder
diisi; BAB I-V + Daftar Pustaka disisipkan dari _body.docx hasil pandoc.
"""
import json, re, sys, zipfile
from pathlib import Path
from xml.sax.saxutils import escape

HERE = Path(__file__).parent
TPL = HERE / "../Template Skripsi Baru.docx"
BODY = HERE / "../build/_body.docx"
OUT = HERE / "../build/Skripsi_71220903.docx"

NAMA, NIM, TAHUN = "Yeheskiel Yunus Tame", "71220903", "2026"
SEMESTER, TA, TANGGAL = "Gasal", "2026/2027", "November 2026"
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
JUDUL_TC_MD = 'Penerapan Model LSTM untuk Optimalisasi Strategi *Yield Farming* pada *Decentralized Finance*'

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
        if s in ('JUDUL TUGAS AKHIR', 'JUDUL DALAM INGGRIS'):
            e = re.sub(r'<w:ind [^>]*/>', '<w:ind w:left="0" w:firstLine="0"/>', e, count=1)
            e = re.sub(r'<w:jc w:val="[^"]*"/>', '<w:jc w:val="center"/>', e, count=1) if '<w:jc ' in e else e.replace('</w:pPr>', '<w:jc w:val="center"/></w:pPr>', 1)
    elif re.match(r'^(Judul Tugas Akhir|Nama Mahasiswa|NIM|Nama)\t+: ?\t?$', t):
        lbl = re.match(r'^(\w[\w ]*)', t).group(1)
        if lbl == 'Judul Tugas Akhir':   # indent gantung agar baris lanjutan rapi di bawah judul
            e = re.sub(r'<w:ind [^>]*/>', '<w:ind w:left="2880" w:hanging="2160"/>', e)
            e = set_text(e, 'Judul Tugas Akhir').replace('</w:t></w:r></w:p>', '</w:t><w:tab/><w:t xml:space="preserve">: </w:t></w:r></w:p>')
            rp = first_rpr(e)   # ': ' sudah ada; istilah asing dimiringkan
            ital = rp.replace('<w:rPr>', '<w:rPr><w:i/>', 1) if rp else '<w:rPr><w:i/></w:rPr>'
            e = e[:-len('</w:p>')] + ''.join(run(x[1:-1], ital) if x.startswith('*') else run(x, rp) for x in re.split(r'(\*[^*]+\*)', JUDUL_TC_MD) if x) + '</w:p>'
        else:
            e = append_text(e, ('' if t.endswith(' ') else ' ') + label_append[lbl])
    elif s == 'Semester: Gasal / Genap' or t.replace('\t', '') == 'Semester: Gasal / Genap':
        e = e.replace('Gasal / Genap', SEMESTER)
    elif 'Tahun Akademik' in t and '20..' in t:
        e = e.replace('20../20…', TA)
    elif s == 'Silahkan diganti bagian ini, disesuaikan':
        continue
    new.append(e)
els = new
# nama pembimbing (persetujuan) dan perbaikan teks template
PEMB1, PEMB2 = 'Yuan Lukito, S.Kom., M.Cs.', 'Nugroho Agus Haryono, S.Si., M.Si.'
for i, e in enumerate(els):
    if not e.startswith('<w:p'): continue
    e = e.replace('>Nama Lengkap Dosen 1 dan Gelar<', f'>{PEMB1}<').replace('>Nama Lengkap Dosen 2 dan Gelar<', f'>{PEMB2}<')
    e = e.replace('(Restyandito,S.Kom.,MSIS.,Ph.D.)', '(Restyandito, S.Kom., MSIS., Ph.D.)').replace('MATERAI Rp.10,000', 'METERAI Rp10.000')
    e = e.replace('dipublikasikan secara online dan', 'dipublikasikan secara </w:t></w:r><w:r><w:rPr><w:i/></w:rPr><w:t>online</w:t></w:r><w:r><w:t xml:space="preserve"> dan')
    e = e.replace('dikemudian hari', 'di kemudian hari').replace('instansi manapun', 'instansi mana pun')
    tt = ptext(e)
    if (tt.startswith('Dosen Pembimbing I') and 'Dosen Pembimbing II' in tt) or (PEMB1 in tt and PEMB2 in tt):
        # dua kolom tanda tangan: label dan nama rata tengah di bawah satu sama lain (tab tengah 1/4 dan 3/4 lebar teks)
        a_, b_ = ('Dosen Pembimbing I', 'Dosen Pembimbing II') if PEMB1 not in tt else (PEMB1, PEMB2)
        e = (re.match(r'<w:p(?: [^>]*)?>', e).group(0) + '<w:pPr><w:tabs><w:tab w:val="center" w:pos="1985"/><w:tab w:val="center" w:pos="5953"/></w:tabs>'
             '<w:spacing w:line="240" w:lineRule="auto"/><w:ind w:firstLine="0"/></w:pPr>'
             f'<w:r><w:tab/><w:t xml:space="preserve">{a_}</w:t><w:tab/><w:t xml:space="preserve">{b_}</w:t></w:r></w:p>')
    if ptext(e).strip() == 'UNIVERSITAS KRISTEN DUTA WACANA YOGYAKARTA' and '<w:pStyle w:val="Heading1"/>' in e:
        # baris kedua judul halaman publikasi: tampil seperti judul, tapi bukan entri Daftar Isi
        e = re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:keepNext/><w:jc w:val="center"/></w:pPr>', e, count=1, flags=re.S)
        e = re.sub(r'<w:rPr><w:rtl w:val="0"/></w:rPr>', '<w:rPr><w:b/><w:bCs/><w:sz w:val="28"/><w:szCs w:val="28"/></w:rPr>', e)
    els[i] = e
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
li_ppr = re.sub(r'<w:jc [^>]*/>', '', li_ppr); li_ppr = re.sub(r'(<w:rPr\b|</w:pPr>)', r'<w:jc w:val="both"/>\1', li_ppr, count=1)   # butir rata kiri-kanan seperti isi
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
    kwp = re.sub(r'(<w:t xml:space="preserve">) ?: [^<]*(</w:t>)', r'\1 : \2', kwp)
    kwp = kwp[:-len('</w:p>')] + md_inline(kw) + '</w:p>'   # istilah asing *miring* ikut terbawa
    sect = re.search(r'<w:sectPr>.*?</w:sectPr>', kwp, re.S); sect = sect.group(0) if sect else ''   # paragraf Keywords memuat section break
    kwp = re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:spacing w:line="240" w:lineRule="auto" w:before="120"/><w:ind w:firstLine="720"/><w:jc w:val="both"/>' + sect + '</w:pPr>', kwp, flags=re.S)
    els[a:b + 1] = [para(t, p_ppr) for t in paras] + [kwp]
    k = a + len(paras) + 1   # paragraf kosong sesudah kata kunci bisa tumpah ke halaman baru -> halaman kosong
    while k < len(els) and els[k].startswith('<w:p') and not ptext(els[k]).strip() and 'sectPr' not in els[k] and 'graphic' not in els[k]:
        del els[k]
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
# relasi hyperlink (DOI/URL daftar pustaka dari citeproc): tanpa ini Word menolak membuka dokumen
linkmap = {}
for rel in re.findall(r'<Relationship [^>]*/hyperlink"[^>]*/>', brels):
    rid = re.search(r'Id="(rId\d+)"', rel).group(1); newid = f'rIdH{rid[3:]}'
    linkmap[rid] = newid; add_rels.append(rel.replace(f'Id="{rid}"', f'Id="{newid}"'))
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
            f'<w:tblLook w:val="0000"/></w:tblPr><w:tblGrid><w:gridCol w:w="7138"/><w:gridCol w:w="800"/></w:tblGrid>'
            f'<w:tr><w:tc><w:tcPr><w:tcW w:w="7138" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>{mathp}</w:tc>'
            f'<w:tc><w:tcPr><w:tcW w:w="800" w:type="dxa"/><w:vAlign w:val="center"/></w:tcPr>'
            f'<w:p><w:pPr><w:jc w:val="right"/></w:pPr>{run(num)}</w:p></w:tc></w:tr></w:tbl>')

def fix_table(t):
    t = t.replace('<w:tblStyle w:val="Table" />', '<w:tblStyle w:val="TableGrid" />')
    t = t.replace('<w:tblPr>', '<w:tblPr><w:jc w:val="center"/>', 1) if '<w:jc' not in t.split('</w:tblPr>')[0] else t
    t = t.replace('w:val="Compact"', 'w:val="TabelIsi"')
    def bold_header(m):
        row = m.group(0)
        row = re.sub(r'<w:r><w:t ', '<w:r><w:rPr><w:b/></w:rPr><w:t ', row)
        return row.replace('<w:rPr><w:i /><w:iCs /></w:rPr>', '<w:rPr><w:b/><w:i/></w:rPr>')
    t = re.sub(r'<w:tr><w:trPr><w:tblHeader[^>]*/></w:trPr>.*?</w:tr>', bold_header, t, flags=re.S)
    return widths(t)

PAD = 260   # margin sel kiri+kanan template (2 x 108) + cadangan
TW = 7938   # lebar teks halaman template (A4, margin kiri 2268, kanan 1701)
NUMCELL = re.compile(r'^(?:[−\-+]?(US\$)?[\d.,]+%?( pp)?( \(\d+\))?|[–—])$')
def wlen(s, bold, mono=False):   # perkiraan lebar teks TNR 10 pt (twips); kode Courier New 10 pt = 120 per huruf
    if mono: return 120 * len(s)
    return int(sum(145 if ch.isupper() else 60 if ch in '.,:;()-/ \u00a0' else 103 for ch in s) * (1.12 if bold else 1.0))

def widths(t):
    """Lebar kolom dari isi (bukan dari panjang '---' markdown): selebar teks terpanjang bila muat,
    minimal selebar kata terpanjang. Kolom angka rata kanan; tabel pendek tidak dipotong antarhalaman."""
    hdr = re.search(r'<w:tr>.*?</w:tr>', t, re.S)   # nama protokol/strategi di isi tabel tidak dipenggal (kepala boleh terlipat)
    body_ = t[hdr.end():]
    for nm in ('Compound V3', 'Aave V3', 'Hold Fluid'):
        body_ = body_.replace(nm, nm.replace(' ', '\u00a0'))
    t = t[:hdr.end()] + body_
    rows = re.findall(r'<w:tr>.*?</w:tr>', t, re.S)
    cells = [re.findall(r'<w:tc>.*?</w:tc>', r, re.S) for r in rows]
    ncol = max(len(c) for c in cells)
    txt = lambda c: (ptext(c) + ''.join(re.findall(r'<m:t>([^<]*)</m:t>', c))).strip()
    nat, mn, hnat, tot = [0] * ncol, [0] * ncol, [0] * ncol, [0] * ncol
    for i, cs in enumerate(cells):
        for j, c in enumerate(cs):
            b = i == 0 or '<w:b/>' in c; s = txt(c); mono = 'VerbatimChar' in c
            if i == 0: hnat[j] = wlen(s, b, mono) + PAD
            if i > 0: nat[j] = max(nat[j], wlen(s, b, mono) + PAD); tot[j] += wlen(s, b, mono)
            mn[j] = max(mn[j], max([wlen(x, b, mono) for x in s.split(' ') if x] or [0]) + PAD)
    nat = [max(n, m) for n, m in zip(nat, mn)]
    num = [all(NUMCELL.match(txt(cs[j])) or not txt(cs[j]) for cs in cells[1:] if j < len(cs)) for j in range(ncol)]
    first = [nat[j] if not num[j] else mn[j] for j in range(ncol)]   # teks utuh, angka seminimal kata terpanjang
    if sum(nat) <= TW:   # sisa lebar dipakai kolom yang kepalanya terlipat
        w, extra = nat[:], TW - sum(nat)
        need = [max(0, hnat[j] - nat[j]) for j in range(ncol)]
        if sum(need): w = [w[j] + min(need[j], int(extra * need[j] / sum(need))) for j in range(ncol)]
    elif sum(first) <= TW:
        extra, span = TW - sum(first), sum(nat[j] - mn[j] for j in range(ncol) if num[j]) or 1
        w = [first[j] + (int(extra * (nat[j] - mn[j]) / span) if num[j] else 0) for j in range(ncol)]
    elif sum(mn[j] for j in range(ncol) if num[j]) + sum(mn[j] for j in range(ncol) if not num[j]) <= TW:
        # kolom angka seminimal mungkin, sisa dibagi ke kolom teks sebanding lebar alaminya
        room = TW - sum(mn[j] for j in range(ncol) if num[j])
        wt = [((nat[j] * tot[j] / max(len(rows) - 1, 1)) ** 0.5) if not num[j] else 0 for j in range(ncol)]   # rerata geometris sel terpanjang dan rata-rata
        w = [mn[j] if num[j] else max(mn[j], int(room * wt[j] / (sum(wt) or 1))) for j in range(ncol)]
        if sum(w) > TW: w = [int(x * TW / sum(w)) for x in w]
    else:
        extra, span = TW - sum(mn), sum(n - m for n, m in zip(nat, mn)) or 1
        w = [m + int(max(extra, 0) * (n - m) / span) for n, m in zip(nat, mn)]
        if sum(w) > TW: w = [int(x * TW / sum(w)) for x in w]
    # tidak ada kolom di bawah lebar kata terpanjangnya: kekurangan diambil dari kolom yang masih longgar
    lack = sum(max(0, mn[j] - w[j]) for j in range(ncol))
    if lack:
        w = [max(w[j], mn[j]) for j in range(ncol)]; slack = [w[j] - mn[j] for j in range(ncol)]
        if sum(slack): w = [w[j] - int(lack * slack[j] / sum(slack)) for j in range(ncol)]
    if sum(w) > TW: w = [int(x * TW / sum(w)) for x in w]   # jaga: tabel tidak pernah melewati margin
    # tabel kecil disatukan; tabel panjang/berteks banyak boleh terpotong, asal tidak menyisakan satu baris
    small = len(rows) <= 8 and len(ptext(t)) < 700
    keep = lambda k: k < len(rows) - 1 and (small or k <= 1 or k == len(rows) - 2)
    def fixrow(k, r):
        seg = re.split(r'(<w:tc>.*?</w:tc>)', r, flags=re.S); j = 0
        for i, x in enumerate(seg):
            if not x.startswith('<w:tc>'): continue
            x = re.sub(r'<w:tcPr ?/>|<w:tcPr>.*?</w:tcPr>', f'<w:tcPr><w:tcW w:w="{w[j]}" w:type="dxa"/></w:tcPr>', x, count=1, flags=re.S)
            ppr_add = ('<w:keepNext/>' if keep(k) else '') + ('<w:jc w:val="right"/>' if num[j] and '<w:jc' not in x else '')
            if ppr_add: x = re.sub(r'(<w:pStyle w:val="TabelIsi" ?/>)', r'\1' + ppr_add, x)
            if k == 0:   # rumus di kepala tabel ikut tebal
                x = re.sub(r'<m:r>(?!<m:rPr>)', '<m:r><m:rPr><m:sty m:val="bi"/></m:rPr>', x)
            if '<m:oMath>' in x and not ptext(x).strip():   # sel berisi rumus saja: Word menjadikannya paragraf rumus, perataannya diatur di sini
                x = re.sub(r'<m:oMath>(.*?)</m:oMath>', lambda mm: '<m:oMathPara><m:oMathParaPr><m:jc m:val="%s"/></m:oMathParaPr><m:oMath>%s</m:oMath></m:oMathPara>' % ('right' if num[j] else 'left', mm.group(1)), x, flags=re.S)
            seg[i] = x; j += 1
        r = ''.join(seg)
        return r.replace('<w:tr>', '<w:tr><w:trPr><w:cantSplit/></w:trPr>', 1) if '<w:trPr>' not in r else r.replace('<w:trPr>', '<w:trPr><w:cantSplit/>', 1)
    it = iter(range(len(rows)))
    t = re.sub(r'<w:tr>.*?</w:tr>', lambda m: fixrow(next(it), m.group(0)), t, flags=re.S)
    # tanggal ISO di sel tabel tidak boleh terpotong pada tanda hubung
    # tanda hubung di sel tabel (tanggal ISO, Bi-LSTM, on-chain) tidak boleh menjadi titik potong baris
    t = re.sub(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)', lambda m: m.group(1) + re.sub(r'(?<=\w)-(?=\w)', '</w:t><w:noBreakHyphen/><w:t xml:space="preserve">', m.group(2)) + m.group(3), t)
    t = re.sub(r'<w:tblGrid>.*?</w:tblGrid>', '<w:tblGrid>' + ''.join(f'<w:gridCol w:w="{x}"/>' for x in w) + '</w:tblGrid>', t, count=1, flags=re.S)
    return re.sub(r'<w:tblW [^>]*/>', f'<w:tblW w:w="{sum(w)}" w:type="dxa"/>', t, count=1)

body_out, i, in_pustaka, after_tbl, after_eq = [], 0, False, False, False
while i < len(bels):
    e = bels[i]; nxt = bels[i + 1] if i + 1 < len(bels) else ''
    if e.startswith('<w:tbl'):
        body_out.append(fix_table(e)); i += 1; after_tbl = True; continue
    if after_tbl and e.startswith('<w:p'):
        e = re.sub(r'(<w:pStyle [^>]*/>)', r'\1<w:spacing w:before="%d"/>' % (360 if re.search(r'w:val="Heading\d"', e) else 240), e, count=1)
        after_tbl = False
    st = re.search(r'<w:pStyle w:val="([^"]+)"', e); st = st.group(1) if st else ''
    t = ptext(e).strip()
    if e.startswith('<w:p') and '<m:oMathPara' in nxt and not ptext(nxt).strip() and st in ('BodyText', 'FirstParagraph'):
        e = re.sub(r'(<w:pStyle [^>]*/>)', r'\1<w:keepNext/>', e, count=1)
    if t.endswith(':') and st in ('BodyText', 'FirstParagraph') and 'numPr' in nxt:
        e = re.sub(r'(<w:pStyle [^>]*/>)', r'\1<w:keepNext/>', e, count=1)
    if after_eq:   # "dengan ..." sesudah rumus melanjutkan kalimat: tanpa indentasi baris pertama
        after_eq = False
        if re.match(r'^[a-z]', t) and st in ('BodyText', 'FirstParagraph'):
            e = re.sub(r'(<w:pStyle [^>]*/>)', r'\1<w:ind w:firstLine="0"/>', e, count=1)
    if st == 'Heading1':
        m = re.match(r'^(BAB [IVX]+)\s+(.+)$', t)
        if m: body_out += [heading(1, m.group(1), True), heading(1, m.group(2))]
        else: body_out.append(heading(1, t, True))
        in_pustaka = t.startswith('DAFTAR PUSTAKA')
    elif st in ('Heading2', 'Heading3'):
        hx = heading(int(st[-1]), t)
        if body_out and body_out[-1].startswith('<w:tbl'):   # judul tepat setelah tabel diberi jarak
            hx = hx.replace('<w:keepNext/>', '<w:keepNext/><w:spacing w:before="360"/>', 1)
        body_out.append(hx)
    elif '<m:oMathPara' in e and not t and re.match(r'^\(\d+\.\d+\)$', ptext(nxt).strip()):
        body_out.append(eq_table(e, ptext(nxt).strip())); i += 1; after_eq = True
    elif '<w:drawing' in e:
        gap = '<w:spacing w:before="240"/>' if body_out and body_out[-1].startswith('<w:tbl') else ''   # gambar tepat setelah tabel
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', f'<w:pPr><w:keepNext/>{gap}<w:jc w:val="center"/></w:pPr>', e, flags=re.S))
    elif re.match(r'^Gambar \d+\.\d+:', t):
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:pStyle w:val="CaptionGambar"/></w:pPr>', e, flags=re.S))
    elif re.match(r'^Tabel \d+\.\d+:', t):
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:pStyle w:val="CaptionTabel"/></w:pPr>', e, flags=re.S))
    elif in_pustaka and st in ('BodyText', 'FirstParagraph', 'Bibliography'):   # entri citeproc (dibungkus field Mendeley Bibliography)
        e = re.sub(r'<w:hyperlink [^>]*>(.*?)</w:hyperlink>', r'\1', e, flags=re.S)   # DOI/URL teks biasa, seperti keluaran Mendeley
        e = re.sub(r'<w:rStyle w:val="Hyperlink" ?/>', '', e)
        body_out.append(re.sub(r'<w:pPr>.*?</w:pPr>', '<w:pPr><w:pStyle w:val="Pustaka"/></w:pPr>', e, flags=re.S))
    else:
        if '<m:oMathPara' in e and not t: after_eq = True   # rumus tampil tanpa nomor
        body_out.append(e)
    i += 1
body_xml = ''.join(body_out)
# spasi tak terputus: "et al.", "Bab IV", "Tabel 4.1", "Gambar 3.2", "Subbab 4.5", "Persamaan (3.9)", "30 bps"
NB = re.compile(r'\b\d{1,2} (?=(?:Januari|Februari|Maret|April|Mei|Juni|Juli|Agustus|September|Oktober|November|Desember)\b)|\b(et) (al\.)|\b(Bab|Tabel|Gambar|Subbab|Persamaan) (?=[IVX]+\b|\d|\()|(\d) (bps|pp)\b')
body_xml = re.sub(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)', lambda m: m.group(1) + NB.sub(lambda n: n.group(0).replace(' ', '\u00a0'), m.group(2)) + m.group(3), body_xml)
# "ke-99,5" tidak boleh terpotong setelah tanda hubung
body_xml = re.sub(r'(<w:t(?: [^>]*)?>)([^<]*)(</w:t>)', lambda m: m.group(1) + re.sub(r'\bke-(?=\d)', 'ke</w:t><w:noBreakHyphen/><w:t xml:space="preserve">', m.group(2)) + m.group(3), body_xml)
for old, newid in relmap.items():
    body_xml = body_xml.replace(f'r:embed="{old}"', f'r:embed="{newid}"')
for old, newid in linkmap.items():
    body_xml = body_xml.replace(f'r:id="{old}"', f'r:id="{newid}"')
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
LI = '<w:pPr><w:ind w:left="720" w:hanging="360"/><w:jc w:val="left"/></w:pPr>'
ROOT = HERE / '../..'
link_rels = []
def link(path, text=None):   # tautan ke berkas (blob) atau folder (tree, akhiran "/") pada cabang main repositori
    url = f"{REPO}/{'tree' if path.endswith('/') else 'blob'}/main/{path.rstrip('/')}" if path else REPO
    rid = f'rIdL{len(link_rels)}'
    link_rels.append(f'<Relationship Id="{rid}" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/hyperlink" '
                     f'Target="{escape(url)}" TargetMode="External"/>')
    return (f'<w:hyperlink r:id="{rid}"><w:r><w:rPr><w:rStyle w:val="Hyperlink"/><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" '
            f'w:cs="Courier New"/><w:sz w:val="20"/></w:rPr><w:t xml:space="preserve">{escape(text or path or url)}</w:t></w:r></w:hyperlink>')
def berkas(path, ket):   # butir daftar: tautan berkas/folder GitHub, lalu keterangan
    return f'<w:p>{LI}{run(chr(8226))}<w:r><w:tab/></w:r>{link(path)}{md_inline(": " + ket)}</w:p>'
def sub(text):           # subjudul lampiran (tebal, tidak masuk Daftar Isi)
    rs = [run(t[1:-1], '<w:rPr><w:b/><w:i/></w:rPr>') if t.startswith('*') else run(t, '<w:rPr><w:b/></w:rPr>')
          for t in re.split(r'(\*[^*]+\*)', text) if t]   # *jargon* tetap miring
    return f'<w:p><w:pPr><w:keepNext/><w:spacing w:before="240" w:after="60"/></w:pPr>{"".join(rs)}</w:p>'
P_KODE = ('<w:pPr><w:spacing w:before="0" w:after="0" w:line="240" w:lineRule="auto"/><w:ind w:left="240" w:hanging="240"/>'
          '<w:jc w:val="left"/></w:pPr>')
R_KODE = '<w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:noProof/><w:sz w:val="16"/><w:szCs w:val="16"/></w:rPr>'
def kode(path):          # listing kode apa adanya; notebook: hanya sel kode, diberi penanda nomor sel
    f = ROOT / path
    if f.suffix == '.ipynb':
        cells = [''.join(c['source']) for c in json.loads(f.read_text())['cells'] if c['cell_type'] == 'code']
        lines = [l for i, c in enumerate(c for c in cells if c.strip()) for l in [f'# [Sel {i + 1}]', *c.splitlines(), '']]
    else:
        lines = f.read_text().splitlines()
    return [f'<w:p>{P_KODE}{run(l, R_KODE) if l else ""}</w:p>' for l in lines]
KODE = [('data/fetch_defillama.py', 'Pengumpulan data APY, TVL, dan data makro dari DefiLlama'),
        ('notebooks/01_data_analysis.ipynb', 'Audit kualitas data, pembersihan, dan analisis eksploratif'),
        ('notebooks/02_lstm_model.ipynb', '*Feature engineering*, pelatihan LSTM, *ensemble* tiga *seed*, dan evaluasi prediksi'),
        ('notebooks/grid_search_lstm.py', '*Grid search* konfigurasi LSTM per protokol'),
        ('notebooks/03_backtest.ipynb', '*Backtesting* strategi, pemilihan parameter, metrik kinerja, dan analisis sensitivitas')]
lamp_a = [para('Kode sumber lengkap penelitian ini tersedia pada repositori GitHub berikut. Setiap subbagian di bawah '
               'memuat tautan langsung ke berkasnya pada cabang main, diikuti kode sumber berkas tersebut. Untuk '
               '*notebook*, yang dimuat adalah seluruh sel kode secara berurutan.', P_BODY),
          f'<w:p><w:pPr><w:ind w:left="720"/></w:pPr>{link("")}</w:p>']
for k, (path, judul) in enumerate(KODE, 1):
    lamp_a += [sub(f'A.{k} {judul}'), f'<w:p><w:pPr><w:spacing w:after="120"/></w:pPr>{run("Berkas: ")}{link(path)}</w:p>', *kode(path)]
els[la:lb] = lamp_a

ld = idx_text(lambda s: s.startswith('Masukkan lampiran lain-lain'))
POOL = [('Aave V3', 'aave-v3__USDC__7e0661bf'), ('Morpho', 'morpho-blue__GTUSDCP__e0672197'),
        ('Compound V3', 'compound-v3__USDC__0c8567f8'), ('Moonwell', 'moonwell-lending__USDC__69cf831d'),
        ('Fluid', 'fluid-lending__USDC__7372edda')]
els[ld:ld + 1] = [
    sub('D.1 Dataset'),
    para('Seluruh data penelitian disimpan pada folder data di repositori. Tautan berikut mengarah langsung ke folder '
         'atau berkas yang digunakan.', P_BODY),
    berkas('data/', 'folder seluruh dataset.'),
    berkas('data/raw/', 'respons asli API DefiLlama (JSON) per *pool* dan data makro, apa adanya.'),
    berkas('data/csv/', 'data harian per *pool* dalam format CSV hasil konversi dari JSON.'),
    *[berkas(f'data/csv/{f}.csv', f'data harian APY dan TVL *pool* USDC {n}.') for n, f in POOL],
    berkas('data/csv/base_aave_pool_tx_fee_daily.csv', 'biaya transaksi harian di jaringan Base (Dune Analytics).'),
    berkas('data/csv/eth_price.csv', 'harga harian ETH dalam US$.'),
    berkas('data/processed/apy_wide.csv', 'APY harian seluruh *pool* dalam satu tabel.'),
    berkas('data/processed/tvl_wide.csv', 'TVL harian seluruh *pool* dalam satu tabel.'),
    berkas('data/MANIFEST.json', 'daftar *pool*, sumber, dan rentang tanggal setiap berkas.'),
    sub('D.2 *Notebook* dan Model'),
    para('*Notebook* dapat dibuka langsung di GitHub beserta keluaran setiap selnya.', P_BODY),
    berkas('notebooks/01_data_analysis.ipynb', 'audit kualitas data dan analisis eksploratif.'),
    berkas('notebooks/02_lstm_model.ipynb', 'pelatihan dan evaluasi model LSTM.'),
    berkas('notebooks/03_backtest.ipynb', 'simulasi *backtesting* dan analisis sensitivitas.'),
    berkas('notebooks/grid_search_lstm.py', 'skrip *grid search* konfigurasi LSTM.'),
    berkas('models/', '15 model terlatih (5 protokol × 3 *seed*), konfigurasi pelatihan, metrik, dan prediksi.'),
    berkas('requirements.txt', 'daftar pustaka Python beserta versinya.'),
]
trels = trels.replace('</Relationships>', ''.join(link_rels) + '</Relationships>')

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
instr = {1: r'TOC \h \z \t "Caption Tabel,9"', 2: r'TOC \h \z \t "Caption Gambar,9"'}   # level 9 -> gaya TOC9 khusus daftar tabel/gambar
for k, m in reversed(list(enumerate(sdts))):
    s = m.group(0).replace('<w:fldChar w:fldCharType="begin"/>', '<w:fldChar w:fldCharType="begin" w:dirty="true"/>')
    if k in instr:
        done = [False]
        def rep(mm):
            if done[0]: return mm.group(1) + mm.group(3)
            done[0] = True; return mm.group(1) + escape(instr[k]) + mm.group(3)
        s = re.sub(r'(<w:instrText[^>]*>)([^<]*)(</w:instrText>)', rep, s)
    # paragraf penutup field (kosong) dibuat setipis mungkin agar tidak tumpah menjadi halaman kosong
    ps = list(re.finditer(r'<w:p(?: [^>]*)?>(?:(?!<w:p[ >]).)*?</w:p>', s, re.S))
    if ps and not ptext(ps[-1].group(0)).strip() and 'fldCharType="end"' in ps[-1].group(0):
        q = re.sub(r'<w:pPr>.*?</w:pPr>', '', ps[-1].group(0), count=1, flags=re.S)
        q = re.sub(r'^(<w:p(?: [^>]*)?>)', r'\1<w:pPr><w:spacing w:before="0" w:after="0" w:line="20" w:lineRule="exact"/><w:rPr><w:sz w:val="2"/></w:rPr></w:pPr>', q)
        s = s[:ps[-1].start()] + q + s[ps[-1].end():]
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
<w:style w:type="paragraph" w:styleId="Pustaka"><w:name w:val="Pustaka"/>{BASE}<w:pPr><w:keepLines/><w:spacing w:line="240" w:lineRule="auto" w:after="240"/><w:ind w:left="720" w:hanging="720"/><w:jc w:val="left"/></w:pPr></w:style>
<w:style w:type="paragraph" w:styleId="TOC9"><w:name w:val="toc 9"/><w:basedOn w:val="Normal"/><w:next w:val="Normal"/><w:uiPriority w:val="39"/><w:unhideWhenUsed/><w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="7928"/></w:tabs><w:ind w:left="1430" w:right="567" w:hanging="1430"/></w:pPr></w:style>
<w:style w:type="character" w:styleId="VerbatimChar"><w:name w:val="Verbatim Char"/><w:rPr><w:rFonts w:ascii="Courier New" w:hAnsi="Courier New" w:cs="Courier New"/><w:sz w:val="20"/></w:rPr></w:style>
'''
styles = styles.replace('</w:styles>', extra + '</w:styles>')
styles = re.sub(r'(<w:style [^>]*w:styleId="TableofFigures">.*?)(</w:style>)', r'\1<w:pPr><w:tabs><w:tab w:val="right" w:leader="dot" w:pos="7928"/></w:tabs>'
                r'<w:ind w:left="1300" w:right="567" w:hanging="1300"/></w:pPr>\2', styles, count=1, flags=re.S)
# Daftar Isi: subbab ikut bertitik penuntun ke nomor halaman; baris lanjutan menggantung di bawah judul
for sid, left, hang in (('TOC1', 360, 360), ('TOC2', 960, 720), ('TOC3', 1380, 900)):
    styles = re.sub(r'(<w:style [^>]*w:styleId="%s">.*?)<w:pPr>.*?</w:pPr>' % sid,
                    lambda m: m.group(1) + f'<w:pPr><w:tabs><w:tab w:val="left" w:pos="{left}"/><w:tab w:val="right" w:leader="dot" w:pos="7928"/></w:tabs>'
                    f'<w:spacing w:after="0"/><w:ind w:left="{left}" w:right="567" w:hanging="{hang}"/></w:pPr>', styles, count=1, flags=re.S)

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

# properti Mendeley (gaya APA 6th) dari pandoc menggantikan milik template (gaya APA 7 dan pengguna lain)
custom = {'docProps/custom.xml': zbody.read('docProps/custom.xml').decode()} if 'docProps/custom.xml' in zbody.namelist() else {}
replace = {**custom, 'word/document.xml': doc, 'word/_rels/document.xml.rels': trels, 'word/styles.xml': styles,
           'word/settings.xml': settings, 'word/numbering.xml': numbering, '[Content_Types].xml': ctypes}
OUT.parent.mkdir(exist_ok=True)
with zipfile.ZipFile(OUT, 'w', zipfile.ZIP_DEFLATED) as z:
    for item in ztpl.infolist():
        data = replace[item.filename].encode() if item.filename in replace else ztpl.read(item.filename)
        z.writestr(item.filename, data)
    for name, data in media.items(): z.writestr(name, data)
print(f'OK -> {OUT.resolve().relative_to(HERE.resolve().parent.parent)}  ({len(bels)} elemen isi, {len(media)} gambar)')
