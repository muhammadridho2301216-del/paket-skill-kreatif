#!/usr/bin/env python3
"""Tempo, garis beat, hentakan besar, dan titik sambung lagu (buat manjangin/mendekkan tanpa kedengaran).
python cari_beat.py lagu.mp3 [--keluar beat.json]      Selalu cocokkan dengan telinga: tempo bisa ketebak 2x atau 1/2x."""
import argparse, json, subprocess as sp
import numpy as np
SR, N, H = 22050, 2048, 256
q = argparse.ArgumentParser(description=__doc__); q.add_argument('lagu'); q.add_argument('--keluar', default='beat.json'); q.add_argument('--bpm', type=float, help='paksa tempo'); o = q.parse_args()
y = np.frombuffer(sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-i', o.lagu, '-vn', '-ac', '1', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True).stdout, np.float32); assert len(y) > SR * 4, 'lagu terlalu pendek / nggak kebaca'
pj = len(y) / SR; r_ = np.sqrt((y[:len(y) // (SR // 4) * (SR // 4)].reshape(-1, SR // 4) ** 2).mean(1)); isi = np.flatnonzero(r_ > np.median(r_[r_ > 1e-5]) * .1); y = y[:min(len(y), (isi[-1] + 1) * (SR // 4))]      # ekor hening nggak dihitung
w = np.hanning(N); n = (len(y) - N) // H; e = np.unique(np.round(np.geomspace(2, N // 2 - 1, 48)).astype(int)); S = np.empty((n, len(e)), np.float32)
for i in range(n): S[i] = np.add.reduceat(np.abs(np.fft.rfft(y[i * H:i * H + N] * w)), e)
L = np.log1p(20 * S); fl = np.maximum(np.diff(L, axis=0, prepend=L[:1]), 0).sum(1); fl -= np.convolve(fl, np.ones(87) / 87, 'same'); fl = np.maximum(fl, 0); fs = np.convolve(fl, [.25, .5, .25], 'same'); fr = SR / H; T = lambda i: (i * H + N / 2) / SR + .032          # +32 ms: lonjakan kebaca sejak ujung jendela kena ketukan (dikalibrasi pakai klik buatan)
def skor(b):                                                  # seberapa pas grid tempo b, fase terbaik
    p = fr * 60 / b; best = (-1, 0)
    for s in np.linspace(0, p, 40, endpoint=False): k = np.arange(s, n - 1, p); v = np.interp(k, np.arange(n), fs).mean(); best = max(best, (v, s))
    return best
if o.bpm: bpm = o.bpm
else:
    ac = np.correlate(fl, fl, 'full')[n - 1:n + int(fr * 2)]; B = np.arange(70, 181, .5); v = np.array([np.interp(fr * 60 / b, np.arange(len(ac)), ac) * np.exp(-.5 * (np.log2(b / 115) / .9) ** 2) for b in B]); b0 = B[v.argmax()]; bpm = max(np.arange(b0 * .975, b0 * 1.025, .02), key=lambda b: skor(b)[0])
_, s = skor(bpm); p = fr * 60 / bpm; beat = T(np.arange(s, n - 1, p)); en = np.convolve((S ** 2).sum(1), np.ones(int(fr)) / fr, 'same'); nk = 10 * np.log10(en[int(fr):] / (en[:-int(fr)] + 1e-9) + 1e-9); hit = []
for i in np.argsort(-nk):
    t = float(T(i + int(fr * .5)));
    if nk[i] < 3 or len(hit) >= 6: break
    if all(abs(t - h) > 3 for h in hit): hit.append(round(float(beat[np.abs(beat - t).argmin()]), 2))
bar = 4 * 60 / bpm; aw = np.array([np.interp(beat[k::4], T(np.arange(n)), fl).mean() for k in range(4)]); ix = [int(np.abs(beat - h).argmin()) % 4 for h in hit]; c_ = np.bincount(ix, minlength=4) if ix else np.zeros(4); b0 = beat[int(c_.argmax() if c_.max() >= 2 else aw.argmax())]          # hentakan biasanya jatuh di ketukan 1
K = np.arange(b0, len(y) / SR - bar, bar); X = []
for t in K: i = int(t * fr); z = L[i:i + int(bar * fr) - 1]; X.append(z)
m = min(map(len, X)); X = np.stack([z[:m] for z in X]); X = X - X.mean((0, 1)); X = X.reshape(len(X), -1); X /= np.linalg.norm(X, axis=1, keepdims=True) + 1e-9; A = X @ X.T; P = sorted(((float(A[i, j]), i, j) for i in range(len(K)) for j in range(i + 2, len(K))), reverse=True)[:6]
r = dict(bpm=round(float(bpm), 2), bar=round(bar, 3), bar_pertama=round(float(b0), 3), beat=[round(float(b), 3) for b in beat], hentakan=sorted(hit), sambung=[dict(dari=round(float(K[j]), 2), lompat_ke=round(float(K[i]), 2), mirip=round(v, 2)) for v, i, j in P], durasi=round(pj, 2)); json.dump(r, open(o.keluar, 'w'))
print(f'{r["bpm"]} BPM, 1 bar {r["bar"]}s, bar pertama ~{r["bar_pertama"]}s, {len(beat)} beat -> {o.keluar}\nhentakan/naik besar: {r["hentakan"]}\ntitik sambung (mirip 1.0 = sama persis; di bawah ~.5 dengerin dulu):'); [print(f'  di {z["dari"]}s boleh lompat ke {z["lompat_ke"]}s, mirip {z["mirip"]}') for z in r['sambung']]
