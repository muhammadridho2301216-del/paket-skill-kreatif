---
name: desain-cetak
description: Desain untuk dicetak dan persiapan file percetakan - poster, brosur, undangan, kartu nama, banner, spanduk, kemasan, stiker, kaos, buku/album foto; bleed, CMYK, DPI, garis potong, PDF. Pakai saat user menyebut cetak, print, percetakan, poster, banner, baliho, undangan, kartu nama, kemasan, sablon, ukuran A3/A4, CMYK, atau hasil cetaknya beda warna/pecah. Print design and prepress - posters, brochures, packaging, business cards, banners; bleed, CMYK, resolution, crop marks, print-ready PDF.
compatibility: Python 3.11+ (pillow, pypdf); Node.js + Playwright (Chromium) untuk cetak.js.
---

# Desain cetak

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Kesalahan di layar bisa dihapus; kesalahan cetak dibayar seribu lembar. **Tanya percetakan dulu:** ukuran, bleed, profil warna, format file, dan bahan.

## Langkah

1. **Tentukan pemakaian:** dilihat dari jarak berapa, berapa lama, dipegang atau ditempel, jumlah, anggaran.
2. **Siapkan bidang:** ukuran jadi + bleed (biasanya 3 mm; banner sering beda) + area aman (minimal 5 mm, poster 10-15 mm).
3. **Rancang** dengan prinsip `dasar-desain`. Poster: satu gambar, satu judul, info praktis. Harus terbaca dari 3 meter.
4. **Bangun.** Teks sebagai vektor. Dari HTML:
   ```bash
   node scripts/cetak.js desain.html poster.pdf 297x420 3
   python scripts/siap_cetak.py poster.pdf --ukuran 297x420 --bleed 3 --tanda --keluar poster-siap.pdf
   ```
   Kerangka A3: `assets/poster.html`. Di Illustrator/InDesign/Affinity, ekspor PDF/X dengan bleed.
5. **Periksa gambar jadi:**
   ```bash
   python scripts/siap_cetak.py desain.png --ukuran 297x420 --cek --jarak-baca 1
   ```
6. **Cetak satu contoh** di bahan aslinya, lihat di cahaya tempat pemasangan, baru setujui jumlahnya.

Ukuran umum, bahan, dan ketentuan tiap produk: `references/produk-dan-bahan.md`.

## Warna

- Layar RGB, kertas CMYK. Biru listrik, hijau neon, oranye menyala, dan ungu terang pasti berubah.
- Jangan mengubah ke CMYK dengan profil tebakan. Pakai profil dari percetakan (`--icc profil.icc`), atau kirim RGB dengan profil kalau mereka memintanya.
- Hitam untuk teks: K100 saja. Hitam bidang besar: hitam kaya sesuai anjuran percetakan. Jumlah tinta biasanya maksimal sekitar 280-320%.
- Warna merek yang harus tepat: warna khusus (Pantone).

`siap_cetak.py` mengatur ukuran, bleed, kotak potong, dan tanda. Ia **tidak** membuat PDF/X, warna khusus, atau overprint, dan PDF dari HTML tetap RGB. Kalau percetakan mensyaratkan itu, selesaikan di aplikasi layout.

## Sebelum kirim

- [ ] Ejaan, tanggal, nomor, alamat dibaca keras-keras oleh orang kedua
- [ ] QR dicoba dari hasil cetak contoh
- [ ] Foto cukup besar; logo vektor
- [ ] Tidak ada teks di area potong
- [ ] Font tertanam atau diubah jadi kurva
- [ ] Jumlah halaman kelipatan 4 untuk jilid kawat
- [ ] Garis lipat dan potong di lapisan terpisah, tidak ikut tercetak
- [ ] User menyetujui contoh secara tertulis
