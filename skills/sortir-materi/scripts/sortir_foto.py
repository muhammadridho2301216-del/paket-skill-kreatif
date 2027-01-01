#!/usr/bin/env python3
"""Nilai teknis foto + kelompok foto kembar -> foto.csv + lembar kontak.
python sortir_foto.py folder --keluar sortir/     (foto asli tidak disentuh)"""
import argparse, csv, glob, os
from concurrent.futures import ProcessPoolExecutor
import cv2, numpy as np
from PIL import Image, ImageOps
cv2.setNumThreads(1)

def nilai(p):
    im = Image.open(p); im.draft('RGB', (1600, 1600)); u = np.asarray(ImageOps.exif_transpose(im).convert('RGB')); s = 1200 / max(u.shape[:2]); u = cv2.resize(u, None, fx=s, fy=s, interpolation=cv2.INTER_AREA); g = cv2.cvtColor(u, cv2.COLOR_RGB2GRAY)
    h, w = g.shape; B = 60; lap = cv2.Laplacian(cv2.GaussianBlur(g, (0, 0), .8), cv2.CV_32F); t = sorted(float(lap[y:y + B, x:x + B].var()) for y in range(0, h - B + 1, B) for x in range(0, w - B + 1, B))
    tajam = float(np.mean(t[-max(3, len(t) // 12):]))                 # bagian paling tajam: latar blur nggak dihukum
    k = cv2.resize(g, (17, 16), interpolation=cv2.INTER_AREA); sidik = np.packbits(k[:, 1:] > k[:, :-1])
    e = 320 / max(h, w); return os.path.basename(p), tajam, float(np.median(g)), float((g >= 252).mean() * 100), float((g <= 5).mean() * 100), sidik, cv2.resize(u, None, fx=e, fy=e, interpolation=cv2.INTER_AREA)

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__); q.add_argument('folder'); q.add_argument('--keluar', default='sortir'); q.add_argument('--mirip', type=int, default=40, help='beda bit maksimum dari 256 untuk dianggap kembar'); o = q.parse_args()
    F = sorted(f for f in glob.glob(os.path.join(o.folder, '**', '*'), recursive=True) if f.lower().endswith(('.jpg', '.jpeg', '.png', '.webp', '.tif'))); assert F, 'nggak ada foto'
    with ProcessPoolExecutor(4) as e: R = list(e.map(nilai, F, chunksize=4))
    md = np.median([r[1] for r in R]); grup = [-1] * len(R); n = 0
    for i in range(len(R)):
        if grup[i] < 0: grup[i] = n; n += 1
        for j in range(i + 1, len(R)):
            if grup[j] < 0 and np.unpackbits(R[i][5] ^ R[j][5]).sum() <= o.mirip: grup[j] = grup[i]
    os.makedirs(o.keluar, exist_ok=True); B = []
    for r, g in zip(R, grup):
        c = [t for t, y in (('kurang tajam', r[1] < .25 * md), ('gelap', r[2] < 35), ('terlalu terang', r[2] > 205), ('highlight hilang', r[3] > 8)) if y]; kembar = [x for x, y in zip(R, grup) if y == g]; terbaik = r[1] == max(x[1] for x in kembar)
        B.append([r[0], round(r[1]), round(r[2]), round(r[3], 1), round(r[4], 1), g, len(kembar), 'ya' if terbaik else 'kembar', ', '.join(c)])
    with open(os.path.join(o.keluar, 'foto.csv'), 'w', newline='', encoding='utf-8') as f: w = csv.writer(f); w.writerow('foto ketajaman terang putih_mentok% hitam_mentok% grup isi_grup paling_tajam catatan'.split()); w.writerows(B)
    for a in range(0, len(R), 40):
        S = np.full((5 * 360, 8 * 330, 3), 24, np.uint8)
        for k, (r, b) in enumerate(zip(R[a:a + 40], B[a:a + 40])):
            y, x = k // 8 * 360, k % 8 * 330; im = r[6][:320, :320]; S[y:y + im.shape[0], x:x + im.shape[1]] = im; cv2.putText(S, f'{r[0][:22]} g{b[5]}', (x + 4, y + 338), 0, .5, (255, 255, 255) if b[7] == 'ya' and not b[8] else (255, 150, 90), 1, cv2.LINE_AA)
        Image.fromarray(S[:-(-len(R[a:a + 40]) // 8) * 360, :min(8, len(R)) * 330]).save(os.path.join(o.keluar, f'kontak_{a // 40 + 1}.jpg'), quality=88)
    print(len(R), 'foto,', n, 'momen berbeda,', sum(bool(b[8]) for b in B), 'bercatatan ->', o.keluar)
