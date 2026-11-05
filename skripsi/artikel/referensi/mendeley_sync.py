#!/usr/bin/env python3
"""Isi pustaka Mendeley dari referensi.json lewat API resmi Mendeley (dev.mendeley.com), lengkap dengan PDF.

Sekali pakai:
  1. Daftarkan aplikasi di https://dev.mendeley.com/myapps.html
     (Redirect URL: http://localhost:8765/callback). Skrip menanyakan ID dan secret saat pertama
     dijalankan, lalu menyimpannya di .mendeley_app.json (lokal, tidak di-commit).
  2. python3 skripsi/artikel/referensi/mendeley_sync.py
     Browser terbuka -> login Mendeley -> Allow. Skrip membuat 25 dokumen, mengunggah PDF,
     memverifikasi isi dari server, dan menulis mendeley_ids.json (kunci -> id dokumen Mendeley).
Dokumen yang judulnya sudah ada di pustaka tidak dibuat dua kali, melainkan ditimpa dengan metadata lengkap; PDF yang sudah terlampir tidak diunggah ulang.
Hanya pustaka standar Python.
"""
import base64, html, http.server, json, os, re, secrets, socket, sys, urllib.error, urllib.parse, urllib.request, webbrowser

HERE = os.path.dirname(os.path.abspath(__file__))
API = 'https://api.mendeley.com'
REDIRECT = 'http://localhost:8765/callback'   # bukan 5000: di macOS port 5000 dipakai AirPlay Receiver
APP, TOKEN = os.path.join(HERE, '.mendeley_app.json'), os.path.join(HERE, '.mendeley_token.json')
UA = {'User-Agent': 'skripsi-mendeley-sync/1.0 (python-urllib)'}   # tanpa ini Cloudflare Mendeley menolak (error 1010)
TYPE = {'article-journal': 'journal', 'paper-conference': 'conference_proceedings', 'webpage': 'web_page', 'report': 'report'}

def plain(s): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', '', s or ''))).strip()

def to_mendeley(r):
    """CSL-JSON -> dokumen Mendeley. Kolom yang dibaca gaya sitasi Mendeley (cite.worker.js):
    source->container-title, city->publisher-place, revision->number, websites[0]->URL, accessed."""
    d = {'type': TYPE[r['type']], 'title': plain(r['title'])}
    people = lambda ns: [{'last_name': n['literal']} if 'literal' in n else {'first_name': n['given'], 'last_name': n['family']} for n in ns]
    d['authors'] = people(r['author'])
    if r.get('editor'): d['editors'] = people(r['editor'])
    dp = r['issued']['date-parts'][0]
    d['year'] = dp[0]
    if len(dp) > 1: d['month'] = dp[1]
    if len(dp) > 2: d['day'] = dp[2]
    for csl, m in [('container-title', 'source'), ('volume', 'volume'), ('issue', 'issue'), ('page', 'pages'), ('publisher', 'publisher'),
                   ('publisher-place', 'city'), ('genre', 'genre'), ('number', 'revision'), ('abstract', 'abstract'), ('language', 'language')]:
        if r.get(csl): d[m] = plain(str(r[csl]))
    if r.get('keyword'): d['keywords'] = [k.strip() for k in r['keyword'].split(',') if k.strip()]
    if r.get('URL'): d['websites'] = [r['URL']]
    if r.get('accessed'): d['accessed'] = '-'.join('%02d' % p for p in r['accessed']['date-parts'][0])
    ids = {}
    for csl, m in [('DOI', 'doi'), ('ISSN', 'issn'), ('ISBN', 'isbn'), ('PMID', 'pmid')]:
        if r.get(csl): ids[m] = r[csl]
    ax = re.search(r'arXiv:\s*(\S+)', r.get('note', ''))
    if ax: ids['arxiv'] = ax.group(1)
    if ids: d['identifiers'] = ids
    return d

def request(method, path, token, body=None, headers=None, raw=False):
    req = urllib.request.Request(path if path.startswith('http') else API + path, data=body, method=method,
                                 headers={**UA, 'Authorization': 'Bearer ' + token, **(headers or {})})
    try:
        with urllib.request.urlopen(req, timeout=120) as f:
            data = f.read(); return f.status, (data if raw else (json.loads(data) if data else None)), f.headers
    except urllib.error.HTTPError as e:
        raise SystemExit(f'{method} {path} gagal: HTTP {e.code} {e.read().decode(errors="ignore")[:400]}')

def token_from(app, form):
    auth = base64.b64encode(f"{app['client_id']}:{app['client_secret']}".encode()).decode()
    req = urllib.request.Request(API + '/oauth/token', data=urllib.parse.urlencode(form).encode(), method='POST',
                                 headers={**UA, 'Authorization': 'Basic ' + auth, 'Content-Type': 'application/x-www-form-urlencoded'})
    with urllib.request.urlopen(req, timeout=60) as f: tok = json.load(f)
    json.dump(tok, open(TOKEN, 'w')); os.chmod(TOKEN, 0o600); return tok['access_token']

