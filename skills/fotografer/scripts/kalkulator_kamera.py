#!/usr/bin/env python3
"""Hitungan lapangan untuk foto dan video.
python kalkulator_kamera.py dof     --lensa 85 --f 1.8 --jarak 2.5 [--sensor ff]
python kalkulator_kamera.py bidang  --lensa 35 --jarak 4              seberapa lebar yang masuk frame
python kalkulator_kamera.py beku    --kecepatan 8 --jarak 10 --lensa 200    shutter untuk membekukan gerak (m/dtk)
python kalkulator_kamera.py nd      --shutter 1/2000 --tujuan 1/50    filter ND yang dibutuhkan
python kalkulator_kamera.py flash   --gn 60 --jarak 3 [--iso 100] [--daya 1/4]
python kalkulator_kamera.py bintang --lensa 20 --f 1.8                shutter terlama sebelum bintang jadi garis
python kalkulator_kamera.py media   --mbps 100 --menit 180 --kamera 2
Sensor: mf, ff, apsc, apsc-canon, mft, 1inci"""
import argparse, math
SENSOR = {'mf': (43.8, 32.9, .038), 'ff': (36, 24, .030), 'apsc': (23.5, 15.6, .020), 'apsc-canon': (22.3, 14.9, .019), 'mft': (17.3, 13, .015), '1inci': (13.2, 8.8, .011)}


def pecah(t):
    a, _, b = str(t).partition('/')
    return float(a) / float(b or 1)


def shutter(s):
    return f'{s:.1f} dtk' if s >= .5 else f'1/{round(1 / s)}'


def dof(lensa, f, jarak, coc):
    """jarak dalam meter; hasil (dekat, jauh, hiperfokal) dalam meter"""
    s = jarak * 1000
    h = lensa ** 2 / (f * coc) + lensa
    dekat = s * (h - lensa) / (h + s - 2 * lensa)
    jauh = s * (h - lensa) / (h - s) if s < h else math.inf
    return dekat / 1000, jauh / 1000, h / 1000


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('hitung', choices='dof bidang beku nd flash bintang media'.split())
    for n in 'lensa f jarak kecepatan gn mbps menit'.split():
        q.add_argument('--' + n, type=float)
    q.add_argument('--sensor', choices=SENSOR, default='ff')
    q.add_argument('--mp', type=float, default=24, help='megapiksel')
    q.add_argument('--iso', type=float, default=100)
    q.add_argument('--daya', default='1/1')
    q.add_argument('--shutter')
    q.add_argument('--tujuan')
    q.add_argument('--kamera', type=int, default=1)
    o = q.parse_args()
    w, h, coc = SENSOR[o.sensor]
    pitch = w / math.sqrt(o.mp * 1e6 * w / h)                     # mm per piksel
    butuh = {'dof': 'lensa f jarak', 'bidang': 'lensa jarak', 'beku': 'kecepatan jarak lensa', 'nd': 'shutter tujuan', 'flash': 'gn jarak', 'bintang': 'lensa f', 'media': 'mbps menit'}[o.hitung].split()
    kurang = [b for b in butuh if getattr(o, b) is None]
    if kurang:
        q.error(f'{o.hitung} butuh ' + ', '.join('--' + k for k in kurang))
    if o.hitung == 'dof':
        a, b, hf = dof(o.lensa, o.f, o.jarak, coc)
        total = 'sampai tak hingga' if b == math.inf else f'tebal {(b - a) * 100:.0f} cm'
        print(f'tajam dari {a:.2f} m sampai {"tak hingga" if b == math.inf else f"{b:.2f} m"} ({total})\nhiperfokal {hf:.1f} m: fokus di situ, tajam dari {hf / 2:.1f} m sampai tak hingga')
        print('Ini standar cetak biasa. Untuk dilihat 100% atau dicetak besar, anggap setengahnya.')
    elif o.hitung == 'bidang':
        print(f'{o.jarak * w / o.lensa:.2f} x {o.jarak * h / o.lensa:.2f} m (posisi mendatar) | sudut mendatar {2 * math.degrees(math.atan(w / 2 / o.lensa)):.0f} derajat | setara {o.lensa * 36 / w:.0f} mm full frame')
    elif o.hitung == 'beku':
        for nama, px in (('tajam di 100%', 2), ('tajam di layar/cetak biasa', 6)):
            print(f'{nama}: {shutter(px * pitch * o.jarak / (o.lensa * o.kecepatan))} atau lebih cepat')
        print('Itu batas teori: gerak melintang penuh, kamera diam. Kalau kamera mengikuti subjek atau subjeknya mendekat,\n2 sampai 3 stop lebih lambat biasanya cukup. Olahraga umumnya 1/1000 sampai 1/2000. Cek satu foto di 100%.')
    elif o.hitung == 'nd':
        stop = math.log2(pecah(o.tujuan) / pecah(o.shutter))
        print('tidak perlu ND, malah kurang cahaya' if stop <= 0 else f'{stop:.1f} stop = ND{2 ** round(stop)} (tertulis juga ND {round(stop) * .3:.1f})')
    elif o.hitung == 'flash':
        print(f'f/{o.gn * math.sqrt(o.iso / 100 * pecah(o.daya)) / o.jarak:.1f} (flash langsung). Softbox/payung memakan 1 sampai 2 stop, pantul plafon 2 sampai 3 stop.')
    elif o.hitung == 'bintang':
        print(f'{(35 * o.f + 30 * pitch * 1000) / o.lensa:.1f} dtk (rumus NPF) | {500 / (o.lensa * 36 / w):.0f} dtk (aturan 500, lebih longgar)')
    else:
        gb = o.mbps * o.menit * 60 * o.kamera / 8000
        print(f'{gb:.0f} GB rekaman | siapkan {gb * 1.3:.0f} GB kartu | {gb * 1.3 * 2:.0f} GB untuk dua salinan')


if __name__ == '__main__':
    main()
