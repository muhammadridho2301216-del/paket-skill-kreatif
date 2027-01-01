#!/usr/bin/env python3
"""Hapus objek/orang latar lewat mask. Subjek dilindungi, grain disamakan, luar mask tidak berubah 1 piksel pun.
python hapus_objek.py foto.jpg --mask objek.png [--jaga subjek.png] [--lama lama.onnx] --keluar bersih.png
Tanpa --lama memakai isian OpenCV: cukup untuk bidang kecil/polos. Latar rumit butuh model LaMa (ONNX 512x512)."""
import argparse, os
import cv2, numpy as np
from PIL import Image, ImageOps
q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('foto'); q.add_argument('--mask', required=True); q.add_argument('--jaga'); q.add_argument('--lama'); q.add_argument('--keluar', default='bersih.png'); q.add_argument('--lebar', type=float, default=.0045, help='pelebaran mask, pecahan sisi panjang'); o = q.parse_args()
u = np.asarray(ImageOps.exif_transpose(Image.open(o.foto)).convert('RGB')); H, W = u.shape[:2]; D = max(H, W); rd = lambda p: cv2.resize(cv2.imread(p, 0), (W, H)) > 60
r = max(2, int(D * o.lebar)); M = cv2.dilate(rd(o.mask).astype(np.uint8), cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2)); J = rd(o.jaga).astype(np.uint8) if o.jaga else np.zeros((H, W), np.uint8); M = M * (1 - J); assert M.any(), 'mask kosong'
if not o.jaga: print('PERINGATAN: tanpa --jaga, bagian subjek yang kena mask ikut terhapus')
sesi = None
if o.lama: import onnxruntime as ort; sesi = ort.InferenceSession(o.lama, providers=['CPUExecutionProvider'])
def isi(c, m):
    h, w = m.shape
    if sesi:
        a = cv2.resize(c, (512, 512), interpolation=cv2.INTER_AREA).astype(np.float32) / 255; k = (cv2.resize(m.astype(np.float32), (512, 512), interpolation=cv2.INTER_AREA) > .02).astype(np.float32); n = [i.name for i in sesi.get_inputs()]; y = sesi.run(None, {n[0]: a.transpose(2, 0, 1)[None], n[1]: k[None, None]})[0][0].transpose(1, 2, 0); return cv2.resize(np.clip(y if y.max() > 2 else y * 255, 0, 255).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
    s = min(1, 900 / max(h, w)); a = cv2.resize(c, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); k = (cv2.resize(m.astype(np.float32), (a.shape[1], a.shape[0]), interpolation=cv2.INTER_AREA) > .02).astype(np.uint8); return cv2.resize(cv2.inpaint(a, k, 5, cv2.INPAINT_TELEA).astype(np.float32), (w, h), interpolation=cv2.INTER_CUBIC)
R = u.astype(np.float32); n, lb, st, _ = cv2.connectedComponentsWithStats(cv2.dilate(M, np.ones((41, 41)))); d = R - cv2.GaussianBlur(R, (0, 0), 1.5); rg = np.random.default_rng(1)
for i in range(1, n):
    x, y, w, h = st[i, :4]; z = max(max(w, h) * .8, 200); cx, cy = x + w / 2, y + h / 2; a0, b0, a1, b1 = int(max(0, cx - z)), int(max(0, cy - z)), int(min(W, cx + z)), int(min(H, cy + z)); m = (M * (lb == i).astype(np.uint8))[b0:b1, a0:a1]
    y_ = isi(R[b0:b1, a0:a1].clip(0, 255).astype(np.uint8), np.maximum(m, cv2.dilate(J[b0:b1, a0:a1], np.ones((7, 7))))); sek = (cv2.dilate(m, np.ones((31, 31))) > 0) & (m == 0); sg = float(np.clip(np.median(np.abs(d[b0:b1, a0:a1][sek])) * 1.48, .3, 5)) if sek.any() else 1
    g = cv2.GaussianBlur(rg.normal(0, 1, m.shape).astype(np.float32), (0, 0), .7); y_ += (g / g.std() * sg)[..., None]; al = (cv2.GaussianBlur(m.astype(np.float32), (0, 0), 1.6) * m)[..., None]; R[b0:b1, a0:a1] = R[b0:b1, a0:a1] * (1 - al) + y_ * al
    print(f'bidang {i}: {w}x{h}px, grain {sg:.1f}')
F = np.where(M[..., None] > 0, R.clip(0, 255) + .5, u).clip(0, 255).astype(np.uint8); Image.fromarray(F).save(o.keluar); v = u.copy(); v[M > 0] = v[M > 0] // 2 + np.array([127, 0, 0], np.uint8); s = 1100 / D; k = lambda x: cv2.resize(x, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); f = os.path.splitext(o.keluar)[0] + '_banding.jpg'; Image.fromarray(np.hstack([k(v), k(F)])).save(f, quality=92); print('mode', 'LaMa' if sesi else 'OpenCV (sederhana)', '| cek garis patah & sisa bayangan di', f)
