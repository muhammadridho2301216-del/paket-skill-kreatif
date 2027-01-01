#!/usr/bin/env python3
"""Mask halus dari kotak kasar (wajah, tangan, orang, benda) memakai GrabCut + perapian tepi.
python buat_mask.py foto.jpg --kotak .30,.12,.22,.30 --kulit --keluar wajah.png
Kotak = x,y,lebar,tinggi dalam pecahan 0-1; boleh diulang. --kulit membatasi ke warna kulit.
Ada bagian kepotong: tambah --pasti x,y,w,h (kotak yang seluruhnya objek). Ada yang bocor: --bukan x,y,w,h.
Selalu lihat *_cek.jpg sebelum dipakai."""
import argparse, os
import cv2, numpy as np
from PIL import Image, ImageOps

def rapikan(I, m, r, e=5e-4):                              # guided filter: tepi mask ikut tepi foto
    f = lambda v: cv2.blur(v, (r, r)); a, b = f(I), f(m); k = (f(I * m) - a * b) / (f(I * I) - a * a + e); return np.clip(f(k) * I + f(b - k * a), 0, 1)

q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('foto'); q.add_argument('--kotak', action='append', required=True); q.add_argument('--kulit', action='store_true'); q.add_argument('--pasti', action='append', default=[]); q.add_argument('--bukan', action='append', default=[]); q.add_argument('--keluar', default='mask.png'); o = q.parse_args()
u = np.asarray(ImageOps.exif_transpose(Image.open(o.foto)).convert('RGB')); H, W = u.shape[:2]; M = np.zeros((H, W), np.float32)
for k in o.kotak:
    x, y, w, h = [float(v) for v in k.split(',')]; x0, y0, x1, y1 = int(x * W), int(y * H), int((x + w) * W), int((y + h) * H); px, py = int((x1 - x0) * .35), int((y1 - y0) * .35); a0, b0, a1, b1 = max(0, x0 - px), max(0, y0 - py), min(W, x1 + px), min(H, y1 + py)
    c = u[b0:b1, a0:a1]; s = min(1, 700 / max(c.shape[:2])); d = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); g = np.full(d.shape[:2], cv2.GC_BGD, np.uint8); X0, Y0, X1, Y1 = [int(v * s) for v in (x0 - a0, y0 - b0, x1 - a0, y1 - b0)]; g[Y0:Y1, X0:X1] = cv2.GC_PR_FGD
    if o.kulit:
        l = cv2.cvtColor(d.astype(np.float32) / 255, cv2.COLOR_RGB2LAB); hu = np.degrees(np.arctan2(l[..., 2], l[..., 1])) % 360; C = np.hypot(l[..., 1], l[..., 2]); kl = (hu > 15) & (hu < 82) & (C > 7) & (C < 60) & (l[..., 0] > 14); g[(g == cv2.GC_PR_FGD) & ~kl] = cv2.GC_PR_BGD
    else: cv2.ellipse(g, ((X0 + X1) // 2, (Y0 + Y1) // 2), (max(1, (X1 - X0) // 6), max(1, (Y1 - Y0) // 6)), 0, 0, 360, cv2.GC_FGD, -1)
    for L, nl in ((o.pasti, cv2.GC_FGD), (o.bukan, cv2.GC_BGD)):
        for z in L: zx, zy, zw, zh = [float(v) for v in z.split(',')]; g[max(0, int((zy * H - b0) * s)):max(0, int(((zy + zh) * H - b0) * s)), max(0, int((zx * W - a0) * s)):max(0, int(((zx + zw) * W - a0) * s))] = nl
    if (g == cv2.GC_PR_FGD).sum() < 30: print('kotak', k, 'nggak ada isinya, lewati'); continue
    cv2.grabCut(cv2.cvtColor(d, cv2.COLOR_RGB2BGR), g, None, np.zeros((1, 65)), np.zeros((1, 65)), 5, cv2.GC_INIT_WITH_MASK); m = np.isin(g, (cv2.GC_FGD, cv2.GC_PR_FGD)).astype(np.uint8); m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3)))
    n, lb, st, _ = cv2.connectedComponentsWithStats(m)
    if n > 1: m = np.isin(lb, [i for i in range(1, n) if st[i, 4] > .08 * st[1:, 4].max()]).astype(np.uint8)
    m = cv2.resize(m.astype(np.float32), (a1 - a0, b1 - b0), interpolation=cv2.INTER_LINEAR); m = rapikan(c.mean(2).astype(np.float32) / 255, m, max(3, max(c.shape[:2]) // 120) | 1); M[b0:b1, a0:a1] = np.maximum(M[b0:b1, a0:a1], m)
cv2.imwrite(o.keluar, (M * 255).astype(np.uint8)); s = 1400 / max(H, W); v = (u * (1 - .55 * M[..., None]) + np.array([255, 30, 60]) * .55 * M[..., None]).astype(np.uint8); cek = os.path.splitext(o.keluar)[0] + '_cek.jpg'; cv2.imwrite(cek, cv2.cvtColor(cv2.resize(v, None, fx=s, fy=s, interpolation=cv2.INTER_AREA), cv2.COLOR_RGB2BGR)); print('mask', o.keluar, f'{M.mean() * 100:.1f}% foto | lihat dulu {cek}')
