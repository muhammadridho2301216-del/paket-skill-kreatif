# Paket Skill Kreatif

20 skill untuk fotografer, videografer, sinematografer, dan desainer grafis, dari cari ide sampai kirim hasil. Bisa dipakai di Claude, Gemini, Codex, dan AI lain. Isinya cara kerja, angka awal, daftar periksa, dan 35 script yang bisa langsung dijalankan.

## Isi

| Skill | Gunanya | Script |
|---|---|---|
| `alur-kerja-editor` | pengarah: urutan kerja, brief, revisi, jenis project | |
| **Persiapan dan pengambilan gambar** | | |
| `praproduksi` | konsep, naskah, shot list, jadwal, jam matahari | `shotlist.py`, `jam_cahaya.py` |
| `fotografer` | setelan, lensa, pose, genre, diagnosa foto gagal | `kalkulator_kamera.py`, `baca_exif.py` |
| `pencahayaan` | cahaya alami, flash, studio, rasio, diagram | `diagram_cahaya.py` |
| `komposisi-visual` | framing, kritik gambar, crop | `panduan_bingkai.py` |
| `sinematografi` | bahasa kamera, blocking, log, bedah referensi | `analisa_referensi.py` |
| `videografer` | liputan, wawancara, suara, amankan data | `salin_aman.py` |
| **Foto** | | |
| `sortir-materi` | pilih foto, analisa footage | `sortir_foto.py`, `analisa_video.py` |
| `color-grading-foto` | 9 look, preset Lightroom, LUT, batch | `buat_preset.py`, `grading_batch.py` |
| `retouch-foto` | masking, kulit, hapus objek | `buat_mask.py`, `seimbangkan_kulit.py`, `hapus_objek.py` |
| **Desain grafis** | | |
| `dasar-desain` | hierarki, grid, huruf, warna, kritik | `palet.py` |
| `desain-sosmed` | carousel, story, kaca | `render.js`, `kaca.py` |
| `identitas-merek` | logo, sistem merek, panduan merek | `uji_logo.py` |
| `desain-cetak` | poster, undangan, banner, kemasan, PDF cetak | `cetak.js`, `siap_cetak.py` |
| **Video** | | |
| `edit-video` | rakit, transisi, stabilisasi, cutout, vertikal, subtitle | `rakit.py`, `stabilkan.py`, `cutout.py`, `ubah_rasio.py`, `subtitle.py` |
| `color-grading-video` | samakan shot dan kamera | `samakan_shot.py` |
| `audio-video` | beat, mixing, SFX | `cari_beat.py`, `mix.py` |
| `motion-graphics` | name tag, badge, judul, sponsor | `overlay.py`, `post_credit.py` |
| `judul-3d-blender` | huruf 3D berjatuhan | `judul3d.py` |
| `qc-kirim` | cek akhir, ganti sebagian, versi ringan | `cek_video.py`, `sambung.py`, `versi_ringan.py` |

File lain: `CLAUDE.md`, `GEMINI.md`, `AGENTS.md` (arahan per AI), `SKILL-LENGKAP.md` (semua skill dalam satu file, untuk AI tanpa fitur skill), `claude-ai/` (file `.skill` untuk diunggah ke claude.ai).

## Pasang cepat

Butuh Python 3.11 ke atas. Dari folder ini:

```bash
python pasang.py
```

Skill masuk ke `~/.claude/skills` dan `~/.agents/skills`. Untuk satu project saja:

```bash
python pasang.py --project /path/ke/project
```

Skill yang namanya sama tidak ditimpa. Untuk memperbarui pakai `--timpa`; versi lamanya dipindah ke folder cadangan.

## Pasang per AI

### Claude Code
`python pasang.py --untuk claude`, lalu mulai sesi baru. Panggil dengan bahasa biasa, atau langsung `/color-grading-foto`.

### Claude di web/desktop
Unggah file dari folder `claude-ai/` satu per satu di pengaturan Skills (menu Customize/Settings), lalu aktifkan. Fitur eksekusi kode harus menyala. Letak menunya bisa berbeda menurut paket dan versi.

### Gemini CLI
`python pasang.py --untuk gemini`, lalu di Gemini CLI jalankan `/skills list`. Kalau tadi memasang untuk semua AI, tidak perlu lagi: Gemini CLI juga membaca `.agents/skills`. Skill yang dipasang per project baru terbaca setelah folder itu ditandai *trusted* di Gemini CLI. `GEMINI.md` diletakkan di folder project (otomatis dengan `--project`), atau salin ke `~/.gemini/GEMINI.md` untuk semua project.

