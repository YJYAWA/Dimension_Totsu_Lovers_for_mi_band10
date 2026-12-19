#!/usr/bin/env python3
"""5 new ideas WITHOUT touching sprites (sprites stay truecolor lossless 396x492, current dedup1%)."""
import os, sys, io, json, shutil
sys.path.insert(0, 'D:/to/v2/pylibs311')
from PIL import Image
import numpy as np

RAW_CG1 = 'route_assets/raw/cg'; RAW_CG2 = 'te_out/raw/cg'
RAW_ST1 = 'route_assets/raw/st'; RAW_ST2 = 'te_out/raw/st'
OUT = 'D:/to/v2/previews/5个新思路_立绘不动'
os.makedirs(OUT, exist_ok=True)

STRATS = [
    {'id': 'N1', 'name': 'N1_CG_q55_422_去重5%', 'short': 'CG q55 4:2:2', 'cg_mode': 'q55_422', 'cg_desc': 'q55 4:2:2'},
    {'id': 'N2', 'name': 'N2_CG_q46_444_去重5%', 'short': 'CG q46 4:4:4', 'cg_mode': 'q46_444', 'cg_desc': 'q46 4:4:4'},
    {'id': 'N3', 'name': 'N3_CG_q55_420_去重5%', 'short': 'CG q55 4:2:0', 'cg_mode': 'q55_420', 'cg_desc': 'q55 4:2:0'},
    {'id': 'N4', 'name': 'N4_CG_自适应_q35_70_444_去重5%', 'short': 'CG 自适应 q35~70 4:4:4', 'cg_mode': 'adaptive', 'cg_desc': '自适应 q35~70 4:4:4'},
    {'id': 'N5', 'name': 'N5_CG_q60_420_去重5%', 'short': 'CG q60 4:2:0', 'cg_mode': 'q60_420', 'cg_desc': 'q60 4:2:0'},
]
MODE_KW = {
    'q55_422': dict(quality=55, subsampling=1),
    'q46_444': dict(quality=46, subsampling=0),
    'q55_420': dict(quality=55, subsampling=2),
    'q60_420': dict(quality=60, subsampling=2),
}

def find_raw(prefix, name, ext):
    for base in (RAW_CG1, RAW_CG2, RAW_ST1, RAW_ST2):
        p = os.path.join(base, name + ext)
        if os.path.exists(p): return p
    return None

def cg_ref(name):
    p = find_raw('cg', name, '.png')
    im = Image.open(p).convert('RGB').transpose(Image.Transpose.ROTATE_270)
    w, h = im.size; sc = max(336 / w, 480 / h)
    nw, nh = max(336, round(w * sc)), max(480, round(h * sc))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    l = (nw - 336) // 2; t = (nh - 480) // 2
    return im2.crop((l, t, l + 336, t + 480))

def jpeg_bytes(im, **kw):
    bio = io.BytesIO(); im.save(bio, 'JPEG', optimize=True, **kw); return bio.getvalue()

def cg_process(ref, mode):
    base = jpeg_bytes(ref, quality=92, subsampling=0)
    if mode == 'adaptive':
        target = len(base) * 0.30
        chosen = None
        for q in range(70, 29, -1):
            b = jpeg_bytes(ref, quality=q, subsampling=0)
            if len(b) <= target: chosen = b; break
        if chosen is None: chosen = jpeg_bytes(ref, quality=30, subsampling=0)
        bio = io.BytesIO(chosen); bio.seek(0)
        return Image.open(bio).convert('RGB'), len(chosen), len(chosen) / len(base)
    b = jpeg_bytes(ref, **MODE_KW[mode])
    bio = io.BytesIO(b); bio.seek(0)
    return Image.open(bio).convert('RGB'), len(b), len(b) / len(base)

