#!/usr/bin/env python3
"""Pasang paket skill kreatif. Tidak menimpa apa pun kecuali diminta.

python pasang.py                       untuk akunmu, semua AI (Claude + Gemini + Codex)
python pasang.py --untuk claude        claude | gemini | umum (folder .agents, dibaca Gemini CLI dan Codex)
python pasang.py --project path/       hanya untuk satu project, sekalian menaruh CLAUDE.md, GEMINI.md, AGENTS.md
python pasang.py --timpa               perbarui skill lama; versi lama disimpan di folder cadangan
python pasang.py --cek                 periksa alat yang dibutuhkan, tanpa memasang
"""
import argparse, importlib.util, shutil, subprocess, sys, time
from pathlib import Path

SINI = Path(__file__).resolve().parent
FOLDER = {'claude': '.claude/skills', 'gemini': '.gemini/skills', 'umum': '.agents/skills'}


def cek_alat():
    print(f'\nPython {sys.version.split()[0]}', 'ok' if sys.version_info >= (3, 11) else '<- butuh 3.11 ke atas')
    kurang = [n for m, n in (('numpy', 'numpy'), ('scipy', 'scipy'), ('cv2', 'opencv-python'), ('PIL', 'pillow'), ('pypdf', 'pypdf')) if not importlib.util.find_spec(m)]
    print('Paket Python:', 'lengkap' if not kurang else 'kurang ' + ', '.join(kurang) + '  ->  pip install -r requirements.txt')
    if shutil.which('ffmpeg') and shutil.which('ffprobe'):
        f = subprocess.run(['ffmpeg', '-hide_banner', '-filters'], capture_output=True, text=True).stdout
        print('ffmpeg: ada', '' if 'vidstabdetect' in f else '(tanpa vidstab: stabilkan.py tidak jalan)', '' if ' ass ' in f else '(tanpa libass: subtitle.py tidak bisa menempel ke video)')
    else:
        print('ffmpeg: BELUM ADA  ->  ffmpeg.org, atau: winget install ffmpeg / brew install ffmpeg / apt install ffmpeg')
    print('Node (render desain):', 'ada' if shutil.which('node') else 'belum ada, hanya perlu untuk render.js dan cetak.js')
    print('Blender (judul 3D):', 'ada' if shutil.which('blender') or importlib.util.find_spec('bpy') else 'belum ada, hanya perlu untuk judul 3D')


def main():
    q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    q.add_argument('--untuk', choices=['semua', *FOLDER], default='semua')
    q.add_argument('--project', type=Path)
    q.add_argument('--timpa', action='store_true')
    q.add_argument('--cek', action='store_true')
    o = q.parse_args()
    if o.cek:
        return cek_alat()
    dasar = o.project.expanduser().resolve() if o.project else Path.home()
    if not dasar.is_dir():
        sys.exit(f'folder tidak ada: {dasar}')
    tujuan = ['claude', 'umum'] if o.untuk == 'semua' else [o.untuk]      # .agents sudah dibaca Gemini CLI, jadi tidak perlu dobel
    skill = sorted(p.parent for p in (SINI / 'skills').glob('*/SKILL.md'))
    for t in tujuan:
        ke = dasar / FOLDER[t]
        ke.mkdir(parents=True, exist_ok=True)
        baru, lewat = 0, []
        for s in skill:
            d = ke / s.name
            if d.exists():
                if not o.timpa:
                    lewat.append(s.name)
                    continue
                cad = ke.parent / f'skills-cadangan-{time.strftime("%Y%m%d-%H%M%S")}'
                cad.mkdir(exist_ok=True)
                shutil.move(str(d), str(cad / s.name))
            shutil.copytree(s, d, ignore=shutil.ignore_patterns('__pycache__', '*.pyc'))
            baru += 1
        print(f'{ke}: {baru} skill dipasang' + (f', {len(lewat)} sudah ada dan dilewati (pakai --timpa untuk memperbarui)' if lewat else ''))
    if o.project:
        for n in ('AGENTS.md', 'CLAUDE.md', 'GEMINI.md'):
            if (dasar / n).exists():
                print(f'{n} sudah ada di project, tidak diubah. Gabungkan sendiri isinya bila perlu: {SINI / n}')
            else:
                shutil.copy2(SINI / n, dasar / n)
                print(f'{n} ditaruh di project')
    cek_alat()
    print('\nMulai sesi baru di AI-nya supaya skill terbaca.')


if __name__ == '__main__':
    main()
