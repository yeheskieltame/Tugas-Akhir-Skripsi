# Checklist Finalisasi Dokumen

**Dokumen utuh sudah dirakit otomatis**: `bash skripsi/draft/build.sh` →
`skripsi/build/Skripsi_71220903.docx` (pandoc isi bab + `assemble.py` menyalin
template FTI dan mengisi placeholder). Yang sudah otomatis: sampul & halaman
judul, pernyataan, persetujuan, pengesahan, publikasi, persembahan, motto, kata
pengantar, daftar isi/tabel/gambar (field TOC, diperbarui saat dibuka), intisari,
abstract, BAB I–V, daftar pustaka (hanging indent), lampiran A, nomor halaman
romawi (depan) → arab (BAB I), persamaan bernomor rata kanan, caption gambar/tabel.

## A. Yang masih manual di Word (buka `Skripsi_71220903.docx`)
- [ ] Saat dibuka Word menanyakan "update fields?" → pilih **Yes** agar Daftar
      Isi/Tabel/Gambar terisi nomor halaman terbaru (atau Ctrl+A lalu F9).
- [ ] Halaman Persetujuan & Kata Pengantar: ganti "[Nama Dosen Pembimbing I/II
      beserta gelar]" dan "Nama Lengkap Dosen 1/2 dan Gelar" dengan nama asli;
      isi "Pada tanggal".
- [ ] Halaman Pengesahan: nama dewan penguji (setelah jadwal sidang) dan tanggal.
- [ ] Persembahan & Motto: teks bawaan template masih dipakai — sesuaikan bila mau.
- [ ] Tanggal "Yogyakarta, September 2026" di beberapa halaman: sesuaikan dengan
      tanggal pengesahan.

## B. Format yang perlu dicek (sudah dibuat otomatis, cek ulang saja)
- [ ] Setiap BAB mulai di halaman baru (Insert > Page Break bila perlu).
- [ ] Nomor halaman: romawi kecil (i, ii, iii, …) untuk halaman depan,
      angka arab mulai BAB I (gunakan Section Break).
- [ ] Daftar Isi/Tabel/Gambar: gunakan field otomatis Word (References >
      Table of Contents; captions untuk tabel & gambar) lalu Update Field.
- [ ] Caption tabel di ATAS tabel, caption gambar di BAWAH gambar; nomor
      mengikuti bab (mis. Tabel 4.1) — sudah sesuai di draf, cek setelah
      penomoran otomatis Word bila dipakai.
- [ ] Persamaan: pastikan render benar; nomor persamaan rata kanan.
- [ ] Justify seluruh paragraf isi; spasi 1,5; Calibri 12.
- [ ] Tabel lebar (Tabel 3.4, 4.8) muat halaman; kecilkan font tabel bila
      perlu (10-11pt konsisten).

## C. Administratif sebelum sidang
- [ ] Pernyataan Keaslian: cetak, tempel materai Rp10.000, tanda tangan.
- [ ] Lampiran A: kode sumber program (ekspor notebook / tautan repositori).
- [ ] Lampiran B & C: scan kartu konsultasi dosen 1 dan dosen 2.
- [ ] Cek Turnitin melalui perpustakaan — syarat < 30%.
- [ ] Konfirmasi tertulis pembimbing atas perubahan objek penelitian dari
      proposal (3 protokol → 5 pool; alasan di Subbab 3.2).
- [ ] (Opsional, menjelang sidang) refresh data & jalankan ulang notebook
      01→02→03, lalu perbarui angka bila rentang data bertambah.

## D. Verifikasi akhir
- [ ] Semua sitasi in-text ada di Daftar Pustaka, dan sebaliknya (26 entri).
- [ ] Semua tabel/gambar/persamaan dirujuk di teks sebelum muncul.
- [ ] Intisari ≤ 300 kata, 3 paragraf (saat ini 242 kata) + kata kunci.
- [ ] Konsistensi istilah & desimal koma pada seluruh angka Indonesia.
