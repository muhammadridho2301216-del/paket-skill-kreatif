# Wajah dan kulit

Angka memakai ruang warna Lab: L = terang 0-100, a = ke merah, b = ke kuning. Ukur di tengah wajah, bukan di highlight.

## Acuan

Acuan terbaik selalu **foto lain dari orang yang sama di project yang sama** yang sudah disetujui. Pola umum kulit Asia Tenggara, hanya untuk mendeteksi yang meleset:

| Kondisi | L | Hubungan a dan b |
|---|---|---|
| Siang/studio | 58-72 | b sedikit di atas a |
| Teduh/moody | 48-60 | sama |
| Malam + lampu | 42-58 | boleh lebih hangat |

- b jauh di atas a (misalnya a 8, b 24): kekuningan.
- a di atas b: kemerahan atau magenta.
- a dan b sama-sama kecil: pucat, abu.

Kulit gelap atau terang di luar rentang ini bukan kesalahan. Jangan "dibetulkan" ke tengah tabel.

## Kinclong

Cirinya: dahi, hidung, dan pipi jauh lebih terang dari tengah wajah dan kehilangan warna.
- `--batas` mengatur selisih maksimum highlight dari tengah. Bawaan 16; wajah berminyak atau kena flash 11 sampai 13.
- Highlight yang sudah putih total tidak bisa dikembalikan. Kurangi kontras sekitarnya, jangan dicat.
- Lebih baik sisakan sedikit kilau. Wajah tanpa highlight terlihat datar.

## Tangan dan leher

- Wajar kalau 2 sampai 5 L lebih gelap dari wajah (`--selisih -3`).
- Warna (a, b) yang harus dekat, bukan terangnya saja.
- Tangan kena cahaya lain (di bawah bayangan, dekat lampu) jangan dipaksa sama. Turunkan `--kuat` ke .4 sampai .5.

## Memeriksa

1. Kecilkan foto sampai sebesar perangko. Wajah harus terbaca lebih dulu, tanpa terasa menyala.
2. Perbesar 100% di batas rambut, kerudung, dan jari. Tidak boleh ada tepi terang atau gelap.
3. Bolak-balik sebelum|sesudah. Kalau yang terasa duluan "diedit", turunkan `--kuat`.
4. Jejerkan dengan dua foto lain dari project yang sama.
