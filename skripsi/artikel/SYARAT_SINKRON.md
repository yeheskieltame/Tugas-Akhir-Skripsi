---
title: "Syarat Jurnal Sinkron dan Status Kesiapan Naskah"
subtitle: "Bahan diskusi bimbingan, 17 Oktober 2026"
---

**Mahasiswa:** Yeheskiel Yunus Tame (71220903), Informatika UKDW\
**Naskah:** *Analysis of LSTM-Based USDC Lending Yield Rotation Across Protocols on the Base Blockchain* (EN) / *Analisis Rotasi Imbal Hasil Lending USDC Antar Protokol Berbasis LSTM di Blockchain Base* (ID, judul dari bimbingan 4)\
**Berkas yang dinilai:** `skripsi/artikel/build/sinkron_draft_en.pdf` dan `sinkron_draft_id.pdf` (hasil build 2 November 2026, setelah revisi bimbingan 4 dan 5)

Dokumen ini mengumpulkan **semua** aturan Sinkron dari setiap sumber resminya, lalu mencocokkan naskah dengan tiap aturan. Pengecekan dilakukan tiga lapis: hitungan otomatis dengan skrip, audit independen oleh pemeriksa kedua yang tidak melihat hasil pertama, lalu setiap temuan penting diverifikasi ulang ke sumber aslinya (PDF referensi, data, atau tampilan PDF naskah).

**Keterangan status:** ✅ memenuhi · ❌ belum memenuhi · ⚠️ berisiko / bergantung tafsir · — tidak berlaku

**Patokan (keputusan penulis, 16 Oktober 2026):** aturan di **halaman web Sinkron [W] adalah acuan utama**. Template [T]/[TF] dipakai untuk hal yang tidak diatur web; bila keduanya bertentangan, web yang diikuti (Bagian 6).

# 1. Sumber aturan

| Kode | Sumber | Lokasi |
|----|------------------------------|----------------|
| **[T]** | Template Sinkron (pembaruan Juni 2021), formulir *Authors Submission Checklist* butir 1.1–12.2. Template menulis: "PLEASE FILL THE FORM BELOW AND DO NOT REMOVE THIS FROM MANUSCRIPT". | `skripsi/artikel/Template_Sinkron.docx`, halaman awal |
| **[TF]** | Template Sinkron, petunjuk format di badan template (judul, gambar, tabel, persamaan, daftar pustaka) | berkas yang sama, setelah formulir |
| **[W]** | Halaman *Author Guidelines* dan *Submission Preparation Checklist* di OJS Sinkron | https://jurnal.polgan.ac.id/index.php/sinkron/about/submissions (diakses 16 Oktober 2026) |
| **[P]** | Contoh artikel terbit di Sinkron, acuan tata letak: Priadinata dkk. (2025), *Sinkron* 9(3), 1024–1035 | `skripsi/artikel/referensi/priadinata2025.pdf` |
| **[S]** | Status indeks jurnal: Scimago/Scopus dan SINTA | tautan per jurnal di Bagian 7 |

# 2. Ringkasan

| Kelompok | Jumlah aturan dinilai | ✅ | ❌ | ⚠️ |
|----------------------------------|------------|--------------|--------------|--------|
| Checklist template [T] (Bagian 3) | 48 | EN 38 · ID 37 | EN 4 · ID 5 | 6 |
| Format badan template [TF] + contoh terbit [P] (Bagian 4) | 12 | 5 | 5 | 2 |
| **Halaman web [W] (Bagian 5, acuan utama)** | 22 | 19 | 0 | 3 |

**Prioritas sebelum submit:**

1. Isi naskah yang keliru (Bagian 8): ~~deskripsi Jia dkk. dan Priadinata dkk.~~ **sudah diperbaiki 16 Oktober 2026 bersama seluruh sitasi yang hanya didukung sebagian (Bagian 8.1)**; Dune Analytics juga sudah disitasi (Bagian 8.2); tersisa dua klaim kesimpulan dan jumlah hari.
2. ~~Referensi 5 tahun terakhir 65,2%~~ **sudah diperbaiki 16 Oktober 2026: 88,0%** (Bagian 7). Mohon tinjau kesesuaian 6 referensi pengganti.
3. ~~Tabel 8 buah (maksimal 6)~~ **sudah 6 tabel (bimbingan 5)**: data sebelum dan sesudah pembersihan ditulis sebagai teks.
4. Formulir *Authors Submission Checklist* belum disertakan; placeholder nama/email pembimbing masih ada.
5. Format belum mengikuti template: ukuran judul, heading, garis tabel, nomor persamaan.
6. ~~Aturan web belum dipenuhi (abstrak tanpa singkatan/merek, kata kunci, 3–5 penelitian terdahulu, Literature Review)~~ **sudah disesuaikan 16 Oktober 2026 (Bagian 8.3)**. Ukuran huruf kembali ke **10 pt** pada 3 November 2026 setelah dicek ke template dan artikel terbit (Bagian 8.5).
7. Tingkat plagiarisme belum dicek (catatan web).

# 3. Checklist template [T]

