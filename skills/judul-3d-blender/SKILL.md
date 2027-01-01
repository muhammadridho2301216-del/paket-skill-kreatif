---
name: judul-3d-blender
description: Judul huruf 3D yang berjatuhan ke permukaan di atas footage memakai Blender, lengkap dengan pantulan, bayangan, dan data waktu jatuh untuk SFX. Pakai saat user minta teks 3D, huruf jatuh, judul 3D, aset Blender, atau elemen 3D di dalam video. 3D falling title text rendered with Blender, transparent background, shadow catcher, impact timing for sound effects.
compatibility: Blender 4.x atau modul Python bpy; ffmpeg untuk menggabung frame.
---

# Judul 3D dengan Blender

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Butuh Blender (`blender -b -P`) atau modul Python `bpy`.

## Langkah

1. **Pilih shot**: kamera diam atau hampir diam, ada lantai/jalan kosong yang cukup, arah cahaya jelas. Huruf 3D di atas shot goyang tanpa tracking akan terlihat mengambang.
2. **Baca cahaya footage:** bayangan jatuh ke mana, keras atau lembut. Cocokkan dengan `--matahari putar,tinggi`.
3. **Cek cepat** beberapa frame:
   ```bash
   blender -b -P scripts/judul3d.py -- --teks "MALANG" --font Font.otf --keluar tes/ --lebar 640 --sampel 8 --frame 22,30,40,70
   ```
   Tempelkan di atas frame footage dan lihat ukuran, sudut, dan bayangannya.
4. **Render penuh** (`--lebar 1920 --sampel 48`), lalu gabung:
   ```bash
   ffmpeg -framerate 25 -i render/%04d.png -vf scale=out_color_matrix=bt709 -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le judul3d.mov
   ```
5. **Masukkan** ke `overlay` di `timeline.json`.
6. **Wajib beri SFX.** Skrip mencetak dan menyimpan detik tiap huruf menyentuh tanah. Taruh satu bunyi jatuh per huruf dengan `puncak` di detik itu. Huruf jatuh tanpa suara terasa kosong dan belum jadi.

## Supaya menyatu dengan footage

- Huruf jangan putih penuh di footage redup. Sesuaikan `--muka` dan `--sisi` dengan palet video.
- Bayangan kontak paling menentukan; `--tanpa-bayangan` hanya kalau latarnya grafis.
- Beri grading yang sama dengan footage, atau turunkan sedikit kontrasnya.
- Satu kata atau dua kata pendek. Kalimat panjang lebih baik 2D.
- Setelah huruf terakhir jatuh, tahan minimal 1 detik supaya terbaca.

## Lama render

Frame pertama biasanya lebih lama karena memuat adegan. Ukur 4 frame di ukuran akhir, lalu kalikan jumlah frame sebelum menjanjikan waktu ke user. Render bisa dibagi dengan `--frame`.
