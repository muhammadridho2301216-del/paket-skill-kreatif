# Stabilisasi dan jelly

**Jelly** = gambar bergoyang seperti agar karena sensor merekam baris demi baris (rolling shutter). Stabilisasi meluruskan rangka, tapi goyangan antar baris tertinggal, jadi jelly malah makin terlihat.

## Membaca angka `stabilkan.py`

- `goyang`: guncangan keseluruhan, makin kecil makin tenang.
- `putar`: miring kiri-kanan.
- `jelly`: bengkok antar bagian gambar. **Ini yang tidak boleh naik.**

Skrip mengatakan "membaik" kalau goyang turun tanpa jelly ikut naik. Tetap tonton di kecepatan normal; angka tidak menangkap semuanya.

## Keputusan

1. Goyang terasa natural (jalan kaki, sepeda) dan shot di bawah 1 detik: **biarkan**.
2. Goyang halus mengganggu: stabilkan `--halus 12` sampai `18`.
3. Jelly muncul: kurangi `--halus`, kecilkan `--zoom`, atau ambil bagian lain dari klip (`paling tenang mulai`).
4. Jelly memang sudah ada di sumber: pakai shot lebih pendek, perlambat, tutup dengan transisi, atau ganti klip.
5. Latar berdenyut di belakang orang: stabilisasi mengunci ke orangnya. Batalkan.

## Di aplikasi lain

- **Premiere Warp Stabilizer:** Smoothness 5-15%, Method Position/Scale/Rotation. *Subspace Warp* sering menghasilkan jelly.
- **Resolve:** mode Similarity atau Translation, Strength rendah.
- Stabilkan sebelum speed ramp, dari klip sumber yang sudah dipotong.

Periksa **setiap** klip yang distabilkan, satu-satu. Jangan menyalakan stabilisasi untuk seluruh timeline.
