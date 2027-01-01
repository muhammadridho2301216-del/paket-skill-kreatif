---
name: qc-kirim
description: Pemeriksaan akhir dan pengiriman hasil edit foto, desain, dan video - cek teknis, bandingkan versi lama dan baru, ganti sebagian video tanpa render ulang, versi ringan untuk WhatsApp. Pakai sebelum menyerahkan atau mengupload hasil apa pun, saat user minta export, render akhir, kompres video, "kirim ke klien", upload ke Drive, atau mau memastikan revisi tidak merusak bagian lain. Final QC, export checks, version comparison, partial re-export, compressed preview copies.
compatibility: Python 3.11+ (numpy, scipy, opencv-python, pillow) dan ffmpeg.
---

# QC dan kirim

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Alat menangkap kesalahan teknis. Rasa, ejaan, dan wajah tetap harus dilihat.

## Video

```bash
python scripts/cek_video.py hasil.mp4 --frame 1500
```

Memeriksa jumlah dan jarak waktu frame, bagian hitam atau beku, ada tidaknya suara, loudness, puncak, dan membuat lembar kontak. **Buka lembarnya**, lalu lihat frame di sekitar setiap potongan dan transisi.

### Revisi kecil tanpa render ulang semua

```bash
python scripts/sambung.py lama.mp4 --keyframe
python ../edit-video/scripts/rakit.py timeline.json --keluar bagian.mp4 --dari 700 --sampai 800 --tanpa-audio
python scripts/sambung.py lama.mp4 --baru bagian.mp4 --dari 700 --sampai 800 --audio mix.wav --keluar baru.mp4
python scripts/cek_video.py baru.mp4 --frame 1500 --lama lama.mp4 --ubah 700:800
```

`--dari` dan `--sampai` harus keyframe; skrip menolak yang bukan dan menyebut yang terdekat. Encoder bagian baru harus sama dengan yang lama (`--preset`, `--crf`). Perintah terakhir membuktikan bagian lain tidak berubah.

### Versi ringan

```bash
python scripts/versi_ringan.py hasil.mp4 --mb 60
```

Kirim dua: kualitas penuh untuk upload, ringan untuk preview di chat. WhatsApp mengompres lagi kalau dikirim sebagai video; kirim sebagai dokumen.

## Foto

- [ ] Jumlah hasil = jumlah yang diminta, nama file sama dengan aslinya
- [ ] sRGB, ukuran penuh, kualitas JPEG 90-95
- [ ] Orientasi benar (tidak terputar)
- [ ] Semua dilihat di lembar kontak; wajah dilihat di 100%
- [ ] Tidak ada foto lama yang tercampur dengan revisi

## Desain

- [ ] Ukuran piksel tepat, teks tidak keluar bidang
- [ ] Ejaan nama, gelar, tanggal, tempat dibandingkan dengan pesan user
- [ ] Terbaca di HP; urutan file `01`, `02`, `03`

## Sebelum diserahkan

1. Cocokkan dengan **daftar permintaan user**, poin demi poin.
2. Buka **file akhirnya**, bukan file kerja.
3. Pastikan file selesai ditulis. `rakit.py` dan `versi_ringan.py` menulis ke nama `.sementara` lalu mengganti nama setelah selesai; lakukan hal yang sama pada perintah sendiri.
4. Laporkan apa adanya: yang dicek, yang tidak bisa dicek (misalnya belum didengar real-time), dan yang perlu dilihat user.

## Upload

Unggah ke folder baru yang jelas (misalnya `EDIT` atau `v3`), jangan menimpa file asli klien. Hitung ulang file di tujuan. Kalau alat tidak sanggup karena ukurannya, katakan dan beri file untuk diunggah user.

Setelan ekspor untuk Premiere, Resolve, CapCut: `references/setelan-ekspor.md`.
