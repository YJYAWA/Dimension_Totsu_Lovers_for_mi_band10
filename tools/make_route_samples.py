#!/usr/bin/env python3
"""Compose 20 script+visual check samples per route from route_snapshots/*.jsonl (raw assets, no app build)."""
import sys, os, json, subprocess
sys.path.insert(0, 'D:/to/v2/pylibs311'); sys.path.insert(0, 'D:/to')
import pac
from PIL import Image, ImageDraw, ImageFont

SNAP = 'D:/to/v2/route_snapshots'
OUT = 'D:/to/v2/route_samples'
ASSETS = 'D:/to/v2/route_samples/_assets'
DUMP = 'D:/to/ref/target/release/dump-pgd.exe'
ROOT = 'D:/to/v2/root'
for _d in ('bg', 'ev', 'sd', 'fa'):
    os.makedirs(os.path.join(ASSETS, _d), exist_ok=True)

_bk = None
def extract_bg(name):
    global _bk
    out = os.path.join(ASSETS, 'bg', name + '.jpg')
    if os.path.exists(out):
        return out
    if _bk is None:
        data, entries = pac.read_index('D:/to/v2/root/bk.pac')
        _bk = (data, {e['name'].upper().rsplit('.', 1)[0]: e for e in entries})
    data, idx = _bk
    e = idx.get(name.upper())
    if not e:
        return None
    open(out, 'wb').write(data[e['offset']:e['offset'] + e['size']])
    return out

def extract_pgd(name, kind):
    out = os.path.join(ASSETS, kind, name + '.png')
    if os.path.exists(out) and os.path.getsize(out) > 100:
        return out
    try:
        subprocess.run([DUMP, ROOT, name + '.PGD', out, '--nls', 'gbk'], capture_output=True, timeout=60)
    except Exception:
        return None
    if os.path.exists(out) and os.path.getsize(out) > 100:
        return out
    return None

def ensure_assets(rec):
    s = rec['snapshot']
    ok = True
    for x in s['bg']:
        ok = ok and bool(extract_bg(x['name']))
    for x in s['cg']:
        ok = ok and bool(extract_pgd(x['name'], 'ev'))
    for x in s['st']:
        ok = ok and bool(extract_pgd(x['name'], 'sd'))
    for x in s['fa']:
        ok = ok and bool(extract_pgd(x['name'], 'fa'))
    return ok

F_CN = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 20)
F_CNB = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 22)
F_S = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 15)

def wrap(s, n=34, maxlines=8):
    out = []
    line = ''
    for ch in s.replace('<br>', ' / ').replace('\n', ' / '):
        line += ch
        if len(line) >= n:
            out.append(line)
            line = ''
    if line:
        out.append(line)
    return out[:maxlines]

def pick_bg(names):
    for n in names:
        if n.startswith('BKL'):
            return n
    return names[0] if names else None

