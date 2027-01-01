#!/usr/bin/env python3
"""Kartu sponsor/post credit yang rapi dari logo terpisah (PNG transparan). Keluar PNG + klip + waktu SFX.
python post_credit.py credit.json --keluar credit.mov
credit.json: {"judul":"Didukung oleh","font":"Font.otf","latar":"#ffffff","baris":[["utama1.png","utama2.png"],["a.png","b.png","c.png"]],"dur":5.5}
Logo diseimbangkan berdasar luas tinta, bukan tinggi, supaya logo lebar nggak kelihatan lebih penting. Warna & bentuk logo tidak diubah."""
import argparse, json, os, subprocess as sp, sys
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
f32 = np.float32; q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('json'); q.add_argument('--keluar', default='credit.mov'); o = q.parse_args(); C = json.load(open(o.json, encoding='utf-8')); D = os.path.dirname(os.path.abspath(o.json)); J = lambda p: p if os.path.isabs(p) else os.path.join(D, p); W, H, fps = 1920, 1080, C.get('fps', 25); hx = lambda h: f32([int(h.lstrip('#')[i:i + 2], 16) for i in (4, 2, 0)]); BG, TX = hx(C.get('latar', '#ffffff')), hx(C.get('warna_teks', '#22304f')); N = round(C.get('dur', 5.5) * fps)
def logo(p):
    a = cv2.imread(J(p), -1); assert a is not None, f'nggak ada {p}'; assert a.ndim == 3 and a.shape[2] == 4, f'{p} belum transparan'; a = a.astype(f32); ys, xs = np.where(a[..., 3] > 10); a = a[ys.min():ys.max() + 1, xs.min():xs.max() + 1]; m = a[..., 3:] / 255; kontras = float((np.abs(a[..., :3] - BG).max(2) * m[..., 0]).sum() / (m.sum() + 1e-6))
    if kontras < 40: print(f'PERINGATAN {p}: hampir nggak kelihatan di latar ini')
    return np.dstack([a[..., :3] * m, m])
def ukur(a, target): h, w = a.shape[:2]; isi = float(a[..., 3].mean()); return np.sqrt(target / (w * h * (.45 + .55 * isi)))
B = [[(p, logo(p)) for p in b] for b in C['baris']]; nb = len(B); tepi = 170; atas = 150 if C.get('judul') else 90; tinggi = (H - atas - 130) / nb; R = []; y = atas + (40 if C.get('judul') else 0)
bobot = [1.9 if i == 0 and nb > 1 and len(b) < len(B[-1]) else 1. for i, b in enumerate(B)]; tot = sum(x ** .5 for x in bobot); ruang = H - y - 120
for b, wt in zip(B, bobot):
    hb = ruang * wt ** .5 / tot; lw = (W - 2 * tepi) / len(b); luas = (min(lw * .78, 420 * wt ** .5) * hb * .42); G = []
    for p, a in b:
        s = min(ukur(a, luas), hb * .72 / a.shape[0], lw * .86 / a.shape[1]); G.append((p, cv2.resize(a, None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4).clip(0, 255), s))
        if s > 1.6: print(f'PERINGATAN {p}: dibesarkan {s:.1f}x, bakal lembut; minta file asli yang lebih besar')
    jml = sum(g[1].shape[1] for g in G); gap = min((W - 2 * tepi - jml) / max(1, len(G) - 1), 190) if len(G) > 1 else 0; x = (W - jml - gap * (len(G) - 1)) / 2
    for p, a, s in G: a[..., 3] = a[..., 3].clip(0, 1); a[..., :3] = np.minimum(a[..., :3], a[..., 3:] * 255); R.append((a, x + a.shape[1] / 2, y + hb / 2)); x += a.shape[1] + gap
    y += hb
if C.get('judul'): f = ImageFont.truetype(J(C['font']), 46 * 3); im = Image.new('L', (W * 3, 90 * 3)); ImageDraw.Draw(im).text((W * 1.5, 45 * 3), C['judul'], font=f, fill=255, anchor='mm'); T = np.asarray(im.resize((W, 90), Image.LANCZOS)).astype(f32)[..., None] / 255
pan = lambda t: 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2; mulai = [round((.35 + .14 * i) * fps) for i in range(len(R))]
def frame(i, akhir=False):
    L = np.broadcast_to(BG, (H, W, 3)).copy(); k = min(1, i / (fps * .36)) if not akhir else 1
    if C.get('judul'): s = L[atas - 45:atas + 45]; m = T * k; L[atas - 45:atas + 45] = s * (1 - m) + TX * m
    for (a, cx, cy), m in zip(R, mulai):
        t = 1 if akhir else (i - m) / (fps * .36)
        if t <= 0: continue
        z = a if t >= 1 else cv2.resize(a, None, fx=.8 + .2 * pan(t), fy=.8 + .2 * pan(t), interpolation=cv2.INTER_LINEAR); op = min(1, t * 2.2); h, w = z.shape[:2]; x0, y0 = round(cx - w / 2), round(cy - h / 2); s = L[y0:y0 + h, x0:x0 + w]; L[y0:y0 + h, x0:x0 + w] = s * (1 - z[..., 3:] * op) + z[..., :3] * op
    if not akhir: L *= np.clip((N - 1 - i) / (fps * .48), 0, 1) ** .8
    return L.clip(0, 255).astype(np.uint8)
c = os.path.splitext(o.keluar)[0]; cv2.imwrite(c + '.png', frame(0, True)); diam = mulai[-1] + round(fps * .4)
if N - diam < fps * 2.2: print(f'PERINGATAN: semua logo lengkap cuma {(N - diam) / fps:.1f}s, panjangkan dur')
p = sp.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-', '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'prores_ks', '-profile:v', '3', '-pix_fmt', 'yuv422p10le', '-colorspace', 'bt709', o.keluar], stdin=sp.PIPE); S = None
for i in range(N):
    if diam < i < N - fps * .5: S = S or frame(i).tobytes(); p.stdin.write(S)
    else: p.stdin.write(frame(i).tobytes())
p.stdin.close(); json.dump(dict(pop=[round((m + 3) / fps, 2) for m in mulai], ring=round(diam / fps, 2)), open(c + '_sfx.json', 'w')); print('kode', p.wait(), o.keluar, f'{N / fps:.1f}s,', len(R), 'logo | lihat', c + '.png')
