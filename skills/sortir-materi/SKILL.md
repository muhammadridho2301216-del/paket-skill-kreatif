---
name: sortir-materi
description: Membaca dan menyortir foto atau footage satu folder sebelum diedit - ketajaman, terang, foto kembar, klip goyang, level suara, lembar kontak. Pakai saat user mengirim folder/Drive berisi foto atau video, bilang "pilih foto yang bagus", "analisa semua videonya dulu", "pilihin", culling, seleksi, atau sebelum project edit apa pun dimulai. Photo culling, footage logging, contact sheets, finding best shots, shaky or duplicate clips.
compatibility: Python 3.11+ (numpy, scipy, opencv-python, pillow) dan ffmpeg.
---

# Sortir materi

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Angka menyaring yang jelas rusak. **Mata yang memilih.** Ekspresi, momen, dan cerita tidak terbaca skrip.

## Foto

```bash
python scripts/sortir_foto.py folder/ --keluar sortir/
```

Hasil: `foto.csv` dan `kontak_*.jpg`. Lalu:

1. Buka semua lembar kontak.
2. Dalam satu grup mirip, bandingkan mata terbuka, ekspresi, tangan, dan latar bocor. Yang paling tajam belum tentu yang terpilih.
3. Catatan `kurang tajam` pada foto motion blur yang disengaja jangan otomatis dibuang.
4. Pilih menurut pemakaian: album butuh variasi (lebar, setengah badan, dekat, detail, interaksi), katalog butuh sudut yang seragam, portofolio cuma yang terkuat.
5. Serahkan daftar dengan alasan singkat per foto, termasuk cadangan.

Foto kembar yang tidak terkumpul: naikkan `--mirip` (bawaan 40). Foto beda yang tergabung: turunkan.

## Video

```bash
python scripts/analisa_video.py folder/ --keluar analisa/
```

Hasil: `video.json` dan lembar kontak bertanda waktu. Kolom `goyang` untuk membandingkan antar klip, bukan nilai mutlak. `paling tenang mulai` berguna untuk mencari titik masuk.

1. Buka lembar kontak tiap klip, catat isi per rentang waktu: siapa, apa, di mana, bagus tidaknya.
2. Dengarkan atau baca level suara. Tandai kalimat lengkap, sorakan, hitungan mundur, nyanyian.
3. Pisahkan per kamera: cam 1, cam 2, drone. Cocokkan kejadian yang sama antar kamera.
4. Tandai yang tidak boleh dipakai: blur, goyang parah, isi dari acara lain.

Hasilnya jadi tabel: `kamera | klip | detik | isi | suara | nilai 1-5`. Tabel ini bahan breakdown di `edit-video`, dan menjadi catatan supaya satu adegan tidak dipakai dua kali.

## Jujur soal cakupan

Kalau belum semua klip dilihat, sebut berapa yang sudah. Materi yang tidak ada dilaporkan tidak ada setelah dicari di semua kamera, bukan setelah menebak dari nama file.