| No | Syarat (ringkas dari template) | EN | ID | Bukti / keterangan | Tindakan |
|----|--------------------------|----|----|------------------------------------|------------------|
| 1.1 | Memakai template Sinkron terbaru (Juni 2021) | ⚠️ | ⚠️ | Header, footer, margin, dan ukuran kertas diambil dari template, tetapi gaya judul/heading masih gaya pandoc (lihat Bagian 4) | Samakan gaya dengan template |
| 1.2 | Pendahuluan, (Tinjauan Pustaka), Metode, Hasil, Pembahasan, Kesimpulan di bagian terpisah | ✅ | ✅ | INTRODUCTION, LITERATURE REVIEW, METHOD, RESULT, DISCUSSIONS, CONCLUSION | — |
| 1.3 | Tanpa *bullet*/penomoran di teks | ✅ | ✅ | Tidak ada daftar; "First…Fifth" ditulis sebagai prosa | — |
| 1.4 | Panjang 6–12 halaman | ✅ | — | EN: artikel 12 halaman (hitungan Word 3 November 2026, di luar halaman formulir checklist) | — |
| 2.1 | Judul ringkas, tanpa singkatan kecuali standar, maks. 14 kata | ✅ | ✅ | EN 13 kata, ID 13 kata; judul ditetapkan pada bimbingan 4. "LSTM" sudah pernah dipakai di judul Sinkron [P] | — |
| 2.2 | Semua penulis tercantum; ada penulis korespondensi | ❌ | ❌ | Masih ada `[Nama Dosen Pembimbing 1]`, `[Nama Dosen Pembimbing 2]`; tanda * ada pada penulis pertama | Isi nama pembimbing |
| 2.3 | Semua penulis mencantumkan e-mail | ❌ | ❌ | Masih ada `[email pembimbing 1]`, `[email pembimbing 2]` | Isi e-mail |
| 2.4 | Afiliasi satu baris (institusi + negara); alamat lengkap satu baris di bawahnya | ⚠️ | ⚠️ | Afiliasi satu baris ✅. Baris alamat lengkap belum ada, tetapi contoh terbit [P] juga tidak memakainya | Tanyakan perlu/tidak |
| 2.5 | Judul *Capitalize Each Word*, kata sambung huruf kecil | ✅ | ✅ | Hanya "on"/"di" huruf kecil | (ID: "Antar Protokol" → "Antarprotokol" sesuai PUEBI, opsional) |
| 2.6 | Tempat/waktu tidak di judul kecuali spesifik | ✅ | ✅ | "Base" adalah objek penelitian | — |
| 3.1 | Abstrak 200–250 kata | ✅ | ✅ | EN 242, ID 226 | — |
| 3.2 | Abstrak terstruktur: latar, tujuan, metode, hasil, kesimpulan | ✅ | ✅ | Kalimat 1 latar, 2 tujuan, 3–4 metode, 5 hasil, 6–8 kesimpulan | — |
| 3.3 | Kata kunci minimal 5 | ✅ | ✅ | 5 kata kunci, masing-masing satu kata (juga memenuhi [W] "maximum of 5 words") | — |
| 3.4 | Semua kata kunci muncul di abstrak | ✅ | ✅ | 5/5 | — |
| 3.5 | Kata kunci urut alfabet | ✅ | ✅ | | — |
| 3.6 | Gabungan kata kunci mewakili isi | ✅ | ✅ | | — |
| 3.7 | Kata kunci bukan kata sifat | ✅ | ✅ | Semua kata benda | — |
| 4.1 | Konteks/objek penelitian sesuai judul | ✅ | ✅ | Paragraf 1 | — |
| 4.2 | Alasan pentingnya penelitian | ✅ | ✅ | Paragraf 2–3 | — |
| 4.3 | Celah penelitian dan beda dengan studi terdahulu | ✅ | ✅ | "None of these studies turns a yield forecast into an allocation decision…" | — |
| 4.4 | Tujuan/kontribusi eksplisit | ✅ | ✅ | Paragraf 5 (kontribusi + pertanyaan penelitian) | — |
| 4.5 | Pendahuluan 300–700 kata | ✅ | ✅ | EN 615, ID 554 | — |
| 5.1 | Tinjauan pustaka (opsional; jika ada, min. 6 paper terbaru) | ✅ | ✅ | Ada (diwajibkan struktur [W]): EN 311 kata, ID 291 kata; 6 paper terbit 2022–2024 (Saengchote, Chen, Mienye, Hewamalage, Gangwal, Thibault) | — |
| 6.1 | Mengutip sumber pemilihan metode | ✅ | ✅ | Hochreiter & Schmidhuber, Hewamalage dkk., Sharpe, Base | — |
| 6.2 | Menjelaskan cara memperoleh data | ✅ | ✅ | DefiLlama dan Dune Analytics disitasi; Ante & Saggu (2024) sebagai preseden pemakaian Dune (Bagian 8.2) | — |
| 6.3 | Prosedur kronologis dan jelas | ✅ | ✅ | | — |
| 6.4 | Cara hasil diukur/diuji/dievaluasi | ✅ | ✅ | Persamaan (3), (8), (9) | — |
| 7.1 | Hasil berurutan logis | ✅ | ✅ | | — |
| 7.2 | Hasil berupa narasi/tabel/grafik, hindari data mentah | ✅ | ✅ | Sampel data dan statistik setelah pembersihan kini ditulis sebagai teks (bimbingan 5) | — |
| 8.1 | Penjelasan dan analisis mendalam | ✅ | ✅ | | — |
| 8.2 | Perbandingan dengan studi lain | ✅ | ✅ | Pembahasan membandingkan dengan Gudgeon, Thibault, Jaquart, Cousaert, Priadinata, Heimbach; deskripsi sudah diperbaiki (Bagian 8.1) | — |
| 8.3 | Keterbatasan penelitian | ✅ | ✅ | Paragraf keterbatasan | — |
| 9.1 | Kontribusi dan jawaban pertanyaan penelitian | ⚠️ | ⚠️ | Ada, tetapi **dua klaim tidak sesuai Tabel 8** (Bagian 8) | Perbaiki kalimat |
| 10.1 | Ucapan terima kasih/pendanaan | ✅ | ✅ | "received no external funding" | — |
| 11.1 | Pakai Mendeley, gaya APA 6th, cek metadata | ✅ | ✅ | 36 sitasi + daftar pustaka sebagai field Mendeley; metadata dikurasi manual dari Crossref/DataCite | Konversi ulang dengan Mendeley Cite dari build terbaru |
| 11.2 | Data referensi lengkap, nama jurnal tanpa singkatan, DOI | ✅ | ✅ | 21/21 DOI yang tersedia tercantum dan valid | (Opsional: nomor seri LNCS Bartoletti, nomor artikel Seck) |
| 11.3a | Minimal 15 referensi | ✅ | ✅ | 25 | — |
| 11.3b | ≥80% artikel jurnal/konferensi | ✅ | ✅ | 20/25 = 80,0%, tepat di batas (tidak dihitung: 3 halaman web, standar NIST, preprint Jia) | Jangan menambah referensi non-jurnal tanpa menambah jurnal |
| 11.3c | ≥80% terbit 5 tahun terakhir | ✅ | ✅ | 22/25 = 88,0% (batas November 2021) setelah 6 referensi lama diganti (Bagian 7) | — |
| 11.4 | >50% dari sumber kredibel (SinkrOn, ScienceDirect, IEEE, ACM, Springer, Scopus, Clarivate, SINTA 1/2) | ✅ | ✅ | 19/25 = 76,0% (Bagian 7) | — |
| 12.1 | Format gambar dan tabel sesuai | ✅ | ✅ | Garis horizontal atas, bawah kepala, dan bawah; keterangan gambar di bawah, judul tabel di atas, rata tengah; tidak ada judul kolom terpotong (dicek di render 3 November 2026) | — |
| 12.2 | Gambar berdiri sendiri (*self-explanatory*) | ⚠️ | ⚠️ | Keterangan Gambar 3 menyebut "on the test period", padahal grafik mencakup Sep 2025–Jul 2026 | Perbaiki keterangan |
| 12.3 | Gambar terbaca saat daring/cetak | ✅ | ❌ | Resolusi efektif ≥340 dpi. **ID: Gambar 2 hanya ±7,5 cm (5 panel), teks sumbu tak terbaca** | Perbesar Gambar 2 ID |
| 12.4 | Gambar bebas masalah hak cipta | ✅ | ✅ | Semua gambar buatan sendiri | — |
| 12.5 | Semua gambar/tabel dirujuk di teks | ✅ | ✅ | Gambar 1–5, Tabel 1–8 | — |
| 12.6 | Maksimal 6 gambar dan 6 tabel (lebih dari itu beri alasan) | ✅ | ✅ | Gambar 5, tabel 6. Setiap sel tabel berisi satu nilai (bimbingan 5) | — |
| 12.1* | Tanpa salah ketik/tata bahasa | ⚠️ | ⚠️ | Belum dicek dengan Grammarly/Word | Jalankan pemeriksa bahasa |
| 12.2* | Kalimat langsung dan pendek | ⚠️ | ⚠️ | Rata-rata ±30 kata/kalimat (EN), 37 kalimat >40 kata | Pecah kalimat panjang |

