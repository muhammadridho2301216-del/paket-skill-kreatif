#!/usr/bin/env python3
"""Lembar bedah komposisi: garis bantu, uji sipit (massa gelap-terang), ukuran jempol, dan pinggir yang mengganggu.
python panduan_bingkai.py foto.jpg --keluar bedah.jpg [--garis sepertiga|emas|tengah|diagonal] [--potong 4:5]
--potong menandai bagian yang hilang kalau foto dipakai di rasio lain."""
import argparse
import cv2
import numpy as np
from PIL import Image, ImageOps


def garis(m, jenis):
    h, w = m.shape[:2]
    G = {'sepertiga': (1 / 3, 2 / 3), 'emas': (.382, .618), 'tengah': (.5,)}.get(jenis, ())
    P = [((round(g * w), 0), (round(g * w), h)) for g in G] + [((0, round(g * h)), (w, round(g * h))) for g in G]
    if jenis == 'diagonal':
        P = [((0, 0), (w, h)), ((w, 0), (0, h))]
    for a, b in P:
        cv2.line(m, a, b, (0, 0, 0), 4, cv2.LINE_AA)
        cv2.line(m, a, b, (255, 255, 255), 2, cv2.LINE_AA)
    return m


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('foto')
    q.add_argument('--keluar', default='bedah.jpg')
    q.add_argument('--garis', choices=['sepertiga', 'emas', 'tengah', 'diagonal'], default='sepertiga')
    q.add_argument('--potong', help='mis. 4:5')
    o = q.parse_args()
    u = np.asarray(ImageOps.exif_transpose(Image.open(o.foto)).convert('RGB'))[..., ::-1]
    s = 900 / max(u.shape[:2])
    u = cv2.resize(u, None, fx=s, fy=s, interpolation=cv2.INTER_AREA)
    h, w = u.shape[:2]
    a = garis(u.copy(), o.garis)
    if o.potong:
        rx, ry = map(float, o.potong.split(':'))
        cw, ch = (h * rx / ry, h) if w / h > rx / ry else (w, w * ry / rx)
        x, y = round((w - cw) / 2), round((h - ch) / 2)
        g = (a * .3).astype(np.uint8)
        g[y:round(y + ch), x:round(x + cw)] = a[y:round(y + ch), x:round(x + cw)]
        a = g
        print(f'potong {o.potong} dari tengah membuang {100 - 100 * cw * ch / (w * h):.0f}% bidang')
    L = cv2.cvtColor(u, cv2.COLOR_BGR2LAB)[..., 0]
    k = cv2.GaussianBlur(L, (0, 0), max(h, w) / 45)
    nilai = (np.digitize(k, [45, 95, 150, 205]) * 63).astype(np.uint8)
    b = cv2.cvtColor(nilai, cv2.COLOR_GRAY2BGR)
    t = max(4, round(min(h, w) * .06))
    sisi = {'atas': k[:t], 'bawah': k[-t:], 'kiri': k[:, :t], 'kanan': k[:, -t:]}
    tengah = float(np.percentile(k[h // 5:-h // 5, w // 5:-w // 5], 90))
    terang = [n for n, z in sisi.items() if np.percentile(z, 90) > tengah + 12]
    print('bagian terang di pinggir:', ', '.join(terang) if terang else 'tidak ada yang mencolok')
    c = np.full_like(u, 245)
    f = 150 / max(h, w)
    kecil = cv2.resize(u, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
    y, x = (h - kecil.shape[0]) // 2, (w - kecil.shape[1]) // 2
    c[y:y + kecil.shape[0], x:x + kecil.shape[1]] = kecil
    sel = np.full((h, 14, 3), 255, np.uint8)
    cv2.imwrite(o.keluar, np.hstack([a, sel, b, sel, c]), [1, 90])
    print('lihat', o.keluar, '| kiri: garis bantu, tengah: uji sipit, kanan: ukuran jempol. Subjek harus tetap terbaca di dua terakhir.')


if __name__ == '__main__':
    main()
