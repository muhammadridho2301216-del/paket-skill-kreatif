#!/usr/bin/env python3
"""Baca semua klip: durasi, goyang, ketajaman, terang, suara -> video.json + lembar kontak bertanda waktu.
python analisa_video.py folder --keluar analisa/"""
import argparse, glob, json, os, re, subprocess as sp
from concurrent.futures import ThreadPoolExecutor
import cv2, numpy as np
W, H, FPS = 480, 270, 8

def klip(p):
    j = json.loads(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'stream=codec_type,width,height,r_frame_rate:format=duration', '-of', 'json', p], capture_output=True, text=True).stdout); v = next((s for s in j['streams'] if s['codec_type'] == 'video'), None)
    if not v: return None
    d = float(j['format']['duration']); ada = any(s['codec_type'] == 'audio' for s in j['streams']); r = sp.Popen(['ffmpeg', '-nostdin', '-v', 'error', '-threads', '2', '-skip_loop_filter', 'all', '-i', p, '-an', '-vf', f'fps={FPS},scale={W}:{H}:force_original_aspect_ratio=decrease,pad={W}:{H}:-1:-1', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-'], stdout=sp.PIPE)
    lama = None; D = []; G = []; k = 0; tiap = max(1, int(FPS * max(1.5, d / 12)))
    while len(b := r.stdout.read(W * H * 3)) == W * H * 3:
        x = np.frombuffer(b, np.uint8).reshape(H, W, 3); g = cv2.cvtColor(x, cv2.COLOR_BGR2GRAY); dx = dy = 0.
        if lama is not None:
            c = cv2.goodFeaturesToTrack(lama, 120, .01, 8)
            if c is not None and len(c) > 12:
                q, s, _ = cv2.calcOpticalFlowPyrLK(lama, g, c, None); ok = s.ravel() == 1
                if ok.sum() > 10: dx, dy = map(float, np.median((q[ok] - c[ok]).reshape(-1, 2), 0))
        D.append([dx, dy, float(cv2.Laplacian(g, cv2.CV_32F).var()), float(g.mean())])
        if k % tiap == min(3, tiap - 1): G.append((k / FPS, x.copy()))
        lama = g; k += 1
    D = np.array(D) if D else np.zeros((1, 4)); gerak = D[:, :2]; a = np.abs(np.diff(gerak, axis=0)).sum(1) if len(D) > 2 else np.zeros(1); lufs = None
    if ada:
        e = sp.run(['ffmpeg', '-nostdin', '-hide_banner', '-i', p, '-vn', '-af', 'ebur128=framelog=quiet', '-f', 'null', '-'], capture_output=True, text=True).stderr; m = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', e); lufs = float(m[-1]) if m and m[-1] != '-inf' else None
    # potongan paling tenang 3 detik
    n = 3 * FPS; best = min(range(0, max(1, len(a) - n)), key=lambda i: a[i:i + n].mean()) / FPS
    return dict(berkas=p, durasi=round(d, 2), ukuran=[v['width'], v['height']], fps=round(eval(v['r_frame_rate'].replace('/0', '/1')), 2), goyang=round(float(a.mean()), 2), tajam=round(float(np.median(D[:, 2]))), terang=round(float(D[:, 3].mean())), suara_lufs=lufs, tenang_mulai=round(best, 2)), G

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__); q.add_argument('folder'); q.add_argument('--keluar', default='analisa'); o = q.parse_args(); F = sorted(f for f in glob.glob(os.path.join(o.folder, '**', '*'), recursive=True) if f.lower().endswith(('.mp4', '.mov', '.mkv', '.mts', '.m4v', '.avi'))); assert F, 'nggak ada video'
    os.makedirs(o.keluar, exist_ok=True); R = []; B = []
    with ThreadPoolExecutor(3) as e:
        for z in e.map(klip, F):
            if not z: continue
            r, G = z; R.append(r); n = os.path.basename(r['berkas']); print(f'{n}: {r["durasi"]:.1f}s goyang {r["goyang"]} tajam {r["tajam"]} terang {r["terang"]} suara {r["suara_lufs"]} | paling tenang mulai {r["tenang_mulai"]}s')
            I = [cv2.putText(cv2.resize(x, (240, 135), interpolation=cv2.INTER_AREA), f'{t:.1f}', (5, 127), 0, .5, (0, 255, 255), 1, cv2.LINE_AA) for t, x in G[:8]]; I += [np.zeros((135, 240, 3), np.uint8)] * (8 - len(I)); j = np.zeros((22, 1920, 3), np.uint8); cv2.putText(j, f'{n}  {r["durasi"]:.1f}s  goyang {r["goyang"]}', (6, 16), 0, .5, (255, 255, 255), 1, cv2.LINE_AA); B.append(np.vstack([j, np.hstack(I)]))
    json.dump(R, open(os.path.join(o.keluar, 'video.json'), 'w'), indent=1)
    for a in range(0, len(B), 7): cv2.imwrite(os.path.join(o.keluar, f'kontak_{a // 7 + 1}.jpg'), np.vstack(B[a:a + 7]), [1, 88])
    print(len(R), 'klip ->', o.keluar)