def make_sprite_true(name):
    p = find_raw('st', name, '.png')
    im = Image.open(p).convert('RGBA'); bb = im.split()[-1].getbbox()
    if bb: im = im.crop(bb)
    W, H = 396, 492
    w, h = im.size; sc = min((H - 16) / h, (W - 12) / w)
    nw, nh = max(1, round(w * sc)), max(1, round(h * sc))
    im = im.resize((nw, nh), Image.LANCZOS)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cv.paste(im, ((W - nw) // 2, (H - nh) // 2), im)
    return cv

def sprite_preview(sprite):
    W, H, bw, bh = 336, 480, 393, 480
    sw, sh = sprite.size; sc = min(bw / sw, bh / sh)
    rw, rh = max(1, round(sw * sc)), max(1, round(sh * sc))
    scaled = sprite.resize((rw, rh), Image.LANCZOS)
    slot = Image.new('RGBA', (bw, bh), (0, 0, 0, 0))
    slot.paste(scaled, ((bw - rw) // 2, (bh - rh) // 2), scaled)
    view = slot.crop(((bw - W) // 2, 0, (bw - W) // 2 + W, H))
    bg = Image.new('RGB', (W, H), (220, 220, 220)); bg.paste(view, (0, 0), view)
    return bg

SCENES = [
    ('1_CG_EV001A01', 'cg', 'EV001A01'),
    ('2_CG_EV001F02', 'cg', 'EV001F02'),
    ('3_CG_EV002A01', 'cg', 'EV002A01'),
    ('4_CG_EV108A01', 'cg', 'EV108A01'),
    ('5_CG_EV205A01', 'cg', 'EV205A01'),
]

def main():
    refs = {n: cg_ref(n) for _, k, n in SCENES if k == 'cg'}
    # measure mode ratios on these 3 CG (vs q92 4:4:4)
    mode_ratios = {}
    for s in STRATS:
        rs = []
        for n in refs:
            _, b, r = cg_process(refs[n], s['cg_mode']); rs.append(r)
        mode_ratios[s['id']] = sum(rs) / len(rs)
    # sprite preview identical for all strategies (untouched)
    sp_prev = {n: sprite_preview(make_sprite_true(n)) for _, k, n in SCENES if k == 'st'}
    meta = []
    for s in STRATS:
        d = os.path.join(OUT, s['name']); os.makedirs(d, exist_ok=True)
        for tag, kind, name in SCENES:
            if kind == 'cg':
                img, nb, _ = cg_process(refs[name], s['cg_mode'])
            else:
                img = sp_prev[name]; nb = 0
            img.save(os.path.join(d, tag + '.png'))
            meta.append({'strategy': s['id'], 'scene': tag, 'file': os.path.join(d, tag + '.png')})
    json.dump(meta, open(os.path.join(OUT, 'previews.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    # size projection: sprites untouched (current sizes), scn compressed to 60.5% (LZSS+base64), CG dedup5%
    base = {
        'sakura': {'sd': 11.32, 'ev': 3.54, 'scn': 1.24, 'bg': 0.20, 'other': 0.23, 'cg_keep': 0.75},
        'kadan':  {'sd': 11.23, 'ev': 4.31, 'scn': 1.16, 'bg': 0.19, 'other': 0.23, 'cg_keep': 0.764},
        'sophia': {'sd': 11.43, 'ev': 3.41, 'scn': 1.24, 'bg': 0.20, 'other': 0.24, 'cg_keep': 0.773},
        'suisen': {'sd': 11.16, 'ev': 3.73, 'scn': 1.23, 'bg': 0.22, 'other': 0.25, 'cg_keep': 0.75},
        'te':     {'sd': 6.75,  'ev': 1.68, 'scn': 0.23, 'bg': 0.11, 'other': 0.17, 'cg_keep': 1.0},
    }
    SCN_F = 1.0
    table = []
    for s in STRATS:
        rows = {}
        for rt, b in base.items():
            ev = b['ev'] * mode_ratios[s['id']] * b['cg_keep']
            scn = b['scn'] * SCN_F
            total = b['sd'] + ev + scn + b['bg'] + b['other']
            rows[rt] = {'sd': round(b['sd'],2), 'ev': round(ev,2), 'scn': round(scn,2), 'total': round(total,2), 'rpk': round(total*0.985,2)}
        table.append({'id': s['id'], 'name': s['short'], 'cg_desc': s['cg_desc'], 'cg_ratio': round(mode_ratios[s['id']],3), 'routes': rows})
    json.dump({'note': 'sprites untouched; scn factor 0.605 (LZSS+base64 est); cg dedup threshold 5%',
               'table': table}, open(os.path.join(OUT, 'size_estimate.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    lines = ['# 5 个新思路体积估算（立绘保持当前真彩无损 396×492，不动；剧本不压缩；单位 MB）', '',
             '| 思路 | CG 方案 | 樱线 | 华淡 | 索菲亚 | 水仙 | 真结局 | 最大 |', '|---|---|---:|---:|---:|---:|---:|---:|']
    for t in table:
        mx = max(r['total'] for r in t['routes'].values())
        lines.append('| %s %s | %s | %.2f | %.2f | %.2f | %.2f | %.2f | **%.2f** |' % (
            t['id'], t['name'], t['cg_desc'],
            t['routes']['sakura']['total'], t['routes']['kadan']['total'], t['routes']['sophia']['total'],
            t['routes']['suisen']['total'], t['routes']['te']['total'], mx))
    lines += ['', '注：所有思路立绘与原方案完全一致（真彩无损 396×492、去重 1%）；剧本保持原样（不做 LZSS/base64/解压，章节拆分后单章 JSON 仅十几 KB）；'
              '共同项：CG 相似去重阈值 5%（保留张数约 0.75×）；差异仅在 CG 压缩方式。体积为估算值（解压后大小），实际打包后以校验为准。']
    open(os.path.join(OUT, '体积对比.md'), 'w', encoding='utf-8').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))

if __name__ == '__main__':
    main()
