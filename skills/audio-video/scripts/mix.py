#!/usr/bin/env python3
"""Campur musik + suara kamera + SFX dari mix.json -> mix.wav, stem, dan laporan level.
python mix.py mix.json --keluar audio/        format: assets/mix.contoh.json
SFX ditaruh berdasar PUNCAK suaranya, jadi 'puncak' = detik saat gambarnya kena."""
import argparse, json, os, re, subprocess as sp, wave
import numpy as np
from scipy.ndimage import minimum_filter1d, uniform_filter1d
from scipy.signal import butter, sosfiltfilt
SR = 48000
def baca(p, a=0, b=None): r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', str(max(0, a))] + (['-t', str(b - a)] if b else []) + ['-i', p, '-vn', '-ac', '2', '-ar', str(SR), '-f', 'f32le', '-'], capture_output=True); assert r.stdout, f'nggak kebaca: {p} {r.stderr.decode()[-200:]}'; return np.frombuffer(r.stdout, np.float32).reshape(-1, 2).copy()
def rms(y): return 20 * np.log10(np.sqrt((y ** 2).mean()) + 1e-7) if len(y) else -140
def taruh(M, y, t, dB, fi, fo):
    n = len(y); g = np.ones(n, np.float32); a, b = min(int(fi * SR), n), min(int(fo * SR), n)
    if a: g[:a] *= np.sin(np.linspace(0, np.pi / 2, a)) ** 2
    if b: g[-b:] *= np.cos(np.linspace(0, np.pi / 2, b)) ** 2
    i = round(t * SR); s = max(0, -i); e = min(n, len(M) - i)
    if e > s: M[i + s:i + e] += (y * g[:, None])[s:e] * 10 ** (dB / 20)
