---
name: komposisi-visual
description: Komposisi dan kritik visual untuk foto, frame video, dan desain - framing, keseimbangan, kedalaman, arah pandang, latar mengganggu, cropping ke rasio lain. Pakai saat user minta pendapat atau kritik foto/frame/desain, "kenapa foto ini kurang", bingung crop, framing, rule of thirds, leading lines, atau mau foto/gambarnya lebih kuat. Composition and visual critique for photos, video frames and layouts - framing, balance, depth, cropping, visual hierarchy.
compatibility: Python 3.11+ (numpy, opencv-python, pillow).
---

# Komposisi visual

> Perintah `scripts/...` dan `references/...` di bawah ini relatif terhadap folder skill ini. Jalankan script dengan path lengkapnya, hasilnya simpan di folder project user.

Komposisi menjawab dua pertanyaan: **mata jatuh ke mana lebih dulu, dan ke mana sesudahnya?** Aturan sepertiga hanya salah satu cara menjawabnya.

## Mengkritik sebuah gambar

1. **Lihat gambarnya sungguhan**, lalu buat lembar bedah:
   ```bash
   python scripts/panduan_bingkai.py foto.jpg --keluar bedah.jpg --potong 4:5
   ```
   - *Uji sipit* (tengah): subjek masih terpisah dari latar saat tinggal gelap-terang?
   - *Ukuran jempol* (kanan): masih terbaca di feed?
   - Pinggir terang yang disebut skrip menarik mata keluar bingkai.
2. **Sebut yang berhasil dulu**, spesifik dengan letaknya.
3. **Satu masalah terbesar**, bukan sepuluh yang kecil. Jelaskan akibatnya ke mata.
4. **Satu perbaikan sekarang** (crop, terang-gelap, bersihkan latar) dan **satu saat memotret lagi** (geser kiri, turun, tunggu).
5. Kalau diminta, buat crop-nya dan tunjukkan berdampingan.

Jujur tapi berguna. "Bagus" tanpa alasan tidak membantu; "jelek" tanpa jalan keluar juga tidak.

## Alat utama, dari yang paling kuat

1. **Kontras:** mata pergi ke yang paling terang, tajam, jenuh, atau berbeda. Wajah dan tulisan selalu menang.
2. **Pemisahan:** kepala tidak menempel garis, tiang, atau warna yang sama. Geser setengah langkah sering cukup.
3. **Kedalaman:** depan, tengah, belakang.
4. **Arah:** ruang di depan pandangan atau gerak, garis yang menuju subjek.
5. **Keseimbangan:** benda besar tenang diimbangi benda kecil mencolok. Simetri hanya kuat kalau benar-benar presisi.
6. **Ruang kosong:** memberi skala dan rasa.
7. **Pinggir bingkai:** periksa empat sisi sebelum menekan tombol.

## Crop

- Jangan memotong tepat di sendi. Potong di tengah paha, tengah lengan, atau atas dahi dengan sengaja.
- Dahi boleh terpotong pada close-up; dagu jangan.
- Satu foto untuk banyak rasio: sisakan ruang saat memotret, periksa dengan `--potong`.
- Horizon lurus, kecuali miringnya jelas disengaja.

Pola komposisi, pengulangan, warna, dan latihan: `references/pola-komposisi.md`.
