# SFX dan mixing

## Peta SFX

| Gambar | Suara | Catatan |
|---|---|---|
| whip, objek melesat | whoosh pendek | pan searah gerakan |
| blur, zoom lambat | whoosh panjang lembut | potong nada tingginya |
| name tag, badge, kartu | pop, klik kecil | satu saja, jangan tiap huruf |
| huruf 3D jatuh | bunyi jatuh/thud per huruf | variasikan nada ±5% supaya tidak seperti mesin |
| freeze/cutout | pop saat beku, whoosh saat pergi | |
| logo penutup | ring/chime pendek | nadanya jangan bentrok dengan lagu |
| masuk puncak | riser atau highpass, lalu hit | hening sebentar sebelum hit |

Puncak suara di frame yang sama dengan gambar kena, toleransi satu frame. Whoosh memuncak di **tengah** transisi.

## Permainan musik

- **Terdengar dari jauh lalu masuk penuh:** lowpass 600-1000 Hz, buka ke 20000 Hz dalam 0,1 detik tepat di hentakan.
- **Tegang sebelum drop:** highpass naik 20 ke 350 Hz selama satu bar, kembali ke 20 di drop.
- **Ruang untuk bicara:** turunkan musik 12-16 dB, mulai 0,2 detik sebelum kata pertama, naik pelan setelah kata terakhir.
- Jangan semua sekaligus. Dua atau tiga permainan per menit cukup.

## Menyambung dua lagu

1. Cari bar terakhir yang dipakai dari lagu 1 dan bar pertama (biasanya drop) lagu 2.
2. Tempo beda: jangan ditumpuk lama. Potong di pukulan, tutup dengan lowpass atau hening + hit.
3. Tempo sama dan nada cocok: crossfade satu bar.
4. Lagu kependekan: pakai daftar `sambung` dari `cari_beat.py`. Kemiripan di atas .9 biasanya mulus, di bawah .5 hampir pasti terdengar.

## Membersihkan suara kamera

- Gemuruh angin/mesin: highpass 80-120 Hz (`lewat_tinggi`).
- Jauh dan bergaung: cari kamera lain yang lebih dekat sebelum mencoba memperbaiki.
- Pecah (clipping) tidak bisa benar-benar dikembalikan. Pakai bagian lain atau tutup dengan musik.

## Cek akhir

- Dengarkan sekali tanpa melihat gambar: ada lompatan, klik, atau bagian kosong?
- Dengarkan pelan: kata-kata masih terbaca?
- Mono: suara tidak menghilang?
