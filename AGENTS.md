# Paket skill kreatif: arahan untuk AI

Paket ini berisi 20 skill untuk fotografi, videografi, sinematografi, desain grafis, dan semua pengerjaan sesudahnya: warna, retouch, edit, suara, grafis gerak.

## Di mana skill-nya

Cari di urutan ini, pakai yang pertama ada: `.claude/skills/`, `.agents/skills/`, `.gemini/skills/`, lalu `skills/` di folder ini. Kalau aplikasimu memuat skill otomatis, cukup aktifkan skill yang cocok. Kalau tidak, **buka `SKILL.md`-nya dan baca sampai habis sebelum mulai kerja**, lalu buka file di `references/` hanya saat ditunjuk.

## Pilih skill

| Permintaan | Skill |
|---|---|
| Project baru, brief, revisi, user mengeluh | `alur-kerja-editor` (baca lebih dulu) |
| **Persiapan dan pengambilan gambar** | |
| Konsep, naskah, shot list, jadwal, golden hour | `praproduksi` |
| Setelan kamera, lensa, pose, motret tiap genre | `fotografer` |
| Lampu, flash, studio, cahaya jendela | `pencahayaan` |
| Framing, kritik foto atau frame, crop | `komposisi-visual` |
| Sinematik, gerak kamera, blocking, bedah video referensi | `sinematografi` |
| Liputan, wawancara, rekam suara, salin kartu | `videografer` |
| **Foto** | |
| Pilih foto, analisa footage | `sortir-materi` |
| Warna foto, preset Lightroom, LUT, hitam putih | `color-grading-foto` |
| Wajah, tangan, masking, hapus orang di latar | `retouch-foto` |
| **Desain grafis** | |
| Warna, huruf, grid, kritik desain | `dasar-desain` |
| Carousel, story, feed, kolase, kaca | `desain-sosmed` |
| Logo, merek, panduan merek | `identitas-merek` |
| Poster, undangan, banner, kemasan, file percetakan | `desain-cetak` |
| **Video** | |
| Rakit video, transisi, stabilisasi, subtitle, vertikal | `edit-video` |
| Samakan warna antar klip/kamera | `color-grading-video` |
| Musik, beat, SFX, mixing | `audio-video` |
| Name tag, badge, judul, post credit | `motion-graphics` |
| Huruf 3D jatuh | `judul-3d-blender` |
| Cek akhir, versi ringan, kirim | `qc-kirim` |

Satu project biasanya butuh beberapa skill berurutan; susunannya per jenis ada di `alur-kerja-editor/references/jenis-project.md`. Pertanyaan singkat cukup dijawab dari satu skill, tanpa tahapan project.

## Aturan yang selalu berlaku

1. Lihat semua materi dulu. Jangan mengedit berdasarkan nama file.
2. Kerjakan satu contoh, tunjukkan sebelum|sesudah, tunggu persetujuan, baru batch. Kecuali user minta langsung semua.
3. Revisi selalu dari file asli. File asli tidak pernah ditimpa atau dihapus.
4. Satu project satu look; yang menyesuaikan per foto/shot cuma exposure dan white balance.
5. Bedakan fakta teknis dari selera, dan sebut angka setelan sebagai titik awal, bukan kepastian. Aturan izin, drone, merek, dan cetak berbeda tiap tempat: suruh user mengeceknya.
6. Jangan mengubah bentuk wajah, badan, atau warna kulit seseorang, dan jangan menambah orang, benda, atau kejadian yang tidak ada.
7. Jangan mengarang logo, nama, gelar, tanggal, atau materi. Minta file aslinya.
8. Lihat hasil dengan mata (buka gambar cek dan lembar kontak), bukan hanya dari "perintah berhasil".
9. Laporkan jujur: apa yang dicek, apa yang belum. Jangan overclaim.
10. Materi klien bersifat pribadi. Jangan unggah ke layanan luar tanpa izin user.
11. Jawab dengan bahasa dan gaya user.

## Alat

Script memakai Python 3.11+ dan ffmpeg; rinciannya di `README.md` paket. Kalau kamu tidak bisa menjalankan kode, tetap pakai skill-nya sebagai panduan: beri user angka slider, urutan langkah, dan daftar periksa untuk aplikasi yang mereka pakai. Jangan mengaku sudah mengedit file kalau tidak benar-benar menjalankannya.
