#!/usr/bin/env python3
"""Rakit timeline.json jadi video: potongan, transisi, look, overlay transparan, suara.
python rakit.py timeline.json --keluar hasil.mp4              semua
python rakit.py timeline.json --keluar cek.mp4 --dari 100 --sampai 180     sebagian (nomor frame)
python rakit.py timeline.json --cek                            periksa tanpa render
Panjang klip ('dur') = jarak antar potongan, jadi potongan tetap jatuh di beat; transisi duduk di tengah potongan.
Transisi: potong, larut, blur, whip-kiri, whip-kanan, whip-atas, whip-bawah, zoom"""
import argparse, json, os, shutil, subprocess as sp, sys, tempfile
import cv2, numpy as np
f32 = np.float32

def info(p):
    j = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=height,duration,color_space:format=duration', '-of', 'json', p], capture_output=True, text=True).stdout); s = j['streams'][0]; return float(s.get('duration') or j['format']['duration']), s['height'], s.get('color_space')

def cube_klip(k, look, path, n=33):
    """gabung koreksi per shot (ev, wb) + look jadi satu LUT, dipakai di bit asli sumbernya"""
    g = np.linspace(0, 1, n, dtype=f32); B, G, R = np.meshgrid(g, g, g, indexing='ij'); x = np.stack([R, G, B], -1).reshape(-1, 3); l = np.where(x > .04045, ((x + .055) / 1.055) ** 2.4, x / 12.92); m = l.max(1, keepdims=True); z = np.clip((m - .5) / .5, 0, 1); z = z * z * (3 - 2 * z); g1 = 2 ** k.get('ev', 0) * np.array(k.get('wb', [1, 1, 1]), f32); w = .28
    l = l * (g1 if k.get('ev', 0) > 0 else g1 * (1 - z) + z)          # saat digelapkan, yang sudah mentok putih tetap putih, bukan abu
    if k.get('ev', 0) > 0 or max(k.get('wb', [1])) > 1: l = np.where(l > .72, .72 + w * (1 - np.exp(-(l - .72) / w)) / (1 - np.exp(-(max(1., float(l.max())) - .72) / w)), l)
    x = np.clip(np.where(l > .0031308, 1.055 * np.maximum(l, 1e-7) ** (1 / 2.4) - .055, l * 12.92), 0, 1)
    if look is not None:
        from scipy.ndimage import map_coordinates; q = (x * (look.shape[0] - 1)).T[::-1]; y = np.stack([map_coordinates(look[..., i], q, order=1, mode='nearest') for i in range(3)], -1); t = k.get('kuat', 1); x = x * (1 - t) + y * t
    with open(path, 'w') as f: f.write(f'LUT_3D_SIZE {n}\n'); f.writelines('%.6f %.6f %.6f\n' % tuple(v) for v in x)

def baca_cube(p):
    v = [l.split() for l in open(p)]; n = next(int(t[1]) for t in v if t and t[0] == 'LUT_3D_SIZE'); return np.array([[float(z) for z in t[:3]] for t in v if t and t[0][0] in '-.0123456789'], f32).reshape(n, n, n, 3)

class Klip:                                                # pembaca frame berurutan, dari titik mana pun
    def __init__(s, k, T, mulai):
        W, H, fps = T['lebar'], T['tinggi'], T['fps']; c = k.get('cepat', 1); ss = max(0, k['in'] + mulai / fps * c); m = k['_info'][2]; m = {'bt470bg': 'bt601', 'smpte170m': 'bt601', 'bt2020nc': 'bt2020'}.get(m, 'bt709' if k['_info'][1] >= 720 else 'bt601') if m != 'bt709' else 'bt709'
        vf = [f'setpts=(PTS-STARTPTS)/{c}', f'fps={fps}', f'scale={W}:{H}:force_original_aspect_ratio=increase:flags=lanczos:in_color_matrix={m},crop={W}:{H}', 'format=gbrp10le', f"lut3d='{k['_cube']}':interp=tetrahedral", 'format=bgr24']
        s.n = W * H * 3; s.bentuk = (H, W, 3); s.p = sp.Popen(['ffmpeg', '-nostdin', '-v', 'fatal', '-ss', f'{ss:.4f}', '-i', k['src'], '-an', '-sn', '-vf', ','.join(vf), '-f', 'rawvideo', '-'], stdout=sp.PIPE, bufsize=s.n); s.akhir = None; s.kurang = 0
    def ambil(s):
        b = s.p.stdout.read(s.n)
        if len(b) == s.n: s.akhir = np.frombuffer(b, np.uint8).reshape(s.bentuk)
        else: s.kurang += 1
        assert s.akhir is not None, 'klip nggak kebaca'; return s.akhir
    def tutup(s): s.p.stdout.close(); s.p.kill(); s.p.wait()