### Gemini di web/HP
Buat Gem baru, tempel isi `GEMINI.md` sebagai instruksi, unggah `SKILL-LENGKAP.md` sebagai pengetahuan. Ia akan memandu langkah dan angka, tapi tidak menjalankan script di komputermu.

### Codex
`python pasang.py --untuk umum` menaruh skill di `.agents/skills`. Taruh juga `AGENTS.md` di folder project.

### AI lain (ChatGPT, Cursor, Copilot, model lokal)
- Bisa membuka file di komputer: taruh paket ini di project dan minta "baca AGENTS.md lalu kerjakan ...".
- Hanya chat: unggah `SKILL-LENGKAP.md`, atau tempel satu `SKILL.md` yang dibutuhkan.

## Pasang alat

```bash
pip install -r requirements.txt
```

```bash
python pasang.py --cek
```

| Alat | Dibutuhkan untuk | Wajib? |
|---|---|---|
| ffmpeg + ffprobe | semua script video dan audio | ya, untuk video |
| ffmpeg dengan libvidstab | `stabilkan.py` | opsional |
| ffmpeg dengan libass | `subtitle.py --video` | opsional |
| Node.js + Playwright | `render.js`, `cetak.js` | untuk desain |
| Blender | judul 3D | opsional |
| onnxruntime + model LaMa 512x512 (`.onnx`) | hapus objek di latar rumit | opsional |

Playwright dipasang di folder tempat kamu menjalankan `render.js` atau `cetak.js`:

```bash
npm i playwright && npx playwright install chromium
```

## Contoh permintaan

- "Besok motret wisuda jam 8 pagi di luar, lensa 35 sama 85. Setelan awal sama daftar fotonya apa?"
- "Bikinin konsep video profil kedai kopi 60 detik, lengkap shot list sama jadwalnya."
- "Cuma punya satu softbox sama jendela, gimana cahaya buat wawancara?"
- "Bedah video referensi ini, apa yang bikin rasanya enak?"
- "Kritik foto ini jujur, apa satu hal yang paling perlu dibenerin?"
- "Bikin poster acara ukuran A3 siap kirim ke percetakan."
- "Jadiin video ini vertikal dan kasih subtitle."
- "Ini folder foto akad 120 file, pilih 50 terbaik lalu grading satu look yang hangat bersih. Contohin 3 dulu."
- "Wajah di foto ini kinclong dan tangannya lebih gelap, tolong seimbangin."
- "Bikinin carousel 6 slide dari foto ini, minimalis, teksnya dikit."
- "Edit video event 60 detik dari tiga kamera, potong di beat lagu ini, kasih name tag dan post credit sponsor."
- "Detik 12 sampai 15 ganti adegan, sisanya jangan berubah."

## Batasannya

- Angka setelan kamera, lampu, dan cetak adalah titik awal. Foto tes, rekaman tes, dan cetak contoh tetap penentunya.
- `siap_cetak.py` mengatur ukuran, bleed, dan tanda potong. Ia tidak membuat PDF/X atau warna khusus; syarat percetakan tetap ditanyakan dulu.
- Aturan drone, izin wajah, dan merek berbeda tiap daerah. Skill mengingatkan, bukan memberi kepastian hukum.
- **RAW belum dibaca script.** Pakai preset `.xmp` di Lightroom, atau ekspor JPG/TIFF 8-bit dulu.
- `.xmp` dan `.cube` adalah pendekatan dari resep yang sama, hasilnya mirip, bukan identik.
- Mask otomatis memakai GrabCut: bagus untuk bentuk jelas, perlu dibantu `--pasti` dan `--bukan` untuk rambut, kacamata, roda, dan latar ramai.
- Tidak dibundel: font, lagu, SFX, model LaMa. Pakai milikmu dan cek lisensinya.
- Script memproses di komputermu sendiri dan tidak mengunggah apa pun. AI yang menjalankannya tetap mengikuti kebijakan data layanannya.

## Mengubah isinya

Semua file teks biasa. Look baru: salin satu file di `skills/color-grading-foto/assets/looks/`, ubah angkanya, jalankan `buat_preset.py`. Gaya kerja sendiri: ubah `SKILL.md`, asal `name` tetap sama dengan nama foldernya. Kalau mengubah skill, pasang ulang dengan `--timpa`.
