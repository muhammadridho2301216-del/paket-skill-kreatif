#!/usr/bin/env python3
"""Panel kaca sungguhan di atas foto: pembiasan tepi, dispersi tipis, kilau, bayangan. Bukan kotak blur.
python kaca.py foto.jpg --kotak .08,.62,.84,.28 --sudut .12 --buram 10 --keluar kaca.png"""
import argparse
import cv2, numpy as np
f32 = np.float32
def hal(x, a, b): t = np.clip((x - a) / (b - a), 0, 1); return (t * t * (3 - 2 * t)).astype(f32)
def bl(a, s): return cv2.GaussianBlur(a, (0, 0), s)
def kaca(a, m, w, k, buram=0, ds=.08, isi=1.05, susu=.04, bay=.28):
    """a: foto 0..1, m: mask 0..1, w: lebar bibir kaca px, k: kuat bias px"""
    H, W = m.shape; d = bl(cv2.distanceTransform((m > .5).astype(np.uint8), cv2.DIST_L2, 5), max(1.2, w * .1)); gx, gy = cv2.Sobel(d, cv2.CV_32F, 1, 0, ksize=5) / 128, cv2.Sobel(d, cv2.CV_32F, 0, 1, ksize=5) / 128; g = np.hypot(gx, gy) + 1e-6; n = np.minimum(g / .6, 1); gx, gy = gx / g * n, gy / g * n
    e = 1 - np.clip(d / w, 0, 1); sl = e ** 1.7; yy, xx = np.mgrid[0:H, 0:W].astype(f32); s = bl(a, buram) if buram else a; o = np.empty_like(a)
    for c, q in ((0, 1 - ds), (1, 1.), (2, 1 + ds)): o[..., c] = cv2.remap(s[..., c], xx + gx * sl * k * q, yy + gy * sl * k * q, cv2.INTER_CUBIC, borderMode=cv2.BORDER_REFLECT)
    o = np.clip(o, 0, 1) * isi * (1 - susu) + susu; lit = np.clip(gx * .62 + gy * .78, 0, 1); op = np.clip(-(gx * .62 + gy * .78), 0, 1); o = o * (1 - .3 * (e ** 2.2 * (1 - lit * .8))[..., None])
    hl = lit ** 2.2 * hal(e, .45, .8) * (1 - hal(e, .86, 1)) * .8 + op ** 2.4 * hal(e, .62, .88) * .45; sp = (hl + np.exp(-((d - w * .045 - 1.5) / (1.6 + w * .012)) ** 2) * .5 * (.35 + .65 * np.maximum(lit, op * .8))) * m; o = 1 - (1 - np.clip(o, 0, 1)) * (1 - np.clip(sp, 0, 1)[..., None])
    b = a * (1 - bay * bl(cv2.warpAffine(m, f32([[1, 0, w * .1], [0, 1, w * .3]]), (W, H)), w * .55 + 8)[..., None]); return np.clip(b * (1 - m[..., None]) + o * m[..., None], 0, 1)
if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__); q.add_argument('foto'); q.add_argument('--kotak', default='.08,.62,.84,.28'); q.add_argument('--sudut', type=float, default=.12, help='pecahan sisi pendek kotak'); q.add_argument('--buram', type=float, default=10); q.add_argument('--keluar', default='kaca.png'); o = q.parse_args()
    a = cv2.imread(o.foto).astype(f32) / 255; H, W = a.shape[:2]; x, y, w, h = [float(v) for v in o.kotak.split(',')]; x0, y0, x1, y1 = x * W, y * H, (x + w) * W, (y + h) * H; r = min(x1 - x0, y1 - y0) * o.sudut; yy, xx = np.mgrid[0:H, 0:W].astype(f32); dx = np.maximum(np.abs(xx - (x0 + x1) / 2) - ((x1 - x0) / 2 - r), 0); dy = np.maximum(np.abs(yy - (y0 + y1) / 2) - ((y1 - y0) / 2 - r), 0)
    m = np.clip(r + .5 - np.hypot(dx, dy), 0, 1).astype(f32); b = min(x1 - x0, y1 - y0) * .16; cv2.imwrite(o.keluar, (kaca(a, m, b, b * .9, o.buram) * 255 + .5).astype(np.uint8)); print('jadi', o.keluar)
