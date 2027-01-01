#!/usr/bin/env python3
"""Periksa dan rapikan subtitle .srt, lalu (opsional) tempel ke video.
python subtitle.py teks.srt                                  periksa: kecepatan baca, tumpang tindih, baris kepanjangan
python subtitle.py teks.srt --video v.mp4 --keluar jadi.mp4 [--font "Inter"] [--posisi .14] [--kotak]
Butuh ffmpeg dengan libass. Video tegak otomatis memakai baris lebih pendek dan posisi lebih tinggi."""
import argparse, json, os, re, subprocess as sp, sys, tempfile


def baca(p):
    R = []
    d = lambda s: sum(float(v) * k for v, k in zip(s.replace(',', '.').split(':'), (3600, 60, 1)))
    for b in re.split(r'\n\s*\n', open(p, encoding='utf-8-sig').read().replace('\r', '').strip()):
        L = b.split('\n')
        i = next((i for i, l in enumerate(L) if '-->' in l), None)
        if i is not None:
            a, c = L[i].split('-->')
            R.append([d(a.strip()), d(c.split()[0]), ' '.join(re.sub(r'<[^>]+>', '', ' '.join(L[i + 1:])).split())])
    return R


def bungkus(t, maks):
    """maksimal dua baris, sepanjang mungkin seimbang"""
    if len(t) <= maks:
        return [t]
    k = t.split()
    P = [(' '.join(k[:i]), ' '.join(k[i:])) for i in range(1, len(k))]
    return list(min(P, key=lambda p: max(map(len, p)) + (3 if p[0].split()[-1].lower() in ('di', 'ke', 'dan', 'yang', 'dari', 'the', 'a', 'of') else 0))) if P else [t]


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('srt')
    q.add_argument('--video')
    q.add_argument('--keluar', default='bersubtitle.mp4')
    q.add_argument('--font', default='Arial')
    q.add_argument('--posisi', type=float, help='jarak dari bawah, pecahan tinggi')
    q.add_argument('--ukuran', type=float, help='pecahan sisi pendek, bawaan .05')
    q.add_argument('--kotak', action='store_true', help='latar gelap di belakang teks')
    q.add_argument('--maks', type=int, help='huruf per baris')
    o = q.parse_args()
    W, H = 1920, 1080
    if o.video:
        W, H = json.loads(sp.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height', '-of', 'json', o.video], capture_output=True, text=True).stdout)['streams'][0].values()
    tegak = H > W
    maks = o.maks or (26 if tegak else 42)
    R, E = baca(o.srt), []
    for i, (a, b, t) in enumerate(R):
        n = f'{i + 1} ({a:.1f}s "{t[:24]}")'
        if b <= a:
            E.append(f'{n}: waktu terbalik')
            continue
        if len(t) / (b - a) > 20:
            E.append(f'{n}: {len(t) / (b - a):.0f} huruf/detik, terlalu cepat dibaca (maks sekitar 17-20)')
        if b - a < .7:
            E.append(f'{n}: cuma tampil {b - a:.2f}s')
        if max(map(len, bungkus(t, maks))) > maks:
            E.append(f'{n}: kepanjangan untuk dua baris, pecah jadi dua subtitle')
        if i and a < R[i - 1][1] - .001:
            E.append(f'{n}: menumpuk dengan sebelumnya')
    print(f'{len(R)} subtitle, {len(E)} catatan')
    print('\n'.join('  ' + e for e in E))
    if not o.video:
        sys.exit(bool(E))
    u = round(min(W, H) * (o.ukuran or .05))
    v = round(H * (o.posisi if o.posisi is not None else .2 if tegak else .07))
    w = lambda s: f'{int(s // 3600)}:{int(s % 3600 // 60):02d}:{s % 60:05.2f}'
    gaya = f'Style: a,{o.font},{u},&H00FFFFFF,&H00FFFFFF,&H{"60" if o.kotak else "40"}101010,&H80000000,-1,0,0,0,100,100,0,0,{3 if o.kotak else 1},{u * (.28 if o.kotak else .055):.1f},{0 if o.kotak else u * .03:.1f},2,{round(W * .06)},{round(W * .06)},{v},1'
    isi = '\n'.join(f'Dialogue: 0,{w(a)},{w(b)},a,,0,0,0,,' + r'\N'.join(bungkus(t, maks)).replace('{', '(').replace('}', ')') for a, b, t in R if b > a)
    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, 's.ass'), 'w', encoding='utf-8').write(f'[Script Info]\nScriptType: v4.00+\nPlayResX: {W}\nPlayResY: {H}\nWrapStyle: 2\nScaledBorderAndShadow: yes\nYCbCr Matrix: TV.709\n\n[V4+ Styles]\nFormat: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding\n{gaya}\n\n[Events]\nFormat: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text\n{isi}\n')
        smt = os.path.abspath('.sementara'.join(os.path.splitext(o.keluar)))
        r = sp.run(['ffmpeg', '-nostdin', '-v', 'error', '-y', '-i', os.path.abspath(o.video), '-vf', 'ass=s.ass,format=yuv420p', '-c:v', 'libx264', '-crf', '17', '-preset', 'medium', '-c:a', 'copy', '-movflags', '+faststart', smt], cwd=tmp).returncode
    if r:
        sys.exit(r)
    os.replace(smt, o.keluar)
    print(o.keluar, '| cocokkan ejaan nama dan istilah dengan orangnya')


if __name__ == '__main__':
    main()
