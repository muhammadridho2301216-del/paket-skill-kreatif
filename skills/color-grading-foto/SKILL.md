---
name: color-grading-foto
description: Color grading foto gaya Lightroom untuk satu foto atau satu project penuh, termasuk bikin preset .xmp dan LUT .cube. Pakai setiap kali user menyebut color grading, tone, preset, Lightroom, Camera Raw, warna foto, "samain warnanya", look film, moody, clean, foto malam, hitam putih, foto produk/makanan/pemandangan/pernikahan/wisuda, atau minta foto satu folder diedit seragam. Photo color grading, Lightroom presets, LUT creation, black and white, consistent batch color for portraits, weddings, events, products, food and landscapes.
compatibility: Python 3.11+ (numpy, scipy, opencv-python, pillow) dan ffmpeg.
---

# Color grading foto

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

**Prinsip: satu project, satu look. Yang berubah per foto cuma exposure dan white balance-nya, sesuai cahaya foto itu.** Look yang beda-beda membuat album terasa dari banyak fotografer; slider yang disalin mentah membuat foto gelap makin gelap.

## Langkah

1. **Kelompokkan menurut cahaya**, bukan nama file: matahari, teduh, indoor lampu, malam + flash, lawan cahaya. Pakai lembar kontak dari `sortir-materi`.
2. **Diagnosa** tiap kelompok: terang, warna cahaya, kulit, highlight hilang, bayangan mampet.
3. **Pilih look.** Mulai dari `assets/looks/` atau tulis resep sendiri (`references/resep-look.md`).
4. **Bikin preset:**
   ```bash
   python scripts/buat_preset.py assets/looks/hangat_bersih.json --keluar preset
   ```
   Hasilnya `.xmp` (Lightroom/Camera Raw) dan `.cube` (Premiere, Resolve, Photoshop, ffmpeg).
5. **Contoh dulu.** Pilih satu foto dari tiap kelompok cahaya, termasuk yang tersulit:
   ```bash
   python scripts/grading_batch.py foto/ hasil/ --lut "preset/Hangat Bersih.cube" --pilih A.jpg B.jpg C.jpg
   ```
   Buka `hasil/CONTOH_sebelum-sesudah.jpg`, periksa sendiri, lalu tunjukkan ke user.
6. **Setelah disetujui**, jalankan perintah yang sama dengan `--semua`.
7. **Lihat hasil dalam satu lembar.** Yang meloncat dari barisan dibenerin satu-satu, dari file asli.
8. Wajah atau tangan belum seimbang: lanjut ke `retouch-foto`.

## Setelan `grading_batch.py`

| Opsi | Bawaan | Kapan diubah |
|---|---|---|
| `--kuat` | .85 | look terasa berat: .6 sampai .7 |
| `--target-l` | 50 | foto malam/moody: 30 sampai 38 |
| `--samakan` | .55 | terang antar foto masih loncat: .7. Suasana harus dijaga: .3 |
| `--maks-ev` | .8 | batas koreksi exposure; file JPEG jangan lewat 1.2 |
| `--batas-kulit` | 70 | pencerahan berhenti saat kulit sudah terang (foto flash) |
| `--wb` | .35 | cahaya campur: .5. Suasana lampu hangat mau dijaga: .1 |

## Yang dijaga

- **Kulit.** Perubahan hijau/biru tidak boleh menyeret kulit. Resep punya `lindungi_kulit`.
- **Putih tetap putih.** Baju pengantin, piring, dan kemasan jangan kuning atau abu.
- **Warna barang jualan harus sama dengan aslinya.** Look dipakai tipis atau tidak sama sekali; cocokkan dengan kartu warna atau barangnya.
- **Hitam tidak berkabut**, kecuali look film memang mengangkatnya sedikit.
- **Foto malam tetap malam.** Terangkan subjeknya, bukan langitnya.

Sebelum kirim: kulit wajar di 100%, baju putih netral, langit tidak belang, foto bersebelahan terasa satu sesi.

## Batas alat

- Skrip membaca JPG/PNG/TIFF/WebP, **bukan RAW**. Untuk RAW, pakai `.xmp` di Lightroom atau ekspor dulu ke JPG kualitas penuh / TIFF 8-bit.
- `.xmp` dan `.cube` adalah pendekatan dari resep yang sama, bukan kembar piksel. Vignette, grain, dan slider dasar hanya ada di `.xmp`.
- Kalau user bekerja sendiri di Lightroom, beri angka slider per panel: `references/panel-lightroom.md`.
