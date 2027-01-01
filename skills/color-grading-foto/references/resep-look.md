# Resep look

## Look bawaan

| File | Cocok untuk | Ciri |
|---|---|---|
| `hangat_bersih` | akad, keluarga, indoor baju putih | hangat tipis, biru ditekan, putih bersih |
| `zaitun_gelap` | wisuda, outdoor banyak pohon | hijau jadi zaitun, kontras dalam |
| `malam_pekat` | malam, lampu jalan | hitam solid, hijau/biru dimatikan, lampu hangat |
| `film_dokumenter` | event, perjalanan, video siang | hitam terangkat tipis, teal halus, daun kalem |
| `cerah_natural` | lifestyle, keluarga | bersih, warna hampir asli |
| `produk_netral` | katalog, toko online | kontras tipis, warna tidak digeser |
| `makanan_segar` | makanan, kafe | hangat, biru dan ungu mati, daun segar |
| `lanskap_dalam` | alam, laut, drone | langit dijaga, hijau tenang |
| `hitam_putih` | potret, street, dokumenter | tanpa warna, biru digelapkan, kulit terang |

## Format

```json
{
  "nama": "Nama Look",
  "kurva": [[0,2],[25,23],[50,52],[75,78],[100,97]],
  "dasar": {"Highlights2012": -20, "Shadows2012": 8},
  "hsl":   {"Green": [-20,-35,-10]},
  "split": {"bayangan": [40,6], "terang": [45,4]},
  "vignette": -14, "grain": 8, "lindungi_kulit": 0.8
}
```

- `kurva`: [masuk, keluar] skala 0-100, harus selalu naik.
- `hsl`: [hue, saturation, luminance], -100 s/d 100, seperti slider Lightroom.
- `split`: [hue 0-360, kekuatan].
- `lindungi_kulit`: 0 = kulit ikut berubah penuh, 1 = kulit tidak tersentuh.
- `dasar`, `vignette`, `grain`: hanya masuk `.xmp`.
- `monokrom: true`: hitam putih murni di `.cube`. `grading_batch.py` otomatis memakainya penuh; di timeline video biarkan `kuat` 1.

## Merancang dari referensi

1. **Hitamnya** pekat atau terangkat? Ini menentukan titik pertama kurva.
2. **Bayangan** berwarna apa? Lihat rambut dan baju hitam.
3. **Putihnya** netral, krem, atau abu?
4. **Hijau dan biru** ditekan atau dibiarkan? Di sinilah rasa look paling terasa.
5. **Kulit** di referensi cerah atau pekat? Jangan paksakan warna kulit orang lain ke subjekmu.

Hitam putih bukan sekadar saturasi nol: terang tiap warna diatur lewat luminance HSL. Naikkan oranye untuk kulit, turunkan biru untuk langit dramatis.

Ubah satu hal, render, bandingkan. Mulai dengan kekuatan setengah dari tebakan pertama.
