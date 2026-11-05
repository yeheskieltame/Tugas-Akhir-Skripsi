# Panduan Penulisan Skripsi, Aturan Mengikat

Rulebook hasil riset 2026-07-06. Sumber otoritas (urutan prioritas):
1. `Template Skripsi Baru.docx`, template resmi FTI UKDW (format & struktur FINAL).
2. Panduan Umum Penulisan Skripsi/Tesis/Disertasi UKDW 2022 + aturan prodi (Turnitin ≤30% syarat sidang).
3. `Kolokium_71220903.pdf`, proposal yang sudah lolos desk evaluation (struktur konten Bab 1–3).
4. Konvensi karya ilmiah Indonesia (PUEBI, paragraf, APA).

---

## 1. Format Fisik (terukur dari template .docx)

| Elemen | Aturan |
|---|---|
| Kertas | A4 (21 × 29,7 cm) |
| Margin | kiri 4 cm, atas 4 cm, kanan 3 cm, bawah 3 cm |
| Font isi | **Times New Roman 12 pt**: bawaan template (docDefaults sz 24 tanpa rFonts; font tema Calibri tidak dirujuk). Heading 3–4 template: Calibri (dicek dari styles.xml, 3 Nov 2026) |
| Font kode program | Courier New (hanya lampiran/potongan kode) |
| Rumus | equation editor (Cambria Math), bernomor per bab: (2.1), (3.4) |
| Spasi | 1,5 (default template); intisari/abstract & kutipan blok: 1 |
| Perataan | justify; awal paragraf menjorok (first-line indent) |
| Judul bab | "BAB I" + nama bab, 14 pt, bold, center, halaman baru |
| Sub-bab | 1.1., 1.1.1., bold, rata kiri, Title Case |
| No. halaman | romawi kecil (iii, iv, …) untuk halaman depan; angka arab mulai BAB I |

## 2. Struktur Dokumen (urutan wajib template)

Cover → Halaman Judul dalam → Pernyataan Keaslian (materai 10rb) → Halaman
Persetujuan (2 pembimbing, kode TI0366) → Halaman Pengesahan (dewan penguji,
Dekan Restyandito, Kaprodi Joko Purwadi) → Persetujuan Publikasi → Persembahan →
Motto → Kata Pengantar → Daftar Isi → Daftar Tabel → Daftar Gambar → **Intisari**
→ **Abstract** → BAB I–V → Daftar Pustaka → Lampiran A (kode sumber), B & C
(kartu konsultasi), D (lain-lain).

**Intisari/Abstract**: tepat 3 paragraf, maks 300 kata: (1) latar belakang,
(2) penelitian yang dilakukan, (3) hasil/simpulan. + kata kunci 3–6.

### Kerangka bab (template + disesuaikan penelitian ini)

- **BAB I PENDAHULUAN**: 1.1 Latar Belakang Masalah · 1.2 Perumusan Masalah ·
  1.3 Batasan Masalah · 1.4 Hipotesis · 1.5 Tujuan Penelitian · 1.6 Manfaat
  Penelitian · 1.7 Metodologi Penelitian (ringkas) · 1.8 Sistematika Penulisan.
- **BAB II TINJAUAN PUSTAKA DAN DASAR TEORI**: 2.1 Tinjauan Pustaka (≥3
  penelitian terkait + PERBEDAAN dengan penelitian ini, detail) · 2.2 Landasan
  Teori (detail, bukan sekadar definisi; rumus bernomor).
- **BAB III METODOLOGI PENELITIAN** (nama sub-bab boleh disesuaikan): objek/
  subjek penelitian, perancangan penelitian, diagram alir, pengumpulan data,
  preprocessing, feature engineering, arsitektur & pelatihan LSTM, perancangan
  pengujian (metrik prediksi + desain backtest), tabel metode (input-proses-
  output-tools).
- **BAB IV IMPLEMENTASI DAN PEMBAHASAN**: implementasi (lingkungan, data,
  kode), hasil pengujian & analisis (metrik, tabel, gambar dari notebook),
  pembahasan (interpretasi, kaitkan ke rumusan masalah & penelitian terdahulu).
- **BAB V KESIMPULAN DAN SARAN**: kesimpulan bernomor menjawab TIAP rumusan
  masalah; saran = keterbatasan + arah pengembangan.