\* Template memakai nomor 12 dua kali (Tables and Figures, lalu Languages).

# 4. Format di badan template [TF] dan contoh terbit [P]

| Aturan | Sumber | Naskah | Status |
|------------------------------------|----------|----------------------------------------|--------------|
| Judul Times New Roman *regular* 24 pt, maks. 12 kata | [TF] | TNR regular **28 pt**; EN 13, ID 13 kata ([W] maks. 14 diutamakan) | ❌ ukuran |
| Heading bab (METHOD, RESULT, …) | [P] tebal, rata tengah, seukuran teks | 20 pt, tidak tebal, rata kiri | ❌ |
| Teks badan TNR ±10 pt, rata kanan-kiri | [TF], [P] | TNR 10 pt, *justify*, inden baris pertama 360 twip, tanpa spasi antarparagraf (Bagian 8.5) | ✅ |
| Abstrak satu paragraf | [TF] | Satu paragraf | ✅ |
| Gambar bernomor angka Arab, keterangan **di bawah** gambar | [TF] | Sesuai | ✅ |
| Keterangan gambar satu baris di tengah, lebih dari satu baris rata kiri | [TF] | Semua rata kiri dan miring | ⚠️ |
| Gambar 300 dpi, PNG/JPEG | [TF] | PNG; metadata 200–220 dpi, resolusi efektif saat ditempatkan ≥340 dpi | ✅ (metadata bisa diset 300) |
| Gambar di atas/bawah halaman, dekat rujukan pertama | [TF] | Di dekat rujukan | ✅ |
| Judul tabel **di atas** tabel, rata kiri | [TF] | Sesuai | ✅ |
| Tabel hanya garis horizontal: di bawah kepala tabel **serta tepat di atas dan di bawah tabel** | [TF] | Hanya garis di bawah kepala tabel | ❌ |
| Persamaan dengan *equation editor*, nomor "(n)" di **sisi kanan** halaman | [TF] | Nomor menempel di samping rumus, tidak di margin kanan | ❌ |
| Rujuk persamaan sebagai "(1)", bukan "Eq. (1)", kecuali di awal kalimat | [TF] | EN: "Equation 6" di judul Tabel 7. ID: "Persamaan (n)" di tengah kalimat 10 kali | ❌ |

# 5. Aturan di halaman web Sinkron [W] (acuan utama)

Kutipan diambil langsung dari halaman *Submissions* (Submission Preparation Checklist dan Author Guidelines), diakses 16 Oktober 2026.

| No | Aturan web (kutipan) | Naskah | Status |
|----|----------------------------------------|--------------------------------------------|----------------|
| W1 | "has not been previously published, nor is it before another journal" | Ya | ✅ |
| W2 | "OpenOffice, Microsoft Word, or RTF document file format" | .docx | ✅ |
| W3 | "Where available, URLs for the references have been provided" | 25/25 punya DOI atau URL | ✅ |
| W4 | "single-spaced; uses a 12-point font; employs italics, rather than underlining" | Spasi tunggal, miring. Huruf **10 pt** mengikuti template dan 5 dari 6 artikel terbit Okt 2026; "12-point" adalah teks baku OJS yang tidak diterapkan di artikel terbit | ⚠️ sengaja ikut template/artikel terbit |
| W5 | "figures, and tables are placed within the text at the appropriate points" | Sesuai | ✅ |
| W6 | Judul "a maximum of 14 words" | EN 13, ID 13 kata | ✅ |
| W7 | Penulis "maximum ... 5 person", nama "without being followed by the Academic Title" | 3 penulis, tanpa gelar; nama pembimbing belum diisi | ⚠️ isi tanpa gelar |
| W8 | Abstrak merangkum "Introduction, Problems, Methods ..., Result, Discussion and Conclusions" | Sesuai | ✅ |
| W9 | "The abstract is not permitted to use abbreviations" | APY dan LSTM ditulis lengkap, tanpa singkatan lain | ✅ (diperbaiki 16 Okt) |
| W10 | "not permitted to include trademark" | "Base network" diganti "a Layer-2 blockchain network" | ✅ (diperbaiki 16 Okt) |
| W11 | "not permitted to contain citations" | Tanpa sitasi | ✅ |
| W12 | "The number of words in the abstract must range between 200-250 words" | EN 242, ID 226 | ✅ |
| W13 | "Keyword ... contains a maximum of 5 words" | EN: Backtesting; Blockchain; Forecasting; Stablecoin; Yield. ID: Peramalan menggantikan Forecasting. 5 kata | ✅ (diperbaiki 16 Okt) |
| W14 | Pendahuluan: "phenomena, problems ..., 3-5 previous research, and solutions offered" | Paragraf penelitian terdahulu memuat 5 studi: Gudgeon, Heimbach, Makarov & Schoar, Priadinata, Jia. Hewamalage dipindah ke Tinjauan Pustaka | ✅ (diperbaiki 16 Okt) |
| W15 | Literature Review: "theories that support the research" | Bagian baru LITERATURE REVIEW / TINJAUAN PUSTAKA: model suku bunga *lending*, LSTM dan evaluasi peramalan, biaya Layer-2, Sharpe ratio | ✅ (ditambahkan 16 Okt) |
| W16 | Proposed Method | METHOD | ✅ |
| W17 | Result and Discussion | RESULT dan DISCUSSIONS (judul bagian mengikuti template) | ✅ |
| W18 | Conclusion and Suggestion: "suggestions for further research" | Saran penelitian lanjutan di akhir kesimpulan | ✅ |
| W19 | Referensi: "national journal, international journals, and books"; "Please use APA Citation style" | APA 6. 1 jurnal nasional (Sinkron), 19 jurnal/prosiding internasional, 3 halaman web, 1 standar NIST, 1 preprint | ⚠️ web tidak menyebut halaman web/standar/preprint |
| W20 | "must use the bibliography of 5 years back with a minimum of 15 bibliography" | Tafsir penulis: minimal 15 referensi terbit ≤5 tahun → 22 referensi (≥ November 2021). Tiga referensi lama dipertahankan | ✅ (konfirmasi dosen) |
| W21 | Catatan: "English Translation" | Versi EN tersedia dan menjadi versi kirim | ✅ |
| W22 | Catatan: "Level of Plagiarism" | Belum dicek | ⚠️ cek Turnitin |
| W23 | Catatan: "Template Suitability" | Lihat Bagian 3–4 | — |

