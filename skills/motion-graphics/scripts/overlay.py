#!/usr/bin/env python3
"""Overlay transparan (ProRes 4444): name tag, judul, badge logo. Keluar juga waktu SFX.
python overlay.py nametag --teks "Nama Lengkap, Gelar" --sub "Jabatan" --dur 4 --font Font.otf --keluar nametag.mov
python overlay.py judul   --teks "Judul Acara" --sub "Kota, tanggal" --dur 3.5 --font Font.otf
python overlay.py badge   --logo logo.png --dur 40 --posisi kanan-atas
--latar foto.jpg membuat gambar cek di atas frame aslinya."""
import argparse, json, os, subprocess as sp
import cv2, numpy as np
from PIL import Image, ImageDraw, ImageFont
f32 = np.float32; S = 3
warna = lambda h: f32([int(h.lstrip('#')[i:i + 2], 16) for i in (4, 2, 0)])
ez = lambda t: 1 - (1 - np.clip(t, 0, 1)) ** 4
def pantul(t): t = np.clip(t, 0, 1); return 1 + 2.2 * (t - 1) ** 3 + 1.2 * (t - 1) ** 2
def teks(t, font, px, spasi=0):
    f = ImageFont.truetype(font, px * S); w = int(sum(f.getlength(c) + spasi * px * S for c in t) + px * S) if spasi else int(f.getlength(t) + px * S); im = Image.new('L', (w, int(px * S * 1.7))); d = ImageDraw.Draw(im)
    if spasi:
        x = px * S / 2
        for c in t: d.text((x, px * S * 1.2), c, font=f, fill=255, anchor='ls'); x += f.getlength(c) + spasi * px * S
    else: d.text((px * S / 2, px * S * 1.2), t, font=f, fill=255, anchor='ls')
    a = np.asarray(im.resize((w // S, im.height // S), Image.LANCZOS)).astype(f32) / 255; x = np.flatnonzero(a.max(0) > .02); return a[:, x[0]:x[-1] + 1]
def lapis(L, a, x, y, c, o=1):                                 # tempel mask a berwarna c ke kanvas premultiplied
    x, y = int(round(x)), int(round(y)); H, W = L.shape[:2]; x0, y0, x1, y1 = max(0, x), max(0, y), min(W, x + a.shape[1]), min(H, y + a.shape[0])
    if x1 <= x0 or y1 <= y0: return
    m = a[y0 - y:y1 - y, x0 - x:x1 - x, None] * o; s = L[y0:y1, x0:x1]; col = c if np.ndim(c) == 1 else c[y0 - y:y1 - y, x0 - x:x1 - x]; L[y0:y1, x0:x1] = s * (1 - m) + np.dstack([np.broadcast_to(col, m.shape[:2] + (3,)) * m, m * 1.])
def kotak(w, h, r): W_, H_ = max(1, int(np.ceil(w))), int(h); im = Image.new('L', (W_ * S, H_ * S)); ImageDraw.Draw(im).rounded_rectangle([0, 0, w * S - 1, h * S - 1], r * S, fill=255); return np.asarray(im.resize((W_, H_), Image.LANCZOS)).astype(f32) / 255

q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('jenis', choices=['nametag', 'judul', 'badge']); q.add_argument('--teks', default=''); q.add_argument('--sub', default=''); q.add_argument('--logo'); q.add_argument('--font'); q.add_argument('--font-sub'); q.add_argument('--dur', type=float, default=4); q.add_argument('--fps', type=float, default=25); q.add_argument('--ukuran', default='1920x1080'); q.add_argument('--gelap', default='#22304f'); q.add_argument('--terang', default='#f6f3ec'); q.add_argument('--aksen', default='#cd2c34'); q.add_argument('--posisi', default='kanan-atas'); q.add_argument('--tanpa-plat', action='store_true', help='badge tanpa kotak'); q.add_argument('--latar'); q.add_argument('--keluar'); o = q.parse_args()
W, H = map(int, o.ukuran.split('x')); u = H / 1080; N = round(o.dur * o.fps); k25 = 25 / o.fps; out = o.keluar or o.jenis + '.mov'; g, t, a = map(warna, (o.gelap, o.terang, o.aksen)); fs = o.font_sub or o.font; sfx = {}
if o.jenis != 'badge': assert o.font and o.teks, 'butuh --font dan --teks'
if o.jenis == 'nametag':
    A = teks(o.teks, o.font, int(42 * u)); B = teks(o.sub, fs, int(28 * u)) if o.sub else None; pad = 34 * u; pw = max(A.shape[1], B.shape[1] if B is not None else 0) + 2 * pad; ph = (86 if B is None else 124) * u; X, Yy = 84 * u, H - 118 * u - ph; assert pw < W - 2 * X, 'nama terlalu panjang: pecah ke --sub'
    def frame(i):
        L = np.zeros((H, W, 4), f32); m = ez(i / 11); z = ez((i - (N / 1 * k25 - 10)) / 9) if i > N * k25 - 11 else 0; w = pw * m * (1 - z)
        if w < 2: return L
        lapis(L, kotak(w, ph, 0), X, Yy, t, .97); b = ez((i - 4) / 11); T_ = np.zeros((int(ph), int(pw)), f32); y0 = (ph - A.shape[0]) / 2 - 2 * u if B is None else 10 * u
        for s, y in ((A, y0), (B, y0 + 50 * u)):
            if s is not None: y = int(y); hh = min(s.shape[0], T_.shape[0] - y); T_[y:y + hh, int(pad):int(pad) + s.shape[1]] = np.maximum(T_[y:y + hh, int(pad):int(pad) + s.shape[1]], s[:hh])
        T_ = cv2.warpAffine(T_, f32([[1, 0, -30 * u * (1 - b)], [0, 1, 0]]), (T_.shape[1], T_.shape[0])); T_[:, int(w):] = 0; lapis(L, T_, X, Yy, g, min(1, b * 1.2)); lapis(L, kotak(8 * u, ph, 0), X, Yy, a, min(1, m * 2) * (1 - z)); return L
    sfx = dict(whoosh=round(.16, 2), pop=round(.44, 2))
elif o.jenis == 'judul':
    f = 150
    while teks(o.teks, o.font, int(f * u)).shape[1] > W * .8: f -= 4
    HR = [teks(c, o.font, int(f * u)) if c != ' ' else None for c in o.teks]; F = ImageFont.truetype(o.font, int(f * u) * S); xs = [F.getlength(o.teks[:i]) / S for i in range(len(o.teks))]; tot = F.getlength(o.teks) / S; B = teks(o.sub, fs, int(38 * u)) if o.sub else None; y0 = H / 2 - f * u * (1.05 if o.sub else .85); n = sum(c is not None for c in HR)
    lsb = [(F.getbbox(c, anchor='ls')[0] / S if c != ' ' else 0) for c in o.teks]
    def frame(i):
        L = np.zeros((H, W, 4), f32); z = 1 - ez((i - (N * k25 - 9)) / 8) if i > N * k25 - 10 else 1; j = 0
        for c, x, l in zip(HR, xs, lsb):
            if c is None: continue
            p = (i - 2 * j * min(1, 9 / n)) / 9; j += 1
            if p > 0: lapis(L, c, (W - tot) / 2 + x + l, y0 + (1 - pantul(p)) * 60 * u, t, min(1, p * 2) * z)
        if B is not None:
            p = ez((i - 20) / 10)
            if i > 20: lapis(L, B, (W - B.shape[1]) / 2, y0 + f * u * 1.28 + (1 - p) * 14 * u, t, p * z)
        al = L[..., 3]; sh = cv2.resize(cv2.GaussianBlur(cv2.resize(al, (W // 4, H // 4), interpolation=cv2.INTER_AREA), (0, 0), 7 * u), (W, H)) * .6          # bayangan lembut biar kebaca di latar ramai
        return np.dstack([L[..., :3], al + sh * (1 - al)])
    sfx = dict(pop=[round((2 * j * min(1, 9 / n) + 3) / 25, 2) for j in range(n)], whoosh=.9 if o.sub else None)
else:
    assert o.logo, 'butuh --logo PNG transparan'; im = cv2.imread(o.logo, -1); assert im is not None and im.shape[2] == 4, 'logo harus PNG transparan'; ys, xs = np.where(im[..., 3] > 8); im = im[ys.min():ys.max() + 1, xs.min():xs.max() + 1].astype(f32); s = min(190 * u / im.shape[1], 96 * u / im.shape[0]); al = im[..., 3:] / 255; z_ = cv2.resize(np.dstack([im[..., :3] * al, al]), None, fx=s, fy=s, interpolation=cv2.INTER_AREA if s < 1 else cv2.INTER_LANCZOS4); LA = z_[..., 3].clip(0, 1); LC = z_[..., :3] / np.maximum(LA, 1e-3)[..., None]; pd = 0 if o.tanpa_plat else 16 * u; bw, bh = LA.shape[1] + 2 * pd, LA.shape[0] + 2 * pd; X = W - 56 * u - bw if 'kanan' in o.posisi else 56 * u; Yy = 48 * u if 'atas' in o.posisi else H - 48 * u - bh
    def frame(i):
        L = np.zeros((H, W, 4), f32); p = ez(i / 12); z = 1 - ez((i - (N * k25 - 9)) / 8) if i > N * k25 - 10 else 1; d = (1 - p) * -24 * u
        if not o.tanpa_plat: lapis(L, kotak(bw, bh, 10 * u), X, Yy + d, t, p * z * .96)
        lapis(L, LA, X + pd, Yy + pd + d, LC, p * z); return L
    sfx = dict(pop=.12)
def lurus(L): al = L[..., 3:]; return np.dstack([np.where(al > .003, L[..., :3] / np.maximum(al, .003), t), al * 255]).clip(0, 255).astype(np.uint8)
p = sp.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgra', '-s', f'{W}x{H}', '-r', f'{o.fps:g}', '-i', '-', '-vf', 'scale=out_color_matrix=bt709', '-c:v', 'prores_ks', '-profile:v', '4444', '-pix_fmt', 'yuva444p10le', '-colorspace', 'bt709', out], stdin=sp.PIPE); diam = None
for i in range(N):
    j = i * k25; tenang = 34 < j < N * k25 - 12
    if not (tenang and diam): b = lurus(frame(j)).tobytes(); diam = b if tenang else None
    p.stdin.write(b)
p.stdin.close(); r = p.wait(); L = frame(min(34, N * k25 / 2)); bg = cv2.resize(cv2.imread(o.latar), (W, H)).astype(f32) if o.latar else np.full((H, W, 3), 96, f32); c = os.path.splitext(out)[0]; cv2.imwrite(c + '_cek.jpg', (bg * (1 - L[..., 3:]) + L[..., :3]).clip(0, 255).astype(np.uint8)); json.dump(sfx, open(c + '_sfx.json', 'w')); print('kode', r, out, N, 'frame | puncak SFX:', sfx, '| lihat', c + '_cek.jpg')
