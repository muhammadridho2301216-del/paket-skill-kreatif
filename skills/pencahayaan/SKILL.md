---
name: pencahayaan
description: Menata dan membaca cahaya untuk foto maupun video - cahaya alami, flash, softbox, LED, pola cahaya wajah, rasio key/fill, warna cahaya campur, dan diagram lighting. Pakai saat user menyebut lighting, pencahayaan, flash, softbox, reflektor, three-point, Rembrandt, low key, high key, cahaya jendela, studio, wajah gelap/keras/datar, atau mau meniru cahaya dari referensi. Lighting for photo and video - natural light, strobes, LED, lighting patterns, ratios, diagrams, mixed color temperature.
compatibility: Python 3.11+ dengan pillow 10.1+ untuk diagram.
---

# Pencahayaan

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Lima hal yang bisa diatur: **arah, ukuran, jarak, kekuatan, warna.** Hampir semua masalah cahaya selesai dengan menggeser salah satunya.

- **Ukuran menurut subjek** menentukan lembut kerasnya bayangan. Softbox 90 cm di 1 meter lembut; di 5 meter keras.
- **Jarak** menentukan jatuhnya cahaya. Lampu dekat: wajah terang, latar cepat gelap. Jarak dua kali, cahaya tinggal seperempat (turun 2 stop).
- **Arah** menentukan bentuk. Dari samping berisi, dari depan datar, dari belakang dramatis.

## Langkah

1. **Baca yang sudah ada.** Matikan lampu satu per satu, lihat jendela, cek bayangan hidung. Sering kali cukup memindah orangnya.
2. **Tentukan rasa:** tenang, tegas, misterius, bersih. Rasa menentukan rasio.
3. **Satu lampu dulu** sampai benar. Baru isi, baru lampu rambut/latar. Kalau satu lampu belum bagus, tiga lampu hanya menambah masalah.
4. **Gambar setup-nya** supaya bisa diulang:
   ```bash
   python scripts/diagram_cahaya.py setup.json --keluar diagram.png
   ```
   Contoh isi: `assets/setup.contoh.json`. Angka stop di sana perkiraan dari daya dan jarak; foto tes tetap penentunya.
5. **Foto/rekam tes**, periksa: pantulan di mata, bayangan hidung, highlight dahi, pemisahan rambut dari latar, warna campur.

## Rasio utama banding isi

| Beda | Rasa | Dipakai untuk |
|---|---|---|
| 0-1 stop | bersih, ceria | produk, korporat, kecantikan |
| 1-2 stop | natural berisi | potret, wawancara |
| 2-3 stop | tegas | potret karakter, musik |
| 3+ stop | dramatis | thriller, low key |

Pola wajah, setup siap pakai, dan alat murah: `references/pola-dan-setup.md`. Warna cahaya, kedip, dan flash di luar ruangan: `references/warna-dan-campuran.md`.

## Meniru cahaya referensi

Baca petunjuknya: pantulan di mata (bentuk, jumlah, dan letak lampu), bayangan hidung (arah dan tinggi), tepi bayangan (ukuran lampu), latar (lampu sendiri atau tidak). Tulis dugaan setup, sebut yakin atau tidaknya, lalu sesuaikan dengan alat yang user punya.

## Keselamatan

Kaki lampu diberi pemberat, kabel dilakban, lampu panas jauh dari kain, jangan flash dekat mata bayi, dan waspadai strobo untuk orang dengan epilepsi fotosensitif.