# 6. Konflik antarsumber dan keputusannya (patokan web)

| Hal | Template [T]/[TF]/[P] | Web [W] | Keputusan |
|--------------|----------------------|----------------------|------------------------------------------|
| Jumlah kata kunci | [T] 3.3: minimal 5 kata kunci | Maksimal 5 **kata** | 5 kata kunci satu kata: memenuhi keduanya |
| Panjang judul | [TF]: maks. 12 kata | Maks. 14 kata | **Ikut web**: judul 13 kata (ditetapkan pada bimbingan 4) |
| Ukuran huruf | [TF] dan [P]: 10 pt | 12 pt | **Ikut template dan artikel terbit: 10 pt** (keputusan 3 November 2026; 5 dari 6 artikel terbit Okt 2026 memakai 10 pt) |
| Panjang naskah | [T] 1.4: 6–12 halaman | Tidak mengatur | Dihitung ulang setelah kembali ke 10 pt; artikel terbit Okt 2026: 8–17 halaman |
| Singkatan dan merek di abstrak | Tidak mengatur | Dilarang | **Ikut web**: ditulis lengkap, tanpa merek |
| Penelitian terdahulu di pendahuluan | [T] 4.3: cukup jelaskan celah | 3–5 penelitian | **Ikut web**: tepat 5 |
| Tinjauan pustaka | [T] 5.1: opsional | Dicantumkan sebagai bagian | **Ikut web**: ditambahkan |
| Referensi 5 tahun | [T] 11.3: ≥80% terbit 5 tahun | "5 years back with a minimum of 15" | Tafsir: minimal 15 referensi ≤5 tahun (22 ✅) dan ≥80% (88,0% ✅) |

# 7. Analisis referensi

**Aturan 5 tahun:** dihitung mundur dari **November 2026**, jadi referensi yang memenuhi terbit **mulai November 2021**. Tanggal terbit diambil dari Crossref/DataCite (tanggal terbit pertama: cetak atau daring).

## 7.1 Penggantian referensi (16 Oktober 2026)

Sebelum penggantian, hanya 15/23 = 65,2% referensi yang terbit ≥ November 2021. Enam referensi lama diganti dengan terbitan baru yang mendukung klaim yang sama. Tiga referensi lama **dipertahankan** karena fondasional: Hochreiter & Schmidhuber (1997, asal-usul LSTM), Sharpe (1994, rumus rasio Sharpe), dan Gudgeon dkk. (2020, studi empiris utama suku bunga *lending* yang dibahas khusus di pendahuluan dan pembahasan). Setiap pengganti sudah dibaca untuk memastikan klaimnya benar-benar didukung. PDF referensi lama disimpan di `referensi/diganti/`.

| No | Lama → Baru | Klaim di naskah | Bukti di sumber baru (kutipan) | Penerbit / indeks |
|---|----------|--------------|----------------------------|--------------|
| 1 | Schär (2021) → **Auer dkk. (2024)**, *Digital Finance* 6(1) | DeFi menggantikan perantara keuangan dengan *smart contract* | "offer services such as lending… without relying on traditional centralized intermediaries… as a suite of smart contracts" (abstrak) | Springer |
| 2 | Bartoletti dkk. (2021) → **Saengchote (2023)**, *J. Int. Financial Markets, Institutions and Money* 87 | APY *lending* ditetapkan algoritmis dari utilisasi *pool* | Model suku bunga Compound ditulis sebagai fungsi *kinked* dari tingkat utilisasi *U* (Persamaan 1–2 paper) | Elsevier (ScienceDirect) |
| 3 | Fischer & Krauss (2018) → **Chen dkk. (2024)**, *CMES* 139(1) | LSTM arsitektur rekuren standar untuk deret waktu keuangan | "LSTM and its variants have emerged to be the dominant type of RNN"; tinjauan model *deep learning* keuangan 2015–2023 | Tech Science Press; Scopus & SCIE |
| 4 | Hewamalage dkk. (2021) → **Mienye dkk. (2024)**, *Information* 15(9) | (sama dengan No. 3) | "LSTM and GRUs are the most widely used RNN variants", termasuk aplikasi prediksi deret waktu keuangan | MDPI; Scopus Q2 |
| 5 | Lim & Zohren (2021) dan Hewamalage dkk. (2021) → **Hewamalage, Ackermann, & Bergmeir (2023)**, *Data Mining and Knowledge Discovery* 37(2) | Deret persisten harus dinilai terhadap *baseline* naif dengan pembagian kronologis | Untuk deret mendekati *random walk*, prakiraan naif adalah "theoretically best forecast" dan "a trivial yet competitive benchmark"; bab evaluasi *fixed/rolling origin* dan *data leakage* | Springer |
| 6 | Zhang dkk. (2021) → **Kim dkk. (2022)**, *IEEE Access* 10 | Sebagian besar studi LSTM kripto meramal harga token | Model SAM-LSTM untuk prediksi harga kripto dengan data *on-chain* | IEEE |

## 7.2 Daftar referensi saat ini (25 entri)

