#!/usr/bin/env python3
"""Ukur tiap klip di timeline.json, isi 'ev' dan 'wb' per shot supaya satu look terasa satu project.
python samakan_shot.py timeline.json --keluar timeline2.json [--target .46] [--kuat .55]
Nilai yang sudah kamu isi manual tidak ditimpa. Keluar lembar sebelum|sesudah."""
import argparse, json, os, subprocess as sp
import cv2, numpy as np
def ambil(k, d, lebar=480):
    R = []
    for f in (.15, .5, .85):
        r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-ss', f'{k["in"] + k["dur"] * k.get("cepat", 1) * f:.3f}', '-i', os.path.join(d, k['src']), '-frames:v', '1', '-vf', f'scale={lebar}:270:force_original_aspect_ratio=increase:in_color_matrix=bt709,crop={lebar}:270', '-f', 'rawvideo', '-pix_fmt', 'rgb24', '-'], capture_output=True).stdout
        if len(r) == lebar * 270 * 3: R.append(np.frombuffer(r, np.uint8).reshape(270, lebar, 3))
    return R
lin = lambda x: np.where(x > .04045, ((x + .055) / 1.055) ** 2.4, x / 12.92); gam = lambda x: np.where(x > .0031308, 1.055 * np.maximum(x, 1e-7) ** (1 / 2.4) - .055, x * 12.92)
if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('timeline'); q.add_argument('--keluar', default='timeline2.json'); q.add_argument('--target', type=float, default=.46); q.add_argument('--kuat', type=float, default=.55); q.add_argument('--wb', type=float, default=.3); o = q.parse_args(); T = json.load(open(o.timeline, encoding='utf-8')); d = os.path.dirname(os.path.abspath(o.timeline)); D = []
    for k in T['klip']:
        S = ambil(k, d); assert S, f'nggak kebaca: {k["src"]}'; x = np.stack(S).astype(np.float32) / 255; y = x @ np.array([.2126, .7152, .0722], np.float32); lab = cv2.cvtColor(x.reshape(1, -1, 3), cv2.COLOR_RGB2LAB)[0]; m = (np.hypot(lab[:, 1], lab[:, 2]) < 14) & (lab[:, 0] > 25) & (lab[:, 0] < 92); ab = np.median(lab[m][:, 1:], 0) if m.sum() > 800 else None; D.append((float((y ** 2.2).mean() ** (1 / 2.2)), float((y > .96).mean()), ab, S[len(S) // 2]))
    Z = [z[2] for z in D if z[2] is not None]; acu = np.median(Z, 0) if Z else np.zeros(2); B = []
    for k, (m, put, ab, im) in zip(T['klip'], D):
        ev = o.kuat * np.log2(o.target / max(m, .02)) * 1.6; ev = float(np.clip(ev, -.6, .7)); ev = min(ev, .15) if put > .12 else ev; k.setdefault('ev', round(ev, 2))
        if ab is not None and 'wb' not in k:
            g = np.clip((acu - ab) * o.wb, -3, 3); a, b = (lin(cv2.cvtColor(np.float32([[[60, *v]]]), cv2.COLOR_LAB2RGB)[0, 0]) for v in (ab, ab + g)); w = b / np.maximum(a, 1e-3); w /= w @ np.array([.2126, .7152, .0722]); k['wb'] = [round(float(v), 3) for v in w]
        l = lin(im / 255.); z = np.clip((l.max(2, keepdims=True) - .5) / .5, 0, 1); z = z * z * (3 - 2 * z); g1 = 2 ** k['ev'] * np.array(k.get('wb', [1, 1, 1])); h = np.clip(gam(l * (g1 if k['ev'] > 0 else g1 * (1 - z) + z)), 0, 1); h = (h * 255).astype(np.uint8); n = k.get('id', os.path.basename(k['src'])); B.append(cv2.putText(np.hstack([im, h]).copy(), f'{n} ev{k["ev"]:+.2f}', (8, 262), 0, .6, (255, 255, 0), 2)); print(f'{n}: terang {m:.2f} putih {put * 100:.0f}% -> ev {k["ev"]:+.2f} wb {k.get("wb")}')
    json.dump(T, open(o.keluar, 'w', encoding='utf-8'), indent=1, ensure_ascii=False); B += [B[0] * 0] * (-len(B) % 2); f = os.path.splitext(o.keluar)[0] + '_shot.jpg'; cv2.imwrite(f, cv2.cvtColor(np.vstack([np.hstack(B[i:i + 2]) for i in range(0, len(B), 2)]), cv2.COLOR_RGB2BGR), [1, 88]); print('cek berderet:', f, '(belum pakai look)')
