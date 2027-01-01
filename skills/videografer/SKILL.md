---
name: videografer
description: Kerja videografer di lapangan - liputan event, pernikahan, wawancara, profil usaha, konten media sosial, b-roll, rekam suara, drone, dan menyelamatkan data kartu memori. Pakai saat user mau merekam sendiri atau tim kecil, tanya apa saja yang harus direkam, setelan gimbal/mic, cara wawancara, suara berisik, backup footage, atau hitung kartu dan baterai. Run-and-gun videography - event and wedding coverage, interviews, b-roll, location audio, drone, safe footage backup.
compatibility: Python 3.11+, tanpa pustaka tambahan.
---

# Videografer

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Kerja videografer berbeda dari set film: **kejadiannya tidak bisa diulang.** Prioritasnya: dapat momennya, dapat suaranya, baru dapat indahnya.

## Sebelum mulai

1. Minta susunan acara dan nama orang penting. Tandai 5 momen yang tidak boleh gagal.
2. Setel semua kamera sama: fps, resolusi, profil warna, WB, jam.
3. Tes suara dengan headphone. Tes rekam 10 detik, **putar ulang**.
4. Ambil suasana kosong dan detail sebelum ramai.

Alat dan izin: `praproduksi/references/daftar-periksa.md`.

## Selama acara

- **Rekam berurutan, bukan acak.** Tiap kegiatan: lebar, sedang, dekat, detail, reaksi. Lima shot jadi satu adegan utuh.
- **Tahan minimal 8 detik** tiap shot, diam dulu baru bergerak. Shot 2 detik sulit diedit.
- **Pidato, janji, lagu, hitungan mundur direkam utuh** tanpa berhenti. Kamera kedua mencari sudut lain.
- **Pikirkan pasangan shot:** ada yang bicara berarti butuh yang mendengar.
- **Suara dipantau terus.** Gambar buruk bisa ditutup b-roll, suara buruk tidak.
- Ganti baterai dan kartu di jeda, sebelum habis.

Daftar liputan per jenis kerja: `references/daftar-liputan.md`. Wawancara dan suara: `references/wawancara-dan-suara.md`.

## Setelan cepat

| Situasi | Setelan |
|---|---|
| Event siang | 25 fps, 1/50, ND, f/2.8-f/5.6, WB kunci |
| Dalam ruangan | 25 fps, 1/50, f/2.8, ISO sampai batas bersih kameramu |
| B-roll lambat | 50 atau 100 fps, shutter 2x fps |
| Panggung | exposure manual ke wajah pemain, bukan lampu |
| Vertikal untuk sosmed | rekam tegak, atau 4K mendatar dengan subjek di tengah |

Gimbal: lutut ditekuk, langkah kecil, mode ikut pelan, gerak dengan tujuan. Tanpa gimbal: tiga titik tumpu (dua siku + tali) dan lensa lebar.

## Setelah selesai

```bash
python scripts/salin_aman.py /media/KARTU_A /disk1/acara/kartuA /disk2/acara/kartuA
```

Menyalin dan membuktikan isinya sama, tanpa menyentuh kartu. **Kartu baru boleh diformat setelah dua salinan terbukti dan beberapa klip diputar.** Skrip tidak pernah menghapus; keputusan format ada di user.

Struktur folder: `2027-06-12_NamaProyek/01_footage/kamA_kartu1`, `02_suara`, `03_musik`, `04_grafis`, `05_proyek`, `06_hasil`.

Lanjut ke `sortir-materi`, lalu `edit-video`.
