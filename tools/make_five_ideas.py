#!/usr/bin/env python3
"""Generate 5 strategy previews (same 5 scenes) + size comparison for package <14MB exploration."""
import os, sys, io, json
sys.path.insert(0, 'D:/to/v2/pylibs311')
from PIL import Image, ImageFilter, ImageDraw, ImageFont
import numpy as np

RAW_CG1 = 'route_assets/raw/cg'
RAW_CG2 = 'te_out/raw/cg'
RAW_ST1 = 'route_assets/raw/st'
RAW_ST2 = 'te_out/raw/st'
OUT = 'D:/to/v2/previews/5个思路预览'
os.makedirs(OUT, exist_ok=True)

STRATS = [
    {'id': 'S1', 'name': '思路1_256色调色板立绘', 'short': '256色调色板立绘',
     'canvas': (396, 492), 'palette': True, 'dedup_st': 1.0, 'cg_q': 92},
    {'id': 'S2', 'name': '思路2_真彩无损_336x480画布_去重2%', 'short': '真彩无损+336画布+去重2%',
     'canvas': (336, 480), 'palette': False, 'dedup_st': 2.0, 'cg_q': 85},
    {'id': 'S3', 'name': '思路3_真彩无损_5%去重_CG85', 'short': '真彩无损+去重5%+CG q85',
     'canvas': (396, 492), 'palette': False, 'dedup_st': 5.0, 'cg_q': 85},
    {'id': 'S4', 'name': '思路4_均衡_真彩336画布_去重5%_CG80', 'short': '真彩336画布+去重5%+CG q80',
     'canvas': (336, 480), 'palette': False, 'dedup_st': 5.0, 'cg_q': 80},
    {'id': 'S5', 'name': '思路5_极限瘦身_256色336画布_去重5%_CG72', 'short': '256色336画布+去重5%+CG q72',
     'canvas': (336, 480), 'palette': True, 'dedup_st': 5.0, 'cg_q': 72},
]

def find_raw(folder, name, ext):
    for base in (RAW_ST1, RAW_ST2, RAW_CG1, RAW_CG2):
        p = os.path.join(base, name + ext)
        if os.path.exists(p): return p
    return None

def quantize_sprite(cv, colors=256):
    src = np.array(cv); a = src[:, :, 3]
    v = src.copy(); v[a == 0] = (0, 0, 0, 1)
    vi = Image.fromarray(v, 'RGBA')
    q = vi.quantize(colors=colors, method=Image.Quantize.FASTOCTREE, dither=Image.Dither.FLOYDSTEINBERG)
    pal = np.array(q.getpalette('RGBA'), dtype=np.int32).reshape(-1, 4)
    arr = np.array(q, dtype=np.int32)
    t_idx = int(pal[:, 3].argmin())
    bad = (a > 0) & (arr == t_idx)
    if bad.any():
        nz = np.where(np.arange(len(pal)) != t_idx)[0]
        ys, xs = np.where(bad); rgba = src[ys, xs, :].astype(np.int32)
        d = ((rgba[:, None, :] - pal[None, nz, :]) ** 2).sum(axis=2)
        arr[ys, xs] = nz[d.argmin(axis=1)]
    arr[a == 0] = t_idx; pal[t_idx, 3] = 0
    out = Image.fromarray(arr.astype(np.uint8), mode='P')
    out.putpalette(pal.flatten().tolist(), rawmode='RGBA')
    return out.convert('RGBA')