def geser(a, dx, dy, blur):
    h, w = a.shape[:2]; a = np.roll(a, (int(dy * h), int(dx * w)), (0, 1)); k = int(blur) | 1; return cv2.blur(a, (k, 1) if dx or abs(dx) > abs(dy) else (1, k)) if k > 1 else a
def transisi(j, A, B, t):
    h, w = A.shape[:2]; e = t * t * (3 - 2 * t); p = np.sin(np.pi * t)
    if j == 'larut': return cv2.addWeighted(A, 1 - e, B, e, 0)
    if j == 'blur':
        def b(x):
            s = .1 + 9 * p; z = cv2.GaussianBlur(cv2.resize(x, (w // 4, h // 4), interpolation=cv2.INTER_AREA), (0, 0), s); return cv2.addWeighted(x, max(0, 1 - 3 * p), cv2.resize(z, (w, h), interpolation=cv2.INTER_CUBIC), min(1, 3 * p), 0)
        return cv2.addWeighted(b(A), 1 - e, b(B), e, 0)
    if j.startswith('whip'):
        ar = dict(kiri=(-1, 0), kanan=(1, 0), atas=(0, -1), bawah=(0, 1))[j.split('-')[1]]; x = A if t < .5 else B; d = (2 * t * t if t < .5 else -2 * (1 - t) ** 2) * .5; k = int(p ** 2 * (w if ar[0] else h) * .14) | 1; z = np.roll(x, (int(ar[1] * d * h), int(ar[0] * d * w)), (0, 1)); return cv2.blur(z, (k, 1) if ar[0] else (1, k))
    if j == 'zoom':
        x = A if t < .5 else B; s = 1 + (t * 2 if t < .5 else (1 - t) * 2) ** 2 * .45; o = np.zeros((h, w, 3), f32)
        for q in np.linspace(0, .10 * p, 7): o += cv2.warpAffine(x, cv2.getRotationMatrix2D((w / 2, h / 2), 0, s + q), (w, h), borderMode=cv2.BORDER_REFLECT) / 7
        return o.clip(0, 255).astype(np.uint8)
    return A if t < .5 else B

def siapkan(f):
    T = json.load(open(f, encoding='utf-8')); D = os.path.dirname(os.path.abspath(f)); T.setdefault('fps', 25); T.setdefault('lebar', 1920); T.setdefault('tinggi', 1080); J = lambda p: p if os.path.isabs(p) else os.path.join(D, p); E = []; t = 0; dt = 0.; fps = T['fps']; pakai = {}
    for i, k in enumerate(T['klip']):
        k['src'] = J(k['src']); k.setdefault('id', f'klip{i + 1}')
        if not os.path.exists(k['src']): E.append(f'{k["id"]}: berkas nggak ada {k["src"]}'); continue
        k['_info'] = info(k['src']); dt += k['dur']; k['_n'] = int(dt * fps + .5) - t; k['_t'] = t; t += k['_n']; tr = k.get('transisi') if i else None; k['_tr'] = (tr['jenis'], max(2, round(tr['dur'] * fps) // 2 * 2)) if tr and tr['jenis'] != 'potong' else ('potong', 0)
    if E: return T, E, t
    K = T['klip']
    for i, k in enumerate(K):
        k['_pre'] = k['_tr'][1] // 2; k['_post'] = K[i + 1]['_tr'][1] // 2 if i + 1 < len(K) else 0; c = k.get('cepat', 1); a = k['in'] - k['_pre'] / fps * c; b = k['in'] + (k['_n'] + k['_post']) / fps * c
        if a < -1e-6: E.append(f'{k["id"]}: kurang sisa di depan {-a:.2f}s buat transisi; geser "in" atau pendekkan transisi')
        if b > k['_info'][0] + .02: E.append(f'{k["id"]}: sumber habis {b - k["_info"][0]:.2f}s sebelum klip selesai')
        if k['_pre'] + k['_post'] > k['_n']: E.append(f'{k["id"]}: transisi lebih panjang dari klipnya')
        for a2, b2, n2 in pakai.get(k['src'], []):
            if min(b, b2) - max(a, a2) > .25 and not k.get('ulang'): E.append(f'{k["id"]} memakai adegan yang sama dengan {n2} ({max(a, a2):.1f}-{min(b, b2):.1f}s). Kalau sengaja, isi "ulang": true')
        pakai.setdefault(k['src'], []).append((a, b, k['id']))
    for v in T.get('overlay', []): v['src'] = J(v['src']); v['_a'] = round(v['mulai'] * fps); E += [] if os.path.exists(v['src']) else [f'overlay nggak ada {v["src"]}']
    for x in ('audio', 'lut'):
        if T.get(x): T[x] = J(T[x]); E += [] if os.path.exists(T[x]) else [f'{x} nggak ada {T[x]}']
    return T, E, t

if __name__ == '__main__':
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('timeline'); q.add_argument('--keluar', default='hasil.mp4'); q.add_argument('--dari', type=int, default=0); q.add_argument('--sampai', type=int); q.add_argument('--crf', type=int, default=16); q.add_argument('--preset', default='medium'); q.add_argument('--cek', action='store_true'); q.add_argument('--tanpa-audio', action='store_true'); o = q.parse_args()
    T, E, TOT = siapkan(o.timeline); fps, W, H = T['fps'], T['lebar'], T['tinggi']
    for k in T['klip']:
        if '_t' in k: print(f'{k["_t"] / fps:7.2f}s  {k["id"]:<12} {k["_n"]:>4}f  {k["_tr"][0]}' if '_tr' in k else k['id'])
    print(f'total {TOT} frame = {TOT / fps:.2f}s')
    if E: print('\n'.join('MASALAH ' + e for e in E)); sys.exit(1)
    if o.cek: sys.exit(0)
    a0, b0 = o.dari, min(o.sampai or TOT, TOT); K = T['klip']; tmp = tempfile.mkdtemp(); look = baca_cube(T['lut']) if T.get('lut') else None
    for i, k in enumerate(K): k['_cube'] = f'{tmp}/{i}.cube'.replace('\\', '/').replace(':', '\\:'); cube_klip(k, look, f'{tmp}/{i}.cube')
    suara = T.get('audio') and not o.tanpa_audio; cmd = ['ffmpeg', '-nostdin', '-v', 'error', '-y', '-f', 'rawvideo', '-pix_fmt', 'bgr24', '-s', f'{W}x{H}', '-r', str(fps), '-i', '-'] + (['-ss', f'{a0 / fps:.4f}', '-t', f'{(b0 - a0) / fps:.4f}', '-i', T['audio'], '-map', '0:v', '-map', '1:a', '-c:a', 'aac', '-b:a', '320k'] if suara else [])
    smt = '.sementara'.join(os.path.splitext(o.keluar))          # nama sementara: file jadi cuma muncul kalau render selesai
    out = sp.Popen(cmd + ['-vf', 'scale=out_color_matrix=bt709:out_range=tv,format=yuv420p', '-c:v', 'libx264', '-preset', o.preset, '-crf', str(o.crf), '-bf', '2', '-g', str(round(fps * 2)), '-colorspace', 'bt709', '-color_primaries', 'bt709', '-color_trc', 'bt709', '-movflags', '+faststart', smt], stdin=sp.PIPE)
    buka = {}; lapis = {}; kurang = {}
    def frame(i, n):
        k = K[i]
        if i not in buka: buka[i] = Klip(k, T, n - k['_t'])
        return buka[i].ambil()
    for n in range(a0, b0):
        i = next(j for j, k in enumerate(K) if k['_t'] <= n < k['_t'] + k['_n']); k = K[i]; kn = K[i + 1] if i + 1 < len(K) else None
        if n < k['_t'] + k['_pre'] and i: j = i - 1, i
        elif kn and n >= k['_t'] + k['_n'] - kn['_pre'] and kn['_pre']: j = i, i + 1
        else: j = (i,)
        if len(j) == 2: b = K[j[1]]; d = b['_tr'][1]; x = transisi(b['_tr'][0], frame(j[0], n), frame(j[1], n), (n - (b['_t'] - d // 2) + .5) / d)
        else: x = frame(i, n)
        for z in [z for z in buka if z < min(j)]: kurang[K[z]['id']] = buka[z].kurang; buka.pop(z).tutup()
        for v, l in enumerate(T.get('overlay', [])):
            if n < l['_a'] or lapis.get(v) == 0: continue
            if v not in lapis: lapis[v] = sp.Popen(['ffmpeg', '-nostdin', '-v', 'fatal', '-ss', f'{max(0, n - l["_a"]) / fps:.4f}', '-i', l['src'], '-vf', f'fps={fps},scale={W}:{H}:in_color_matrix=bt709,format=bgra', '-f', 'rawvideo', '-'], stdout=sp.PIPE)
            b = lapis[v].stdout.read(W * H * 4)
            if len(b) < W * H * 4: lapis[v].wait(); lapis[v] = 0; continue
            b = np.frombuffer(b, np.uint8).reshape(H, W, 4); ys = np.flatnonzero(b[..., 3].any(1))
            if len(ys): s = slice(ys[0], ys[-1] + 1); al = b[s, :, 3:].astype(f32) / 255; x = x.copy(); x[s] = (x[s] * (1 - al) + b[s, :, :3] * al + .5).astype(np.uint8)
        out.stdin.write(np.ascontiguousarray(x).tobytes())
    for z in buka: kurang[K[z]['id']] = buka[z].kurang; buka[z].tutup()
    for z in lapis.values():
        if z: z.kill()
    out.stdin.close(); r = out.wait(); shutil.rmtree(tmp, ignore_errors=True); r or os.replace(smt, o.keluar); m = {a: b for a, b in kurang.items() if b > 1}; print('selesai', o.keluar, b0 - a0, 'frame, kode', r, f'| FRAME BEKU di ujung: {m}' if m else ''); sys.exit(r)