def watch_frame(rec, w=336, h=480):
    s = rec['snapshot']
    bg = pick_bg([x['name'] for x in s['bg']])
    cgs = [x['name'] for x in s['cg']]
    sts = [x['name'] for x in s['st']]
    frame = Image.new('RGB', (w, h), (0, 0, 0))
    if cgs:
        p = extract_pgd(cgs[-1], 'ev')
        if p:
            im = Image.open(p).convert('RGB').transpose(Image.Transpose.ROTATE_270)
            sc = max(w / im.width, h / im.height)
            nw, nh = max(w, round(im.width * sc)), max(h, round(im.height * sc))
            im = im.resize((nw, nh), Image.LANCZOS)
            l = (nw - w) // 2
            t = (nh - h) // 2
            frame.paste(im.crop((l, t, l + w, t + h)), (0, 0))
    elif bg:
        p = extract_bg(bg)
        if p:
            im = Image.open(p).convert('RGB')
            cw = round(im.height * 0.7)
            l = max(0, (im.width - cw) // 2)
            im = im.crop((l, 0, min(im.width, l + cw), im.height)).resize((w, h), Image.LANCZOS)
            frame.paste(im, (0, 0))
    if sts and not cgs:
        n = min(3, len(sts))
        cw = w // n
        for k, name in enumerate(sts[:3]):
            p = extract_pgd(name, 'sd')
            if not p:
                continue
            im = Image.open(p).convert('RGBA')
            bb = im.split()[-1].getbbox()
            if bb:
                im = im.crop(bb)
            sc = min((cw - 4) / im.width, (h - 4) / im.height)
            im = im.resize((max(1, round(im.width * sc)), max(1, round(im.height * sc))), Image.LANCZOS)
            frame.paste(im, (k * cw + (cw - im.width) // 2, h - im.height), im)
    return frame

def raw_thumb(p, box, fill=(30, 26, 34)):
    im = Image.open(p).convert('RGBA')
    im.thumbnail(box, Image.LANCZOS)
    bg = Image.new('RGB', box, fill)
    bg.paste(im, ((box[0] - im.width) // 2, (box[1] - im.height) // 2), im)
    return bg

def compose(route, ridx, rec, outpath):
    s = rec['snapshot']
    bg = pick_bg([x['name'] for x in s['bg']])
    cgs = [x['name'] for x in s['cg']]
    sts = [x['name'] for x in s['st']]
    fas = [x['name'] for x in s['fa']]
    W, H = 1240, 920
    cv = Image.new('RGB', (W, H), (22, 18, 26))
    d = ImageDraw.Draw(cv)
    d.text((20, 12), '[%s] 第%d句  chapter=%s  speaker=%s' % (
        route, ridx, rec['chapter'], rec['speaker'] or '(旁白)'), font=F_CNB, fill=(255, 220, 170))
    d.rectangle((18, 58, 18 + 336, 58 + 480), outline=(140, 110, 130))
    cv.paste(watch_frame(rec), (20, 60))
    d.text((20, 550), '当前画面模拟: bg=%s cg=%s' % (bg, cgs[-1] if cgs else '-'), font=F_S, fill=(170, 220, 255))
    d.text((20, 572), 'ST=%s' % (sts,), font=F_S, fill=(170, 220, 255))
    d.text((20, 594), 'FA=%s%s' % (fas, '  (app未渲染)' if fas else ''), font=F_S,
           fill=(255, 170, 120) if fas else (170, 220, 255))
    x0 = 380
    y = 60
    cells = []
    if bg:
        cells.append(('BG raw: ' + bg, extract_bg(bg), (330, 240)))
    if cgs:
        cells.append(('CG raw: ' + cgs[-1], extract_pgd(cgs[-1], 'ev'), (330, 240)))
    for fa in fas[:2]:
        cells.append(('FA raw: ' + fa + ' (app未渲染)', extract_pgd(fa, 'fa'), (330, 240)))
    for label, p, box in cells:
        if y + box[1] > H - 80:
            break
        d.rectangle((x0, y, x0 + box[0], y + box[1]), outline=(120, 100, 130))
        if p:
            try:
                if label.startswith('CG raw'):
                    im = Image.open(p).convert('RGBA').transpose(Image.Transpose.ROTATE_270)
                    im.thumbnail((box[0] - 4, box[1] - 4), Image.LANCZOS)
                    bgim = Image.new('RGB', box, (30, 26, 34))
                    bgim.paste(im, ((box[0] - im.width) // 2, (box[1] - im.height) // 2), im)
                    cv.paste(bgim, (x0, y))
                else:
                    cv.paste(raw_thumb(p, box), (x0, y))
            except Exception as e:
                d.text((x0 + 8, y + 8), 'ERR ' + str(e)[:40], font=F_S, fill=(255, 80, 80))
        d.text((x0 + 4, y + box[1] + 2), label, font=F_S, fill=(200, 220, 255))
        y += box[1] + 30
    tx = 740
    d.rectangle((tx - 10, 54, W - 16, H - 20), outline=(120, 100, 130))
    yy = 66
    d.text((tx, yy), '剧本: %s' % (rec['speaker'] or '(旁白)'), font=F_CNB, fill=(180, 255, 200))
    yy += 34
    for ln in wrap(rec['body'] or '', 21, 18):
        d.text((tx, yy), ln, font=F_CN, fill=(255, 255, 255))
        yy += 28
    yy += 10
    for tag, val, col in (
        ('bg', [x['name'] for x in s['bg']], (180, 200, 255)),
        ('cg', [x['name'] for x in s['cg']], (180, 200, 255)),
        ('st', sts, (180, 200, 255)),
        ('fa', fas, (180, 200, 255)),
        ('fx', [x['name'] for x in s['fx']][:6], (150, 160, 180)),
    ):
        d.text((tx, yy), '%s=%s' % (tag, val), font=F_S, fill=col)
        yy += 22
    d.text((tx, yy), 'chapter_pc=0x%X  snap_idx=%d' % (rec.get('chapter_pc', 0), ridx),
           font=F_S, fill=(130, 140, 160))
    cv.save(outpath)
    return {'route': route, 'idx': ridx, 'chapter': rec['chapter'], 'speaker': rec['speaker'] or '',
            'body': rec['body'] or '', 'bg': bg, 'cg': cgs, 'st': sts, 'fa': fas, 'file': outpath}

def has_visual(rec):
    s = rec['snapshot']
    return bool(s['bg'] or s['cg'] or s['st'] or s['fa'])

def pick_samples(route):
    recs = [json.loads(l) for l in open(os.path.join(SNAP, route + '.jsonl'), encoding='utf-8')]
    chapters = []
    cur = None
    for idx, r in enumerate(recs):
        if cur is None or r['chapter'] != cur[0]:
            cur = [r['chapter'], []]
            chapters.append(cur)
        cur[1].append((idx, r))
    if not chapters:
        return []
    n_ch = min(20, len(chapters))
    chosen_ch = [chapters[round(k * (len(chapters) - 1) / max(1, n_ch - 1))] if n_ch > 1 else chapters[0]
                 for k in range(n_ch)]
    seen = set()
    cc = []
    for ch in chosen_ch:
        if ch[0] not in seen:
            seen.add(ch[0])
            cc.append(ch)
    for ch in chapters:
        if len(cc) >= 20:
            break
        if ch[0] not in seen:
            seen.add(ch[0])
            cc.append(ch)
    out = []
    patterns = ['cg', 'st', 'fa', 'bg_st', 'any']
    for k, ch in enumerate(cc[:20]):
        cands = [(idx, r) for idx, r in ch[1] if (r.get('body') or '').strip() and has_visual(r)]
        if not cands:
            continue
        pref = patterns[k % len(patterns)]
        def score(item):
            s = item[1]['snapshot']
            cat = 'cg' if s['cg'] else ('fa' if s['fa'] else ('st' if s['st'] else 'bg'))
            good = (pref == 'any' and cat != 'bg') or (pref == 'bg_st' and cat == 'st' and s['bg']) or (pref == cat)
            return 0 if good else 1
        cands.sort(key=lambda it: (score(it), it[0]))
        picked = None
        for idx, r in cands[:6]:
            if ensure_assets(r):
                picked = (idx, r)
                break
        if picked:
            out.append(picked)
    if len(out) < 20:
        used = {i for i, _ in out}
        for idx, r in enumerate(recs):
            if len(out) >= 20:
                break
            if idx in used or not (r.get('body') or '').strip() or not has_visual(r):
                continue
            if ensure_assets(r):
                out.append((idx, r))
                used.add(idx)
    return out

def main():
    for route in ('sakura', 'kadan', 'sophia', 'suisen', 'te'):
        d = os.path.join(OUT, route)
        os.makedirs(d, exist_ok=True)
        meta = []
        picks = pick_samples(route)
        for j, (idx, rec) in enumerate(sorted(picks, key=lambda x: x[0]), 1):
            fn = os.path.join(d, '%02d_%s.png' % (j, rec['chapter']))
            m = compose(route, idx, rec, fn)
            meta.append(m)
        json.dump(meta, open(os.path.join(d, 'samples.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print(route, 'samples', len(meta), 'chapters', len({m['chapter'] for m in meta}))

if __name__ == '__main__':
    main()