## 3. Aturan Paragraf (konvensi karya ilmiah Indonesia)

1. **Satu paragraf = satu ide pokok.** Kalimat topik (biasanya di awal) +
   kalimat penjelas (data/contoh/argumen) + opsional kalimat penegas.
2. **Minimal 3 kalimat, ideal 3–7 kalimat.** Tidak boleh ada paragraf
   1–2 kalimat; paragraf >10 kalimat dipecah.
3. Kesatuan (semua kalimat mendukung ide pokok), kepaduan (transisi antar
   kalimat: "selanjutnya", "oleh karena itu", "berdasarkan hal tersebut"),
   kelengkapan (klaim selalu ditopang data/sitasi).
4. Antar paragraf mengalir logis; akhir sub-bab panjang diberi paragraf
   pengait ke bagian berikutnya.
5. Jangan memulai paragraf dengan kata rujukan tanpa acuan jelas ("Hal ini…"
   di awal paragraf baru dilarang).

## 4. Aturan Bahasa

- Ragam ilmiah baku (PUEBI): tidak ada bahasa percakapan, singkatan tidak resmi,
  atau kata ganti orang pertama ("saya", "kita") di bab isi. "Penulis" hanya di
  Kata Pengantar; bab isi memakai bentuk pasif atau "penelitian ini" /
  "peneliti" secara konsisten (pilih satu, default: pasif + "penelitian ini").
- Istilah asing dicetak *miring* saat pertama muncul, diberi padanan bila lazim:
  *yield farming*, *lending*, *stake and hold*. Istilah yang sudah diserap tidak
  miring. Konsisten satu istilah untuk satu konsep (imbal hasil = APY;
  jangan bergantian "keuntungan/return/yield" tanpa definisi).
- Singkatan didefinisikan saat pertama muncul: "Long Short-Term Memory (LSTM)",
  selanjutnya cukup "LSTM". Berlaku juga per bab pertama pemakaian.
- Angka: desimal pakai koma (5,29%), ribuan pakai titik (10.000), konsisten
  bahasa Indonesia; angka di awal kalimat ditulis huruf; satuan mata uang
  konsisten (US$).
- Kalimat efektif: satu kalimat satu gagasan; hindari kalimat >3 baris;
  hindari nominalisasi berlebihan dan "dimana/di mana" sebagai konjungsi.

## 5. Sitasi (mengikuti pola persis template FTI)

**Sitasi tidak diketik manual.** Tulis dengan sintaks pandoc; `build.sh` menjalankan
citeproc (APA 6 English, `artikel/referensi/apa-6th-edition.csl`, sama dengan Mendeley Cite "English (US)") lalu
`artikel/mendeley.lua` membungkus tiap sitasi menjadi field Mendeley Cite dan
Daftar Pustaka menjadi field bibliografi Mendeley. Metadata hanya dari
`artikel/referensi/referensi.json` (sama dengan artikel); `90_daftar_pustaka.md`
cukup berisi `::: {#refs}`.

- Parenthetical: `[@gudgeon2020]`; beberapa sumber: `[@auer2024; @werner2022]`.
  Citeproc otomatis menulis semua penulis (3–5) pada sitasi pertama dan et al. sesudahnya.
- Naratif (APA 6: nama di kalimat dengan "dan", hanya tahun di kurung): ketik nama
  penulis lalu tahun lewat `[-@kunci]` (fitur *suppress author* Mendeley):
  `Gudgeon et al. [-@gudgeon2020] meneliti …`. Sitasi pertama 3–5 penulis diketik
  lengkap: `Jia, You, Luo, Liu, dan Sun [-@jia2026]`; sesudahnya "et al.". Karena nama
  diketik, sesuaikan sendiri bila urutan sitasi pertama berubah.
- Setelah Refresh di Mendeley Cite, rapikan Daftar Pustaka:
  `python3 skripsi/draft/rapikan_mendeley.py <masuk.docx> <keluar.docx>`.
- Sumber baru: tambahkan ke `referensi.json` (dan PDF-nya ke `artikel/referensi/`), bukan ke daftar pustaka.

Template memakai **gaya APA dengan pola sitasi pertama menyebut semua penulis**
(pola APA ed. 6, contoh di template: "(Chrismanto, Delima, Santoso, Wibowo, &
Kristiawan, 2019)"), ikuti pola template, konsisten di seluruh dokumen:

- **Parenthetical**: (Nama, Tahun). Dua penulis: (Qin & Gervais, 2021).
  3–5 penulis: sitasi PERTAMA sebut semua, (Gudgeon, Perez, Harz, Livshits, &
  Gervais, 2020); sitasi berikutnya (Gudgeon et al., 2020). ≥6 penulis:
  langsung et al.
- **Naratif** (penulis jadi subjek kalimat): "Harvey et al. (2021) membuktikan
  bahwa …", gunakan "**dan**" (bukan &) di luar kurung: "Hochreiter dan
  Schmidhuber (1997)".
- **Multi-sumber sekaligus**: (Gudgeon et al., 2020; Qin et al., 2021), urut alfabet, pisah titik-koma.
- **Kutipan langsung** hanya untuk definisi penting yang rugi diparafrase:
  <40 kata → dalam tanda kutip + halaman: (Harvey et al., 2021, hlm. 12);
  ≥40 kata → paragraf blok menjorok, spasi 1, tanpa tanda kutip. Maksimalkan
  **parafrase** (wajib demi Turnitin ≤30%), parafrase = tulis ulang dengan
  struktur kalimat sendiri, bukan ganti sinonim.
- **Larangan**: sitasi sekunder ("dalam") kecuali sumber asli mustahil diakses;
  klaim angka/fakta tanpa sitasi; sitasi yang tidak ada di Daftar Pustaka
  (dan sebaliknya, daftar pustaka hanya berisi yang disitasi).
- Setiap paragraf tinjauan pustaka/landasan teori yang memuat klaim orang lain
  HARUS bersitasi; posisi sitasi menempel pada klaimnya, bukan ditumpuk di
  akhir paragraf.

## 6. Daftar Pustaka (APA)

- Urut alfabet nama belakang penulis pertama; hanging indent; spasi 1 dengan
  jarak antar entri.
- Jurnal: Nama, A. B., & Nama, C. (Tahun). Judul artikel. *Nama Jurnal*,
  *Vol*(No), hal–hal. https://doi.org/xxx
- Proceeding, buku, laporan, situs (dengan tanggal akses untuk sumber web
  dinamis seperti dokumentasi API).
- ⚠️ Daftar pustaka proposal TIDAK konsisten (entri Kitzler bergaya ACM, entri
  Bakare bergaya lain, DOI Wang salah format "https://10.1109/…"), WAJIB
  dirapikan ulang seragam APA saat dipakai di skripsi.
- Kelola dengan Zotero/Mendeley (disarankan eksplisit oleh template); simpan
  master `refs.bib`/RIS di repo agar reproducible.

## 7. Mencari & Menyeleksi Referensi (best practice)

1. Mesin: Google Scholar (operator "frasa", filter tahun), Scopus, SINTA
   (jurnal nasional), arXiv/SSRN untuk working paper DeFi.
2. **Prioritas sumber primer** (paper asli metode/temuan), bukan blog/medium;
   dokumentasi resmi protokol (Aave/Morpho docs) boleh untuk fakta teknis
   mekanisme, disitasi sebagai sumber web.
3. Kebaruan: mayoritas ≤10 tahun terakhir (ideal ≤5); pengecualian karya klasik
   fundamental (Hochreiter & Schmidhuber 1997; Sharpe 1994).
4. Hindari jurnal predator: cek indeksasi (Scopus/SINTA), kewajaran proses
   review; ragu → cari alternatif.
5. Snowballing: telusuri daftar pustaka paper kunci (mundur) dan "cited by"
   di Scholar (maju).
6. Verifikasi setiap entri: DOI hidup, nama & tahun benar, JANGAN mengutip
   paper yang tidak dibaca minimal abstrak+bagian relevannya. **Tidak boleh
   ada referensi fiktif.**

## 8. Tabel, Gambar, Rumus

- Penomoran per bab: Tabel 4.1, Gambar 4.2, Persamaan (3.1).
- Caption **tabel di atas** tabel; caption **gambar di bawah** gambar; sumber
  disitasi di caption bila bukan karya sendiri.