| No | Referensi | Jenis | Terbit | ≥ Nov 2021 | Penerbit | Sumber kredibel 11.4 | Berkas PDF |
|---|-----------|-----------------|----------|-----|-------------|--------------|-------------|
| 1 | Auer dkk. | Jurnal Digital Finance | 1 Agu 2023 (daring), nomor 2024 | ✓ | Springer | ✅ Springer | *Working paper* BIS No. 1066 (judul dan penulis sama) |
| 2 | Ante & Saggu | Jurnal JRFM | 4 Jan 2024 | ✓ | MDPI | ✅ Scopus | Naskah diterima (arXiv 2501.05299), dibagikan sesuai kebijakan MDPI |
| 3 | Base | Halaman web | 2026 (diakses 4 Jul 2026) | ✓ | — | ✗ | Tangkapan web 15 Okt 2026 |
| 4 | Chen dkk. | Jurnal CMES | 29 Des 2023 (daring), nomor 2024 | ✓ | Tech Science Press | ✅ Scopus & SCIE | Versi terbit |
| 5 | Cousaert dkk. | Konferensi IEEE ICBC | 2 Mei 2022 | ✓ | IEEE | ✅ IEEE | Preprint arXiv |
| 6 | DefiLlama | Halaman web | 2026 (diakses 4 Jul 2026) | ✓ | — | ✗ | Tangkapan web 15 Okt 2026 |
| 7 | Dune Analytics | Halaman web | 2026 (diakses 16 Okt 2026) | ✓ | — | ✗ | Tangkapan web 16 Okt 2026 |
| 8 | Gangwal dkk. | Jurnal JNCA | Jan 2023 | ✓ | Elsevier | ✅ ScienceDirect | Preprint arXiv |
| 9 | Gudgeon dkk. | Konferensi ACM AFT '20 | 21 Okt 2020 | ✗ (fondasional) | ACM | ✅ ACM | Preprint arXiv |
| 10 | Heimbach dkk. | Konferensi AFT 2023 (LIPIcs) | 2023 | ✓ | Schloss Dagstuhl | ✅ Scopus (seri prosiding LIPIcs) | Versi terbit |
| 11 | Hewamalage, Ackermann, & Bergmeir | Jurnal Data Min. Knowl. Discov. | 2 Des 2022 (daring), nomor 2023 | ✓ | Springer | ✅ Springer | Preprint arXiv |
| 12 | Hochreiter & Schmidhuber | Jurnal Neural Computation | Nov 1997 | ✗ (fondasional) | MIT Press | ✅ Scopus Q1 | Salinan penulis |
| 13 | Jaquart dkk. | Jurnal JFDS | Nov 2021 ¹ | ✓ | KeAi/Elsevier | ✅ ScienceDirect (Scopus Q2) | Versi terbit |
| 14 | Jia dkk. | Preprint arXiv | 22 Apr 2026 | ✓ | arXiv | ✗ | Preprint |
| 15 | Kim dkk. | Jurnal IEEE Access | 2022 | ✓ | IEEE | ✅ IEEE | Versi terbit |
| 16 | Makarov & Schoar | Jurnal BPEA | Mar 2022 | ✓ | Brookings / Project MUSE | ✅ Scopus Q1 | Versi terbit (repositori LSE) |
| 17 | Mienye dkk. | Jurnal Information | 25 Agu 2024 | ✓ | MDPI | ✅ Scopus Q2 | Versi terbit |
| 18 | NIST | Standar FIPS 204 | 13 Agu 2024 | ✓ | NIST (lembaga resmi AS) | ✗ | Versi terbit |
| 19 | Priadinata dkk. | Jurnal Sinkron | 12 Jul 2025 | ✓ | Politeknik Ganesha | ✅ SinkrOn (SINTA 3) | Versi terbit |
| 20 | Saengchote | Jurnal JIFMIM | Sep 2023 | ✓ | Elsevier | ✅ ScienceDirect (Scopus Q1) | Preprint arXiv |
| 21 | Seabe dkk. | Jurnal Fractal and Fractional | 18 Feb 2023 | ✓ | MDPI | ✅ Scopus Q2 | Versi terbit |
| 22 | Seck & Roux-Langlois | Jurnal IACR Comm. Cryptology | 6 Okt 2025 | ✓ | IACR | ✗ belum terindeks Scopus | Versi terbit |
| 23 | Sharpe | Jurnal JPM | Okt 1994 | ✗ (fondasional) | With Intelligence | ✅ Scopus Q2 | Cetak ulang resmi oleh penulis |
| 24 | Thibault dkk. | Jurnal IEEE Access | 18 Agu 2022 | ✓ | IEEE | ✅ IEEE | Versi terbit |
| 25 | Werner dkk. | Konferensi ACM AFT '22 | 19 Sep 2022 | ✓ | ACM | ✅ ACM | Preprint arXiv |

¹ Tanggal nomor terbitan (volume) November 2021. Kalau editor memakai tanggal terbit daring yang lebih awal, Jaquart keluar dari jendela, tetapi syarat tetap terpenuhi (21/25 = 84,0%).

## 7.3 Rekap

| Syarat | Hasil | Status |
|--------------------------------|------------------------|----|
| Minimal 15 referensi [T 11.3], [W] | 25 | ✅ |
| ≥80% jurnal/konferensi [T 11.3] | 20/25 = 80,0%, tepat di batas (tidak dihitung: 3 halaman web, standar NIST, preprint Jia) | ✅ |
| ≥80% terbit 5 tahun terakhir (≥ Nov 2021) [T 11.3], [W] | **22/25 = 88,0%** (sebelumnya 65,2%); tetap 84,0% bila tanggal daring dipakai | ✅ |
| >50% sumber kredibel [T 11.4] | 19/25 = 76,0% (11 dari penerbit yang disebut eksplisit + 8 terindeks Scopus) | ✅ |

Semua referensi pengganti sudah diunduh PDF-nya ke `referensi/` dan disiapkan untuk Mendeley (`referensi/mendeley_tambahan.bib`), sesuai aturan pembimbing. File itu juga memuat 2 entri tambahan 16 Oktober: Ante & Saggu (2024) dan Dune Analytics (2026).

# 8. Temuan pada isi naskah (terverifikasi ke sumber asli)

