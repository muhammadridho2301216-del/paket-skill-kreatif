#!/usr/bin/env python3
"""Cutout: freeze objek dengan garis tepi, latar mundur, lalu objek melesat keluar. Keluar klip + waktu SFX.
python cutout.py klip.mov --frame 20 --mask objek.png --keluar cutout.mov [--keluar-ke kanan]
Mask: PNG abu-abu dari frame yang sama (buat_mask.py di skill retouch-foto, atau model matting)."""
import argparse, json, os, subprocess as sp
import cv2, numpy as np
f32 = np.float32
q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('klip'); q.add_argument('--frame', type=int, required=True); q.add_argument('--mask', required=True); q.add_argument('--keluar', default='cutout.mov'); q.add_argument('--tahan', type=float, default=.65, help='detik objek diam sebelum melesat; jangan kelamaan'); q.add_argument('--keluar-ke', default='kanan', choices=['kanan', 'kiri', 'atas', 'bawah']); q.add_argument('--garis', type=int, default=12); o = q.parse_args()
v = cv2.VideoCapture(o.klip); fps = v.get(5) or 25; F = []; th = round(o.tahan * fps); ex = max(4, round(.26 * fps)); r25 = 25 / fps
while len(F) <= o.frame:
    ok, m = v.read(); assert ok, 'klip lebih pendek dari --frame'; F.append(m)
z = F[-1].astype(f32); H, W = z.shape[:2]; a = cv2.resize(cv2.imread(o.mask, 0), (W, H)).astype(f32) / 255; n, l, s, _ = cv2.connectedComponentsWithStats((a > .35).astype(np.uint8)); assert n > 1, 'mask kosong'
a = np.clip((a - .08) / .84, 0, 1) * cv2.dilate((l == 1 + s[1:, 4].argmax()).astype(np.uint8), np.ones((9, 9))); w = o.garis; g = cv2.dilate((cv2.GaussianBlur(a, (0, 0), 2) > .5).astype(np.uint8), cv2.getStructuringElement(2, (2 * w + 1,) * 2)).astype(f32); g = np.clip((cv2.GaussianBlur(g, (0, 0), 2.2) - .3) / .4, 0, 1)
e = (a > .95).astype(f32); k = cv2.GaussianBlur(e, (0, 0), 4)[..., None]; C = np.where((a > .95)[..., None], z, np.where(k > .02, cv2.GaussianBlur(z * e[..., None], (0, 0), 4) / np.maximum(k, .02), z)); L = np.dstack([(C * a[..., None] + f32([236, 243, 246]) * (1 - a[..., None])) * g[..., None], g]); ys, xs = np.where(a > .5); cx, cy = float(xs.mean()), float(ys.mean())
p = sp.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', f'{fps:g}', '-i', '-', '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'prores_ks', '-profile:v', '3', '-pix_fmt', 'yuv422p10le', '-colorspace', 'bt709', o.keluar], stdin=sp.PIPE); N = th + ex; d = dict(kanan=(1, 0), kiri=(-1, 0), atas=(0, -1), bawah=(0, 1))[o.keluar_ke]
for f in F[:-1]: p.stdin.write(f.tobytes())
for i in range(N):
    t = (i + 1) * r25; q_ = min(1, t / 3); b = cv2.warpAffine(z, cv2.getRotationMatrix2D((W / 2, H / 2), 0, 1 + .10 * q_ + .004 * t), (W, H)); b = cv2.resize(cv2.GaussianBlur(cv2.resize(b, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), .3 + 7 * q_), (W, H), interpolation=cv2.INTER_CUBIC); y = b.mean(2, keepdims=True); b = (b * (1 - .6 * q_) + y * .6 * q_) * (1 - .4 * q_); x = 0; J = 40 if i >= th else 1
    for u in np.linspace(0, .6, J):
        r = 1 - np.exp(-.75 * (t + u * r25)) * np.cos(.95 * (t + u * r25)); k_ = max(0, (i + u - th + 1) / ex) ** 2 * 1.5; M = cv2.getRotationMatrix2D((cx, cy), -1.4 * r, 1 + .08 * r + .003 * t); M[0, 2] += d[0] * k_ * W; M[1, 2] += d[1] * k_ * H; x = x + cv2.warpAffine(L, M, (W, H), flags=cv2.INTER_LINEAR) / J
    al = x[..., 3:]; sh = cv2.GaussianBlur(np.roll(al[..., 0], 14, 0), (0, 0), 16)[..., None] * .5 * q_; h = np.clip(b * (1 - sh) * (1 - al) + x[..., :3], 0, 255).astype(np.uint8); p.stdin.write(h.tobytes())
    if i == th // 2: cv2.imwrite(os.path.splitext(o.keluar)[0] + '_cek.jpg', h)
p.stdin.close(); c = dict(pop=round(o.frame / fps, 3), whoosh=round((o.frame + th + ex * .4) / fps, 3), selesai=round((o.frame + N) / fps, 3)); json.dump(c, open(os.path.splitext(o.keluar)[0] + '_sfx.json', 'w')); print('kode', p.wait(), '| puncak SFX (detik dalam klip ini):', c)
