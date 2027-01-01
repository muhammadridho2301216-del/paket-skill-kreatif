---
name: edit-video
description: Merakit video dari footage - breakdown cerita, potongan di beat, transisi, stabilisasi, cutout objek, multi-kamera, subtitle, ubah ke vertikal - untuk iklan, profil usaha, wawancara, dokumenter, tutorial, video musik, event, dan reels. Pakai saat user minta edit video, video highlight, aftermovie, cinematic, transisi, warp stabilizer, freeze/cutout, potong di beat, subtitle/caption, jadikan 9:16, gabung cam 1/cam 2/drone, atau merevisi video (adegan salah, kembar, jelly, kepotong). Video editing for ads, interviews, documentaries, tutorials, music videos, events and reels; beat cutting, subtitles, vertical reframing, transitions, stabilization, rolling-shutter jelly check, multicam.
compatibility: Python 3.11+ (numpy, scipy, opencv-python) dan ffmpeg; stabilisasi butuh ffmpeg dengan libvidstab.
---

# Edit video

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

## Alur

1. **Baca semua footage** lewat `sortir-materi`. Jangan menyusun dari nama file.
2. **Analisa lagu** dengan `audio-video/scripts/cari_beat.py`: tempo, bar, hentakan.
3. **Tulis breakdown** lalu minta persetujuan sebelum render:

   | Detik | Isi | Klip + titik masuk | Transisi | Suara |
   |---|---|---|---|---|

4. **Tulis `timeline.json`** (contoh: `assets/timeline.contoh.json`).
5. **Cek tanpa render:** `python scripts/rakit.py timeline.json --cek`. Ini menangkap sumber habis, sisa klip kurang untuk transisi, dan **adegan yang dipakai dua kali**.
6. **Samakan warna** dengan `color-grading-video`.
7. **Render sebagian** yang paling berisiko, lihat, baru render semua:
   ```bash
   python scripts/rakit.py timeline.json --keluar cek.mp4 --dari 100 --sampai 180 --preset veryfast --tanpa-audio
   python scripts/rakit.py timeline.json --keluar hasil.mp4
   ```
8. **Periksa** dengan `qc-kirim`.

## Isi timeline

- `dur` = jarak antar potongan, jadi potongan tetap di beat walau ada transisi. Transisi duduk di tengah titik potong dan butuh sisa footage di kedua sisi.
- `in` = detik mulai di sumber. `cepat` = 0.5 slow motion, 1.2 dipercepat. Slow motion hanya mulus kalau sumbernya 50/60 fps atau lebih.
- `ev`, `wb` = koreksi per shot; `lut` = look seluruh video; `kuat` = kekuatan look di klip itu.
- `ulang: true` hanya bila adegan memang sengaja diulang.
- `transisi.jenis`: `potong, larut, blur, whip-kiri, whip-kanan, whip-atas, whip-bawah, zoom`.
- Potong di beat: `dur` dihitung dari daftar `beat` hasil analisa lagu, bukan dikira-kira.

## Aturan potongan

- **Kalimat dan sorakan utuh.** Cari awal dan akhirnya di suara, sisakan napas kecil di belakang.
- **Tiap potongan menambah info** baru: ukuran, sudut, orang, atau tempat.
- **Adegan dalam satu kamera jangan kembar**, termasuk momen yang sama dengan detik sedikit berbeda.
- **Transisi biasa paling banyak.** Kira-kira 7 dari 10 perpindahan cukup potong langsung; efek untuk pindah bab atau pukulan musik.
- **Arah gerak nyambung:** whip kiri setelah kamera atau orang bergerak ke kiri.

Yang digerakkan bicara (wawancara, tutorial, dokumenter) disusun dari kalimatnya dulu, bukan dari beat. Cara menyusun tiap jenis: `references/jenis-video.md`. Struktur cerita: `references/struktur-cerita.md`. Transisi: `references/transisi.md`.

## Stabilisasi

```bash
python scripts/stabilkan.py klip.mp4 --ukur
python scripts/stabilkan.py klip.mp4 --keluar stabil.mov
```

Hanya untuk klip yang terasa mengganggu, dan hanya yang benar-benar membaik. Baca `references/stabil-dan-jelly.md` sebelum memakainya ke banyak klip.

## Versi vertikal dan subtitle

```bash
python scripts/ubah_rasio.py hasil.mp4 --ke 9:16 --pusat "0:.5, 4:.5, 4.04:.72" --keluar tegak.mp4
python scripts/subtitle.py teks.srt
python scripts/subtitle.py teks.srt --video tegak.mp4 --font "Inter" --keluar tegak-sub.mp4
```

- `--pusat` ditentukan dengan melihat tiap shot, bukan ditebak; di potongan tulis dua titik berdempetan. Shot lebar yang penting utuh: `--mode latar`.
- Grafis yang sudah menempel di video ikut terpotong. Lebih baik ubah rasio sebelum memasang judul.
- Subtitle diperiksa dulu tanpa `--video`. Transkrip otomatis selalu dicek ejaan nama, angka, dan istilahnya.

## Cutout (freeze objek)

```bash
ffmpeg -ss 12.4 -t 2 -i klip.mp4 -an -c:v prores_ks potong.mov
python scripts/cutout.py potong.mov --frame 20 --mask objek.png --keluar cutout.mov
```

Mask dibuat dari frame yang sama dengan `retouch-foto/scripts/buat_mask.py`. Periksa helm, rambut, roda, dan jari: itu yang paling sering terpotong. Objek jangan diam lama (bawaan 0,65 detik) lalu melesat, dan **wajib punya suara**: waktu `pop` dan `whoosh` ada di `cutout_sfx.json`.