| No | Lokasi | Tertulis di naskah | Fakta di sumber | Usulan |
|---|------------|---------------------------|-----------------------------|-----------------------------|
| 1 | Pendahuluan, paragraf 4 | Jia dkk. (2026) "showed that sequence models can forecast the timing of on-chain events in protocols including Aave and Morpho" | Aave dan Morpho hanya ada di **dataset**; hasil peramalan (Table 3 paper) hanya untuk **Pendle dan Uniswap V3** | ✅ **Diperbaiki 16 Okt** (Bagian 8.1) |
| 2 | Pendahuluan, paragraf 4 | Priadinata dkk. (2025): "directional accuracy of only 52% to 55%" | Itu akurasi **klasifikasi 5 kelas** (sangat bearish s.d. sangat bullish): ETH 55%, BNB 52%, BTC 50% | ✅ **Diperbaiki 16 Okt**: akurasi terbaik klasifikasi lima kelas 50%–55% (Bagian 8.1) |
| 3 | Kesimpulan | "the gated strategy stayed above the best hold in every cost and capital scenario" | Tabel 8: di US$100 / Q0.90 nilainya **5,26% = 5,26%** (seri dengan Fluid) | ✅ **Diperbaiki 3 Nov 2026**: sesuai Tabel 6 (kesimpulan) dan models/predictions*.csv (uji: prediksi 2 Jan–3 Jul 2026 = 183 hari; validasi 2 Sep 2025–1 Jan 2026 = 122 hari) |
| 4 | Kesimpulan | "pure rotation fell to or below the best hold with US$1,000 or less" | Tabel 8: di US$1.000 / Q0.10 nilainya **5,43%**, di atas Fluid 5,26% | ✅ **Diperbaiki 3 Nov 2026**: sesuai Tabel 6 (kesimpulan) dan models/predictions*.csv (uji: prediksi 2 Jan–3 Jul 2026 = 183 hari; validasi 2 Sep 2025–1 Jan 2026 = 122 hari) |
| 5 | Metode dan seluruh naskah | Periode uji "1 January to 3 July 2026 (183 days)"; validasi "122 days (2 September to 31 December 2025)" | Secara kalender 1 Jan–3 Jul = **184** hari dan 2 Sep–31 Des = **121** hari. Berkas prediksi uji berisi 184 tanggal (2 Jan–4 Jul) | ✅ **Diperbaiki 3 Nov 2026**: sesuai Tabel 6 (kesimpulan) dan models/predictions*.csv (uji: prediksi 2 Jan–3 Jul 2026 = 183 hari; validasi 2 Sep 2025–1 Jan 2026 = 122 hari) |
| 6 | Metode, paragraf biaya | Biaya diambil dari tabel `base.transactions` di **Dune Analytics** | Tidak ada di daftar pustaka | ✅ **Diperbaiki 16 Okt**: disitasi Dune Analytics (2026) + Ante & Saggu (2024) (Bagian 8.2) |
| 7 | Judul Tabel 5 (EN; dulu Tabel 7) | "Equation 6" | Aturan [TF]: cukup "(6)" | Ganti "(6)" |
| 8 | Keterangan Gambar 3 | "…per day on the test period" | Grafik mencakup Sep 2025–Jul 2026 dengan penanda awal periode uji | "…per day on the validation and test periods (test period marked)" |

## 8.1 Revisi sitasi 16 Oktober 2026: setiap sitasi harus didukung penuh

Prinsip: kalimat yang disitasi hanya boleh memuat apa yang **tertulis di sumber**. Klaim yang tidak didukung dihapus atau dipindahkan ke data penelitian sendiri. Semua perubahan diverifikasi ulang ke PDF di `referensi/`. Hasilnya, peta sitasi berubah dari 26 didukung, 5 sebagian, dan 2 perlu revisi menjadi **33/33 didukung**. Naskah EN dan ID tetap 12 halaman.

| Lokasi | Masalah sebelumnya | Perbaikan | Bukti di sumber |
|------------|---------------------------|-----------------------------|-------------------|
| Pendahuluan P3 | "most crypto-related LSTM studies…": klaim "sebagian besar" tidak dibuktikan oleh 3 contoh | "crypto-related LSTM studies forecast token prices, **for example** of Bitcoin, Ethereum, Litecoin, and Binance Coin" | Kim hlm. 10 (BTC), Seabe hlm. 1 (BTC, ETH, LTC), Priadinata hlm. 1 (BTC, ETH, BNB) |
| Pendahuluan P3 | "gas is on the order of cents (Gangwal; Thibault)": kedua sumber tidak menyebut besaran sen | Gangwal: rollup mengeksekusi transaksi di luar jaringan utama dan menerbitkannya dalam *batch* terkompresi sehingga biaya turun. Thibault: penurunan **diperkirakan** sekitar 10× pada Optimism dan Arbitrum. Angka "satu sen" dirujuk ke data sendiri (Gambar 3) | Gangwal hlm. 8 dan 1; Thibault hlm. 9–10 |
| Pendahuluan P4 | Gudgeon "rate gaps between protocols persist": tidak ada di sumber | Aturan berbasis utilisasi, suku bunga antarprotokol saling memengaruhi, pasar relatif tidak efisien | Gudgeon hlm. 3–4 dan 13 |
| Pendahuluan P4 | Heimbach "re-priced": kabur | "borrowing rates … jumped by two orders of magnitude around the Ethereum Merge" | Heimbach hlm. 1 |
| Pendahuluan P4 | Priadinata "directional accuracy 52%–55%" | "best accuracy of only 50% to 55% in classifying daily price movements into five classes" | Priadinata hlm. 9 (Tabel 3–5) |
| Pendahuluan P4 | Jia "forecast … in protocols including Aave and Morpho" | Dataset mencakup Uniswap V3, Aave, Morpho, Pendle; peramalan *temporal point process* pada Pendle dan Uniswap V3 | Jia hlm. 1, 4, 7 |
| Pembahasan P1 | Gudgeon "persistent cross-protocol rate differences"; Gangwal "mainnet gas orders of magnitude higher, condition not met on mainnet": keduanya tidak ada di sumber | Gudgeon: pasar *lending* relatif tidak efisien. Sitasi Gangwal diganti Thibault: biaya rollup diperkirakan sekitar 10× lebih rendah. Klaim "tidak terpenuhi di mainnet" dihapus | Gudgeon hlm. 13; Thibault hlm. 9–10 |
| Pembahasan P4 | Seck "blockchains are expected to migrate…"; "tens of times larger than ECDSA" tanpa sumber | ECDSA dipakai Bitcoin dan banyak kripto lain, tidak aman terhadap komputer kuantum; penggantiannya dengan ML-DSA sudah dianalisis, kunci dan tanda tangan *lattice* besar. Perbandingan "puluhan kali" dihapus | Seck hlm. 1–3; NIST hlm. 26; Base hlm. 1 dan 4 |
| Pembahasan P5 | Priadinata "the same disconnect" tanpa angka | "daily-price MAPE near 1% but at most 55% accuracy on five-class price movements" | Priadinata hlm. 1 dan 9 |

Catatan: kutipan "fees a thousand times cheaper" (Thibault hlm. 10) yang sebelumnya diusulkan **tidak dipakai** karena berlaku untuk Anytrust (sidechain), bukan rollup. Rincian per baris ada di Google Sheet *Peta Sitasi*.

