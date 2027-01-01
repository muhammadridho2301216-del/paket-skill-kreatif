#!/usr/bin/env python3
"""Salin kartu memori ke satu atau beberapa tujuan, lalu buktikan isinya sama (SHA-256). Sumber tidak pernah diubah atau dihapus.
python salin_aman.py /media/KARTU_A  /disk1/acara/kartuA  /disk2/acara/kartuA
Bisa dilanjutkan kalau terputus. File tujuan yang isinya beda tidak ditimpa, hanya dilaporkan."""
import argparse, csv, hashlib, os, shutil, sys
from pathlib import Path


def sidik(p):
    with open(p, 'rb') as f:
        return hashlib.file_digest(f, 'sha256').hexdigest()


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('sumber', type=Path)
    q.add_argument('tujuan', type=Path, nargs='+')
    o = q.parse_args()
    S = o.sumber.resolve()
    if not S.is_dir():
        sys.exit(f'sumber tidak ada: {S}')
    T = [t.resolve() for t in o.tujuan]
    for t in T:
        if t == S or S in t.parents or t in S.parents:
            sys.exit(f'tujuan tidak boleh di dalam atau di atas sumber: {t}')
    F = sorted(p for p in S.rglob('*') if p.is_file())
    if not F:
        sys.exit('sumber kosong')
    total = sum(p.stat().st_size for p in F)
    for t in T:
        t.mkdir(parents=True, exist_ok=True)
        perlu = sum(p.stat().st_size for p in F if not (t / p.relative_to(S)).exists())
        if shutil.disk_usage(t).free < perlu * 1.02:
            sys.exit(f'ruang kurang di {t}: butuh {perlu / 1e9:.1f} GB')
    print(f'{len(F)} file, {total / 1e9:.2f} GB')
    gagal, catat = [], []
    for i, p in enumerate(F, 1):
        r, h = p.relative_to(S), sidik(p)
        for t in T:
            d = t / r
            if not d.exists():
                d.parent.mkdir(parents=True, exist_ok=True)
                smt = d.with_name(d.name + '.sementara')
                shutil.copy2(p, smt)
                with open(smt, 'rb+') as f:
                    os.fsync(f.fileno())
                os.replace(smt, d)
            if sidik(d) != h:
                gagal.append(str(d))
        catat.append((r.as_posix(), p.stat().st_size, h))
        if i % 25 == 0 or i == len(F):
            print(f'{i}/{len(F)}', flush=True)
    for t in T:
        with open(t / 'daftar-salinan.csv', 'w', newline='', encoding='utf-8') as f:
            w = csv.writer(f)
            w.writerow(('file', 'byte', 'sha256'))
            w.writerows(catat)
    if gagal:
        print('\n'.join('BEDA ' + g for g in gagal))
        sys.exit('JANGAN format kartunya. Periksa file di atas.')
    print(f'semua sama di {len(T)} tujuan.' + (' Baru satu salinan: buat satu lagi sebelum kartu diformat.' if len(T) < 2 else ' Coba putar beberapa klip sebelum kartu diformat.'))


if __name__ == '__main__':
    main()
