#!/usr/bin/env python3
"""Align complete static story (story_raw) with VM snapshots (full_snapshots), pick single speaker sprite per line."""
import json, os, re, difflib, sys
from collections import OrderedDict

ROUTES = ('sakura', 'kadan', 'sophia', 'suisen', 'te')
OUT = 'D:/to/v2/alloc_out'

PREFIX_SPEAKER = {
    '01': '樱', '31': '樱', '02': '华淡', '32': '华淡', '03': '索菲亚', '33': '索菲亚',
    '04': '水仙', '34': '水仙', '05': '槐',
    '06': '美绪', '07': '森道', '08': 'Ｎ．ａ．ｖ．ｉ．', '09': '桧木', '10': '清枫',
    '11': '马修', '12': '碳化男', '13': '人块', '14': '满眼少女', '15': '书虫',
    '16': '系统－大狱', '17': '地罚的神官', '18': '守墓人们', '20': '黑车掌',
    '22': '华淡', '25': '地罚的神官', '35': '华淡', '42': '华淡', '43': '索菲亚',
}

def fix_title(t):
    try:
        t2 = t.encode('gbk').decode('cp932')
    except Exception:
        t2 = t
    m = re.match(r'^\d+[a-zA-Z]?_(.*)$', t2)
    disp = m.group(1) if m else t2
    fw = str.maketrans('０１２３４５６７８９', '0123456789')
    disp = disp.translate(fw)
    for jp, cn in (('共通ルート', '共通线'), ('桜ルート', '樱线'), ('華淡ルート', '华淡线'),
                   ('ソフィアルート', '索菲亚线'), ('水仙ルート', '水仙线'), ('グランドルート', '真结局')):
        if disp.startswith(jp):
            disp = cn + disp[len(jp):]
            break
    disp = disp.replace('：', ' ').replace('　', ' ').strip()
    disp = re.sub(r'\s+', ' ', disp)
    return disp

def clean_text(t):
    t = (t or '').replace('<br>', '\n')
    t = re.sub(r'<[^>]+>', '', t)
    return t

def prefix_of(name):
    m = re.match(r'^ST(\d+)[A-Z]_', name or '')
    return m.group(1) if m else None

def pick_single_st(snapshot, speaker, prev_prefix):
    sts = [x.get('name') for x in snapshot.get('st', []) if x.get('name')]
    cand = [(n, prefix_of(n)) for n in sts]
    cand = [(n, p) for n, p in cand if p and p != '05']  # exclude protagonist sprite (05)
    if not cand:
        return None, prev_prefix
    sp = (speaker or '').strip()
    matches = [n for n, p in cand if PREFIX_SPEAKER.get(p) == sp]
    if matches:
        n = matches[-1]
        return n, prefix_of(n)
    if prev_prefix:
        same = [n for n, p in cand if p == prev_prefix]
        if same:
            return same[-1], prev_prefix
    n = cand[-1][0]
    return n, prefix_of(n)

def pick_bg(snapshot):
    names = [x.get('name') for x in snapshot.get('bg', []) if x.get('name')]
    if not names:
        return None
    for n in names:
        if n.startswith('BKL'):
            return n
    return names[0]

def pick_cg(snapshot):
    names = []
    for x in snapshot.get('cg', []):
        n = x.get('name')
        if n and n not in names:
            names.append(n)
    return names[-1] if names else None

