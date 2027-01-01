#!/usr/bin/env python3
"""Satu resep look (.json) -> preset Lightroom/Camera Raw (.xmp) + LUT 33 titik (.cube).

python buat_preset.py look.json --keluar folder
Isi look.json: lihat assets/looks/. LUT hanya memuat kurva, HSL, dan split toning.
Slider 'dasar', vignette, dan grain hanya hidup di .xmp.
"""
import argparse, json, os, re, uuid, xml.dom.minidom
from xml.sax.saxutils import escape
import cv2, numpy as np
from scipy.interpolate import PchipInterpolator

WARNA = ['Red', 'Orange', 'Yellow', 'Green', 'Aqua', 'Blue', 'Purple', 'Magenta']
PUSAT = np.array([35, 62, 97, 138, 197, 277, 312, 350.])          # perkiraan sudut hue di Lab

def halus(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1); return t * t * (3 - 2 * t)

def ke_lab(rgb): return cv2.cvtColor(rgb.astype(np.float32).reshape(1, -1, 3), cv2.COLOR_RGB2LAB)[0].astype(np.float64)
def ke_rgb(lab): return np.clip(cv2.cvtColor(lab.astype(np.float32).reshape(1, -1, 3), cv2.COLOR_LAB2RGB)[0], 0, 1)

def bobot_kulit(h, c): return halus(h, 26, 40) * (1 - halus(h, 68, 82)) * halus(c, 9, 18) * (1 - halus(c, 50, 64))

def arah(hue):                                                     # hue 0-360 -> arah a,b di Lab
    import colorsys
    l = ke_lab(np.array([colorsys.hsv_to_rgb(hue / 360, .5, .8)]))[0]; v = l[1:]; return v / (np.hypot(*v) + 1e-9)

def terapkan(rgb, look):
    """rgb Nx3 0..1 -> rgb Nx3 sesudah look"""
    lab = ke_lab(rgb); L, a, b = lab.T; C = np.hypot(a, b); h = np.degrees(np.arctan2(b, a)) % 360
    aman = 1 - look.get('lindungi_kulit', .7) * bobot_kulit(h, C)
    hsl = np.array([look.get('hsl', {}).get(w, [0, 0, 0]) for w in WARNA], float)
    def per_hue(k): return np.interp(h, np.r_[PUSAT[-1] - 360, PUSAT, PUSAT[0] + 360], np.r_[hsl[-1, k], hsl[:, k], hsl[0, k]])
    w = halus(C, 2, 10) * aman
    h2 = h + per_hue(0) * .30 * w; C2 = C * np.clip(1 + per_hue(1) / 100 * w, 0, 3); L = L * (1 + per_hue(2) / 100 * .35 * w * halus(C, 8, 30))
    if look.get('monokrom'): C2 = C2 * 0                           # benar-benar tanpa warna; split toning tetap bisa memberi rona
    kx, ky = np.array(look.get('kurva', [[0, 0], [100, 100]]), float).T; L = PchipInterpolator(kx, ky)(np.clip(L, 0, 100))
    a, b = C2 * np.cos(np.radians(h2)), C2 * np.sin(np.radians(h2))
    for nama, m in (('bayangan', 1 - halus(L, 8, 55)), ('terang', halus(L, 55, 90) * (1 - halus(L, 94, 100)))):
        hu, s = look.get('split', {}).get(nama, [0, 0]); v = arah(hu) * s * .28; a = a + v[0] * m * aman; b = b + v[1] * m * aman
    return ke_rgb(np.stack([L, a, b], 1))

def tulis_cube(look, path, n=33):
    g = np.linspace(0, 1, n); B, G, R = np.meshgrid(g, g, g, indexing='ij'); v = terapkan(np.stack([R.ravel(), G.ravel(), B.ravel()], 1), look)
    with open(path, 'w') as f:
        f.write(f'TITLE "{look["nama"]}"\nLUT_3D_SIZE {n}\nDOMAIN_MIN 0.0 0.0 0.0\nDOMAIN_MAX 1.0 1.0 1.0\n'); f.writelines('%.6f %.6f %.6f\n' % tuple(p) for p in v)
    return v

