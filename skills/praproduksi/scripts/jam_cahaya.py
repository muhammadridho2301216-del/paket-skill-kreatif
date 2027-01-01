#!/usr/bin/env python3
"""Jam matahari untuk jadwal syuting/foto: terbit, terbenam, golden hour, blue hour, arah dan tinggi matahari. Tanpa internet.
python jam_cahaya.py --lat -7.98 --lon 112.63 --tanggal 2027-06-15 --utc 7
Selatan dan barat bernilai minus. Gunung atau gedung membuat matahari hilang lebih cepat dari jam ini."""
import argparse, datetime as dt, math


def matahari(t):
    """waktu UTC -> deklinasi (derajat) dan persamaan waktu (menit), rumus NOAA"""
    jd = t.timestamp() / 86400 + 2440587.5
    T = (jd - 2451545) / 36525
    L = (280.46646 + T * (36000.76983 + T * .0003032)) % 360
    M = math.radians(357.52911 + T * (35999.05029 - .0001537 * T))
    e = .016708634 - T * (.000042037 + .0000001267 * T)
    C = math.sin(M) * (1.914602 - T * (.004817 + .000014 * T)) + math.sin(2 * M) * (.019993 - .000101 * T) + math.sin(3 * M) * .000289
    om = math.radians(125.04 - 1934.136 * T)
    lam = math.radians(L + C - .00569 - .00478 * math.sin(om))
    ob = math.radians(23 + (26 + (21.448 - T * (46.815 + T * (.00059 - T * .001813))) / 60) / 60 + .00256 * math.cos(om))
    y = math.tan(ob / 2) ** 2
    l = math.radians(L)
    eot = 4 * math.degrees(y * math.sin(2 * l) - 2 * e * math.sin(M) + 4 * e * y * math.sin(M) * math.cos(2 * l) - .5 * y * y * math.sin(4 * l) - 1.25 * e * e * math.sin(2 * M))
    return math.degrees(math.asin(math.sin(ob) * math.sin(lam))), eot


def posisi(t, lat, lon):
    d, eot = matahari(t)
    menit = t.hour * 60 + t.minute + t.second / 60 + eot + 4 * lon
    ha, d, p = math.radians(menit / 4 - 180), math.radians(d), math.radians(lat)
    z = math.sin(p) * math.sin(d) + math.cos(p) * math.cos(d) * math.cos(ha)
    az = math.degrees(math.atan2(math.sin(ha), math.cos(ha) * math.sin(p) - math.tan(d) * math.cos(p))) + 180
    return math.degrees(math.asin(z)), az % 360


def saat(hari, lat, lon, tinggi, pagi, zona):
    """waktu lokal saat matahari di ketinggian tertentu, None kalau tidak pernah terjadi"""
    t = dt.datetime.combine(hari, dt.time(6 if pagi else 18), zona).astimezone(dt.timezone.utc)
    for _ in range(4):
        d, eot = matahari(t)
        p, d = math.radians(lat), math.radians(d)
        c = (math.sin(math.radians(tinggi)) - math.sin(p) * math.sin(d)) / (math.cos(p) * math.cos(d))
        if abs(c) > 1:
            return None
        h = math.degrees(math.acos(c)) * (-1 if pagi else 1)
        menit = 720 + 4 * (h - lon) - eot + zona.utcoffset(None).total_seconds() / 60
        t = (dt.datetime.combine(hari, dt.time(0), zona) + dt.timedelta(minutes=menit % 1440)).astimezone(dt.timezone.utc)
    return t.astimezone(zona)


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('--lat', type=float, required=True)
    q.add_argument('--lon', type=float, required=True)
    q.add_argument('--tanggal', type=dt.date.fromisoformat, default=dt.date.today())
    q.add_argument('--utc', type=float, required=True, help='WIB 7, WITA 8, WIT 9')
    o = q.parse_args()
    zona = dt.timezone(dt.timedelta(hours=o.utc))
    j = lambda a, pagi: (lambda t: t.strftime('%H:%M') if t else '--:--')(saat(o.tanggal, o.lat, o.lon, a, pagi, zona))
    print(f'{o.tanggal} di {o.lat}, {o.lon} (UTC{o.utc:+g})')
    print(f'pagi : blue hour {j(-6, 1)}-{j(-4, 1)} | golden {j(-4, 1)}-{j(6, 1)} | terbit {j(-.833, 1)}')
    print(f'sore : golden {j(6, 0)}-{j(-4, 0)} | terbenam {j(-.833, 0)} | blue hour {j(-4, 0)}-{j(-6, 0)}')
    print('\njam    tinggi  arah   panjang bayangan (x tinggi benda)')
    for h in range(5, 20):
        a, z = posisi(dt.datetime.combine(o.tanggal, dt.time(h), zona).astimezone(dt.timezone.utc), o.lat, o.lon)
        if a > 0:
            print(f'{h:02d}:00  {a:5.0f}  {z:5.0f} {["U", "TL", "T", "TG", "S", "BD", "B", "BL"][round(z / 45) % 8]:<3} {1 / math.tan(math.radians(a)):6.1f}' + ('   cahaya dari atas, mata jadi gelap' if a > 65 else ''))


if __name__ == '__main__':
    main()
