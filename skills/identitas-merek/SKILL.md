---
name: identitas-merek
description: Merancang identitas visual dan logo - riset, strategi merek, konsep logo, varian, warna, huruf, pola, dan panduan merek (brand guideline). Pakai saat user menyebut logo, branding, rebranding, identitas visual, brand guideline, nama usaha butuh desain, maskot, atau mau menguji apakah logonya sudah baik. Brand identity and logo design - strategy, concepts, logo variants, color and type systems, brand guidelines, logo testing.
compatibility: Python 3.11+ (numpy, pillow 10.1+).
---

# Identitas merek

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Logo hanya tanda tangan. Yang diingat orang adalah **sistemnya**: warna, huruf, foto, nada bicara, dan cara semuanya diulang konsisten.

## Proses

1. **Dengarkan.** Siapa pelanggannya, apa bedanya, tiga kata sifat yang konkret, siapa pesaingnya, logo ini akan paling sering muncul di mana.
2. **Peta pesaing:** warna dan bentuk apa yang sudah dipakai semua orang? Cari yang kosong.
3. **Satu kalimat posisi:** "Untuk [siapa], [merek] adalah [apa] yang [beda], karena [bukti]." Minta user menyetujui ini dulu.
4. **Konsep:** tiga arah dari ide yang berbeda, hitam putih. Tiap arah: idenya, kenapa cocok, risikonya.
5. **Kembangkan satu arah**, uji, baru beri warna.
6. **Bangun sistem,** lalu panduan (`references/panduan-merek.md`).

## Membuat logo

- **Vektor asli** (SVG). Bentuk sederhana, titik sedikit, kurva bersih, sudut konsisten.
- Jenis: wordmark (nama pendek/khas), huruf awal, simbol + nama, emblem. Usaha baru biasanya lebih tertolong oleh wordmark yang kuat.
- Sesuaikan secara optik: lingkaran sedikit lebih besar dari kotak supaya tampak sama; jarak huruf diatur dengan mata.
- Gambar dari AI bukan logo jadi: gambar ulang sebagai vektor, periksa kemiripan, dan beri tahu user asal-usulnya.

Jangan: terlalu banyak detail, mengikuti tren sesaat, menggambarkan jualannya secara harfiah, atau meniru merek lain.

## Menguji

```bash
python scripts/uji_logo.py logo.png --foto latar.jpg --gelap "#22304f" --keluar uji.png
```

Lihat lembarnya: terbaca di 24 px? Bekerja satu warna? Hilang di latar gelap (berarti butuh versi terang)? Masih dikenali saat buram? Lalu tanya tiga orang yang belum pernah melihat: "ini usaha apa menurutmu?"

## Serahkan

`logo/` berisi utama, mendatar, tumpuk, ikon; masing-masing warna, hitam, putih; dalam SVG, PDF, dan PNG transparan. Ditambah kode warna HEX/RGB/CMYK, nama font + tautan lisensinya, dan panduan singkat.

## Hukum

Cari nama dan bentuk serupa di basis data merek negara tujuan sebelum final, dan katakan kalau pencarian itu belum dilakukan. Kepastian hukum tugas konsultan HKI. Sepakati tertulis kapan hak logo berpindah ke klien.
