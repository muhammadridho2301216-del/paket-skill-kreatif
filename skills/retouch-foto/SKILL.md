---
name: retouch-foto
description: Retouch foto manusia secara natural - masking wajah dan tangan, menyeimbangkan kulit, mengatasi wajah kinclong/kuning/kusam, menghapus orang bocor atau objek di latar. Pakai saat user menyebut retouch, masking, Photoshop, kulit, wajah kinclong/glowing/gelap/belang, tangan beda warna dengan wajah, "hapus orang di belakang", object removal, atau clean up foto. Natural portrait retouching, skin tone matching, masking, background people and object removal.
compatibility: Python 3.11+ (numpy, opencv-python, pillow); onnxruntime + model LaMa opsional.
---

# Retouch foto

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Tujuannya: orang yang melihat bilang "bagus fotonya", bukan "bagus editannya". Yang disentuh cahaya dan warna kulit, bukan bentuk wajah, badan, atau umur seseorang.

## Kenapa wajah sering rusak

Menambal per bagian (dahi diturunkan, pipi dinaikkan, hidung dihaluskan) menghasilkan wajah plastik dan kinclong, karena gradasi asli cahaya hilang. Cara yang aman: **satu kurva terang dan satu geser warna untuk seluruh wajah, dihitung dari foto asli.** Bentuk cahayanya tetap, cuma levelnya pindah.

## Urutan

1. **Ambil foto asli**, bukan hasil grading terakhir yang sudah ditambal.
2. **Bandingkan dulu:** taruh foto bermasalah di sebelah foto satu project yang wajahnya sudah pas. Sebut bedanya: lebih terang, lebih kuning, atau highlight-nya pecah.
3. **Mask wajah dan tangan:**
   ```bash
   python scripts/buat_mask.py foto.jpg --kotak .42,.18,.16,.20 --kulit --keluar wajah.png
   python scripts/buat_mask.py foto.jpg --kotak .30,.60,.10,.08 --kotak .55,.62,.10,.08 --kulit --keluar tangan.png
   ```
   Kotak = x, y, lebar, tinggi dalam pecahan 0-1. **Buka `*_cek.jpg`.** Kepotong: tambah `--pasti x,y,w,h`. Bocor ke baju atau latar: tambah `--bukan x,y,w,h`.
4. **Seimbangkan:**
   ```bash
   python scripts/seimbangkan_kulit.py foto.jpg --wajah wajah.png --tangan tangan.png --keluar hasil.jpg
   ```
   Tanpa target, wajah dibiarkan dan tangan mengikuti wajah. Kalau wajahnya sendiri bermasalah, beri `--target-l` dan `--target-ab` yang diukur dari foto pembanding.
5. **Lihat `*_banding.jpg`** di ukuran penuh, di wajah dan di batas mask. Tunjukkan satu foto ini sebelum mengerjakan yang lain.

Batas wajar dan cara membaca angkanya: `references/wajah-dan-kulit.md`.

## Menghapus orang atau objek

```bash
python scripts/hapus_objek.py foto.jpg --mask objek.png --jaga subjek.png --lama lama.onnx --keluar bersih.png
```

- **Selalu beri `--jaga`** (mask subjek) kalau objek menempel ke subjek. Tanpa itu, tangan atau baju subjek ikut terhapus.
- Tanpa `--lama`, isian OpenCV hanya cukup untuk bidang kecil atau polos. Latar rumit butuh model LaMa ONNX 512x512, yang tidak dibundel: unduh sendiri dan cek lisensinya.
- Sertakan bayangan dan pantulan objek di mask; itu yang paling sering ketinggalan.
- Objek besar dihapus per bagian, dari luar ke dalam.
- Cek garis lurus (tembok, lantai), pola berulang, dan sisa bayangan.

Jangan menghapus orang yang termasuk subjek atau tamu penting tanpa diminta, dan jangan menambah orang atau benda yang tidak ada.

## Jangan

- Menghaluskan kulit sampai pori hilang, memutihkan kulit, atau mengubah bentuk tubuh.
- Menyamakan warna kulit semua orang; tiap orang punya warnanya sendiri.
- Menjalankan satu setelan wajah ke puluhan foto tanpa melihat tiap mask.
