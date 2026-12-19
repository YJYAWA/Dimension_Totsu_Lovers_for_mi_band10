import sys, json, os, re
sys.path.insert(0, 'D:/to/v2/pylibs311')
from PIL import Image, ImageDraw, ImageFont

OUT = 'D:/to/v2/te_out/samples'
os.makedirs(OUT, exist_ok=True)
recs = [json.loads(l) for l in open('D:/to/v2/te_out/lines.jsonl', encoding='utf-8')]
res = json.load(open('D:/to/v2/te_out/resources.json', encoding='utf-8'))

def snapnames(r):
    s = r['snapshot']
    bg = [x['name'] for x in s['bg']]
    cg = []
    for x in s['cg']:
        if x['name'] not in cg: cg.append(x['name'])
    st = []
    for x in s['st']:
        nm = x['name']; prefix = nm[:5]
        for k, ex in enumerate(st):
            if ex[:5] == prefix:
                st[k] = nm; break
        else:
            st.append(nm)
    fa = [x['name'] for x in s['fa']]
    return bg, cg, st, fa

def pick(cond):
    for i, r in enumerate(recs):
        if cond(r, i): return i
    return None

samples = []
# 1: CG line (no st)
samples.append(('01_cg_1char', pick(lambda r, i: any(x['name'].startswith('EV') for x in r['snapshot']['cg']) and r['speaker'] and r['chapter']== 'p024C')))
# 2: bg + 1 st + speaker
samples.append(('02_bg_1st', pick(lambda r, i: r['snapshot']['bg'] and len({x['name'] for x in r['snapshot']['st']})==1 and r['speaker'] and r['chapter']=='p0250' and not r['snapshot']['cg'])))
# 3: bg + 2 st
samples.append(('03_bg_2st', pick(lambda r, i: r['snapshot']['bg'] and len({x['name'] for x in r['snapshot']['st']})==2 and not r['snapshot']['cg'])))
# 4: later chapter with CG
samples.append(('04_late_cg', pick(lambda r, i: r['chapter']=='p0274' and r['snapshot']['cg'])))
# 5: bg only narration
samples.append(('05_bg_narration', pick(lambda r, i: r['snapshot']['bg'] and not r['snapshot']['st'] and not r['snapshot']['cg'] and not r['speaker'] and r['chapter']=='p0276')))
# 6: line with FA overlay
samples.append(('06_fa_overlay', pick(lambda r, i: r['snapshot']['fa'] and r['speaker'])))

W = 1000
font_cn = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 20)
font_cn_b = ImageFont.truetype('C:/Windows/Fonts/msyhbd.ttc', 22)
font_small = ImageFont.truetype('C:/Windows/Fonts/msyh.ttc', 16)

def wrap(s, n=42):
    out = []; line = ''
    for ch in s.replace('\n', ' / '):
        line += ch
        if len(line) >= n:
            out.append(line); line = ''
    if line: out.append(line)
    return out[:6]

def compose(tag, idx):
    r = recs[idx]
    bg, cg, st, fa = snapnames(r)
    canvas = Image.new('RGB', (W, 760), (24, 20, 28))
    d = ImageDraw.Draw(canvas)
    # bg box
    box = (20, 20, 356, 500)
    d.rectangle(box, outline=(120, 100, 110))
    if cg:
        p = 'D:/to/v2/te_out/out_img/ev/%s.jpg' % cg[-1]
        try:
            im = Image.open(p).convert('RGB')
            im.thumbnail((336, 480)); canvas.paste(im, (20, 20))
        except Exception as e:
            d.text((30, 30), 'CG missing ' + cg[-1], font=font_small, fill=(255, 80, 80))
    elif bg:
        p = 'D:/to/v2/te_out/out_img/bg/%s.png' % (bg[0] if not any(x.startswith('BKL') for x in bg) else [x for x in bg if x.startswith('BKL')][0])
        try:
            im = Image.open(p).convert('RGB')
            im.thumbnail((336, 480)); canvas.paste(im, (20, 20))
        except Exception as e:
            d.text((30, 30), 'BG missing ' + str(bg), font=font_small, fill=(255, 80, 80))
    else:
        d.text((30, 30), '(no bg)', font=font_small, fill=(160, 160, 160))
    # characters box
    x0 = 380
    d.rectangle((x0, 20, W - 20, 500), outline=(120, 100, 110))
    if st:
        n = len(st[:3])
        cw = (W - 20 - x0) // max(1, n)
        for k, name in enumerate(st[:3]):
            try:
                im = Image.open('D:/to/v2/te_out/out_img/sd/%s.png' % name).convert('RGBA')
                sc = min(1.0, 440 / im.height)
                im2 = im.resize((max(1, int(im.width * sc)), max(1, int(im.height * sc))), Image.LANCZOS)
                px = x0 + k * cw + (cw - im2.width) // 2
                py = 500 - im2.height
                canvas.paste(im2, (px, py), im2)
            except Exception as e:
                d.text((x0 + k * cw + 10, 40), 'ST missing ' + name, font=font_small, fill=(255, 80, 80))
    else:
        d.text((x0 + 20, 40), '(no standing)', font=font_small, fill=(160, 160, 160))
    # caption
    y = 520
    d.text((20, y), 'chapter=%s idx=%d speaker=%s' % (r['chapter'], idx, r['speaker'] or '(narration)'), font=font_cn_b, fill=(255, 220, 180))
    y += 32
    d.text((20, y), 'bg=%s  cg=%s  st=%s  fa=%s' % (bg, cg, st, fa), font=font_small, fill=(180, 220, 255))
    y += 26
    raw = r['body'] or ''
    for ln in wrap(raw):
        d.text((20, y), ln, font=font_cn, fill=(255, 255, 255))
        y += 28
    path = '%s/%s.png' % (OUT, tag)
    canvas.save(path)
    return {'tag': tag, 'idx': idx, 'chapter': r['chapter'], 'speaker': r['speaker'], 'body': raw, 'bg': bg, 'cg': cg, 'st': st, 'fa': fa, 'file': path}

meta = []
for tag, idx in samples:
    if idx is None:
        print('no sample for', tag); continue
    m = compose(tag, idx)
    meta.append(m)
    print(tag, 'idx', idx, m['chapter'], m['speaker'], '| bg', m['bg'], 'cg', m['cg'], 'st', m['st'], 'fa', m['fa'])
    print('    text:', m['body'][:60].replace('\n', ' '))
json.dump(meta, open(OUT + '/samples.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
