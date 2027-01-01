#!/usr/bin/env python3
"""Diagram cahaya tampak atas dari setup.json, sekalian menghitung beda terang antar lampu.
python diagram_cahaya.py setup.json --keluar diagram.png        contoh: assets/setup.contoh.json
sudut: 0 = dari arah kamera, 90 = kanan kamera, -90 = kiri, 180 = dari belakang subjek. jarak dalam meter."""
import argparse, json, math
from PIL import Image, ImageDraw, ImageFont
WARNA = {'utama': '#e0592a', 'isi': '#3d7ea6', 'rambut': '#8a5cb0', 'latar': '#5c8a4a', 'lain': '#555555'}


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('setup')
    q.add_argument('--keluar', default='diagram.png')
    o = q.parse_args()
    S = json.load(open(o.setup, encoding='utf-8'))
    L = S['lampu']
    W, H, cx, cy = 1600, 1560, 800, 700
    sk = 400 / max([l['jarak'] for l in L] + [S.get('kamera', {}).get('jarak', 2)])
    im = Image.new('RGB', (W, H), '#fbfaf7')
    d = ImageDraw.Draw(im)
    fn = lambda u: ImageFont.load_default(u)
    titik = lambda s, j: (cx + math.sin(math.radians(s)) * j * sk, cy + math.cos(math.radians(s)) * j * sk)
    d.text((60, 44), S.get('judul', 'Setup cahaya'), fill='#1d1d1d', font=fn(46))
    d.line((cx - 420, 176, cx + 420, 176), fill='#9a948a', width=10)
    d.text((cx + 436, 160), 'latar', fill='#77716a', font=fn(26))
    for l in L:                                                   # berkas cahaya dulu, supaya di bawah ikon
        x, y = titik(l['sudut'], l['jarak'])
        k = WARNA.get(l.get('peran'), WARNA['lain'])
        r, g, b = (int(k[i:i + 2], 16) for i in (1, 3, 5))
        lap = Image.new('RGBA', im.size, (0, 0, 0, 0))
        u = 75 if l.get('keras') else 130
        tx, ty = (x, 176) if l.get('peran') == 'latar' else (cx, cy)
        s = math.atan2(ty - y, tx - x)
        ImageDraw.Draw(lap).polygon([(x, y), (tx + math.cos(s + 1.57) * u, ty + math.sin(s + 1.57) * u), (tx + math.cos(s - 1.57) * u, ty + math.sin(s - 1.57) * u)], fill=(r, g, b, 46))
        im.paste(lap, (0, 0), lap)
    d = ImageDraw.Draw(im)
    d.ellipse((cx - 62, cy - 32, cx + 62, cy + 32), fill='#39352f')
    d.ellipse((cx - 30, cy - 30, cx + 30, cy + 30), fill='#d9b38c', outline='#39352f', width=4)
    d.polygon([(cx - 9, cy + 28), (cx + 9, cy + 28), (cx, cy + 46)], fill='#39352f')
    km = S.get('kamera', {})
    kx, ky = titik(km.get('sudut', 0), km.get('jarak', 2))
    d.rounded_rectangle((kx - 44, ky - 22, kx + 44, ky + 34), 8, fill='#1d1d1d')
    d.rectangle((kx - 16, ky - 42, kx + 16, ky - 20), fill='#1d1d1d')
    d.text((kx + 58, ky - 12), ' '.join(str(v) for v in ('kamera', km.get('lensa', ''))).strip(), fill='#1d1d1d', font=fn(26))
    ref = next((l for l in L if l.get('peran') == 'utama'), L[0])
    teks = []
    for i, l in enumerate(L, 1):
        x, y = titik(l['sudut'], l['jarak'])
        k = WARNA.get(l.get('peran'), WARNA['lain'])
        d.ellipse((x - 34, y - 34, x + 34, y + 34), fill=k)
        d.text((x, y), str(i), fill='white', font=fn(34), anchor='mm')
        b = f'{i}. {l.get("nama", l.get("peran", "lampu"))}: {l["sudut"]:g} derajat, {l["jarak"]:g} m'
        if l.get('tinggi') is not None:
            b += f', tinggi {l["tinggi"]:g} m'
        if 'daya' in l and 'daya' in ref:
            e = lambda z: z['daya'] * z.get('sisa', 1) / z['jarak'] ** 2
            st = math.log2(e(l) / e(ref))
            b += ', acuan' if l is ref else f', {st:+.1f} stop dari utama'
        teks.append((b + (f' ({l["catatan"]})' if l.get('catatan') else ''), k))
    for i, (b, k) in enumerate(teks):
        d.text((60, 1290 + i * 44), b, fill=k, font=fn(29))
        print(b)
    im.save(o.keluar)
    print('lihat', o.keluar, '| beda stop = perkiraan dari daya dan jarak; pastikan dengan light meter atau foto tes')


if __name__ == '__main__':
    main()
