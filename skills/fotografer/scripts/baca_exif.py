#!/usr/bin/env python3
"""Baca setelan kamera dari satu folder foto: kebiasaan memotret dan foto yang setelannya berisiko.
python baca_exif.py folder/ [--keluar exif.csv]      JPG/TIFF; RAW tidak dibaca"""
import argparse, collections, csv, pathlib
from PIL import Image


def baca(p):
    with Image.open(p) as im:
        e = im.getexif()
        d = {**e, **e.get_ifd(0x8769)}
    a = lambda k: float(d[k]) if d.get(k) not in (None, '') else None
    iso = d.get(34855)
    return dict(foto=p.name, kamera=str(d.get(272, '')).strip('\0 '), lensa=str(d.get(42036, '')).strip('\0 '), shutter=a(33434), f=a(33437), iso=int(iso[0] if isinstance(iso, tuple) else iso) if iso else None, mm=a(37386), mm_ff=a(41989), flash=bool(int(d.get(37385) or 0) & 1))


def risiko(r):
    c = []
    mm = r['mm_ff'] or r['mm']
    if r['shutter'] and mm and not r['flash'] and r['shutter'] > 1 / mm * 1.05:
        c.append('shutter lebih lambat dari 1/panjang lensa')
    if r['shutter'] and not r['flash'] and r['shutter'] > 1 / 100:
        c.append('orang bergerak bisa blur')
    if r['iso'] and r['iso'] >= 6400:
        c.append('ISO tinggi')
    return c


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('folder')
    q.add_argument('--keluar', default='exif.csv')
    o = q.parse_args()
    R = [baca(p) for p in sorted(pathlib.Path(o.folder).rglob('*')) if p.suffix.lower() in ('.jpg', '.jpeg', '.tif', '.tiff')]
    isi = [r for r in R if r['shutter'] or r['iso']]
    print(f'{len(R)} foto, {len(isi)} punya data kamera')
    if not isi:
        return print('EXIF kosong: biasanya terhapus saat ekspor atau dikirim lewat chat. Minta file aslinya.')
    for k, n in (('kamera', 'kamera'), ('lensa', 'lensa'), ('mm', 'panjang lensa'), ('f', 'bukaan'), ('iso', 'ISO')):
        c = collections.Counter(r[k] for r in isi if r[k])
        if c:
            print(f'{n}: ' + ', '.join(f'{v:g} ({j})' if isinstance(v, (int, float)) else f'{v} ({j})' for v, j in c.most_common(5)))
    with open(o.keluar, 'w', newline='', encoding='utf-8') as f:
        w = csv.DictWriter(f, [*isi[0], 'catatan'])
        w.writeheader()
        for r in isi:
            w.writerow({**r, 'shutter': '' if not r['shutter'] else f'{r["shutter"]:g}' if r['shutter'] >= .5 else f'1/{round(1 / r["shutter"])}', 'catatan': '; '.join(risiko(r))})
    n = collections.Counter(c for r in isi for c in risiko(r))
    print('berisiko: ' + (', '.join(f'{a} ({b})' for a, b in n.items()) or 'tidak ada') + f' -> {o.keluar}\nIni dugaan dari angka. Cek fotonya di 100% sebelum menyimpulkan.')


if __name__ == '__main__':
    main()
