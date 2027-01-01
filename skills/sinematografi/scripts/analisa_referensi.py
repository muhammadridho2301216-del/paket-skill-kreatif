#!/usr/bin/env python3
"""Bedah video referensi: titik potong, panjang rata-rata shot, irama, terang, kontras, dan palet tiap shot.
python analisa_referensi.py referensi.mp4 --keluar bedah/ [--peka 1.0]
Yang dipelajari prinsipnya. Jangan memakai ulang gambar, musik, atau grafis orang lain."""
import argparse, json, os, subprocess as sp
import cv2
import numpy as np


def palet(m, n=5):
    lab = cv2.cvtColor(cv2.resize(m, (48, 27), interpolation=cv2.INTER_AREA).astype(np.float32) / 255, cv2.COLOR_BGR2LAB).reshape(-1, 3)
    cv2.setRNGSeed(1)
    _, i, c = cv2.kmeans(lab, n, None, (3, 30, .5), 3, cv2.KMEANS_PP_CENTERS)
    urut = np.argsort(-np.bincount(i.ravel(), minlength=n))
    return (cv2.cvtColor(c[urut][None], cv2.COLOR_LAB2BGR)[0].clip(0, 1) * 255).astype(np.uint8)


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('video')
    q.add_argument('--keluar', default='bedah')
    q.add_argument('--peka', type=float, default=1.0, help='lebih besar = lebih banyak potongan terdeteksi')
    o = q.parse_args()
    os.makedirs(o.keluar, exist_ok=True)
    v = cv2.VideoCapture(o.video)
    fps, W, H = v.get(5) or 25, int(v.get(3)), int(v.get(4))
    v.release()
    w, h = 320, max(2, round(320 * H / W / 2) * 2)
    p = sp.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-i', o.video, '-an', '-vf', f'fps={fps:g},scale={w}:{h}', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
    F, D, lama = [], [0.], None
    while len(b := p.stdout.read(w * h * 3)) == w * h * 3:
        m = np.frombuffer(b, np.uint8).reshape(h, w, 3)
        F.append(m)
        k = cv2.cvtColor(cv2.resize(m, (64, 36), interpolation=cv2.INTER_AREA), cv2.COLOR_BGR2HSV)
        x = np.concatenate([cv2.calcHist([k[y:y + 18]], [0, 2], None, [12, 8], [0, 180, 0, 256]).ravel() for y in (0, 18)]) / 1152
        if lama is not None:
            D.append(float(np.abs(x - lama).sum()) / 2)
        lama = x
    D = np.array(D)
    potong = [0]
    for i in range(1, len(D)):                                    # lonjakan tajam dibanding tetangganya = potong langsung
        a = np.r_[D[max(0, i - 8):i], D[i + 1:i + 9]]
        if D[i] > .28 / o.peka and D[i] > 2.5 * (np.median(a) + .02) and i - potong[-1] > fps * .16:
            potong.append(i)
    potong.append(len(F))
    jelas = lambda a, b: cv2.Laplacian(cv2.cvtColor(F[(a + b) // 2], cv2.COLOR_BGR2GRAY), cv2.CV_32F).var()
    T = [jelas(a, b) for a, b in zip(potong, potong[1:])]
    kabur = [i for i in range(1, len(T)) if potong[i + 1] - potong[i] < fps * .4 and T[i] < .3 * np.median(T)]
    potong = [p for i, p in enumerate(potong) if i not in kabur]      # potongan pendek yang buram = transisi whip/blur, bukan shot
    S = []
    for a, b in zip(potong, potong[1:]):
        m = F[(a + b) // 2]
        L = cv2.cvtColor(m, cv2.COLOR_BGR2LAB)[..., 0] / 2.55
        S.append(dict(mulai=round(a / fps, 2), panjang=round((b - a) / fps, 2), terang=round(float(L.mean())), kontras=round(float(np.percentile(L, 95) - np.percentile(L, 5))), palet=['#%02x%02x%02x' % tuple(int(z) for z in c[::-1]) for c in palet(m)]))
    P = np.array([s['panjang'] for s in S])
    json.dump(dict(durasi=round(len(F) / fps, 2), fps=fps, jumlah_shot=len(S), rata=round(float(P.mean()), 2), tengah=round(float(np.median(P)), 2), shot=S), open(os.path.join(o.keluar, 'bedah.json'), 'w'), indent=1)
    sel = []
    for s, a, b in zip(S, potong, potong[1:]):
        m = F[(a + b) // 2].copy()
        cv2.putText(m, f'{s["mulai"]:.1f}s  {s["panjang"]:.1f}s', (6, 20), 0, .55, (0, 255, 255), 1, cv2.LINE_AA)
        st = np.hstack([np.full((26, 64, 3), c, np.uint8) for c in palet(F[(a + b) // 2])])
        sel.append(np.vstack([m, st]))
    sel += [sel[0] * 0] * (-len(sel) % 6)
    n = 0
    for i in range(0, len(sel), 36):
        n += 1
        g = sel[i:i + 36]
        cv2.imwrite(os.path.join(o.keluar, f'shot_{n}.jpg'), np.vstack([np.hstack(g[j:j + 6]) for j in range(0, len(g), 6)]), [1, 88])
    Q = np.array_split(P, 4) if len(P) >= 8 else []
    print(f'{len(F) / fps:.1f}s, {len(S)} shot, rata-rata {P.mean():.2f}s, tengah {np.median(P):.2f}s, terpendek {P.min():.2f}s, terpanjang {P.max():.2f}s' + (f', {len(kabur)} transisi buram' if kabur else ''))
    if Q:
        print('irama awal -> akhir (rata-rata detik per shot):', ' -> '.join(f'{t.mean():.1f}' for t in Q))
    print(f'terang rata-rata {np.mean([s["terang"] for s in S]):.0f}/100, kontras {np.mean([s["kontras"] for s in S]):.0f}/100 | lihat {o.keluar}/shot_1.jpg\nLarut dan transisi halus sering tidak terhitung. Ukuran shot dan gerak kamera dibaca dengan mata.')


if __name__ == '__main__':
    main()
