#!/usr/bin/env python3
"""Seimbangkan kulit: terang wajah ke target, lalu tangan/leher mengikuti wajah. Tekstur tidak dihaluskan.
python seimbangkan_kulit.py foto.jpg --wajah wajah.png --tangan tangan.png --keluar hasil.jpg
Satu kurva terang + satu geser warna per area, dihitung dari foto ASLI. Keluar juga *_banding.jpg."""
import argparse, os
import cv2, numpy as np
from PIL import Image, ImageOps
f32 = np.float32
lin = lambda x: np.where(x > .04045, ((x + .055) / 1.055) ** 2.4, x / 12.92).astype(f32)
gam = lambda x: np.where(x > .0031308, 1.055 * np.maximum(x, 1e-7) ** (1 / 2.4) - .055, x * 12.92).astype(f32)
Y = lambda L: ((L + 16) / 116) ** 3

def med(lab, m): t = m > .7; return np.median(lab[t], 0) if t.sum() > 60 else None

def geser(rgb, m, L_to, ab_to, kuat, maks_ev, batas):
    """exposure di cahaya linear (bukan nambah abu-abu), warna digeser rata, highlight dijaga"""
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB); b = med(lab, m)
    if b is None: return rgb, None, None
    ev = float(np.clip(np.log2(Y(L_to) / Y(max(b[0], 3))) * kuat, -maks_ev, maks_ev)); x = lin(rgb) * 2 ** ev; x = np.where(x > .7, .7 + .3 * (1 - np.exp(-(x - .7) / .3)), x); n = cv2.cvtColor(np.clip(gam(x), 0, 1), cv2.COLOR_RGB2LAB)
    md = np.median(n[m > .7], 0); hi = md[0] + batas; n[..., 0] = np.where(n[..., 0] > hi, hi + (n[..., 0] - hi) * .45, n[..., 0])      # kilap ditekan, bukan dihapus
    if ab_to is not None:
        d = np.clip((np.asarray(ab_to) - md[1:]) * kuat, -7, 7); w = np.clip((n[..., 0] - 8) / 26, 0, 1)[..., None]; n[..., 1:] += d * w        # alis & bulu mata tetap netral
    h = cv2.cvtColor(n.astype(f32), cv2.COLOR_LAB2RGB); r = rgb * (1 - m[..., None]) + np.clip(h, 0, 1) * m[..., None]; return r.astype(f32), b, med(cv2.cvtColor(r.astype(f32), cv2.COLOR_RGB2LAB), m)

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('foto'); q.add_argument('--wajah'); q.add_argument('--tangan'); q.add_argument('--keluar', default='hasil.jpg'); q.add_argument('--target-l', type=float, help='L* wajah yang dituju; kosong = wajah dibiarkan'); q.add_argument('--target-ab', help='a,b kulit, mis. 13,18; kosong = warna wajah dibiarkan')
    q.add_argument('--selisih', type=float, default=-3, help='tangan dibanding wajah; wajar kalau sedikit lebih gelap'); q.add_argument('--kuat', type=float, default=.75); q.add_argument('--maks-ev', type=float, default=.7); q.add_argument('--batas', type=float, default=16, help='highlight kulit maks di atas tengah (L*)'); o = q.parse_args()
    im = Image.open(o.foto); icc = im.info.get('icc_profile'); u = np.asarray(ImageOps.exif_transpose(im).convert('RGB')).astype(f32) / 255; H, W = u.shape[:2]; s = max(1, max(H, W) * .0015)
    def mask(p): m = cv2.imread(p, 0); assert m is not None, p; return cv2.GaussianBlur(cv2.resize(m, (W, H)).astype(f32) / 255, (0, 0), s)
    r = u; F = mask(o.wajah) if o.wajah else None; acuan = None; t = lambda v: '-' if v is None else '/'.join(f'{z:.0f}' for z in v)
    if F is not None:
        if o.target_l: r, a, b = geser(r, F, o.target_l, [float(v) for v in o.target_ab.split(',')] if o.target_ab else None, o.kuat, o.maks_ev, o.batas); print('wajah  L/a/b', t(a), '->', t(b))
        acuan = med(cv2.cvtColor(r, cv2.COLOR_RGB2LAB), F); print('acuan wajah', t(acuan))
    if o.tangan:
        assert acuan is not None, 'butuh --wajah sebagai acuan'; r, a, b = geser(r, mask(o.tangan) * (1 - F), acuan[0] + o.selisih, acuan[1:], o.kuat, o.maks_ev, o.batas); print('tangan L/a/b', t(a), '->', t(b))
    h = (r * 255 + .5).astype(np.uint8); Image.fromarray(h).save(o.keluar, quality=96, subsampling=0, **({'icc_profile': icc} if icc else {})); z = 1100 / max(H, W); k = lambda x: cv2.resize(x, None, fx=z, fy=z, interpolation=cv2.INTER_AREA); v = np.hstack([k((u * 255).astype(np.uint8)), k(h)]); f = os.path.splitext(o.keluar)[0] + '_banding.jpg'; Image.fromarray(v).save(f, quality=92); print('tunjukkan dulu:', f)