def kurva(P, n, log=False): x, v = np.array(P, float).T; t = np.arange(n) / SR; return np.exp(np.interp(t, x, np.log(v))) if log else np.interp(t, x, v)
def sapu(y, lp, hp):
    """lowpass/highpass yang bergerak, lewat STFT: nggak ada klik"""
    n, h = 2048, 512; w = np.sin(np.pi * (np.arange(n) + .5) / n); f = np.fft.rfftfreq(n, 1 / SR); z = np.pad(y, ((n, n), (0, 0))); o = np.zeros_like(z); N = len(y); L = kurva(lp, N, True) if lp else None; K = kurva(hp, N, True) if hp else None
    for i in range(0, len(z) - n, h):
        c = min(max(i + n // 2 - n, 0), N - 1); g = np.ones_like(f)
        if L is not None: g = g / np.sqrt(1 + (f / L[c]) ** 8)
        if K is not None: g = g / np.sqrt(1 + (K[c] / np.maximum(f, 1)) ** 8)
        o[i:i + n] += np.fft.irfft(np.fft.rfft(z[i:i + n] * w[:, None], axis=0) * g[:, None], n, axis=0) * w[:, None] * (2 * h / n)
    return o[n:n + N].astype(np.float32)
def tulis(p, y):
    with wave.open(p, 'wb') as w: w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((np.clip(y, -1, 1) * 32767).astype('<i2').tobytes())
def lufs(p): e = sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-af', 'ebur128=peak=true:framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; I, P = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', e), re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e); return float(I[-1]), float(P[-1])

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('mix'); q.add_argument('--keluar', default='audio'); o = q.parse_args(); C = json.load(open(o.mix, encoding='utf-8')); D = os.path.dirname(os.path.abspath(o.mix)); J = lambda p: p if os.path.isabs(p) else os.path.join(D, p); N = round(C['durasi'] * SR); Z = lambda: np.zeros((N, 2), np.float32); mus, cam, sfx = Z(), Z(), Z(); os.makedirs(o.keluar, exist_ok=True)
    for m in C.get('musik', []): a, b = m.get('ambil', [0, None]); taruh(mus, baca(J(m['src']), a, b), m['di'], m.get('dB', 0), *m.get('fade', [.02, .05]))
    if C.get('lowpass_musik') or C.get('highpass_musik'): mus = sapu(mus, C.get('lowpass_musik'), C.get('highpass_musik'))
    g = kurva(C['volume_musik'], N) if C.get('volume_musik') else np.zeros(N)
    for a, b in C.get('bicara', []): g = g + kurva([[0, 0], [max(1e-3, a - .35), 0], [a, 1], [b, 1], [b + .6, 0], [1e6, 0]], N) * C.get('turun_saat_bicara', -14)
    mus *= (10 ** (g / 20))[:, None]
    for m in C.get('kamera', []):
        a, b = m['ambil']; y = baca(J(m['src']), a, b); y = sosfiltfilt(butter(2, m.get('lewat_tinggi', 110), 'high', fs=SR, output='sos'), y, axis=0).astype(np.float32); taruh(cam, y, m['di'], m.get('rata', -24) - rms(y), *m.get('fade', [.08, .15]))        # dB = rata-rata yang dituju
    for m in C.get('sfx', []):
        y = baca(J(m['src'])); c = m.get('cepat', 1)
        if c != 1: n = int(len(y) / c); y = np.stack([np.interp(np.arange(n) * c, np.arange(len(y)), y[:, k]) for k in (0, 1)], 1).astype(np.float32)
        y = y / (np.abs(y).max() + 1e-9); e = uniform_filter1d(np.abs(y).max(1), 480); k = int(e.argmax()) / SR
        if m.get('pan') is not None: p = m['pan'] if isinstance(m['pan'], list) else [m['pan']] * 2; x = np.linspace(p[0], p[1], len(y)); mo = y.mean(1); y = np.stack([mo * np.cos((x + 1) * np.pi / 4), mo * np.sin((x + 1) * np.pi / 4)], 1).astype(np.float32) * 1.41
        if m['puncak'] - k < -.01: print(f'PERINGATAN {m["src"]}: puncak suaranya {k:.2f}s, kepotong kalau ditaruh di {m["puncak"]}s')
        taruh(sfx, y, m['puncak'] - k, m.get('dB', -8), m.get('fade', [.002, .08])[0], m.get('fade', [.002, .08])[1]); i = int(m['puncak'] * SR); print(f'sfx {m["puncak"]:7.2f}s {os.path.basename(m["src"]):<24} dibanding musik+kamera {rms(sfx[i - 1200:i + 2400]) - rms((mus + cam)[i - 1200:i + 2400]):+.0f} dB')
    mix = mus + cam + sfx; pk = 10 ** (C.get('puncak', -1.5) / 20); f = os.path.join(o.keluar, 'mix.wav'); G = 1.
    for _ in range(4):                                        # kejar target keras suara, limiter menjaga puncak
        x = mix * G; r = np.minimum(1, pk / np.maximum(np.abs(x).max(1), 1e-6)); r = uniform_filter1d(minimum_filter1d(r, 481), 481)[:, None]; tulis(f, x * r); I, P = lufs(f); d = C.get('target_lufs', -14) - I
        if abs(d) < .3 or not np.isfinite(d): break
        G *= 10 ** (d / 20)
    for n, y in (('musik', mus), ('kamera', cam), ('sfx', sfx)): tulis(os.path.join(o.keluar, n + '.wav'), y * G * r)
    print(f'{f}: {N / SR:.2f}s, {I:.1f} LUFS, puncak {P:.1f} dBFS, limiter menahan paling banyak {20 * np.log10(r.min()):.1f} dB')
    for a in np.arange(0, N / SR, max(2, N / SR / 15)): s = slice(int(a * SR), int((a + max(2, N / SR / 15)) * SR)); print(f'  {a:6.1f}s  musik {rms(mus[s] * G):5.0f}  kamera {rms(cam[s] * G):5.0f}  sfx {rms(sfx[s] * G):5.0f}')
