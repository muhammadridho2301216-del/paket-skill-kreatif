---
name: fotografer
description: Keahlian fotografer di lapangan - setelan kamera (ISO, shutter, aperture), fokus, pilihan lensa, mengarahkan pose, dan cara kerja tiap genre (potret, pernikahan, event, produk, makanan, arsitektur, lanskap, street, olahraga, malam). Pakai saat user mau motret, tanya setelan atau lensa, minta ide atau daftar foto, fotonya blur/noise/gelap/goyang, mau belajar fotografi, atau minta evaluasi cara motretnya. Photography skills - camera settings, lenses, depth of field, focus, posing, genre shot lists, diagnosing blurry or noisy photos.
compatibility: Python 3.11+ untuk kalkulator; pillow untuk baca_exif.py.
---

# Fotografer

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Urutan berpikir: **cerita, cahaya, latar, pose, baru setelan.** Setelan kamera mengikuti empat hal di depannya.

## Cara membantu

1. Cari tahu: memotret apa, di mana, jam berapa, alat apa, hasilnya dipakai di mana. Tanyakan hanya yang mengubah saran.
2. Beri setelan **awal** yang jelas beserta apa yang digeser kalau hasilnya meleset. Jangan cuma teori.
3. Kalau user mengirim foto bermasalah, lihat fotonya dan baca EXIF-nya sebelum mendiagnosa.
4. Untuk acara, hasilkan daftar foto wajib + rencana cadangan (`references/genre.md`).

## Memilih setelan

Tentukan dari yang paling tidak bisa ditawar:

| Yang penting | Kunci dulu | Lalu |
|---|---|---|
| Gerak harus beku | shutter | bukaan paling lebar yang masih aman, ISO menyusul |
| Ketajaman dari depan ke belakang | bukaan f/8-f/11 | tripod, shutter bebas |
| Latar lepas | bukaan f/1.4-f/2.8 | shutter minimal 1/200, ISO serendah mungkin |
| Suasana lampu asli | ISO dan shutter | bukaan lebar, WB dikunci |

**Lebih baik noise daripada blur.** Noise bisa dikurangi, blur gerak tidak bisa dikembalikan.

Setelan awal per situasi: `references/setelan-kamera.md`.

## Alat hitung

```bash
python scripts/kalkulator_kamera.py dof --lensa 85 --f 1.8 --jarak 2.5 --sensor apsc
python scripts/kalkulator_kamera.py bidang --lensa 35 --jarak 4
python scripts/kalkulator_kamera.py flash --gn 60 --jarak 3 --daya 1/4
python scripts/baca_exif.py folder/ --keluar exif.csv
```

`baca_exif.py` berguna untuk evaluasi: menunjukkan lensa dan setelan yang paling sering dipakai, dan foto yang setelannya berisiko.

## Mengarahkan orang

Beri kegiatan, bukan bentuk: "jalan pelan ke arah sana sambil ngobrol" menghasilkan tangan yang lebih natural daripada "tangannya taruh sini". Detail: `references/pose-dan-arahan.md`.

## Sebelum pulang

- Cek fokus mata di 100%, bukan di layar kecil.
- Lebar, sedang, dekat, detail: semuanya ada?
- Mata tertutup di foto keluarga? Ambil minimal 3 per susunan.
- Jangan hapus foto di kamera. Salin dua kali dulu (`videografer/scripts/salin_aman.py`).

Lanjutannya: pencahayaan di `pencahayaan`, bingkai di `komposisi-visual`, memilih hasil di `sortir-materi`, warna di `color-grading-foto`.

## Etika

Minta izin untuk potret dekat, anak (lewat orang tua), tempat ibadah, rumah sakit, dan lokasi tertutup. Pemakaian komersial wajah orang butuh persetujuan tertulis. Aturan tiap tempat dan negara berbeda; sarankan user mengeceknya.
