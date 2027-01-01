# Kamera campur dan log

## Urutan node/layer

1. Konversi log ke Rec.709 (kalau log)
2. Exposure
3. White balance
4. Penyamaan hitam dan kontras
5. Look/LUT, kekuatan 50-85%
6. Koreksi lokal (wajah, langit)
7. Grain/vignette, kalau perlu

Di Premiere (Lumetri): koreksi di Basic Correction, look di Creative dengan Intensity, koreksi lokal di HSL Secondary. Pasang look di Adjustment Layer, koreksi di tiap klip. Di Resolve: satu node per langkah; look di node Timeline atau grup.

## Mencocokkan dua kamera

1. Pilih shot acuan dari kamera yang paling banyak dipakai.
2. Cari benda yang muncul di keduanya: baju yang sama, aspal, tembok.
3. Samakan berurutan: hitam, tengah, WB, saturasi.
4. Periksa di scope: parade RGB untuk WB, vectorscope untuk kulit (jatuh dekat garis kulit).

## Log

- Salah LUT konversi membuat kulit oranye atau hijau. Cocokkan dengan kamera dan mode rekamnya: S-Log2, S-Log3, D-Log, D-Log M, C-Log, V-Log semuanya berbeda.
- Log 8-bit mudah belang di langit. Koreksi sekecil mungkin.
- Footage log yang direkam gelap penuh noise saat diangkat; tambah noise reduction sebelum grading.

## Matriks warna

Footage HD memakai matriks bt709, SD memakai bt601. Salah matriks menggeser merah dan hijau sedikit, sulit dilihat tapi terasa di kulit. `rakit.py` membaca matriks sumber dan menulis bt709. Kalau memakai ffmpeg sendiri saat RGB berubah ke YUV, tulis eksplisit: `-vf scale=out_color_matrix=bt709 -colorspace bt709`.
