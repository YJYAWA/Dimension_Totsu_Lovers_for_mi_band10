#!/usr/bin/env python3
"""Dump per-line bg/cg/st/fa snapshots for each route's own chapter procs (no select chapters)."""
import sys, re, json, os, time
sys.path.insert(0, 'D:/to/v2/tools')
import vm_trace as V

LUA = 'D:/to/v2/lua/cn_all.lua'
OUTDIR = 'D:/to/v2/route_snapshots'
os.makedirs(OUTDIR, exist_ok=True)
L = open(LUA, encoding='utf-8').read().split('\n')
fns = {}; order = []
for i, l in enumerate(L):
    m = re.match(r'local function proc_p([0-9A-F]+)_([0-9A-F]{8})\(', l)
    if m:
        pid = int(m.group(1), 16); fns[pid] = (int(m.group(2), 16), i + 1); order.append((pid, i + 1))
order.sort(key=lambda x: x[1]); ends = {}
for k, (pid, ln) in enumerate(order):
    ends[pid] = order[k + 1][1] if k + 1 < len(order) else len(L)

def title(pid):
    s, e = fns[pid][1] - 1, ends[pid]
    for j in range(s, e):
        m = re.search(r'set_window_text\("([^"]*)"', L[j])
        if m: return m.group(1)
    return ''

def has_select(pid):
    s, e = fns[pid][1] - 1, ends[pid]
    for j in range(s, e):
        st = L[j].strip()
        if st.startswith('select(') or st.startswith('select_commit('): return True
    return False

def classify(name):
    if not name: return None
    if name.startswith('BK'): return 'bg'
    if name.startswith('EV'): return 'cg'
    if name.startswith('ST'): return 'st'
    if name.startswith('FA'): return 'fa'
    return 'fx'

ROUTES = {
    'sakura': (0xdc, 0x137),
    'kadan':  (0x13a, 0x190),
    'sophia': (0x192, 0x1ee),
    'suisen': (0x1f0, 0x24c),
    'te':     (0x24e, 0x276),
}

def run_chapter(pid):
    pc = fns[pid][0]; vm = V.VM()
    try: vm.run(pc, max_steps=3_000_000)
    except V.Halt: pass
    slots = {}; faces = {}; records = []
    for ev in vm.events:
        t = ev['t']
        if t in ('sp_set', 'sp_set_ex'):
            sl = ev['slot']; slots.pop(sl, None); slots[sl] = ev.get('name') or ''
        elif t == 'sp_cls':
            sl = ev['slot']
            if sl == -1: slots.clear()
            else: slots.pop(sl, None)
        elif t == 'face_set':
            faces[ev['face_id']] = ev.get('name') or ''
        elif t == 'face_cls':
            a = ev.get('args') or [0]; faces.pop(a[0], None)
        elif t == 'text':
            snap = {'bg': [], 'cg': [], 'st': [], 'fa': [], 'fx': []}
            for sl, nm in slots.items():
                k = classify(nm)
                if k: snap[k].append({'slot': sl, 'name': nm})
            for fid, nm in faces.items():
                k = classify(nm)
                if k: snap[k].append({'face_id': fid, 'name': nm})
            records.append({'chapter': 'p%04X' % pid, 'chapter_pc': pc, 'chapter_title': title(pid),
                            'speaker': ev['name'], 'body': ev['body'], 'voice': ev.get('voice', ''),
                            'snapshot': snap})
    return records

def main():
    for route, (lo, hi) in ROUTES.items():
        if route == 'te':
            src = 'D:/to/v2/te_out/lines.jsonl'
            data = open(src, encoding='utf-8').read()
            open(os.path.join(OUTDIR, 'te.jsonl'), 'w', encoding='utf-8').write(data)
            print('te copied', sum(1 for _ in open(os.path.join(OUTDIR, 'te.jsonl'), encoding='utf-8')))
            continue
        fo = open(os.path.join(OUTDIR, route + '.jsonl'), 'w', encoding='utf-8')
        total = 0; skipped = []
        t0 = time.time()
        for pid in sorted(p for p in fns if lo <= p <= hi):
            if not title(pid): continue
            if has_select(pid):
                skipped.append('p%04X' % pid); continue
            try:
                recs = run_chapter(pid)
            except Exception as e:
                skipped.append('p%04X(ERR %s)' % (pid, str(e)[:40])); continue
            for r in recs: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
            total += len(recs)
        fo.close()
        print('%s lines=%d skipped=%s %.1fs' % (route, total, skipped, time.time() - t0))

if __name__ == '__main__':
    main()
