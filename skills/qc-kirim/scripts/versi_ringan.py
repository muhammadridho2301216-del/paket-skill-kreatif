#!/usr/bin/env python3
"""Versi ringan buat WhatsApp/preview.  python versi_ringan.py hasil.mp4 [--mb 60]   (tanpa --mb: kualitas tetap)"""
import argparse, os, subprocess as sp
q = argparse.ArgumentParser(description=__doc__); q.add_argument('video'); q.add_argument('--mb', type=float); q.add_argument('--keluar'); o = q.parse_args(); f = o.keluar or os.path.splitext(o.video)[0] + '-ringan.mp4'; assert os.path.abspath(f) != os.path.abspath(o.video); d = float(sp.run(['ffprobe', '-v', 'error', '-show_entries', 'format=duration', '-of', 'csv=p=0', o.video], capture_output=True, text=True).stdout)
m = min(6000, (o.mb * 8000 / d - 192) * .95) if o.mb else 6000; assert m > 300, 'target ukuran terlalu kecil buat durasi ini'; t = f + '.sementara.mp4'          # tulis ke nama sementara dulu, biar nggak ada yang ngirim file setengah jadi
sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', o.video, '-c:v', 'libx264', '-preset', 'veryfast', '-crf', '24', '-maxrate', f'{m:.0f}k', '-bufsize', f'{2 * m:.0f}k', '-pix_fmt', 'yuv420p', '-c:a', 'aac', '-b:a', '192k', '-movflags', '+faststart', t], check=True); os.replace(t, f); print(f, f'{os.path.getsize(f) / 1e6:.0f} MB')
