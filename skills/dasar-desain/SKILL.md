---
name: dasar-desain
description: Dasar dan cara berpikir desainer grafis - hierarki, grid, tipografi, teori warna, palet, kontras, pemilihan font, konsep, dan kritik desain. Pakai saat user minta memilih warna atau font, palet dari foto, layout terasa berantakan, desain apa pun yang bukan khusus sosmed/cetak/logo, belajar desain, atau minta desainnya dikritik. Graphic design fundamentals - hierarchy, grids, typography, color theory, palettes, contrast, font pairing, design critique.
compatibility: Python 3.11+ (numpy, opencv-python, pillow).
---

# Dasar desain

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Desain yang baik terasa tak terhindarkan: bentuknya datang dari isinya. Karena itu mulai dari isi, bukan dari gaya.

## Proses

1. **Rumuskan masalahnya:** siapa yang membaca, di mana, berapa detik, lalu apa yang harus mereka lakukan?
2. **Kumpulkan dan urutkan isi.** Nomori dari paling penting. Buang yang tidak perlu sebelum menata.
3. **Cari ide** dari dunia subjeknya: bahan, alat, tempat, bahasa, sejarahnya. Tulis 10 kata benda konkret; biasanya idenya ada di nomor 6 ke atas.
4. **Sketsa tiga susunan yang berbeda struktur** dalam hitam putih. Belum ada warna, belum ada efek.
5. **Pilih satu, jelaskan alasannya,** lalu tentukan huruf, warna, dan gambar.
6. **Bangun, lihat di ukuran sebenarnya, kurangi.**
7. Tunjukkan satu bagian kunci ke user sebelum menyelesaikan semua.

## Hierarki

Pakai sesedikit mungkin alat untuk membedakan: ukuran, ketebalan, warna, jarak. Dua perbedaan sekaligus sudah cukup. Tiga tingkat baca cukup untuk hampir semua bahan.

Uji sipit: `komposisi-visual/scripts/panduan_bingkai.py` bekerja juga untuk desain.

## Warna

```bash
python scripts/palet.py foto.jpg --jumlah 6 --keluar palet.png
python scripts/palet.py --kontras "#22304f" "#f2f1ec"
```

Dari hasilnya pilih 3 atau 4: dasar, teks, pendukung, satu aksen. Teks isi butuh kontras minimal 4,5:1; teks besar 3:1. Jangan mengandalkan warna saja untuk membedakan arti, karena ada yang buta warna.

## Huruf

Satu keluarga yang lengkap mengalahkan tiga font. Kalau dua: bedakan jelas perannya (judul berkarakter, isi tenang). Periksa karakter yang dibutuhkan (angka, tanda baca, aksen), keterbacaan di ukuran kecil, dan lisensinya.

Rincian grid, tipografi, teori warna: `references/prinsip.md`. Cara mengkritik dan mencari ide: `references/kritik-dan-ide.md`.

## Ke mana sesudahnya

Sosmed: `desain-sosmed`. Poster, undangan, kemasan: `desain-cetak`. Logo dan merek: `identitas-merek`. Video: `motion-graphics`.
