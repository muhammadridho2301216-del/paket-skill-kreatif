#!/usr/bin/env python3
"""Stabilkan klip seperlunya, lalu buktikan lewat angka. Kalau hasilnya lebih jelly, dibilang jelly.
python stabilkan.py klip.mp4 --keluar stabil.mov [--halus 18] [--zoom 5]
python stabilkan.py klip.mp4 --ukur          ukur saja"""
import argparse, os, subprocess as sp, tempfile
import cv2, numpy as np
from scipy.ndimage import gaussian_filter1d as gf

def ukur(p):
    """px RMS di tepi 1080p: goyang (geser), putar+napas zoom, jelly (miring/mulur = ciri rolling shutter)"""
    v = cv2.VideoCapture(p); G = None; M = []
    while 1:
        ok, m = v.read()
        if not ok: break
        g = cv2.cvtColor(cv2.resize(m, (960, 540), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2GRAY)
        if G is not None:
            r = (0,) * 6; c = cv2.goodFeaturesToTrack(G, 400, .008, 9)
            if c is not None and len(c) > 20:
                e, s, _ = cv2.calcOpticalFlowPyrLK(G, g, c, None, winSize=(25, 25)); k = s.ravel() == 1; A = cv2.estimateAffine2D(c[k], e[k], method=cv2.RANSAC, ransacReprojThreshold=1.2, maxIters=3000)[0] if k.sum() > 20 else None
                if A is not None: a, b, d, f = A[0, 0], A[0, 1], A[1, 0], A[1, 1]; t = A @ np.array([480, 270, 1]); r = ((b + d) * 540, (f - a) * 540, ((a + f) / 2 - 1) * 960, (d - b) / 2 * 960, (t[0] - 480) * 2, (t[1] - 270) * 2)
            M.append(r)
        G = g
    P = np.cumsum(np.array(M), 0); s = np.sqrt(((P - gf(P, 4, axis=0, mode='nearest')) ** 2).mean(0)); return dict(goyang=round(float(np.hypot(s[4], s[5])), 1), putar=round(float(np.hypot(s[2], s[3])), 1), jelly=round(float(np.hypot(s[0], s[1])), 1))

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('klip'); q.add_argument('--keluar', default='stabil.mov'); q.add_argument('--halus', type=int, default=18); q.add_argument('--zoom', type=float, default=5, help='zoom maksimum persen'); q.add_argument('--ukur', action='store_true'); o = q.parse_args(); a = ukur(o.klip); print('asli  ', a)
    if o.ukur: raise SystemExit
    with tempfile.TemporaryDirectory() as d:
        t = os.path.join(d, 't.trf').replace('\\', '/').replace(':', '\\:')
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', o.klip, '-an', '-vf', f"vidstabdetect=shakiness=6:accuracy=15:result='{t}'", '-f', 'null', '-'], check=True)
        sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', o.klip, '-an', '-vf', f"vidstabtransform=input='{t}':smoothing={o.halus}:optzoom=1:zoom=0:maxshift=-1:maxangle=.03:interpol=bicubic,unsharp=3:3:.3", '-c:v', 'prores_ks', '-profile:v', '3', '-pix_fmt', 'yuv422p10le', o.keluar], check=True)
    b = ukur(o.keluar); print('stabil', b)
    if b['jelly'] > max(2, a['jelly'] * 1.25) or b['goyang'] > a['goyang']: print('LEBIH BURUK: pakai aslinya, turunkan --halus, atau ganti adegan')
    elif b['jelly'] > 6: print('jelly masih tinggi (rolling shutter): perlambatan malah makin kelihatan. Cari potongan lain.')
    else: print('membaik: tonton dulu di kecepatan normal sebelum dipakai')
