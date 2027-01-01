#!/usr/bin/env python3
"""Periksa video sebelum dikirim. Keluar kode 1 kalau ada masalah.
python cek_video.py hasil.mp4 [--frame 1500] [--lama versi_lama.mp4 --ubah 700:780]
--ubah = rentang frame yang memang diganti; di luar itu harus sama dengan versi lama."""
import argparse, json, os, re, subprocess as sp, sys
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('video'); q.add_argument('--frame', type=int); q.add_argument('--lama'); q.add_argument('--ubah', default=''); q.add_argument('--lufs', default='-16:-12'); q.add_argument('--lembar', type=int, default=30); o = q.parse_args(); X = []
def pr(*a): return sp.run(['ffprobe', '-v', 'error', *a, o.video], capture_output=True, text=True).stdout
def stempel(): L = [l.split(',') for l in pr('-select_streams', 'v:0', '-show_entries', 'packet=pts_time', '-of', 'csv=p=0').split()]; return np.sort([float(l[0]) for l in L if l[0] not in ('', 'N/A')])
def gambar(): return sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', o.video, '-an', '-vf', 'scale=480:-2,blackdetect=d=0.08:pix_th=0.08,freezedetect=n=-60dB:d=0.5', '-f', 'null', '-'], capture_output=True, text=True).stderr
def suara(): return sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-nostats', '-i', o.video, '-vn', '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr
j = json.loads(pr('-show_entries', 'stream=codec_type,codec_name,width,height,r_frame_rate,duration,pix_fmt:format=duration,size', '-of', 'json')); v = next(s for s in j['streams'] if s['codec_type'] == 'video'); a = next((s for s in j['streams'] if s['codec_type'] == 'audio'), None); n_, d_ = map(int, v['r_frame_rate'].split('/')); fps = n_ / d_
with ThreadPoolExecutor(3) as e: t, g, s = e.submit(stempel), e.submit(gambar), e.submit(suara) if a else None; t = t.result(); g = g.result(); s = s.result() if s else ''
N = len(t); print(f'{v["codec_name"]} {v["width"]}x{v["height"]} {fps:g}fps {v["pix_fmt"]} | {N} frame, {N / fps:.2f}s | {int(j["format"]["size"]) / 1e6:.0f} MB')
if o.frame and N != o.frame: X.append(f'jumlah frame {N}, harusnya {o.frame}')
d = np.diff(t); b = np.flatnonzero(np.abs(d - 1 / fps) > .25 / fps)
if len(b): X.append(f'{len(b)} jarak waktu antar frame aneh, pertama di {t[b[0]]:.2f}s')
if v['pix_fmt'] != 'yuv420p': X.append(f'format piksel {v["pix_fmt"]}: sebagian HP nggak bisa muter')
for k, nm in (('black_start', 'hitam'), ('freeze_start', 'gambar diam')):
    for z in re.findall(k + r':\s*([\d.]+)', g): print(f'  {nm} mulai {float(z):.2f}s  <- sengaja?')
if not a: print('  TANPA SUARA')
else:
    I, P = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', s)[-1], re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', s)[-1]; print(f'suara {I} LUFS, puncak {P} dBFS'); lo, hi = map(float, o.lufs.split(':'))
    if not lo <= float(I) <= hi: X.append(f'keras suara {I} LUFS di luar {o.lufs}')
    if float(P) > -.5: X.append(f'puncak {P} dBFS: rawan pecah')
    if abs(float(a.get('duration', N / fps)) - N / fps) > .1: X.append('panjang suara beda dengan gambar')
V = cv2.VideoCapture(o.video); R = []; F = np.linspace(2, N - 3, min(o.lembar, N)).astype(int)
for k in F:
    V.set(1, int(k)); ok, m = V.read()
    if ok: R.append(cv2.putText(cv2.resize(m, (384, 384 * m.shape[0] // m.shape[1]), interpolation=cv2.INTER_AREA), f'{k / fps:.1f}', (6, 22), 0, .6, (0, 255, 255), 2))
R += [R[0] * 0] * (-len(R) % 6); f = os.path.splitext(o.video)[0] + '_lembar.jpg'; cv2.imwrite(f, np.vstack([np.hstack(R[i:i + 6]) for i in range(0, len(R), 6)]), [1, 88]); print('lihat', f)
if o.lama:
    U = [tuple(map(int, u.split(':'))) for u in o.ubah.split(',') if u]; L = cv2.VideoCapture(o.lama); nl = int(L.get(7)); titik = {int(k) for k in np.linspace(5, min(N, nl) - 5, 24)} | {x + k for u in U for x in u for k in (-3, -2, -1, 0, 1, 2)}
    for k in sorted(x for x in titik if 0 <= x < min(N, nl)):
        V.set(1, k); L.set(1, k); p, r = V.read(), L.read()
        if not (p[0] and r[0]): continue
        z = float(np.abs(p[1].astype(int) - r[1]).mean()); dalam = any(a_ <= k < b_ for a_, b_ in U)
        if z > 2.5 and not dalam: X.append(f'frame {k} beda dari versi lama ({z:.1f}) padahal nggak diubah')
    print('dibandingkan dengan versi lama,', len(titik), 'titik')
print('\n'.join('MASALAH ' + x for x in X) if X else 'lolos cek teknis. Tetap tonton dari awal sampai habis dengan suara.'); sys.exit(bool(X))
