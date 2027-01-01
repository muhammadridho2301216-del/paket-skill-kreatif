# Setelan video

## Frame rate dan shutter

| Proyek | Normal | Slow motion |
|---|---|---|
| 24 | 1/48 atau 1/50 | 48, 60, 120 |
| 25 | 1/50 | 50, 100 |
| 30 | 1/60 | 60, 120 |

- Listrik 50 Hz: proyek 25 fps paling aman dari kedip lampu.
- Shutter cepat (1/200+) membuat gerak patah dan tegang. Boleh untuk aksi, aneh untuk percakapan.
- Jangan mencampur 24, 25, dan 30 tanpa rencana. Ubah di kamera, bukan di timeline.

## ND

Hitung: `fotografer/scripts/kalkulator_kamera.py nd --shutter 1/2000 --tujuan 1/50`. Untuk siang luar ruangan siapkan ND8 sampai ND64 atau variabel. ND variabel murah bisa menimbulkan silang gelap di lensa lebar; tes dulu.

## Codec dan warna

- **10-bit** kalau mau grading serius, apalagi log. Log 8-bit mudah belang.
- **Log** memberi ruang highlight, tapi butuh exposure benar, monitoring dengan LUT, dan waktu grading. Tenggat mepet atau tanpa grading: profil standar yang rapi lebih aman.
- 4:2:2 untuk green screen. Intra-frame (All-I) ringan diedit tapi besar.
- Hitung kebutuhan kartu: `kalkulator_kamera.py media --mbps 100 --menit 180 --kamera 2`.

## Exposure

1. Lindungi highlight yang penting (kulit, baju putih). Matahari dan lampu boleh pecah.
2. Zebra: 70% untuk kulit terang, 95-100% untuk batas putih, di Rec.709.
3. Log: banyak kamera lebih bersih kalau direkam 1-1,7 stop lebih terang dari nol meter, **asal highlight aman**. Tergantung kamera; tes sebelum hari syuting.
4. Kenali ISO dasar (beberapa kamera punya dua).
5. Exposure antar shot dalam satu adegan disamakan di lokasi; lebih cepat daripada di editing.

## Fokus

- AF wajah bagus untuk satu orang; berbahaya saat orang lain lewat. Turunkan kecepatan peralihan.
- Tarik fokus manual: tandai titik, latihan dua kali.
- f/2.8-f/4 untuk wawancara supaya kedua mata aman.

## Kamera HP

Kunci exposure dan fokus, 4K 25/30, lensa utama (bukan ultra-wide di tempat gelap), aplikasi yang bisa mengatur shutter, ND jepit. Matikan HDR kalau akan digabung dengan kamera lain. Setel frame rate tetap bila tersedia.

## Anamorphic dan bar hitam

Rasio 2.39:1 dipilih karena ruangnya dipakai, bukan supaya terlihat film. Bingkai dari awal dengan garis bantu; memotong belakangan membuang kepala orang.