- SEMUA tabel/gambar/rumus wajib dirujuk di teks SEBELUM muncul ("… disajikan
  pada Tabel 4.1.") dan masuk Daftar Tabel/Gambar.
- Gambar hasil penelitian diekspor dari notebook (PNG resolusi cukup, ≥150 dpi);
  gaya visual konsisten (palet & font seragam, sudah dipenuhi notebook).
- Tabel diketik ulang sebagai tabel Word (bukan screenshot).

## 9. Anti-Plagiarisme (Turnitin ≤30%, syarat sidang)

- Semua narasi ditulis ulang dengan kalimat sendiri, TERMASUK dari proposal
  sendiri (bagian proposal boleh diadaptasi tetapi diparafrase & diperbarui
  sesuai penelitian final).
- Kutipan langsung dibatasi seminimal mungkin.
- Rumus, tabel data, kode tidak memicu Turnitin, tetapi deskripsi di sekitarnya
  harus orisinal.

## 10. Penyesuaian Wajib dari Proposal → Skripsi (jujur & dijustifikasi)

Bab 3–4 mendeskripsikan yang BENAR-BENAR dilakukan; perubahan dari proposal
dijelaskan dengan alasan (praktik akademik yang benar, bukan aib):

| Proposal | Realisasi | Justifikasi |
|---|---|---|
| 3 protokol (Aave, Moonwell, Compound) | 5 pool USDC (+ Morpho, Fluid) | Moonwell/Compound TVL runtuh ($2,4jt/$0,8jt); Morpho & Fluid kini likuiditas utama Base |
| Data 12 bulan | 627–971 hari/pool (test 183 hari) | ketersediaan data lebih panjang → uji lebih kuat |
| Utilization rate dari Dune | fitur turunan APY/TVL + makro ETH | endpoint historis berbayar; fitur pengganti terbukti cukup |
| MinMaxScaler | StandardScaler (fit di train saja) | mencegah kebocoran; robust utk delta |
| LSTM 3 lapis 128/64/32, MSE | 1 lapis 32–64/protokol (grid search), Huber, target delta | data ~500 sampel/protokol; kurva konvergen; MAPE membaik |
| Split 70/15/15 | split by-date (train → Jul'25, val 5 bln, test 6 bln) | periode uji identik antar protokol (syarat backtest adil) |
| Threshold 2% | ambang 0,5 pp + rebalance 14 hari (dipilih di kisi validasi 10×6 dengan biaya riil rerata, pemecah seri: ambang terendah lalu k terendah) | dipilih berbasis data validasi, bukan angka arbitrer |
| Fee $0,01–0,05/tx | biaya riil = mean harian biaya transaksi sukses ke Aave V3 Pool Base (Dune base.transactions); skenario pembanding: tanpa biaya, Q₀,₁₀, Q₀,₉₀, tetap US$0,30 (pesimis); efisiensi reward 99% | biaya diukur dari data *on-chain*, bukan asumsi |
| Benchmark equal-weight hold | 5 hold individual + basket + rotasi naif | pembanding lebih ketat & kontrol eksperimen |

## 11. Sumber Angka (single source of truth)

Semua angka hasil di Bab 4 HANYA dari output notebook ter-commit
(`notebooks/01–03`, `models/metrics.csv`): akurasi test (100−MAPE): Aave 91,9 ·
Fluid 90,3 · Morpho 89,4 · Compound 84,0 · Moonwell 82,5; backtest 183 hari:
biaya utama = riil rerata harian (Dune, Aave V3 Pool Base): Rotasi murni 5,44%/thn (34 pindah, US$0,93) > LSTM+ambang 5,33 (2 pindah) > Hold Fluid 5,26 > Rotasi naif 5,05 (4 pindah) > …; skenario: tanpa biaya murni 5,46/ambang 5,34; biaya tetap US$0,30 (skenario pesimis) murni 5,25/ambang 5,32;
DirAcc ~54%; akurasi pemilihan protokol 50,3%; sensitivitas modal×gas &
efisiensi reward. Dilarang menulis angka dari ingatan.

## 12. Alur Kerja Penulisan

1. Draf per bab dalam Markdown di `skripsi/draft/` (versi git) →
2. Build ke .docx dengan pandoc + reference-doc dari template UKDW →
3. Finalisasi halaman administratif (materai, tanda tangan) manual di Word.
Urutan penulisan: Bab III → IV → II → I → V → Intisari/Abstract → halaman depan
(bab hasil ditulis dulu selagi angka segar; pendahuluan & abstrak terakhir agar
konsisten dengan isi).