## 8.2 Sitasi Dune Analytics (16 Oktober 2026)

Paragraf biaya di Metode kini menyitasi **Dune Analytics (2026)**, yaitu halaman dokumentasi tabel `base.transactions` (`referensi/dune2026.pdf`): "The base.transactions table contains information about all transactions on the base blockchain" (hlm. 1), dengan kolom `gas_price` (hlm. 1), `gas_used`, `success`, dan `to` (hlm. 2). Biaya data L1 tetap dirujuk ke Base (2026), bukan ke Dune.

Karena Dune adalah halaman web, proporsi jurnal/konferensi akan turun ke 19/24 = 79,2% (< 80%, syarat 11.3b). Atas keputusan penulis, ditambahkan **Ante & Saggu (2024)**, *Journal of Risk and Financial Management* 17(1), 19 (`referensi/ante2024.pdf`, naskah diterima): "Ethereum and blockchain data providers such as Etherscan …, Dune Analytics …, Glassnode …, and Flipside Crypto … are utilized … This analysis aims at identifying and documenting relevant markets, wallets, contracts, and estimated transaction costs" (hlm. 12). Kalimat naskah: "…Dune Analytics (2026), a data provider also used to document estimated Ethereum transaction costs (Ante & Saggu, 2024); …". Hasil: 25 referensi, 20/25 = 80,0% jurnal/konferensi, 22/25 = 88,0% terbit ≥ November 2021, peta sitasi **35/35 didukung**, 30 sitasi Mendeley, EN dan ID tetap 12 halaman.

## 8.3 Penyesuaian ke aturan web Sinkron (16 Oktober 2026)

| Aturan web | Sebelum | Sesudah |
|-----------------|---------------------------|-----------------------------|
| Huruf 12 pt | Teks 10 pt, tabel 9 pt, 12 halaman | Teks 12 pt, tabel 10 pt, **17 halaman** (EN dan ID). Lebar kolom tabel menyesuaikan isi agar judul kolom tidak terpotong |
| Abstrak tanpa singkatan dan merek | Ada APY, LSTM, dan "Base network" | Ditulis lengkap; "a Layer-2 blockchain network". EN 242 kata, ID 226 kata |
| Kata kunci maks. 5 kata | 6 kata kunci, 11 kata | Backtesting; Blockchain; Forecasting/Peramalan; Stablecoin; Yield. Semua muncul di abstrak, urut alfabet |
| 3–5 penelitian terdahulu | 6 di paragraf penelitian terdahulu | 5; kalimat Hewamalage dipindah ke Tinjauan Pustaka dan disesuaikan dengan bunyi sumber |
| Literature Review | Tidak ada | 3 paragraf teori: model suku bunga *lending* (Gudgeon, Saengchote), LSTM dan evaluasi peramalan (Hochreiter, Chen, Mienye, Hewamalage), biaya Layer-2 dan Sharpe ratio (Gangwal, Thibault, Base, Sharpe). Kalimat LSTM dan rollup dipindah dari Pendahuluan |

Semua kalimat baru diverifikasi ke PDF sumber: Gudgeon hlm. 1 dan 4, Saengchote hlm. 13, Hochreiter hlm. 1 dan 6, Chen hlm. 22, Mienye hlm. 10 dan 20, Hewamalage hlm. 2, 9, dan 11, Base hlm. 1, Sharpe hlm. 2. Peta sitasi menjadi **40/40 didukung** dengan 36 sitasi Mendeley. Jumlah referensi tetap 25.

## 8.4 Revisi dari catatan bimbingan 4 dan 5 (2 November 2026)

| Catatan | Perubahan |
|-----------------|-----------------------------|
| Judul jurnal (bimbingan 4) | ID: "Analisis Rotasi Imbal Hasil Lending USDC Antar Protokol Berbasis LSTM di Blockchain Base"; EN: "Analysis of LSTM-Based USDC Lending Yield Rotation Across Protocols on the Base Blockchain" (13 kata, [W] maks. 14) |
| Sitasi dan daftar pustaka Mendeley (bimbingan 4) | Sudah: 36 sitasi dan daftar pustaka berupa field Mendeley gaya APA; sitasi berkelompok hanya bila setiap sumber mendukung pernyataan yang sama (peta sitasi 40/40). Tinggal di-*refresh* dengan Mendeley Cite |
| Tanggal sumber web (bimbingan 5) | Tanggal terbit = tanggal perubahan terakhir halaman: Base 29 Oktober 2026, DefiLlama 28 Oktober 2026 (commit terakhir repo GitHub DefiLlama/api-docs), Dune 26 Februari 2026. Base dan DefiLlama ditangkap ulang 2 November 2026; semua kutipan masih ada di halaman yang sama (Base hlm. 1 dan 4, DefiLlama hlm. 1). PDF lama disimpan di `referensi/diganti/` |
| Tabel pembersihan jadi teks (bimbingan 5) | Tabel 1 (sampel data) dan Tabel 2 (statistik setelah pembersihan) dihapus; isinya ditulis di paragraf Data Description dan Data Cleaning tanpa angka yang hilang. Tabel tinggal 6 dan dinomori ulang |
| Satu data satu sel (bimbingan 5) | Tabel kisi ambang (kini Tabel 3): ROI dan jumlah perpindahan dipisah menjadi dua blok baris. Tabel modal (kini Tabel 6): rotasi berambang dan murni dipisah menjadi kolom sendiri. Tabel tidak lagi terpotong antarhalaman; akibatnya naskah 18 halaman |

## 8.5 Format dibangun ulang di atas template (3 November 2026)

Docx sebelumnya memakai style pandoc dan default 12 pt sehingga header terpotong, judul 28 pt, heading rata kiri 20 pt, dan file terbuka sebagai *Compatibility Mode*. Sekarang `build.sh` memanggil `sinkron_docx.py`, yang membangun docx **di atas paket `Template_Sinkron.docx`**: style, settings (Word 2013+), font, tema, header/footer, ukuran A4, margin (atas 1701, bawah 1560, kiri/kanan 1418 twip, header 567, footer 284), dan nomor halaman mulai 1 diambil utuh. Formulir *Authors Submission Checklist* disalin ke depan naskah dan kolom *Authors Claim* diisi (OK; butir 1.4, 2.4, dan Languages 12.1–12.2 diberi highlight beserta alasannya).

Pembanding: XML template dan 6 artikel terbit Sinkron Vol. 10 No. 4 (Oktober 2026; ID 16238, 16481, 16621, 16700, 16761, 16843), diukur langsung dari PDF-nya.

