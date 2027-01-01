# Setelan ekspor

| Tujuan | Ukuran | Setelan awal |
|---|---|---|
| YouTube 1080p | 1920x1080 | H.264 High, 16-24 Mbps, AAC 320 kbps |
| YouTube 4K | 3840x2160 | H.264/H.265, 45-70 Mbps |
| Reels/TikTok/Story | 1080x1920 | H.264, 12-20 Mbps, 30 fps atau sesuai sumber |
| Feed video 4:5 | 1080x1350 | H.264, 10-16 Mbps |
| Arsip/master | sesuai timeline | ProRes 422 HQ atau H.264 CRF 14-16 |

- Frame rate ekspor = frame rate timeline. Jangan mengubah 25 ke 30 saat ekspor; geraknya jadi patah.
- Rec.709, 8-bit, `yuv420p` untuk kompatibilitas paling luas.
- Loudness -14 LUFS, puncak -1 dBTP.

## Premiere
Format H.264, VBR 2 pass, centang *Maximum Render Quality* kalau ada pengecilan ukuran.

## DaVinci Resolve
Deliver > H.264/H.265, Data Levels *Auto*, Color Space Tag Rec.709, Gamma Tag *Rec.709-A* di Mac untuk mengurangi kesan pucat di QuickTime.

## CapCut
1080p, bitrate *Higher*, frame rate sama dengan project, Smart HDR mati.

## Ciri masalah

- **Warna pucat hanya di satu pemutar:** tag warna, bukan gradingnya. Coba pemutar lain.
- **Langit belang:** naikkan bitrate atau beri grain tipis.
- **Suara telat:** footage HP dengan frame rate berubah-ubah (VFR). Ubah ke frame rate tetap sebelum diedit.
