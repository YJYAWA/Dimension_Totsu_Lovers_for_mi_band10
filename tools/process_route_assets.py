#!/usr/bin/env python3
"""Process raw assets into final app assets: bg/cg JPEG q20, sprite PNG 48-color with alpha-hole fix."""
import os, sys, json, io
sys.path.insert(0, 'D:/to/v2/pylibs311')
from PIL import Image
import numpy as np
from concurrent.futures import ThreadPoolExecutor, as_completed
import time

RAW1 = 'D:/to/v2/te_out/raw'
RAW2 = 'D:/to/v2/route_assets/raw'
OUT = 'D:/to/v2/route_assets/proc'
for d in ('bg','ev','sd'): os.makedirs(os.path.join(OUT,d), exist_ok=True)
u = {'bg': set(), 'cg': set(), 'st': set()}
for rt in ('sakura','kadan','sophia','suisen','te'):
    r = json.load(open('D:/to/v2/alloc_out/%s/resources.json' % rt, encoding='utf-8'))
    for k in u: u[k].update(r[k])

def rawpath(kind, n):
    if kind == 'bg':
        for d in (RAW1+'/bg', RAW2+'/bg'):
            p = os.path.join(d, n + '.jpg')
            if os.path.exists(p): return p
    else:
        sub = 'cg' if kind == 'cg' else 'st'
        for d in (RAW1+'/'+sub, RAW2+'/'+sub):
            p = os.path.join(d, n + '.png')
            if os.path.exists(p): return p
    return None

def proc_bg(n):
    out = os.path.join(OUT, 'bg', n + '.jpg')
    if os.path.exists(out): return ('bg', n, 'exists')
    p = rawpath('bg', n)
    if not p: return ('bg', n, 'NO RAW')
    im = Image.open(p).convert('RGB')
    w, h = im.size
    cw = round(h * 0.7); l = max(0, (w - cw) // 2)
    im2 = im.crop((l, 0, min(w, l + cw), h)).resize((336, 480), Image.LANCZOS)
    from PIL import ImageFilter
    LIMIT = 3000
    picked = None
    for r in (0.8, 1.0, 1.2, 1.5, 1.8, 2.2, 2.8, 3.5, 4.5):
        sm = im2.filter(ImageFilter.GaussianBlur(r))
        for q in (35, 30, 26, 22, 20, 18, 16, 14, 12, 10, 8, 6, 4):
            bio = io.BytesIO(); sm.save(bio, 'JPEG', quality=q, optimize=True)
            if len(bio.getvalue()) <= LIMIT:
                picked = (r, q, bio.getvalue()); break
        if picked: break
    if picked is None:
        sm = im2.filter(ImageFilter.GaussianBlur(6)); bio = io.BytesIO(); sm.save(bio, 'JPEG', quality=4, optimize=True)
        picked = (6, 4, bio.getvalue())
    open(out, 'wb').write(picked[2])
    return ('bg', n, 'ok')

def proc_cg(n):
    out = os.path.join(OUT, 'ev', n + '.jpg')
    if os.path.exists(out): return ('cg', n, 'exists')
    p = rawpath('cg', n)
    if not p: return ('cg', n, 'NO RAW')
    im = Image.open(p).convert('RGB').transpose(Image.Transpose.ROTATE_270)
    w, h = im.size
    sc = max(336 / w, 480 / h)
    nw, nh = max(336, round(w * sc)), max(480, round(h * sc))
    im2 = im.resize((nw, nh), Image.LANCZOS)
    l = (nw - 336) // 2; t = (nh - 480) // 2
    im2 = im2.crop((l, t, l + 336, t + 480))
    # 用户选定最终方案：轻抹匀 GaussianBlur(0.5) + JPEG quality=70, 4:2:0, optimize
    from PIL import ImageFilter
    im2 = im2.filter(ImageFilter.GaussianBlur(0.5))
    im2.save(out, 'JPEG', quality=70, subsampling=2, optimize=True)
    return ('cg', n, 'ok')

def proc_st(n):
    out = os.path.join(OUT, 'sd', n + '.png')
    if os.path.exists(out): return ('st', n, 'exists')
    p = rawpath('st', n)
    if not p: return ('st', n, 'NO RAW')
    im = Image.open(p).convert('RGBA')
    bb = im.split()[-1].getbbox()
    if bb: im = im.crop(bb)
    w, h = im.size
    W, H = 396, 492
    sc = min((H - 16) / h, (W - 12) / w)
    nw, nh = max(1, round(w * sc)), max(1, round(h * sc))
    im = im.resize((nw, nh), Image.LANCZOS)
    cv = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    cv.paste(im, ((W - nw) // 2, (H - nh) // 2), im)
    cv.save(out, 'PNG', optimize=True)
    return ('st', n, 'ok')

def main():
    jobs = [('bg', n) for n in sorted(u['bg'])] + [('cg', n) for n in sorted(u['cg'])] + [('st', n) for n in sorted(u['st'])]
    t0 = time.time(); ok = 0; fails = []
    fn = {'bg': proc_bg, 'cg': proc_cg, 'st': proc_st}
    with ThreadPoolExecutor(max_workers=8) as ex:
        futs = [ex.submit(fn[k], n) for k, n in jobs]
        for i, f in enumerate(as_completed(futs), 1):
            try:
                k, n, st = f.result()
                if st in ('ok','exists'): ok += 1
                else: fails.append((k, n, st))
            except Exception as e:
                fails.append(('ERR', '', repr(e)))
            if i % 200 == 0: print('progress %d/%d ok=%d fails=%d %.0fs' % (i, len(jobs), ok, len(fails), time.time()-t0), flush=True)
    print('DONE ok=%d fails=%d %.0fs' % (ok, len(fails), time.time()-t0))
    for x in fails[:20]: print('FAIL', x)
    for k in ('bg','ev','sd'):
        d = os.path.join(OUT, k); fs = os.listdir(d)
        print(k, len(fs), '%.2fMB' % (sum(os.path.getsize(os.path.join(d,f)) for f in fs)/1048576))

if __name__ == '__main__':
    main()