| Unsur | Template | Artikel terbit | Dipakai |
|---|---|---|---|
| Badan teks | TNR 10 pt (default), justify, inden 288–360 | 10 pt (5/6), inden 18 pt | 10 pt, justify, inden 360, tanpa spasi antarparagraf |
| Judul | 24 pt regular, rata tengah | Sama (6/6) | Sama |
| Penulis | 10 pt regular | 10 pt **tebal** (6/6) | Tebal |
| Afiliasi, email | 10 pt, email biru bergaris bawah | 10 pt hitam (6/6) | Hitam |
| Submitted/Accepted/Published | Label tebal | Sama | Sama |
| Abstrak, kata kunci | Inden kiri 1276, kanan 1085, label tebal | Sama | Sama |
| Heading | Heading1, tebal, rata tengah, kapital | Sama (6/6) | Sama, satu baris kosong sebelumnya |
| Keterangan gambar | Di bawah gambar, 10 pt; satu baris di tengah | Rata tengah, 10 pt | Rata tengah, 10 pt regular |
| Judul tabel | Di atas tabel | Rata tengah, 10 pt | Rata tengah, 10 pt regular |
| Garis tabel | Hanya horizontal: atas, bawah kepala, bawah | Isi tabel 9–10 pt | Sesuai template; kepala tabel tebal; isi 9 pt untuk semua tabel (tabel 10 kolom tidak muat di 10 pt); lebar kolom dihitung dari isi sehingga tidak ada kata terpotong |
| Persamaan | Nomor (n) di sisi kanan | Sama | Rumus di tengah, nomor rata kanan |
| Daftar pustaka | 10,5 pt, inden gantung 300 | 10 pt (6/6) | 10 pt, inden gantung 300, spasi sesudah 150 |

# 9. Status berkas referensi dan sitasi Mendeley

| Hal | Status |
|--------------------------|--------------------------------------------------------------------------|
| PDF setiap referensi | ✅ 25/25 di `skripsi/artikel/referensi/<kunci>.pdf`, dibuka dan dicocokkan judul serta penulisnya |
| Versi PDF | 11 versi terbit penerbit, 7 preprint arXiv, 1 naskah diterima (*accepted manuscript*, Ante & Saggu), 3 *working paper*/salinan penulis, 3 tangkapan halaman web (Base dan DefiLlama ditangkap ulang 2 November 2026 agar sesuai tanggal perubahan terakhir halaman). Semua dari sumber legal; versi terbit yang berbayar tidak diunduh |
| Pustaka Mendeley | ✅ 23 entri lama sudah diimpor dengan PDF. Untuk penggantian: hapus 6 entri lama dari Mendeley, impor `referensi/mendeley_tambahan.bib` (8 entri: 6 pengganti + Ante & Saggu 2024 + Dune Analytics 2026), lampirkan PDF-nya. Kalau 6 pengganti sudah diimpor, impor 2 entri terakhir saja agar tidak dobel |
| Sitasi di naskah | ✅ Field Mendeley (APA 6th), 36 sitasi. Setelah revisi 16 Oktober (Bagian 8.1–8.3), salinan `*_mendeley.docx` perlu dibuat ulang dari build terbaru lalu dikonversi lagi dengan Mendeley Cite |
| Sitasi berkelompok, misalnya "(Schär, 2021; Werner et al., 2022)" | Diizinkan APA 6 (urut alfabet, dipisah titik koma). Tidak diwajibkan dan tidak dilarang Sinkron. Dipakai bila satu klaim umum didukung beberapa sumber independen |

# 10. Pertanyaan untuk dosen

1. **Referensi pengganti:** 6 referensi lama sudah diganti (Bagian 7.1). Apakah penggantinya sesuai, dan apakah 3 referensi fondasional (Hochreiter 1997, Sharpe 1994, Gudgeon 2020) boleh dipertahankan?
2. ~~Tabel 8 → 6~~ selesai (bimbingan 5).
3. **Panjang naskah:** setelah kembali ke 10 pt jumlah halaman perlu dicek; batas template 12 halaman, artikel terbit Okt 2026 ada yang 14–17 halaman. Boleh melebihi 12?
4. **Versi naskah yang dikirim:** bahasa Inggris, sesuai catatan web "English Translation". Mohon konfirmasi
5. **Penulis:** urutan, nama, dan e-mail pembimbing; siapa penulis korespondensi?
6. ~~Tabel 10 pt~~ tidak relevan lagi: seluruh naskah 10 pt.
7. ~~Judul~~ ditetapkan pada bimbingan 4.
8. **Alamat lengkap afiliasi:** perlu ditambahkan (template 2.4) meski contoh terbit tidak memakainya?
9. **Sitasi berkelompok:** dipertahankan atau dipecah satu sumber per klaim (konsekuensi: naskah melebihi 12 halaman)?

# Sumber

- Template Sinkron (pembaruan Juni 2021): `skripsi/artikel/Template_Sinkron.docx`
- Author Guidelines dan Submission Checklist Sinkron: https://jurnal.polgan.ac.id/index.php/sinkron/about/submissions
- Contoh artikel terbit: Priadinata, I. P. B., dkk. (2025). *Sinkron*, 9(3), 1024–1035. https://doi.org/10.33395/sinkron.v9i3.14795
- Tanggal terbit referensi: Crossref REST API (https://api.crossref.org/works/{DOI}) dan DataCite
- Status indeks: Scimago Journal Rank (https://www.scimagojr.com, data Maret 2026), Scopus Sources (https://www.scopus.com/sources), Clarivate Master Journal List (https://mjl.clarivate.com), SINTA Sinkron (https://sinta.kemdiktisaintek.go.id/journals/profile/3320). Halaman per jurnal: Neural Computation https://www.scopus.com/sourceid/24782 · Phil. Trans. R. Soc. A https://www.scopus.com/sourceid/29784 · Fractal and Fractional https://www.scopus.com/sourceid/21101020132 · J. Portfolio Management https://www.scopus.com/sourceid/16525 · Brookings Papers https://www.scopus.com/sourceid/28418 · LIPIcs https://www.scopus.com/sourceid/21100244929 · Fed. St. Louis Review https://www.scopus.com/sourceid/4400151503 · J. Finance and Data Science https://www.scopus.com/sourceid/21101021576
- Kompatibilitas Mendeley Cite dengan sitasi Mendeley Desktop: https://www.elsevier.support/mendeley/answer/can-i-use-documents-containing-citations-made-with-the-citation-plugin-available-with-mendeley-desktop-with-mendeley-cite
