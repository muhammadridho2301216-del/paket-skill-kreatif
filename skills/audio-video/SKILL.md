---
name: audio-video
description: Suara untuk video - mencari tempo dan beat, menyambung dua lagu, musik turun saat orang bicara, lowpass/highpass, penempatan SFX whoosh/pop/hit, mixing, dan loudness. Pakai saat user menyebut musik, lagu, beat, BPM, SFX, sound effect, suara kecil/pecah, ducking, transisi audio, mastering, LUFS, atau video terasa "diam" dan kosong. Audio mixing for video, beat detection, music edits, ducking, sound effects placement, loudness normalization.
compatibility: Python 3.11+ (numpy, scipy, opencv-python, pillow) dan ffmpeg.
---

# Audio video

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

**Yang terlihat kena harus terdengar kena.** Huruf jatuh, objek melesat, logo muncul: semuanya butuh suara di frame yang tepat. Sebaliknya, SFX di setiap potongan membuat telinga capek.

## Langkah

1. **Analisa lagu:**
   ```bash
   python scripts/cari_beat.py lagu.mp3 --keluar beat.json
   ```
   Dapat BPM, panjang bar, waktu tiap beat, hentakan besar, dan titik sambung. Ketuk sambil mendengarkan: tempo bisa terbaca dua kali atau setengahnya. Kalau meleset, paksa dengan `--bpm`.
2. **Susun lapisan** di `mix.json` (contoh: `assets/mix.contoh.json`): suara orang, musik, suara tempat, SFX.
3. **Campur:**
   ```bash
   python scripts/mix.py mix.json --keluar audio/
   ```
   Keluar `mix.wav`, stem terpisah, dan laporan level tiap SFX terhadap musik.
4. **Baca laporannya**, lalu dengarkan di speaker HP dan earphone.

## Isi `mix.json`

- `musik.ambil` = potongan lagu yang dipakai; `di` = mulai di detik video.
- `volume_musik`, `lowpass_musik`, `highpass_musik` = daftar `[detik, nilai]` yang dihubungkan mulus. Di sinilah musik "bermain".
- `bicara` = rentang orang bicara; musik otomatis turun sebesar `turun_saat_bicara` dB.
- `kamera` = suara asli; `rata` = loudness yang dituju.
- `sfx.puncak` = detik saat **puncak** suaranya jatuh, bukan saat filenya mulai. Ambil dari `*_sfx.json` keluaran skrip grafis.
- `pan` boleh bergerak `[-0.6, 0.6]`, searah gerakan di layar.

## Patokan level

| Lapisan | Patokan |
|---|---|
| Hasil akhir | -14 LUFS untuk sosmed/YouTube, puncak maksimum -1 dBFS |
| Orang bicara | paling depan; musik 12-16 dB di bawahnya |
| SFX transisi | 6-12 dB di bawah musik; terasa, bukan menonjol |
| SFX pukulan utama | 2-6 dB di bawah musik |
| Suara tempat | tipis, 15-20 dB di bawah musik |

## Aturan

- **Potong lagu di awal bar.** Sambungan di tengah bar langsung terasa janggal.
- **Kalimat utuh.** Beri fade 0,1 sampai 0,25 detik supaya tidak ada klik.
- **SFX nyata, bukan sintetis aneh.** Whoosh, pop, klik, dan hit rekaman asli. Satu keluarga suara untuk satu video.
- **Izin lagu dan SFX** tanggung jawab user; ingatkan sekali, terutama untuk iklan dan akun bisnis.

Detail SFX, filter, dan menyambung lagu: `references/sfx-dan-mixing.md`.
