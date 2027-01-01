#!/usr/bin/env python3
"""Satu look untuk satu project, disesuaikan ke cahaya tiap foto.

Contoh dulu (default, 3 foto, sebelum|sesudah):  python grading_batch.py foto/ hasil/ --lut look.cube
Pilih fotonya sendiri:                            ... --pilih DSC001.jpg DSC014.jpg
Sesudah disetujui, semua foto:                    ... --semua
"""
import argparse, glob, os
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageOps
from scipy.ndimage import map_coordinates
cv2.setNumThreads(1)

def baca_cube(p):
    n, v = None, []
    for b in open(p):
        t = b.split()
        if not t or t[0].startswith('#'): continue
        if t[0] == 'LUT_3D_SIZE': n = int(t[1])
        elif t[0][0] in '-.0123456789': v.append([float(x) for x in t[:3]])
    assert n and len(v) == n ** 3, f'LUT rusak: {p}'
    return np.array(v, np.float32).reshape(n, n, n, 3)

def pakai_lut(x, T):
    q = (np.clip(x, 0, 1) * (T.shape[0] - 1)).reshape(-1, 3).T[::-1]
    return np.stack([map_coordinates(T[..., i], q, order=1, mode='nearest') for i in range(3)], -1).reshape(x.shape).astype(np.float32)

lin = lambda x: np.where(x > .04045, ((np.maximum(x, .0) + .055) / 1.055) ** 2.4, x / 12.92).astype(np.float32)
gam = lambda x: np.where(x > .0031308, 1.055 * np.maximum(x, 1e-7) ** (1 / 2.4) - .055, x * 12.92).astype(np.float32)
def redam(x, k=.72):                                     # bahu halus: putih tetap putih, highlight nggak patah
    w = 1 - k; return np.where(x > k, k + w * (1 - np.exp(-(x - k) / w)), x).astype(np.float32)

def ukur(x):
    k = cv2.resize(x, (240, max(8, round(240 * x.shape[0] / x.shape[1]))), interpolation=cv2.INTER_AREA); lab = cv2.cvtColor(k, cv2.COLOR_RGB2LAB); h, w = k.shape[:2]
    yy, xx = np.mgrid[0:h, 0:w]; wt = np.exp(-(((xx / w - .5) / .38) ** 2 + ((yy / h - .48) / .42) ** 2)); L = lab[..., 0].ravel(); i = np.argsort(L); c = np.cumsum(wt.ravel()[i]); med = float(L[i][np.searchsorted(c, c[-1] / 2)])
    C = np.hypot(lab[..., 1], lab[..., 2]); m = (C < 12) & (lab[..., 0] > 25) & (lab[..., 0] < 92); ab = np.median(lab[m][:, 1:], 0) if m.sum() > 200 else np.zeros(2)
    hu = np.degrees(np.arctan2(lab[..., 2], lab[..., 1])) % 360; k = (hu > 25) & (hu < 78) & (C > 10) & (C < 55) & (lab[..., 0] > 30) & (wt > .25); kulit = float(np.percentile(lab[k][:, 0], 92)) if k.sum() > 25 else None
    return med, ab, kulit

