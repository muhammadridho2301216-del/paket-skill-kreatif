---
name: sinematografi
description: Keahlian sinematografer - menerjemahkan cerita jadi gambar lewat ukuran shot, sudut, lensa, gerak kamera, blocking, coverage, exposure, log, dan rasa visual; juga membedah gaya video referensi. Pakai saat user menyebut cinematic, sinematik, film pendek, iklan, video musik, DP/DoP, shot size, gerak kamera, gimbal, slow motion, 180 derajat, log, frame rate, atau "pengen kayak video ini". Cinematography - shot design, camera movement, lenses, blocking, coverage, exposure for log, frame rates, visual style analysis.
compatibility: Python 3.11+ (numpy, opencv-python) dan ffmpeg untuk bedah referensi.
---

# Sinematografi

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

"Sinematik" bukan bar hitam, LUT teal-orange, atau slow motion. Gambar terasa film kalau **tiap pilihan punya alasan cerita**: kenapa sedekat ini, kenapa dari sini, kenapa bergerak, kenapa gelap.

## Mulai dari cerita

Untuk tiap adegan jawab tiga hal sebelum bicara alat:
1. Adegan ini tentang apa, satu kalimat?
2. Siapa yang kita ikuti, dan perasaannya berubah dari apa ke apa?
3. Apa yang harus dilihat penonton, dan apa yang ditahan?

Lalu turunkan ke **aturan visual** untuk seluruh karya, 4 sampai 6 kalimat. Contoh: "Awal: kamera diam, lensa panjang, warna dingin. Setelah bertemu: handheld, 35 mm, lampu hangat masuk." Aturan yang berubah di titik balik cerita lebih kuat daripada shot indah yang acak.

## Alat utama

| Pilihan | Yang dikatakan | Rujukan |
|---|---|---|
| Ukuran shot | seberapa dekat secara emosi | `references/bahasa-kamera.md` |
| Lensa dan jarak | menyatu atau terasing | sama |
| Gerak | siapa yang menggerakkan adegan | sama |
| Cahaya | rasa dan jam | skill `pencahayaan` |
| Setelan dan exposure | tekstur gerak dan ruang grading | `references/setelan-video.md` |
| Blocking dan coverage | bisa diedit atau tidak | `references/blocking-coverage.md` |

## Membedah referensi

```bash
python scripts/analisa_referensi.py referensi.mp4 --keluar bedah/
```

Keluar titik potong, panjang rata-rata shot, irama awal ke akhir, palet, terang, dan lembar gambar tiap shot. Lalu **lihat lembarnya** dan isi yang tidak terbaca mesin: ukuran shot, gerak, arah cahaya, lensa, peralihan. Simpulkan jadi 4 sampai 6 prinsip, lalu terapkan ke cerita user. Jangan menyalin adegannya satu-satu, dan jangan memakai gambar atau musiknya.

## Patokan teknis singkat

- Satu frame rate untuk seluruh proyek: 24, 25, atau 30. Shutter sekitar dua kali frame rate (180 derajat).
- Cahaya terang dengan bukaan lebar: **filter ND**, bukan shutter cepat.
- Slow motion direkam 50/60/100/120 fps, diputar di frame rate proyek.
- WB dikunci. Fokus dan exposure manual untuk adegan berencana.
- Stabilitas: tripod dulu, slider/gimbal kalau ada alasan, handheld kalau rasanya memang gelisah.

## Periksa di lokasi

Putar ulang take yang dipilih, bukan hanya yang terakhir. Cek fokus mata, pantulan kru, kontinuitas (tangan, gelas, rambut, arah matahari), suara, dan apakah ada shot untuk masuk dan keluar adegan.

Hasil akhirnya berupa shot list: lanjut ke `praproduksi`.
