---
name: praproduksi
description: Persiapan sebelum syuting atau sesi foto - konsep, treatment, naskah, moodboard, shot list, storyboard, jadwal, call sheet, cek lokasi dan jam matahari, daftar alat, izin, dan rencana cadangan. Pakai saat user mau bikin video/foto dan belum merekam, minta ide konsep, naskah, shot list, rundown, storyboard, jadwal syuting, golden hour, checklist alat, atau pembagian kru. Pre-production for film, video and photo shoots - treatment, script, shot list, schedule, call sheet, location scouting, golden hour.
compatibility: Python 3.11+, tanpa pustaka tambahan.
---

# Praproduksi

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Satu jam di sini menghemat setengah hari di lokasi. Ukur kedalamannya: konten satu orang cukup satu halaman; iklan dengan kru butuh semuanya.

## Langkah

1. **Tujuan dalam satu kalimat:** siapa penontonnya, mereka harus merasa atau melakukan apa, tayang di mana, berapa lama.
2. **Konsep:** tawarkan 2 atau 3 arah yang benar-benar berbeda (bukan satu ide dengan tiga warna). Tiap arah: satu kalimat ide, cara berceritanya, contoh 3 gambar, biaya/kesulitannya. Beri rekomendasi. Tunggu pilihan user.
3. **Naskah atau kerangka** (`references/naskah-dan-treatment.md`).
4. **Shot list + jadwal:** tulis `rencana.json` (contoh `assets/rencana.contoh.json`), lalu:
   ```bash
   python scripts/shotlist.py rencana.json --keluar rencana
   ```
   Keluar halaman siap cetak dan CSV. Jam dihitung dari waktu siap + rekam + pindah lokasi, dan jadwal yang mustahil ditandai.
5. **Cahaya alami:**
   ```bash
   python scripts/jam_cahaya.py --lat -7.98 --lon 112.63 --tanggal 2027-06-15 --utc 7
   ```
   Masukkan jamnya ke kolom `harus` pada shot luar ruangan.
6. **Lokasi, alat, izin, cadangan** (`references/daftar-periksa.md`).

## Menyusun urutan pengambilan

Urutan syuting bukan urutan cerita. Kelompokkan menurut: lokasi, arah kamera dan setup lampu, lalu pemain. Dahulukan yang tergantung matahari, yang paling penting, dan yang melelahkan. Shot lebar sebelum dekat, karena lampu lebar lebih sulit diubah.

Perkiraan waktu yang realistis, termasuk menyiapkan:

| Jenis | Siap | Rekam |
|---|---|---|
| Shot tangan, cahaya alami | 3-5 mnt | 5 |
| Shot tripod + reflektor | 5-10 | 5-10 |
| Wawancara dua kamera + lampu | 25-45 | 20-40 |
| Dialog, tiap sudut | 15-30 | 15-20 |
| Pindah lokasi dekat | 20-45 | |

Tambah 20% untuk hal tak terduga. Kalau tidak muat, **kurangi shot, jangan kurangi istirahat.** Tandai shot wajib dan shot bonus.

## Storyboard

Kotak sederhana sudah cukup: orang sebagai bentuk, panah gerak, ukuran shot, satu kalimat. Buat hanya untuk shot sulit, urutan aksi, dan VFX. Kalau memakai gambar contoh dari internet, beri label "referensi" dan jangan dimasukkan ke hasil akhir.

## Serah terima

Yang dibawa ke lokasi: satu halaman call sheet, shot list, kontak, peta, rencana hujan. Yang dikirim ke klien: konsep, jadwal, apa yang mereka siapkan, dan kapan mereka perlu menyetujui.