def proses(a):
    p, o = a; T = baca_cube(o.lut); im = Image.open(p); icc, exif = im.info.get('icc_profile'), im.getexif(); im = ImageOps.exif_transpose(im).convert('RGB'); u = np.asarray(im).astype(np.float32) / 255
    med, ab, kulit = ukur(u); Y = lambda L: ((L + 16) / 116) ** 3; ev = float(np.clip(np.log2(Y(o.target_l) / Y(max(med, 3))) * o.samakan, -o.maks_ev, o.maks_ev))
    if kulit and ev > 0: ev = min(ev, max(0., float(np.log2(Y(o.batas_kulit) / Y(kulit)))))      # kulit yang sudah terang (flash) jangan ikut dinaikkan
    x = lin(u)
    if ev > 0: x = redam(x * 2 ** ev)
    else: z = np.clip((x.max(2, keepdims=True) - .5) / .5, 0, 1); z = z * z * (3 - 2 * z); x = x * (2 ** ev * (1 - z) + z)          # putih tetap putih
    x = gam(x)
    if o.wb > 0:
        lab = cv2.cvtColor(np.clip(x, 0, 1), cv2.COLOR_RGB2LAB); g = np.clip(-ab * o.wb, -6, 6); jaga = (1 - np.clip((lab[..., 0] - 88) / 10, 0, 1))[..., None]; lab[..., 1:] += g * jaga; x = cv2.cvtColor(lab, cv2.COLOR_LAB2RGB)
    y = pakai_lut(x, T); t = 1 if np.ptp(T, axis=-1).max() < .004 else o.kuat; y = x * (1 - t) + y * t;        # LUT hitam putih selalu penuh, kalau tidak warnanya bocor
    h = (np.clip(y, 0, 1) * 255 + .5).astype(np.uint8); n = os.path.splitext(os.path.basename(p))[0]
    if o.semua:
        exif[0x0112] = 1; kw = {'icc_profile': icc} if icc else {}
        Image.fromarray(h).save(os.path.join(o.keluar, n + '.jpg'), quality=95, subsampling=0, exif=exif, **kw); gbr = None
    else:
        s = 900 / max(h.shape[:2]); k = lambda z: cv2.resize(z, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); gbr = np.hstack([k((u * 255).astype(np.uint8)), k(h)])
    return n, med, ev, ab, kulit, float((h.min(2) >= 250).mean() * 100), gbr

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('masuk'); q.add_argument('keluar'); q.add_argument('--lut', required=True)
    q.add_argument('--kuat', type=float, default=.85); q.add_argument('--target-l', type=float, default=50, help='terang tengah yang dituju, L* 0-100'); q.add_argument('--samakan', type=float, default=.55, help='0 = biarkan, 1 = paksa sama terang')
    q.add_argument('--maks-ev', type=float, default=.8); q.add_argument('--batas-kulit', type=float, default=70, help='pencerahan berhenti kalau bagian terang kulit sampai L* ini'); q.add_argument('--wb', type=float, default=.35); q.add_argument('--pilih', nargs='*'); q.add_argument('--semua', action='store_true'); q.add_argument('--proses', type=int, default=3); o = q.parse_args()
    F = sorted(f for f in glob.glob(os.path.join(o.masuk, '*')) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.tif', '.tiff', '.webp'))); assert F, 'nggak ada foto'
    assert os.path.abspath(o.masuk) != os.path.abspath(o.keluar), 'folder hasil harus beda, biar foto asli nggak ketimpa'
    if o.pilih: F = [f for f in F if os.path.basename(f) in o.pilih]
    elif not o.semua:                                     # ambil gelap, sedang, terang: kondisi paling beda
        M = sorted(F, key=lambda f: np.asarray(Image.open(f).convert('L').resize((32, 32))).mean()); F = [M[i] for i in sorted({0, len(M) // 2, len(M) - 1})]
    os.makedirs(o.keluar, exist_ok=True); B = []
    with ProcessPoolExecutor(min(o.proses, len(F))) as e:
        for n, med, ev, ab, kl, put, g in e.map(proses, [(f, o) for f in F]):
            print(f'{n}: L tengah {med:.0f}, koreksi {ev:+.2f} EV, warna abu a{ab[0]:+.1f} b{ab[1]:+.1f}, kulit terang {"-" if kl is None else round(kl)}, putih mentok {put:.1f}%' + ('  <- CEK highlight' if put > 4 else '')); B.append(g)
    if not o.semua:
        w = max(g.shape[1] for g in B); S = np.vstack([cv2.copyMakeBorder(g, 0, 10, 0, w - g.shape[1], cv2.BORDER_CONSTANT, value=(255, 255, 255)) for g in B]); f = os.path.join(o.keluar, 'CONTOH_sebelum-sesudah.jpg'); Image.fromarray(S).save(f, quality=92); print('lihat dulu:', f, '| kalau cocok jalankan lagi dengan --semua')
