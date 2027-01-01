#!/usr/bin/env python3
"""Ganti sebagian video tanpa render ulang semuanya.
python sambung.py lama.mp4 --keyframe                                 daftar titik potong yang boleh
python sambung.py lama.mp4 --baru bagian.mp4 --dari 700 --sampai 800 [--audio mix.wav] --keluar baru.mp4
'bagian.mp4' harus hasil render frame [dari, sampai) dengan pengaturan encoder yang sama. Tanpa --sampai = ganti sampai habis."""
import argparse, os, subprocess as sp, sys, tempfile
q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('lama'); q.add_argument('--baru'); q.add_argument('--dari', type=int, default=0); q.add_argument('--sampai', type=int); q.add_argument('--audio'); q.add_argument('--keluar', default='baru.mp4'); q.add_argument('--keyframe', action='store_true'); o = q.parse_args()
def pr(p, *a): return sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', *a, '-of', 'csv=p=0', p], capture_output=True, text=True).stdout.split()
n, d = map(int, pr(o.lama, '-show_entries', 'stream=r_frame_rate')[0].strip(',').split('/')); fps = n / d; K = [round(float(l.split(',')[0]) * fps) for l in pr(o.lama, '-show_entries', 'packet=pts_time,flags') if ',K' in l]; jml = lambda p: int(pr(p, '-count_packets', '-show_entries', 'stream=nb_read_packets')[0].strip(',')); N = jml(o.lama)
if o.keyframe or not o.baru: print('frame keyframe:', K, '| total', N); sys.exit()
ujung = o.sampai or N
for nm, k in (('--dari', o.dari), ('--sampai', ujung)):
    if k not in K and k != N: sys.exit(f'{nm} {k} bukan keyframe. Terdekat: {sorted(K, key=lambda x: abs(x - k))[:4]}')
par = lambda p: pr(p, '-show_entries', 'stream=codec_name,profile,width,height,pix_fmt,r_frame_rate')
if par(o.lama) != par(o.baru): sys.exit(f'format beda: {par(o.lama)} vs {par(o.baru)}')
nb = jml(o.baru); ff = lambda *a: sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', *a], check=True); ts = ['-video_track_timescale', str(n)]        # basis waktu semua bagian harus sama, kalau beda kecepatannya kacau
if o.sampai and nb != ujung - o.dari: sys.exit(f'bagian baru {nb} frame, harusnya {ujung - o.dari}')
with tempfile.TemporaryDirectory() as t:
    B = []; j = lambda x: os.path.join(t, x)
    if o.dari: ff('-i', o.lama, '-an', '-c', 'copy', '-frames:v', str(o.dari), *ts, j('a.mp4')); B.append('a.mp4')
    ff('-i', o.baru, '-an', '-c', 'copy', *ts, j('b.mp4')); B.append('b.mp4')
    if ujung < N: ff('-ss', f'{ujung / fps + .001:.4f}', '-i', o.lama, '-an', '-c', 'copy', *ts, '-avoid_negative_ts', 'make_zero', j('c.mp4')); B.append('c.mp4')
    open(j('d.txt'), 'w').writelines(f"file '{j(b)}'\n".replace('\\', '/') for b in B); src = o.audio or o.lama
    ff('-f', 'concat', '-safe', '0', '-i', j('d.txt'), '-i', src, '-map', '0:v', '-map', '1:a?', '-c:v', 'copy', *(['-c:a', 'aac', '-b:a', '320k'] if o.audio else ['-c:a', 'copy']), *ts, '-movflags', '+faststart', o.keluar)
h, mau = jml(o.keluar), o.dari + nb + (N - ujung); print(o.keluar, h, 'frame, harusnya', mau, 'OK' if h == mau else 'SALAH'); print(f'lanjut: python cek_video.py {o.keluar} --frame {mau} --lama {o.lama} --ubah {o.dari}:{max(ujung, o.dari + nb)}'); sys.exit(h != mau)