def make_sprite(name, canvas, palette):
    p = find_raw('st', name, '.png')
    im = Image.open(p).convert('RGBA')
    bb = im.split()[-1].getbbox()
    if bb: im = im.crop(bb)
    W, H = canvas
    w, h = im.size
    sc = min((H - 16) / h, (W - 12) / w)
    nw, nh = max(1, round(w * sc)), max(1, round(h * sc))
    im = im.resize((nw, nh), Image.LANCZOS)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cv.paste(im, ((W - nw) // 2, (H - nh) // 2), im)
    if palette: return quantize_sprite(cv)
    return cv

def sprite_screen_preview(sprite_rgba, canvas):
    # simulate band10 single slot (393x480) then visible screen 336x480 center crop
    W, H = 336, 480
    bw, bh = 393, 480
    sw, sh = sprite_rgba.size
    sc = min(bw / sw, bh / sh)
    rw, rh = max(1, round(sw * sc)), max(1, round(sh * sc))
    scaled = sprite_rgba.resize((rw, rh), Image.LANCZOS)
    slot = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    slot.paste(scaled, ((bw - rw) // 2, (bh - rh) // 2), scaled)
    view = slot.crop(((bw - W) // 2, 0, (bw - W) // 2 + W, H))
    bg = Image.new('RGB', (W, H), (220, 220, 220))
    bg.paste(view, (0, 0), view)
    return bg

def cg_ref(name):
    p = find_raw('cg', name, '.png')
    im = Image.open(p).convert('RGB').transpose(Image.Transpose.ROTATE_270)
    w, h = im.size
    sc = max(336 / w, 480 / h)
    nw, nh = max(336, round(w * sc)), max(480, round(h * sc))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    l = (nw - 336) // 2; t = (nh - 480) // 2
    return im2.crop((l, t, l + 336, t + 480))

def cg_preview(name, q):
    ref = cg_ref(name)
    bio = io.BytesIO(); ref.save(bio, 'JPEG', quality=q, subsampling=0, optimize=True); bio.seek(0)
    return Image.open(bio).convert('RGB'), len(bio.getvalue())

SCENES = [
    ('1_CG_EV001A01', 'cg', 'EV001A01'),
    ('2_CG_EV002A01', 'cg', 'EV002A01'),
    ('3_CG_EV108A01', 'cg', 'EV108A01'),
    ('4_SPR_ST01A_A010', 'st', 'ST01A_A010'),
    ('5_SPR_ST31A_A010', 'st', 'ST31A_A010'),
]

def main():
    meta = []
    for s in STRATS:
        d = os.path.join(OUT, s['name']); os.makedirs(d, exist_ok=True)
        for tag, kind, name in SCENES:
            if kind == 'cg':
                img, nbytes = cg_preview(name, s['cg_q'])
            else:
                sp = make_sprite(name, s['canvas'], s['palette'])
                img = sprite_screen_preview(sp, s['canvas'])
                bio = io.BytesIO()
                if s['palette']:
                    sp.quantize(colors=256, method=Image.Quantize.FASTOCTREE).save(bio, 'PNG', optimize=True)
                    nbytes = len(bio.getvalue())
                else:
                    sp.save(bio, 'PNG', optimize=True); nbytes = len(bio.getvalue())
            img.save(os.path.join(d, tag + '.png'))
            meta.append({'strategy': s['id'], 'scene': tag, 'file': os.path.join(d, tag + '.png'), 'sample_bytes': nbytes})
    json.dump(meta, open(os.path.join(OUT, 'previews.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # ---- size projection ----
    # baseline breakdown measured from apps (q92 CG + truecolor 396 canvas + dedup1%)
    base = {
        'sakura': {'sd': 11.32, 'ev': 3.54, 'scn': 1.24, 'bg': 0.20, 'other': 0.23, 'kept1': 100},
        'kadan':  {'sd': 11.23, 'ev': 4.31, 'scn': 1.16, 'bg': 0.19, 'other': 0.23, 'kept1': 101},
        'sophia': {'sd': 11.43, 'ev': 3.41, 'scn': 1.24, 'bg': 0.20, 'other': 0.24, 'kept1': 101},
        'suisen': {'sd': 11.16, 'ev': 3.73, 'scn': 1.23, 'bg': 0.22, 'other': 0.25, 'kept1': 101},
        'te':     {'sd': 6.75,  'ev': 1.68, 'scn': 0.23, 'bg': 0.11, 'other': 0.17, 'kept1': 54},
    }
    kept = {
        1.0: {'sakura':100,'kadan':101,'sophia':101,'suisen':101,'te':54},
        2.0: {'sakura':88,'kadan':89,'sophia':89,'suisen':89,'te':47},
        5.0: {'sakura':80,'kadan':75,'sophia':78,'suisen':75,'te':45},
    }
    # measure sprite size factors on sample sprites
    samples = ['ST01A_A010', 'ST31A_A010', 'ST04A_A010', 'ST16A_A010', 'ST09A_C042', 'ST05A_A010']
    def pngsize(im):
        bio = io.BytesIO(); im.save(bio, 'PNG', optimize=True); return len(bio.getvalue())
    base396 = []; tc336 = []; pal396 = []; pal336 = []
    for n in samples:
        try:
            a = make_sprite(n, (396, 492), False); base396.append(pngsize(a))
            b = make_sprite(n, (336, 480), False); tc336.append(pngsize(b))
            c = make_sprite(n, (396, 492), True); q = c.quantize(colors=256, method=Image.Quantize.FASTOCTREE); bio = io.BytesIO(); q.save(bio, 'PNG', optimize=True); pal396.append(len(bio.getvalue()))
            d = make_sprite(n, (336, 480), True); q = d.quantize(colors=256, method=Image.Quantize.FASTOCTREE); bio = io.BytesIO(); q.save(bio, 'PNG', optimize=True); pal336.append(len(bio.getvalue()))
        except Exception as e:
            print('sample err', n, e)
    f_tc396 = 1.0
    f_tc336 = sum(tc336) / sum(base396)
    f_pal396 = sum(pal396) / sum(base396)
    f_pal336 = sum(pal336) / sum(base396)
    print('size factors', f_tc336, f_pal396, f_pal336)
    # CG quality ratio measured from 3 sample CGs
    cg_ratios = {}
    for q in (92, 85, 80, 72):
        tot = 0
        for n in ('EV001A01', 'EV001F02', 'EV002A01'):
            _, nb = cg_preview(n, q)
            if q == 92: pass
            tot += nb
        cg_ratios[q] = tot
    ref92 = cg_ratios[92]
    qratio = {q: cg_ratios[q] / ref92 for q in cg_ratios}
    print('cg ratios', qratio)
    # compute projected route sizes
    table = []
    for s in STRATS:
        rows = {}
        for rt, b in base.items():
            k1 = kept[1.0][rt]; k = kept[s['dedup_st']][rt]
            if s['palette']:
                fac = f_pal336 if s['canvas'] == (336, 480) else f_pal396
            else:
                fac = f_tc336 if s['canvas'] == (336, 480) else f_tc396
            sd = b['sd'] * fac * (k / k1)
            ev = b['ev'] * qratio[s['cg_q']]
            scn = b['scn']
            total = sd + ev + scn + b['bg'] + b['other']
            rpk = total * 0.93  # rough deflate gain (images mostly incompressible; scn compresses)
            rows[rt] = {'sd': round(sd,2), 'ev': round(ev,2), 'total': round(total,2), 'rpk': round(rpk,2)}
        table.append({'id': s['id'], 'name': s['short'], 'canvas': s['canvas'], 'palette': s['palette'],
                      'dedup_st': s['dedup_st'], 'cg_q': s['cg_q'], 'routes': rows})
    json.dump({'factors': {'tc336': f_tc336, 'pal396': f_pal396, 'pal336': f_pal336}, 'cg_ratios': qratio, 'table': table},
              open(os.path.join(OUT, 'size_estimate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # write markdown
    lines = ['# 5 个思路体积估算（单位 MB，未打包，按最终素材计算/估算）', '',
             '| 思路 | 画布 | 立绘 | 去重 | CG | 樱线 | 华淡 | 索菲亚 | 水仙 | 真结局 | 最大(含索菲亚等) |',
             '|---|---|---|---|---|---:|---:|---:|---:|---:|---:|']
    for t in table:
        mx = max(r['total'] for r in t['routes'].values())
        lines.append('| %s %s | %dx%d | %s | %.0f%% | q%d 4:4:4 | %.2f | %.2f | %.2f | %.2f | %.2f | %.2fMB |' % (
            t['id'], t['name'], t['canvas'][0], t['canvas'][1], '256色' if t['palette'] else '真彩无损',
            t['dedup_st'], t['cg_q'],
            t['routes']['sakura']['total'], t['routes']['kadan']['total'], t['routes']['sophia']['total'],
            t['routes']['suisen']['total'], t['routes']['te']['total'], mx))
    lines += ['', '说明：total=rpk 解压后大小（含 scn/bg/other）；rpk 压缩后约 total×0.93。实际打包后以校验为准。']
    open(os.path.join(OUT, '体积对比.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

if __name__ == '__main__':
    main()