def login(app):
    if os.path.exists(TOKEN):   # coba perpanjang token lama dulu (berlaku 1 jam)
        try: return token_from(app, {'grant_type': 'refresh_token', 'refresh_token': json.load(open(TOKEN))['refresh_token'], 'redirect_uri': REDIRECT})
        except Exception: pass
    state, got = secrets.token_urlsafe(16), {}
    class H(http.server.BaseHTTPRequestHandler):
        def do_GET(self):
            q = urllib.parse.parse_qs(urllib.parse.urlparse(self.path).query); got.update({k: v[0] for k, v in q.items()})
            self.send_response(200); self.send_header('Content-Type', 'text/html; charset=utf-8'); self.end_headers()
            self.wfile.write('<h3>Izin Mendeley diterima. Tutup tab ini dan kembali ke terminal.</h3>'.encode())
        def log_message(self, *a): pass
    class Dual(http.server.HTTPServer):   # dengarkan IPv6 dan IPv4 sekaligus: browser bisa membuka localhost sebagai ::1 atau 127.0.0.1
        address_family = socket.AF_INET6
        def server_bind(self):
            self.socket.setsockopt(socket.IPPROTO_IPV6, socket.IPV6_V6ONLY, 0); super().server_bind()
    srv = Dual(('::', 8765), H)
    url = API + '/oauth/authorize?' + urllib.parse.urlencode({'client_id': app['client_id'], 'redirect_uri': REDIRECT, 'response_type': 'code', 'scope': 'all', 'state': state})
    print('Membuka browser untuk login Mendeley...\n  (kalau tidak terbuka, salin alamat ini ke browser)\n ', url)
    webbrowser.open(url)
    while 'code' not in got and 'error' not in got: srv.handle_request()
    if got.get('state') != state or 'code' not in got: raise SystemExit(f'Login dibatalkan atau tidak sah: {got}')
    return token_from(app, {'grant_type': 'authorization_code', 'code': got['code'], 'redirect_uri': REDIRECT})

def main():
    if not os.path.exists(APP):   # pertama kali: tanya ID dan secret aplikasi, simpan lokal (tidak di-commit)
        import getpass
        app = {'client_id': input('Application ID (angka dari dev.mendeley.com): ').strip(),
               'client_secret': getpass.getpass('Secret (tidak tampil saat diketik): ').strip()}
        json.dump(app, open(APP, 'w')); os.chmod(APP, 0o600)
    app = json.load(open(APP)); tok = login(app)
    refs = json.load(open(os.path.join(HERE, 'referensi.json')))
    _, existing, _ = request('GET', '/documents?view=all&limit=500', tok, headers={'Accept': 'application/vnd.mendeley-document.1+json'})
    by_title = {re.sub(r'\W', '', d['title'].lower()): d for d in existing}
    ids, laporan = {}, []
    for r in refs:
        want = to_mendeley(r); key = re.sub(r'\W', '', want['title'].lower())
        doc = by_title.get(key)
        hdr = {'Content-Type': 'application/vnd.mendeley-document.1+json', 'Accept': 'application/vnd.mendeley-document.1+json'}
        if doc:   # sudah ada (mis. hasil impor BibTeX yang kolomnya kosong): timpa dengan metadata lengkap
            _, doc, _ = request('PATCH', f"/documents/{doc['id']}", tok, json.dumps(want).encode(), hdr)
        else:
            _, doc, _ = request('POST', '/documents', tok, json.dumps(want).encode(), hdr)
        ids[r['id']] = doc['id']
        _, files, _ = request('GET', f"/files?document_id={doc['id']}", tok, headers={'Accept': 'application/vnd.mendeley-file.1+json'})
        pdf = os.path.join(HERE, r['id'] + '.pdf')
        if not files and os.path.exists(pdf):
            request('POST', '/files', tok, open(pdf, 'rb').read(), {'Content-Type': 'application/pdf',
                    'Content-Disposition': f'attachment; filename="{r["id"]}.pdf"', 'Link': f'<{API}/documents/{doc["id"]}>; rel="document"',
                    'Accept': 'application/vnd.mendeley-file.1+json'})
        # verifikasi: baca ulang dari server dan bandingkan tiap kolom yang dikirim (keywords diurutkan server, jadi dibandingkan tanpa urutan)
        _, got, _ = request('GET', f"/documents/{doc['id']}?view=all", tok, headers={'Accept': 'application/vnd.mendeley-document.1+json'})
        _, files, _ = request('GET', f"/files?document_id={doc['id']}", tok, headers={'Accept': 'application/vnd.mendeley-file.1+json'})
        beda = [k for k, v in want.items() if k != 'identifiers' and (sorted(got.get(k) or []) != sorted(v) if k == 'keywords' else got.get(k) != v)] + \
               [f'identifiers.{k}' for k, v in want.get('identifiers', {}).items() if (got.get('identifiers') or {}).get(k) != v]
        laporan.append((r['id'], 'ada' if files else 'TIDAK ADA', beda))
    json.dump(ids, open(os.path.join(HERE, 'mendeley_ids.json'), 'w'), indent=1)
    print(f'\n{"referensi":16} {"PDF":10} kolom yang berbeda dari referensi.json')
    for k, f, b in laporan: print(f'{k:16} {f:10} {", ".join(b) or "-"}')
    print(f'\n{len(ids)} dokumen di Mendeley, {sum(f == "ada" for _, f, _ in laporan)} dengan PDF. ID tersimpan di mendeley_ids.json.')

if __name__ == '__main__':
    main()
