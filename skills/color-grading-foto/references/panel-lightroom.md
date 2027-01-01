# Panel Lightroom: urutan dan angka awal

Angka di sini titik mulai. Yang menentukan tetap mata dan histogram.

## 1. Light
1. **Exposure** sampai wajah pas, bukan sampai histogram penuh.
2. **Highlights** -20 s/d -60 untuk langit dan baju putih.
3. **Shadows** +5 s/d +25. Lebih dari +40 pada JPEG biasanya memunculkan noise dan rasa HDR.
4. **Whites/Blacks**: tahan Alt/Option sambil geser; berhenti saat titik kecil mulai muncul.
5. **Contrast** seperlunya. Bentuk utama ada di kurva.

## 2. Color
- **Temp/Tint** dari benda netral (baju putih, tembok abu). Kalau tidak ada, dari kulit.
- **Vibrance** lebih aman dari Saturation karena warna yang sudah pekat ditahan. Rentang wajar -15 s/d +15.

## 3. Tone Curve
- S lembut: bayangan turun sedikit, tengah naik sedikit, highlight ditahan.
- Rasa film: angkat titik hitam 2 sampai 4 (skala 100), turunkan titik putih ke 95 sampai 97. Lebih dari itu jadi berkabut.

## 4. Color Mixer (HSL)

| Warna | Kegunaan | Arah umum |
|---|---|---|
| Orange | kulit | Luminance +3 s/d +10, Saturation -5 s/d -10. Hue jangan lewat ±5 |
| Yellow | daun, kulit kekuningan | Saturation -15 s/d -35 |
| Green | rumput, pohon | Hue ke kuning, Saturation -25 s/d -50 |
| Aqua/Blue | langit, bayangan, baju putih kebiruan | Saturation -25 s/d -60 |
| Purple/Magenta | pinggiran ungu, lampu | Saturation -20 s/d -40 |

## 5. Color Grading
Bayangan dan highlight masing-masing saturasi 3 sampai 10. Di atas 15 mulai kelihatan filternya. Hangat di dua ujung untuk akad dan keluarga; bayangan teal tipis + highlight hangat untuk dokumenter.

## 6. Detail dan Effects
- Sharpening: Amount 40-60, Radius 0.8-1.0, Masking 50-80 (tahan Alt) supaya kulit tidak ikut tajam.
- Noise Luminance malam: 15-35. Terlalu tinggi, kulit jadi lilin.
- Texture/Clarity ±10. Untuk kulit, Clarity minus global membuat foto kabur; pakai mask.
- Vignette -8 s/d -22. Grain 8 s/d 15.

## 7. Masking
1. **Select Subject** + Exposure +0.1 s/d +0.3 bila subjek tenggelam.
2. **Select People > Face Skin**: seimbangkan terang.
3. **Body Skin** (tangan, leher): samakan dengan wajah. Ini yang paling sering dilupakan.
4. **Select Sky**: Highlights turun, jangan tambah saturasi.
5. **Background**: Exposure -0.1 s/d -0.4 supaya mata ke subjek.

## Menyalin ke satu project
Selesaikan satu foto per kelompok cahaya, lalu Sync **tanpa** mencentang Exposure, White Balance, Crop, dan Masking. Empat hal itu disetel per foto.

## Memasang preset
- **Lightroom Classic:** modul Develop > panel Presets > tanda + > Import Presets, pilih `.xmp`.
- **Lightroom (desktop):** Edit > Presets > menu titik tiga > Import Presets.
- **Photoshop:** filter Camera Raw > Presets > titik tiga > Import. File `.cube` dipakai lewat Adjustment Layer > Color Lookup.
Letak menu bisa bergeser antar versi aplikasi.
