#!/usr/bin/env python3
"""Ubah rasio video (16:9 ke 9:16, 4:5, 1:1, atau sebaliknya) tanpa menarik gambar.
python ubah_rasio.py video.mp4 --ke 9:16 --pusat "0:.5, 4:.5, 5.2:.72" --keluar tegak.mp4     bingkai mengikuti subjek
python ubah_rasio.py video.mp4 --ke 9:16 --mode latar --keluar tegak.mp4                       gambar utuh, latar buram
--pusat = detik:posisi (0 kiri/atas, 1 kanan/bawah); di antara titik bergerak halus. Di potongan, tulis dua titik berdempetan."""
import argparse, json, os, subprocess as sp, sys


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('video')
    q.add_argument('--ke', default='9:16')
    q.add_argument('--mode', choices=['potong', 'latar'], default='potong')
    q.add_argument('--pusat', default='0:.5')
    q.add_argument('--sisi', type=int, default=1080, help='panjang sisi pendek hasil')
    q.add_argument('--keluar', default='ubah.mp4')
    q.add_argument('--crf', type=int, default=17)
    o = q.parse_args()
    j = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height:stream_side_data=rotation', '-of', 'json', o.video], capture_output=True, text=True).stdout)['streams'][0]
    w, h = j['width'], j['height']
    if any(abs(int(s.get('rotation', 0))) % 180 == 90 for s in j.get('side_data_list', [])):
        w, h = h, w
    a, b = (float(v) for v in o.ke.split(':'))
    genap = lambda v: round(v / 2) * 2
    W, H = (o.sisi, genap(o.sisi * b / a)) if a <= b else (genap(o.sisi * a / b), o.sisi)
    datar = w / h > a / b                                         # sumber lebih lebar: geser mendatar
    cw, ch = (min(w, genap(h * a / b)), h) if datar else (w, min(h, genap(w * b / a)))
    if o.mode == 'latar':
        vf = f'split[x][y];[x]scale={W // 4}:{H // 4}:force_original_aspect_ratio=increase,crop={W // 4}:{H // 4},gblur=sigma=14,eq=brightness=-.08,scale={W}:{H}[l];[y]scale={W}:{H}:force_original_aspect_ratio=decrease:flags=lanczos[g];[l][g]overlay=(W-w)/2:(H-h)/2'
    else:
        K = sorted((float(t), min(1., max(0., float(p)))) for t, p in (z.split(':') for z in o.pusat.split(',')))
        e = f'{K[-1][1]}'
        for (t0, p0), (t1, p1) in reversed(list(zip(K, K[1:]))):
            u = f'((t-{t0})/{max(t1 - t0, 1e-3)})'
            e = f'if(lt(t,{t1}),{p0}+({p1 - p0})*{u}*{u}*(3-2*{u}),{e})'
        e = f'if(lt(t,{K[0][0]}),{K[0][1]},{e})'
        n, c = ('iw', cw) if datar else ('ih', ch)
        g = f"'max(0,min({n}-{c},({e})*{n}-{c}/2))'"
        vf = f'crop={cw}:{ch}:' + (f'{g}:0' if datar else f'0:{g}') + f',scale={W}:{H}:flags=lanczos'
        if W / cw > 1.25:
            print(f'PERINGATAN gambar dibesarkan {W / cw:.1f}x, jadi lembut. Sumber 4K lebih aman, atau pakai --mode latar')
    smt = '.sementara'.join(os.path.splitext(o.keluar))
    r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', o.video, '-vf', vf + ',format=yuv420p', '-c:v', 'libx264', '-preset', 'medium', '-crf', str(o.crf), '-c:a', 'copy', '-movflags', '+faststart', smt]).returncode
    if r:
        sys.exit(r)
    os.replace(smt, o.keluar)
    print(f'{o.keluar} {W}x{H}. Tonton: kepala, tangan, dan teks di pinggir jangan terpotong.')


if __name__ == '__main__':
    main()
