#!/usr/bin/env python3
"""Jadikan karya siap cetak: PDF dengan ukuran potong, bleed, dan tanda potong, sekaligus memeriksa resolusinya.
python siap_cetak.py desain.png --ukuran 297x420 --bleed 3 --tanda --keluar poster.pdf
python siap_cetak.py desain.pdf --ukuran 90x55 --bleed 3 --tanda      PDF dari cetak.js, teks tetap vektor
python siap_cetak.py desain.png --ukuran 297x420 --cek                periksa saja
Ukuran dalam mm (lebar x tinggi, sesudah dipotong). Karya harus sudah termasuk bleed di keempat sisi.
--icc profil.icc mengubah gambar ke CMYK. Minta profilnya ke percetakan; jangan menebak."""
import argparse, io, sys
from PIL import Image, ImageCms, ImageOps
MM = 72 / 25.4


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('karya')
    q.add_argument('--ukuran', required=True)
    q.add_argument('--bleed', type=float, default=3)
    q.add_argument('--tanda', action='store_true')
    q.add_argument('--icc')
    q.add_argument('--jarak-baca', type=float, default=.5, help='meter; spanduk dilihat dari jauh boleh DPI rendah')
    q.add_argument('--cek', action='store_true')
    q.add_argument('--keluar', default='siap-cetak.pdf')
    o = q.parse_args()
    from pypdf import PageObject, PdfReader, PdfWriter, Transformation
    from pypdf.generic import DecodedStreamObject, NameObject, RectangleObject
    w, h = (float(v) for v in o.ukuran.lower().split('x'))
    W, H = w + 2 * o.bleed, h + 2 * o.bleed
    X = []
    if o.karya.lower().endswith('.pdf'):
        hal = PdfReader(o.karya).pages
        for i, p in enumerate(hal, 1):
            a, b = float(p.mediabox.width) / MM, float(p.mediabox.height) / MM
            if abs(a - W) > .6 or abs(b - H) > .6:
                X.append(f'halaman {i} berukuran {a:.1f}x{b:.1f} mm, harusnya {W:g}x{H:g} mm (termasuk bleed)')
        print(f'{len(hal)} halaman PDF. Gambar di dalamnya tidak diperiksa resolusinya.')
    else:
        im = ImageOps.exif_transpose(Image.open(o.karya))
        dpi = min(im.width / W, im.height / H) * 25.4
        butuh = min(300, max(60, 150 / max(o.jarak_baca, .1)))
        print(f'{im.width}x{im.height}px mode {im.mode} -> {dpi:.0f} DPI di ukuran cetak (patokan {butuh:.0f} untuk jarak baca {o.jarak_baca:g} m)')
        if dpi < butuh * .95:
            X.append(f'resolusi kurang: butuh sekitar {round(W / 25.4 * butuh)}x{round(H / 25.4 * butuh)}px')
        if abs(im.width / im.height / (W / H) - 1) > .01:
            X.append(f'rasio gambar {im.width / im.height:.3f}, harusnya {W / H:.3f} (termasuk bleed {o.bleed:g} mm)')
        if im.mode in ('RGBA', 'LA', 'P'):
            dasar = Image.new('RGB', im.size, 'white')
            z = im.convert('RGBA')
            dasar.paste(z, mask=z.getchannel('A'))
            im = dasar
        if o.icc:
            im = ImageCms.profileToProfile(im.convert('RGB'), ImageCms.createProfile('sRGB'), o.icc, renderingIntent=1, outputMode='CMYK', flags=ImageCms.Flags.BLACKPOINTCOMPENSATION)
            print('diubah ke CMYK memakai', o.icc)
        elif im.mode != 'CMYK':
            print('masih RGB: warna neon, biru terang, dan hijau menyala akan lebih kusam di kertas')
        m = io.BytesIO()
        im.save(m, 'PDF', resolution=dpi, quality=95)
        hal = PdfReader(m).pages
    print('\n'.join('MASALAH ' + x for x in X) if X else 'ukuran dan resolusi aman')
    if o.cek or X:
        sys.exit(bool(X))
    K = PdfWriter()
    t = 8 if o.tanda else 0                                       # ruang tanda potong, mm
    for p in hal:
        LW, LH = (W + 2 * t) * MM, (H + 2 * t) * MM
        n = PageObject.create_blank_page(width=LW, height=LH)
        mb = p.mediabox
        n.merge_transformed_page(p, Transformation().translate(-float(mb.left), -float(mb.bottom)).scale(W * MM / float(mb.width), H * MM / float(mb.height)).translate(t * MM, t * MM))
        x0, y0, x1, y1 = (v * MM for v in (t + o.bleed, t + o.bleed, t + o.bleed + w, t + o.bleed + h))
        if o.tanda:
            j, g = 5 * MM, (o.bleed + 1) * MM                     # panjang garis, mulai di luar bleed
            G = [(x, y0 - g, x, y0 - g - j) for x in (x0, x1)] + [(x, y1 + g, x, y1 + g + j) for x in (x0, x1)] + [(x0 - g, y, x0 - g - j, y) for y in (y0, y1)] + [(x1 + g, y, x1 + g + j, y) for y in (y0, y1)]
            s = DecodedStreamObject()
            s.set_data(('q 0 0 0 1 K .25 w ' + ' '.join(f'{a:.3f} {b:.3f} m {c:.3f} {d:.3f} l S' for a, b, c, d in G) + ' Q').encode())
            z = PageObject.create_blank_page(width=LW, height=LH)
            z[NameObject('/Contents')] = s
            n.merge_page(z)
        n.trimbox = RectangleObject((x0, y0, x1, y1))
        n.bleedbox = RectangleObject((t * MM, t * MM, LW - t * MM, LH - t * MM))
        K.add_page(n)
    K.write(o.keluar)
    print(f'{o.keluar}: potong {w:g}x{h:g} mm, bleed {o.bleed:g} mm. Cetak satu contoh dulu sebelum jumlah banyak.')


if __name__ == '__main__':
    main()
