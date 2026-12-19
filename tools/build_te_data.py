#!/usr/bin/env python3
"""Convert TE line snapshots into witch-vela engine data files (scn / scene-index / scene-assets)."""
import json, os, re

LINES = 'D:/to/v2/te_out/lines.jsonl'
OUT = 'D:/to/v2/te_out'

def fix_title(t):
    try:
        return t.encode('gbk').decode('cp932')
    except Exception:
        return t

def clean_text(t):
    t = t.replace('<br>', '\n')
    t = re.sub(r'<[^>]+>', '', t)
    return t

def pick_bg(names):
    if not names:
        return None
    for n in names:
        if n.startswith('BKL'):
            return n
    return names[0]

def main():
    recs = [json.loads(l) for l in open(LINES, encoding='utf-8')]
    chapters = []
    cur = None
    for r in recs:
        if cur is None or cur['chapter'] != r['chapter']:
            cur = {'chapter': r['chapter'], 'title': fix_title(r['chapter_title']), 'lines': []}
            chapters.append(cur)
        cur['lines'].append(r)
    os.makedirs(os.path.join(OUT, 'scn'), exist_ok=True)
    os.makedirs(os.path.join(OUT, 'scene-assets'), exist_ok=True)
    for _d in (os.path.join(OUT, 'scn'), os.path.join(OUT, 'scene-assets')):
        for _f in os.listdir(_d):
            if _f.endswith('.txt'): os.remove(os.path.join(_d, _f))

    scene_index = {'common': []}
    all_bg = set(); all_cg = set(); all_st = set()
    total_ops = 0
    for idx, ch in enumerate(chapters, 1):
        sid = '%03d' % idx
        ops = []
        title = ch['title']
        # strip leading "NNN_" numeric prefix for display title, keep rest
        m = re.match(r'^\d+_(.*)$', title)
        disp_title = m.group(1) if m else title
        _fw = str.maketrans('０１２３４５６７８９', '0123456789')
        if disp_title.startswith('グランドルート'):
            num = disp_title.split('：')[-1].translate(_fw)
            disp_title = '真结局 ' + num
        elif disp_title.startswith('水仙ルート'):
            disp_title = '水仙线·尾声'
        ops.append([1, disp_title])
        cur_bg = None; cur_cg = None
        for r in ch['lines']:
            snap = r['snapshot']
            bg_names = [x['name'] for x in snap['bg']]
            cg_names = []
            for x in snap['cg']:
                if x['name'] not in cg_names:
                    cg_names.append(x['name'])
            bg = pick_bg(bg_names)
            cg = cg_names[-1] if cg_names else None
            # background / cg state ops
            if cg:
                if cg != cur_cg:
                    ops.append([5, cg]); cur_cg = cg
                    all_cg.add(cg)
                if bg and bg != cur_bg:
                    # remember desired bg without clearing the CG display
                    cur_bg_pending = bg
                    # only emit when cg is cleared (handled below); stash for after
                    pending_bg = bg
                else:
                    pending_bg = None
            else:
                pending_bg = bg
                if cur_cg is not None:
                    ops.append([5, '']); cur_cg = None
            if pending_bg and pending_bg != cur_bg:
                ops.append([2, pending_bg]); cur_bg = pending_bg; all_bg.add(pending_bg)
            # characters: keep every sprite slot present in the snapshot, no dedup / no truncation
            st_names = [x['name'] for x in snap['st']]
            chars = [[n, 'center', '', ''] for n in st_names]
            for n in st_names:
                all_st.add(n)
            speaker = (r.get('speaker') or '').strip()
            text = clean_text(r.get('body') or '')
            ops.append([3, speaker, text, chars])
        total_ops += len(ops)
        with open(os.path.join(OUT, 'scn', sid + '.txt'), 'w', encoding='utf-8') as f:
            json.dump(ops, f, ensure_ascii=False)
        scene_index['common'].append({'id': sid, 'path': sid + '.txt'})

    with open(os.path.join(OUT, 'scene-index.txt'), 'w', encoding='utf-8') as f:
        json.dump(scene_index, f, ensure_ascii=False)

    # resources
    res = {'bg': sorted(all_bg), 'cg': sorted(all_cg), 'st': sorted(all_st)}
    with open(os.path.join(OUT, 'resources.json'), 'w', encoding='utf-8') as f:
        json.dump(res, f, ensure_ascii=False, indent=1)

    # scene-assets per scene: build maps from resources actually referenced in that scene
    global_char_map = {'%s||' % n: '/common/sd/%s.png' % n for n in res['st']}
    global_bg_paths = {n: '/common/bg/%s.png' % n for n in res['bg']}
    global_ev_paths = {n: '/common/ev/%s.jpg' % n for n in res['cg']}
    for idx, ch in enumerate(chapters, 1):
        sid = '%03d' % idx
        ops = json.load(open(os.path.join(OUT, 'scn', sid + '.txt'), encoding='utf-8'))
        bgs = set(); cgs = set(); sts = set()
        for op in ops:
            if op[0] == 2: bgs.add(op[1])
            elif op[0] == 5 and op[1]: cgs.add(op[1])
            elif op[0] == 3:
                for c in op[3]:
                    sts.add(c[0])
        asset = {
            'characterMap': {('%s||' % n): global_char_map['%s||' % n] for n in sts},
            'characterFaceMap': {},
            'resourceManifest': {'paths': {
                'bg': {n: global_bg_paths[n] for n in bgs},
                'ev': {n: global_ev_paths[n] for n in cgs},
                'sd': {},
                'overlay': {},
            }},
        }
        with open(os.path.join(OUT, 'scene-assets', sid + '.txt'), 'w', encoding='utf-8') as f:
            json.dump(asset, f, ensure_ascii=False)

    print('chapters', len(chapters), 'total_ops', total_ops)
    print('bg', len(res['bg']), 'cg', len(res['cg']), 'st', len(res['st']))
    print('titles:')
    for i, ch in enumerate(chapters[:4], 1):
        print('  %03d %s' % (i, ch['title']))

if __name__ == '__main__':
    main()