def align_route(route):
    raw = [json.loads(l) for l in open('D:/to/v2/story_raw/%s.jsonl' % route, encoding='utf-8')]
    vm = [json.loads(l) for l in open('D:/to/v2/full_snapshots/%s.jsonl' % route, encoding='utf-8')]
    a = [(r.get('speaker') or '', r.get('text') or '') for r in raw]
    b = [(r.get('speaker') or '', r.get('body') or '') for r in vm]
    sm = difflib.SequenceMatcher(None, a, b, autojunk=False)
    out = [None] * len(a)
    # helper snapshot from vm index
    def snap_at(i):
        if i < 0: i = 0
        if i >= len(vm): i = len(vm) - 1
        return vm[i]
    ops = sm.get_opcodes()
    for tag, i1, i2, j1, j2 in ops:
        if tag == 'equal':
            for k in range(i2 - i1):
                v = vm[j1 + k]
                r = raw[i1 + k]
                out[i1 + k] = {'chapter': v['chapter'], 'chapter_pc': v.get('chapter_pc', 0),
                               'chapter_title': v.get('chapter_title', ''),
                               'speaker': r.get('speaker') or '', 'body': r.get('text') or '',
                               'snapshot': v['snapshot']}
        elif tag == 'insert':  # static-only lines: inherit neighbor snapshot
            for k in range(i1, i2):
                base = snap_at(j1 - 1 if j1 > 0 else j1)
                r = raw[k]
                out[k] = {'chapter': base['chapter'], 'chapter_pc': base.get('chapter_pc', 0),
                          'chapter_title': base.get('chapter_title', ''),
                          'speaker': r.get('speaker') or '', 'body': r.get('text') or '',
                          'snapshot': base['snapshot']}
        elif tag == 'replace':
            # align proportionally within block
            na, nb = i2 - i1, j2 - j1
            for k in range(na):
                v = vm[j1 + min(nb - 1, int(k * nb / max(1, na)))] if nb else snap_at(j1 - 1)
                r = raw[i1 + k]
                out[i1 + k] = {'chapter': v['chapter'], 'chapter_pc': v.get('chapter_pc', 0),
                               'chapter_title': v.get('chapter_title', ''),
                               'speaker': r.get('speaker') or '', 'body': r.get('text') or '',
                               'snapshot': v['snapshot']}
        elif tag == 'delete':  # vm-only lines: ignore
            pass
    # Some raw entries may remain None?
    for k in range(len(out)):
        if out[k] is None:
            base = vm[min(k, len(vm) - 1)]
            r = raw[k]
            out[k] = {'chapter': base['chapter'], 'chapter_pc': base.get('chapter_pc', 0),
                      'chapter_title': base.get('chapter_title', ''),
                      'speaker': r.get('speaker') or '', 'body': r.get('text') or '',
                      'snapshot': base['snapshot']}
    # assign single sprite + collect assets
    prev_prefix = {}
    used = {'bg': set(), 'cg': set(), 'st': set()}
    for r in out:
        ch = r['chapter']
        st, np = pick_single_st(r['snapshot'], r['speaker'], prev_prefix.get(ch))
        prev_prefix[ch] = np
        r['single_st'] = st or ''
        if st: used['st'].add(st)
        bg = pick_bg(r['snapshot']); cg = pick_cg(r['snapshot'])
        r['use_bg'] = bg or ''; r['use_cg'] = cg or ''
        if bg: used['bg'].add(bg)
        if cg: used['cg'].add(cg)
    # write
    d = os.path.join(OUT, route); os.makedirs(d, exist_ok=True)
    with open(os.path.join(d, 'lines.jsonl'), 'w', encoding='utf-8') as f:
        for r in out:
            f.write(json.dumps(r, ensure_ascii=False) + '\n')
    res = {k: sorted(v) for k, v in used.items()}
    json.dump(res, open(os.path.join(d, 'resources.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    chs = []
    for r in out:
        if not chs or chs[-1][0] != r['chapter']:
            chs.append([r['chapter'], fix_title(r['chapter_title']), 0])
        chs[-1][2] += 1
    json.dump(chs, open(os.path.join(d, 'chapters.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    print('%-6s lines=%d chapters=%d bg=%d cg=%d st=%d' % (route, len(out), len(chs), len(res['bg']), len(res['cg']), len(res['st'])), flush=True)

if __name__ == '__main__':
    for rt in ROUTES:
        align_route(rt)