def l_ke_255(L):
    y = ((L + 16) / 116) ** 3 if L > 8 else L / 903.3
    return int(round(255 * min(1, max(0, 1.055 * y ** (1 / 2.4) - .055 if y > .0031308 else 12.92 * y))))

def tulis_xmp(look, path):
    at = dict(look.get('dasar', {}))
    for w, (h, s, l) in look.get('hsl', {}).items(): at.update({f'HueAdjustment{w}': h, f'SaturationAdjustment{w}': s, f'LuminanceAdjustment{w}': l})
    sb, st = look.get('split', {}).get('bayangan', [0, 0]), look.get('split', {}).get('terang', [0, 0])
    at.update(SplitToningShadowHue=sb[0], SplitToningShadowSaturation=sb[1], SplitToningHighlightHue=st[0], SplitToningHighlightSaturation=st[1], SplitToningBalance=0)
    if look.get('vignette'): at.update(PostCropVignetteAmount=look['vignette'], PostCropVignetteMidpoint=50, PostCropVignetteFeather=80, PostCropVignetteRoundness=0, PostCropVignetteStyle=1)
    if look.get('grain'): at.update(GrainAmount=look['grain'], GrainSize=20, GrainFrequency=50)
    tanda = lambda k, v: str(v) if 'Hue' in k and 'Split' in k or 'Split' in k or 'Grain' in k or v <= 0 else f'+{v}'
    attr = ''.join(f'\n   crs:{k}="{tanda(k, v)}"' for k, v in at.items())
    li = ''.join(f'\n     <rdf:li>{l_ke_255(x)}, {l_ke_255(y)}</rdf:li>' for x, y in look.get('kurva', [[0, 0], [100, 100]]))
    benar = ''.join(f'\n   crs:{k}="True"' for k in ('SupportsAmount', 'SupportsColor', 'SupportsMonochrome', 'SupportsHighDynamicRange', 'SupportsNormalDynamicRange', 'SupportsSceneReferred', 'SupportsOutputReferred'))
    alt = lambda t, v: f'   <crs:{t}>\n    <rdf:Alt>\n     <rdf:li xml:lang="x-default">{escape(v)}</rdf:li>\n    </rdf:Alt>\n   </crs:{t}>\n'
    x = f'''<x:xmpmeta xmlns:x="adobe:ns:meta/" x:xmptk="Adobe XMP Core 7.0-c000 1.000000, 0000/00/00-00:00:00">
 <rdf:RDF xmlns:rdf="http://www.w3.org/1999/02/22-rdf-syntax-ns#">
  <rdf:Description rdf:about=""
    xmlns:crs="http://ns.adobe.com/camera-raw-settings/1.0/"
   crs:PresetType="Normal"
   crs:Cluster=""
   crs:UUID="{uuid.uuid5(uuid.NAMESPACE_DNS, look['nama']).hex.upper()}"{benar}
   crs:Version="15.0"
   crs:ProcessVersion="11.0"{attr}
   crs:HasSettings="True">
{alt('Name', look['nama'])}{alt('Group', look.get('grup', 'Preset Kreatif'))}   <crs:ToneCurvePV2012>
    <rdf:Seq>{li}
    </rdf:Seq>
   </crs:ToneCurvePV2012>
  </rdf:Description>
 </rdf:RDF>
</x:xmpmeta>
'''
    xml.dom.minidom.parseString(x); open(path, 'w', encoding='utf-8').write(x)

if __name__ == '__main__':
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument('look', nargs='+'); p.add_argument('--keluar', default='preset'); a = p.parse_args()
    os.makedirs(a.keluar, exist_ok=True)
    for f in a.look:
        look = json.load(open(f, encoding='utf-8')); n = os.path.join(a.keluar, re.sub(r'[\\/:*?"<>|]', '-', look['nama'])); v = tulis_cube(look, n + '.cube'); tulis_xmp(look, n + '.xmp')
        abu = terapkan(np.array([[.5, .5, .5]]), look)[0]; kulit = np.array([[.80, .60, .48]]); k2 = terapkan(kulit, look)[0]
        print(f'{look["nama"]}: xmp + cube jadi | abu tengah -> {abu.round(3)} | contoh kulit {kulit[0]} -> {k2.round(3)}')
