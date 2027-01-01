---
name: motion-graphics
description: Grafis gerak untuk video - name tag/lower third, judul, badge logo di pojok, kartu sponsor dan post credit, semuanya dengan latar transparan. Pakai saat user menyebut name tag, lower third, nama narasumber, judul video, badge/logo di pojok, bumper, sponsor, "post credit", watermark, atau bilang videonya masih polos. Motion graphics overlays, lower thirds, title cards, corner logo bug, sponsor end cards with transparent ProRes.
compatibility: Python 3.11+ (numpy, scipy, opencv-python, pillow) dan ffmpeg.
---

# Motion graphics

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Masuk cepat, diam cukup lama untuk dibaca, keluar bersih. Gerakan melambat di akhir, bukan memantul-mantul.

## Name tag, judul, badge

```bash
python scripts/overlay.py nametag --teks "Nama Lengkap" --sub "Ketua panitia" --dur 4 --font Font.otf --latar frame.png --keluar nametag.mov
python scripts/overlay.py judul   --teks "Judul Acara" --sub "Kota, tanggal" --dur 3.5 --font Font.otf --latar frame.png --keluar judul.mov
python scripts/overlay.py badge   --logo logo.png --dur 60 --posisi kanan-atas --latar frame.png --keluar badge.mov
```

- `--latar` memakai frame asli videonya dan menghasilkan `*_cek.jpg`. Selalu pakai; teks yang terbaca di latar polos bisa hilang di footage.
- Warna: `--gelap`, `--terang`, `--aksen`. Ambil dari logo acara.
- Masukkan `.mov` ke daftar `overlay` di `timeline.json`.
- Waktu SFX tersimpan di `*_sfx.json`; pindahkan ke `mix.json`.

## Sponsor / post credit

```bash
python scripts/post_credit.py credit.json --keluar credit.mov
```

`baris` paling atas untuk sponsor utama. Logo diseimbangkan menurut luas tintanya, jadi logo lebar tidak terlihat lebih penting dari logo bulat. Tahan 4 sampai 6 detik, lebih lama kalau logonya banyak.

## Periksa

1. **Ejaan nama, gelar, tanggal** disalin dari pesan user huruf demi huruf. Ini kesalahan yang paling memalukan.
2. **Badge menutupi wajah?** Cek pojoknya di banyak frame sepanjang video, bukan satu. Kalau kena, pindah pojok atau sembunyikan di shot itu. Hal sama untuk logo lain di footage.
3. **Batas aman:** minimal 5% dari tepi; untuk 9:16 jauhi bagian bawah dan kanan yang tertutup tombol aplikasi.
4. **Lama baca:** kira-kira 0,35 detik per kata + 1 detik, minimal 2,5 detik.
5. **Logo asli.** Minta file vektor atau PNG transparan besar. Jangan menggambar ulang, mengganti warna, atau memotong logo dari screenshot kalau masih bisa meminta. Skrip memperingatkan kalau logo harus dibesarkan.
6. Overlay tidak bertabrakan: name tag dan judul jangan muncul bersamaan.

Gaya, waktu gerak, dan resep di After Effects/Premiere: `references/gerak-dan-gaya.md`.
