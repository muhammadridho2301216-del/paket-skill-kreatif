#!/usr/bin/env python3
"""Ambil palet dari foto dan uji kontras teksnya (WCAG).
python palet.py foto.jpg --jumlah 6 --keluar palet.png
python palet.py --kontras "#22304f" "#f2f1ec"          dua warna saja"""
import argparse, itertools
import cv2
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


def luminans(x):
    c = np.array([int(x.lstrip('#')[i:i + 2], 16) for i in (0, 2, 4)]) / 255
    return float(np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4) @ [.2126, .7152, .0722])


def kontras(a, b):
    p, q = sorted((luminans(a), luminans(b)), reverse=True)
    return (p + .05) / (q + .05)


def nilai(k):
    return 'aman semua ukuran' if k >= 4.5 else 'hanya teks besar' if k >= 3 else 'jangan untuk teks'


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('foto', nargs='?')
    q.add_argument('--jumlah', type=int, default=6)
    q.add_argument('--keluar', default='palet.png')
    q.add_argument('--kontras', nargs=2)
    o = q.parse_args()
    if o.kontras:
        k = kontras(*o.kontras)
        return print(f'{k:.1f}:1, {nilai(k)}')
    if not o.foto:
        q.error('beri foto atau --kontras')
    im = ImageOps.exif_transpose(Image.open(o.foto)).convert('RGB')
    im.thumbnail((160, 160))
    lab = cv2.cvtColor(np.asarray(im, np.float32) / 255, cv2.COLOR_RGB2LAB).reshape(-1, 3)
    cv2.setRNGSeed(1)
    n = o.jumlah * 3                                              # ambil lebih banyak, lalu pilih yang saling beda
    _, i, c = cv2.kmeans(lab, n, None, (3, 50, .2), 4, cv2.KMEANS_PP_CENTERS)
    luas = np.bincount(i.ravel(), minlength=n) / len(lab)
    skor = luas ** .5 * (1 + np.hypot(c[:, 1], c[:, 2]) / 40)     # aksen kecil tapi pekat ikut terpilih
    pilih = [int(skor.argmax())]
    while len(pilih) < o.jumlah:
        d = np.min([np.linalg.norm(c - c[p], axis=1) for p in pilih], axis=0)
        pilih.append(int((skor * np.minimum(d, 40)).argmax()))
    pilih.sort(key=lambda p: c[p, 0])
    rgb = (cv2.cvtColor(c[pilih][None], cv2.COLOR_LAB2RGB)[0].clip(0, 1) * 255).round().astype(int)
    X = ['#%02x%02x%02x' % tuple(v) for v in rgb]
    S = Image.new('RGB', (220 * len(X), 300), 'white')
    d = ImageDraw.Draw(S)
    for j, (x, p) in enumerate(zip(X, pilih)):
        d.rectangle((j * 220, 0, j * 220 + 219, 299), fill=x)
        t = '#ffffff' if kontras(x, '#ffffff') > kontras(x, '#000000') else '#000000'
        d.text((j * 220 + 18, 246), x, fill=t, font=ImageFont.load_default(28))
        print(f'{x}  {luas[p] * 100:4.1f}% foto')
    S.save(o.keluar)
    P = sorted(((kontras(a, b), a, b) for a, b in itertools.combinations(X, 2)), reverse=True)
    print('pasangan teks/latar terbaik:', '; '.join(f'{a} + {b} {k:.1f}:1' for k, a, b in P[:3] if k >= 3) or 'tidak ada yang cukup kontras, tambahkan warna sangat gelap atau sangat terang')
    print('lihat', o.keluar, '| pilih 3-4 warna saja')


if __name__ == '__main__':
    main()
