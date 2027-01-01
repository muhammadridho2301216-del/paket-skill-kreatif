#!/usr/bin/env python3
"""Shot list + jadwal dari rencana.json -> halaman siap cetak (HTML) dan CSV. Jam dihitung otomatis, yang mustahil ditandai.
python shotlist.py rencana.json --keluar rencana        contoh: assets/rencana.contoh.json
Urutan di JSON = urutan pengambilan, bukan urutan cerita. Isi "adegan" untuk urutan cerita."""
import argparse, csv, datetime as dt, html, json, os, sys
KOLOM = [('jam', 'Jam'), ('no', 'No'), ('adegan', 'Adegan'), ('ukuran', 'Ukuran'), ('isi', 'Isi gambar'), ('gerak', 'Gerak'), ('lensa', 'Lensa'), ('suara', 'Suara'), ('catatan', 'Catatan')]


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('rencana')
    q.add_argument('--keluar', default='rencana')
    o = q.parse_args()
    R = json.load(open(o.rencana, encoding='utf-8'))
    jam = lambda s: dt.datetime.combine(dt.date.today(), dt.time.fromisoformat(s))
    t, akhir = jam(R['mulai']), jam(R['selesai'])
    B, E, lok, no = [], [], None, 0
    for s in R['shot']:
        if s.get('jeda'):
            B.append(dict(jam=f'{t:%H:%M}', jeda=f'{s["jeda"]} ({s["menit"]} menit)'))
            t += dt.timedelta(minutes=s['menit'])
            continue
        no += 1
        if s.get('lokasi', lok) != lok:
            if lok is not None:
                pindah = s.get('pindah', R.get('pindah', 20))
                B.append(dict(jam=f'{t:%H:%M}', jeda=f'Pindah ke {s["lokasi"]} ({pindah} menit)'))
                t += dt.timedelta(minutes=pindah)
            else:
                B.append(dict(jam=f'{t:%H:%M}', jeda=f'Lokasi: {s["lokasi"]}'))
            lok = s['lokasi']
        nama = f'shot {no} ({s.get("isi", "")[:40]})'
        E += [f'{nama}: kolom "{k}" kosong' for k in ('adegan', 'ukuran', 'isi') if not s.get(k)]
        selesai = t + dt.timedelta(minutes=s.get('siap', 5) + s.get('rekam', 5))
        if s.get('harus'):
            a, b = (jam(x) for x in s['harus'].split('-'))
            if t + dt.timedelta(minutes=s.get('siap', 5)) < a or selesai > b:
                E.append(f'{nama}: terjadwal {t:%H:%M}-{selesai:%H:%M}, padahal harus {s["harus"]}')
        B.append({**s, 'no': no, 'jam': f'{t:%H:%M}'})
        t = selesai
    if t > akhir:
        E.append(f'jadwal lewat {round((t - akhir).total_seconds() / 60)} menit dari jam selesai {R["selesai"]}')
    with open(o.keluar + '.csv', 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.DictWriter(f, [k for k, _ in KOLOM], extrasaction='ignore')
        w.writeheader()
        w.writerows({**b, 'isi': b.get('jeda', b.get('isi'))} for b in B)
    e = lambda v: html.escape(str(v if v is not None else ''))
    baris = ''.join(f'<tr class="jeda"><td>{b["jam"]}</td><td colspan="8">{e(b["jeda"])}</td></tr>' if 'jeda' in b else '<tr>' + ''.join(f'<td>{e(b.get(k))}</td>' for k, _ in KOLOM) + '</tr>' for b in B)
    info = ''.join(f'<p><b>{e(k)}</b> {e(", ".join(v) if isinstance(v, list) else v)}</p>' for k, v in R.get('info', {}).items())
    open(o.keluar + '.html', 'w', encoding='utf-8').write(f'''<!doctype html><html lang="id"><meta charset="utf-8"><title>{e(R["judul"])}</title><style>
@page{{size:A4 landscape;margin:12mm}}body{{font:13px/1.4 system-ui,sans-serif;color:#1b1b1b;margin:24px}}h1{{font-size:26px;margin:0 0 4px}}.info{{columns:3;margin:12px 0 18px}}.info p{{margin:0 0 5px;break-inside:avoid}}
table{{border-collapse:collapse;width:100%}}th{{text-align:left;border-bottom:2px solid #1b1b1b;padding:5px 7px}}td{{border-bottom:1px solid #ccc;padding:6px 7px;vertical-align:top}}tr{{break-inside:avoid}}.jeda td{{background:#eee;font-weight:600}}td:first-child{{white-space:nowrap;font-variant-numeric:tabular-nums}}</style>
<h1>{e(R["judul"])}</h1><div>{e(R.get("tanggal", ""))}, {R["mulai"]} sampai {R["selesai"]}. {no} shot, perkiraan selesai {t:%H:%M}</div><div class="info">{info}</div>
<table><thead><tr>{"".join(f"<th>{n}</th>" for _, n in KOLOM)}</tr></thead><tbody>{baris}</tbody></table></html>''')
    print(f'{no} shot, selesai {t:%H:%M} (batas {R["selesai"]}) -> {o.keluar}.html, {o.keluar}.csv')
    print('\n'.join('MASALAH ' + x for x in E))
    sys.exit(bool(E))


if __name__ == '__main__':
    main()
