#!/usr/bin/env python3
"""Lembar uji logo: ukuran kecil, satu warna, latar gelap/terang/foto, buram, dan abu-abu.
python uji_logo.py logo.png --keluar uji.png [--foto latar.jpg] [--gelap "#22304f"]      logo PNG transparan"""
import argparse
import numpy as np
from PIL import Image, ImageDraw, ImageFilter, ImageFont, ImageOps


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('logo')
    q.add_argument('--keluar', default='uji.png')
    q.add_argument('--foto')
    q.add_argument('--gelap', default='#22304f')
    o = q.parse_args()
    L = Image.open(o.logo).convert('RGBA')
    a = L.getchannel('A')
    if a.getextrema()[0] > 250:
        raise SystemExit('logo tidak transparan: minta SVG/PDF/PNG transparan. Jangan dipotong dari screenshot.')
    L = L.crop(a.point(lambda v: 255 if v > 8 else 0).getbbox())
    if max(L.size) < 1000:
        print(f'PERINGATAN logo cuma {L.width}x{L.height}px. Minta vektor untuk cetak.')

    def polos(w):
        z = Image.new('RGBA', L.size, w)
        z.putalpha(L.getchannel('A'))
        return z

    def muat(z, w, h):
        s = min(w / z.width, h / z.height)
        return z.resize((max(1, round(z.width * s)), max(1, round(z.height * s))), Image.LANCZOS)

    W, H = 520, 360
    S = Image.new('RGB', (W * 4, H * 2 + 190), 'white')
    d = ImageDraw.Draw(S)
    f = ImageFont.load_default(20)

    def kotak(k, b, latar, z, nama, ink='#555555'):
        x, y = k * W, b * H
        S.paste(latar if isinstance(latar, Image.Image) else Image.new('RGB', (W, H), latar), (x, y))
        m = muat(z, W * .6, H * .5)
        S.paste(m, (x + (W - m.width) // 2, y + (H - m.height) // 2), m)
        d.text((x + 16, y + H - 34), nama, fill=ink, font=f)

    kotak(0, 0, '#ffffff', L, 'asli di putih')
    kotak(1, 0, o.gelap, L, 'asli di gelap', '#dddddd')
    kotak(2, 0, '#ffffff', polos('#000000'), 'satu warna hitam')
    kotak(3, 0, '#000000', polos('#ffffff'), 'satu warna putih', '#aaaaaa')
    ft = ImageOps.fit(ImageOps.exif_transpose(Image.open(o.foto)).convert('RGB'), (W, H), centering=(.5, .35)) if o.foto else Image.fromarray((np.random.default_rng(1).random((9, 13, 3)) * 255).astype(np.uint8)).resize((W, H), Image.BICUBIC)
    kotak(0, 1, ft, L, 'asli di latar ramai', '#ffffff')
    kotak(1, 1, ft, polos('#ffffff'), 'putih di latar ramai', '#ffffff')
    abu = L.convert('LA').convert('RGBA')
    kotak(2, 1, '#ffffff', abu, 'fotokopi abu-abu')
    besar = Image.new('RGBA', (L.width * 2, L.height * 2), (255, 255, 255, 0))
    besar.paste(L, (L.width // 2, L.height // 2))
    kotak(3, 1, '#ffffff', besar.filter(ImageFilter.GaussianBlur(max(L.size) * .025)), 'dilihat sekilas / jauh')
    x = 30
    for u in (16, 24, 32, 48, 80, 120):
        m = muat(L, u * 3, u)
        S.paste(m, (x, H * 2 + 20 + (120 - m.height) // 2), m)
        d.text((x, H * 2 + 152), f'{m.height}px', fill='#555555', font=f)
        x += max(m.width, 60) + 50
    S.save(o.keluar)
    g, al = np.asarray(L.convert('L'), float), np.asarray(L.getchannel('A')) > 128
    print(f'rasio {L.width / L.height:.2f}:1, {100 * al.mean():.0f}% bidang terisi, terang rata-rata {g[al].mean() / 2.55:.0f}/100')
    print('lihat', o.keluar, '| tanya: masih dikenali di 24px? masih terbaca satu warna? butuh versi khusus untuk latar gelap?')


if __name__ == '__main__':
    main()
