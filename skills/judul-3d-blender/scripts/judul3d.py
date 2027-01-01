#!/usr/bin/env python3
"""Huruf 3D berjatuhan satu-satu dengan pantulan kecil, latar transparan. Keluar PNG 16-bit + waktu jatuh buat SFX.
blender -b -P judul3d.py -- --teks "MALANG" --font Font.otf --keluar render/      (atau python judul3d.py ... kalau modul bpy terpasang)
Cek cepat: --lebar 640 --sampel 8 --frame 30,45,60      Final: --lebar 1920 --sampel 48
Gabung jadi overlay: ffmpeg -framerate 25 -i render/%04d.png -vf scale=out_color_matrix=bt709 -c:v prores_ks -profile:v 4444 -pix_fmt yuva444p10le judul3d.mov"""
import argparse, json, math, os, sys
import bpy
from mathutils import Vector
A = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
q = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); q.add_argument('--teks', required=True); q.add_argument('--font'); q.add_argument('--keluar', default='render'); q.add_argument('--dur', type=float, default=3.2); q.add_argument('--fps', type=int, default=25); q.add_argument('--lebar', type=int, default=1280); q.add_argument('--sampel', type=int, default=24); q.add_argument('--frame', help='mis. 30,45,60'); q.add_argument('--muka', default='e6ebf6'); q.add_argument('--sisi', default='27286b'); q.add_argument('--jeda', type=int, default=4, help='frame antar huruf'); q.add_argument('--matahari', default='-35,25', help='putar,tinggi derajat: samakan dengan bayangan di footage'); q.add_argument('--tanpa-bayangan', action='store_true'); o = q.parse_args(A)
bpy.ops.wm.read_factory_settings(use_empty=True); s = bpy.context.scene; lin = lambda h: [((int(h[i:i + 2], 16) / 255 + .055) / 1.055) ** 2.4 for i in (0, 2, 4)]
def mat(n, c, r): m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']; b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; return m
muka, sisi = mat('muka', lin(o.muka), .5), mat('sisi', lin(o.sisi), .42); font = bpy.data.fonts.load(os.path.abspath(o.font)) if o.font else None; x = 0; H = []
def huruf(c, tebal, off, m):
    d = bpy.data.curves.new(c, 'FONT'); d.body = c; d.size = 1.5; d.extrude = tebal; d.bevel_depth = .018; d.bevel_resolution = 3; d.offset = off
    if font: d.font = font
    ob = bpy.data.objects.new(c, d); s.collection.objects.link(ob); d.materials.append(m); ob.rotation_euler = (math.pi / 2, 0, 0); return ob
for c in o.teks:
    if c == ' ': x += .5; continue
    b = huruf(c, .28, -.018, sisi); f = huruf(c, .02, -.03, muka); bpy.context.view_layer.update(); xs = [v[0] for v in b.bound_box]; ys = [v[1] for v in b.bound_box]; w = max(xs) - min(xs); e = bpy.data.objects.new('e', None); s.collection.objects.link(e); cx = (max(xs) + min(xs)) / 2
    for k, z in ((b, 0), (f, -.30)): k.parent = e; k.location = (-cx, z, -min(0, min(ys)))
    H.append((e, x + w / 2)); x += w + .09
tot = x - .09; g = 9.8 * 1.15 / o.fps ** 2; tinggi = 5.2; t0 = math.sqrt(2 * tinggi / g); N = round(o.dur * o.fps)
def jatuh(t):
    if t < t0: return tinggi - .5 * g * t * t
    t -= t0; v = g * t0
    for k in (.20, .07):
        u = v * k; d = 2 * u / g
        if t < d: return u * t - .5 * g * t * t
        t -= d
    return 0.
for i, (e, cx) in enumerate(H):
    for f in range(N + 1): z = jatuh(max(0, f - i * o.jeda)); e.location = (cx - tot / 2, 0, z); e.rotation_euler = (0, math.radians((-1) ** i * 9) * min(1, z / 2.5), 0); e.keyframe_insert('location', frame=f); e.keyframe_insert('rotation_euler', frame=f)
c = bpy.data.cameras.new('c'); cam = bpy.data.objects.new('c', c); s.collection.objects.link(cam); s.camera = cam; c.lens = 50; jr = max(tot / .72 * 50 / 36, 5); cam.location = (0, -jr, jr * .20 + .6); cam.rotation_euler = (Vector((0, 0, .75)) - cam.location).to_track_quat('-Z', 'Y').to_euler()
if not o.tanpa_bayangan: bpy.ops.mesh.primitive_plane_add(size=tot * 6, location=(0, 0, 0)); bpy.context.object.is_shadow_catcher = True
w = bpy.data.worlds.new('w'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (.72, .8, .95, 1); w.node_tree.nodes['Background'].inputs[1].default_value = .55; L = bpy.data.lights.new('m', 'SUN'); L.energy = 3; L.angle = math.radians(8); L.color = (1, .9, .76); m = bpy.data.objects.new('m', L); s.collection.objects.link(m); az, el = [math.radians(float(v)) for v in o.matahari.split(',')]; m.rotation_euler = (-Vector((math.sin(az) * math.cos(el), -math.cos(az) * math.cos(el), math.sin(el)))).to_track_quat('-Z', 'Y').to_euler()
r = s.render; r.engine = 'CYCLES'; s.cycles.samples = o.sampel; s.cycles.use_denoising = True; s.cycles.max_bounces = 4; r.film_transparent = True; r.use_motion_blur = True; r.motion_blur_shutter = .5; r.fps = o.fps; r.resolution_x = o.lebar; r.resolution_y = o.lebar * 9 // 16; r.resolution_percentage = 100; s.view_settings.view_transform = 'Standard'; r.image_settings.file_format = 'PNG'; r.image_settings.color_mode = 'RGBA'; r.image_settings.color_depth = '16'; r.use_persistent_data = True
os.makedirs(o.keluar, exist_ok=True); T = [round((i * o.jeda + t0) / o.fps, 3) for i in range(len(H))]; json.dump(dict(jatuh=T), open(os.path.join(o.keluar, 'sfx.json'), 'w'))
if max(T) > o.dur - .5: print('PERINGATAN huruf terakhir jatuh', max(T), 's, panjangkan --dur')
for f in ([int(v) for v in o.frame.split(',')] if o.frame else range(N)):
    p = os.path.abspath(os.path.join(o.keluar, f'{f:04d}.png'))
    if os.path.exists(p): continue
    s.frame_set(f); r.filepath = p; bpy.ops.render.render(write_still=True)
print('selesai | tiap huruf kena tanah di', T, '-> WAJIB diberi SFX')
