# Gerak dan gaya

## Waktu (25 fps)

| Elemen | Masuk | Diam | Keluar |
|---|---|---|---|
| Name tag | 8-12 frame | 2,5-4 dtk | 6-10 frame |
| Judul | 12-20 frame | 1,5-3 dtk | 8-12 frame |
| Badge pojok | 8 frame | sepanjang video | 8 frame |
| Kartu sponsor | 15-25 frame bertahap | 4-6 dtk | fade 10-15 frame |

Keluar selalu lebih cepat dari masuk.

## Kurva gerak

- Masuk: mulai cepat, berhenti halus (ease out). Di After Effects: Easy Ease, lalu tarik influence keyframe akhir ke 75-90%.
- Jangan linear untuk apa pun kecuali putaran terus-menerus.
- Satu arah gerak untuk satu keluarga grafis. Name tag dari kiri, maka semua name tag dari kiri.

## Gaya

- Bidang solid + teks kontras lebih terbaca daripada teks telanjang dengan bayangan.
- Teks putih tanpa bidang hanya di atas bagian gelap dan tenang.
- Nama ditulis tebal, jabatan lebih kecil dan ringan. Dua baris cukup.
- Satu aksen warna dari logo acara.

## Teks di belakang orang

Judul besar yang sebagian tertutup orang memberi kedalaman. Butuh mask orang di tiap frame; pakai shot diam atau tripod, dan pastikan huruf tetap terbaca.

## Format transparan

- ProRes 4444 `.mov`: aman di Premiere, Resolve, Final Cut, dan `rakit.py`.
- Di CapCut, alpha video belum tentu terbaca. Alternatifnya PNG transparan yang dianimasikan di aplikasi, atau latar hijau lalu chroma key.
