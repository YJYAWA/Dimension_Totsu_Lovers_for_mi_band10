#!/usr/bin/env python3
"""Process TE images following the band-port txt specs:
- bg  : 16:9 -> crop 7:10 -> 336x480 PNG <=12KB, 18-color dither
- cg  : rotate right 90 -> cover-fit/crop 336x480 JPG quality 32
- st  : crop bbox -> fit <=310x1000 PNG <=25KB, 18-color dither
"""
import sys, os, io, json
sys.path.insert(0, 'D:/to/v2/pylibs311')
from PIL import Image

RAW = 'D:/to/v2/te_out/raw'
OUT = 'D:/to/v2/te_out/out_img'
os.makedirs(OUT + '/bg', exist_ok=True)
os.makedirs(OUT + '/ev', exist_ok=True)
os.makedirs(OUT + '/sd', exist_ok=True)
res = json.load(open('D:/to/v2/te_out/resources.json', encoding='utf-8'))

def quantize_png(im, max_colors, max_bytes, dither=True):
    colors = max_colors
    while colors >= 4:
        q = im.quantize(colors=colors, method=Image.Quantize.FASTOCTREE if im.mode == 'RGBA' else Image.Quantize.MEDIANCUT,
                        dither=Image.Dither.FLOYDSTEINBERG if dither else Image.Dither.NONE)
        bio = io.BytesIO(); q.save(bio, 'PNG', optimize=True)
        if len(bio.getvalue()) <= max_bytes:
            return bio.getvalue(), colors
        colors -= 2
    return bio.getvalue(), colors

stats = {'bg': [], 'ev': [], 'st': []}
for n in res['bg']:
    im = Image.open('%s/bg/%s.jpg' % (RAW, n)).convert('RGB')
    w, h = im.size
    cw = round(h * 0.7)
    l = max(0, (w - cw) // 2)
    im2 = im.crop((l, 0, min(w, l + cw), h)).resize((336, 480), Image.LANCZOS)
    data, c = quantize_png(im2.convert('RGB'), 18, 12 * 1024)
    open('%s/bg/%s.png' % (OUT, n), 'wb').write(data)
    stats['bg'].append((n, len(data), c))

for n in res['cg']:
    im = Image.open('%s/cg/%s.png' % (RAW, n)).convert('RGB')
    im = im.transpose(Image.Transpose.ROTATE_270)  # 90 deg clockwise
    w, h = im.size
    sc = max(336 / w, 480 / h)
    nw, nh = max(336, round(w * sc)), max(480, round(h * sc))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    l = (nw - 336) // 2; t = (nh - 480) // 2
    im2 = im2.crop((l, t, l + 336, t + 480))
    bio = io.BytesIO(); im2.save(bio, 'JPEG', quality=32)
    open('%s/ev/%s.jpg' % (OUT, n), 'wb').write(bio.getvalue())
    stats['ev'].append((n, len(bio.getvalue())))

for n in res['st']:
    im = Image.open('%s/st/%s.png' % (RAW, n)).convert('RGBA')
    bbox = im.split()[-1].getbbox()
    if bbox:
        im = im.crop(bbox)
    w, h = im.size
    sc = min(310 / w, 1000 / h)
    if sc < 1:
        im = im.resize((max(1, round(w * sc)), max(1, round(h * sc))), Image.LANCZOS)
    data, c = quantize_png(im, 18, 25 * 1024)
    open('%s/sd/%s.png' % (OUT, n), 'wb').write(data)
    stats['st'].append((n, len(data), c, im.size))

for k in stats:
    arr = stats[k]
    sizes = [x[1] for x in arr]
    print(k, 'count', len(arr), 'total %.2fMB' % (sum(sizes) / 1048576), 'max %.1fKB' % (max(sizes) / 1024))
    if k in ('bg', 'st'):
        print('   colors dist', sorted(set(x[2] for x in arr)))
print('done')
