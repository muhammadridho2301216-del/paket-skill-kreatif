---
name: desain-sosmed
description: Desain grafis untuk media sosial - carousel Instagram, feed, story, kolase foto, cover, poster, dan efek kaca (glass) - dari layout sampai file PNG siap upload. Pakai saat user menyebut carousel, feed, story, kolase, desain, layout, tipografi, aesthetic, clean, minimalis, glow, glass, atau mengeluh desainnya jelek, kaku, template, atau "keliatan AI". Social media graphic design, Instagram carousel and story layouts, typography, collage, glassmorphism, PNG export.
compatibility: Node.js + Playwright (Chromium) untuk render.js; Python 3.11+ dengan numpy, opencv-python, pillow untuk kaca.py.
---

# Desain sosmed

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

**Foto adalah desainnya. Huruf dan bentuk cuma mengantar mata.** Kalau foto sudah kuat, tugasmu memilih, memotong, dan memberi ruang.

## Langkah

1. **Tentukan isi sebelum gaya.** Tulis satu kalimat per slide: slide ini untuk apa? Slide tanpa tugas dibuang.
2. **Pilih foto** yang saling bercerita: lebar, sedang, dekat, detail. Jangan lima pose sama.
3. **Tulis rencana kecil:** 3 atau 4 warna (ambil dari fotonya), satu keluarga huruf, satu grid, satu unsur khas. Cukup satu.
4. **Tantang rencana itu:** kalau nama acaranya diganti dan desainnya masih cocok untuk siapa pun, berarti masih template. Ganti struktur atau unsur khasnya.
5. **Bangun di HTML** dari `assets/carousel.html`, lalu render:
   ```bash
   node scripts/render.js desain.html hasil/ 1
   ```
   Skala 1 = 1080x1350; skala 2 untuk file lebih besar. Skrip memberi peringatan kalau teks keluar bidang (elemen diberi atribut `data-teks`).
6. **Lihat semua slide berjajar**, lalu satu-satu seukuran layar HP.
7. **Tunjukkan slide 1 dan satu slide isi** dulu sebelum menyelesaikan semuanya.

## Ukuran

| Format | Piksel | Aman untuk teks |
|---|---|---|
| Feed/carousel 4:5 | 1080x1350 | tepi 64-80 px; grid profil bisa memotong pinggir |
| Story/Reels 9:16 | 1080x1920 | kosongkan kira-kira 250 px atas dan 320 px bawah |
| Persegi | 1080x1080 | tepi 64 px |

## Aturan yang paling sering menyelamatkan

- **Satu keluarga huruf**, dua ketebalan. Ukuran harus beda jelas: judul minimal 2,5 kali isi.
- **Judul pendek.** Dua sampai lima kata. Isi slide satu kalimat.
- **Rata kiri atau tengah, pilih satu** untuk seluruh carousel.
- **Jarak konsisten:** satu angka tepi, satu angka celah.
- **Teks tidak menimpa wajah.**
- Kata-katanya milik user dan acaranya. Bukan slogan generik.

Prinsip umum, pemilihan warna dan huruf: skill `dasar-desain`. Detail sosmed: `references/tipografi-dan-layout.md`. Kolase, kaca, coretan, dan cahaya: `references/gaya-dan-efek.md`.

## Ciri desain "keliatan AI", hindari

Label kecil huruf kapital renggang di atas tiap judul; nomor 01/02/03 tanpa urutan; gradasi ungu-biru; semua kotak bersudut bulat sama; ikon hiasan; garis tipis di mana-mana; satu kata judul dimiringkan atau diwarnai; tiga font sekaligus; slogan kosong. Satu-dua boleh kalau memang keputusan, bukan kebiasaan.

## Kaca

```bash
python scripts/kaca.py foto.jpg --kotak .08,.62,.84,.28 --keluar kaca.png
```
Hasilnya foto dengan panel kaca; teks ditaruh di HTML di atasnya. Satu panel per slide. Kaca di latar polos tidak terlihat, jadi taruh di bagian foto yang bertekstur.
