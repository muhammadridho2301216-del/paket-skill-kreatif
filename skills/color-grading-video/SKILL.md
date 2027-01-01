---
name: color-grading-video
description: Color correction dan color grading video - menyamakan exposure dan white balance antar shot, antar kamera, dan drone, lalu memberi satu look/LUT. Pakai saat user menyebut grading video, LUT, warna footage, log (S-Log, D-Log, C-Log), "warna antar klip beda", cinematic look, atau saat footage berasal dari beberapa kamera. Video color correction, shot matching, multi-camera matching, LUTs, log footage.
compatibility: Python 3.11+ (numpy, scipy, opencv-python, pillow) dan ffmpeg.
---

# Color grading video

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Urutannya tidak boleh dibalik: **samakan shot, baru beri look.** LUT di atas shot yang belum sama hanya memperbesar bedanya.

## Langkah

1. **Kenali sumbernya.** Abu dan pucat merata = kemungkinan log; butuh LUT konversi resmi kamera itu (log ke Rec.709) sebelum apa pun. Warna normal = langsung koreksi.
2. **Siapkan look** dari `color-grading-foto/scripts/buat_preset.py`. File `.cube`-nya sama-sama dipakai di video, jadi foto dan video satu acara bisa serasi.
3. **Samakan shot:**
   ```bash
   python scripts/samakan_shot.py timeline.json --keluar timeline2.json
   ```
   Skrip mengisi `ev` dan `wb` tiap klip dan membuat lembar sebelum|sesudah. Nilai yang kamu isi manual tidak ditimpa.
4. **Lihat lembarnya** dan betulkan manual:
   - Siluet, sunset, dan malam memang harus gelap: isi `"ev": 0`.
   - Klip yang didominasi satu warna (rumput, tembok kuning) menipu hitungan WB: isi `"wb": [1,1,1]`.
5. **Isi `lut`** di timeline, render beberapa detik di perpindahan kamera, lihat.
6. Look terlalu berat di satu klip: `"kuat": .6` di klip itu.

## Patokan

- Kulit orang yang sama harus terasa sama di semua kamera. Ini lebih penting daripada langit yang sama.
- Putih yang sudah pecah tetap putih. Menggelapkannya cuma menghasilkan abu kusam.
- Hitam antar shot sama dalamnya; perbedaan hitam lebih terasa daripada perbedaan warna.
- Drone biasanya lebih tajam, biru, dan kontras. Turunkan saturasi biru dan kontrasnya supaya menyatu.
- Lihat potongan demi potongan, bukan frame tunggal. Loncatan warna hanya terasa saat berganti.

Rincian kamera campur, log, dan padanan di Premiere/Resolve: `references/kamera-campur.md`.
