#!/usr/bin/env python3
"""Run the minimal VM over TE chapter procs and dump per-dialogue-line sprite snapshots."""
import sys, re, json, os
sys.path.insert(0, 'D:/to/v2/tools')
import vm_trace as V

LUA = 'D:/to/v2/lua/cn_all.lua'
OUT = 'D:/to/v2/te_out/lines.jsonl'

L = open(LUA, encoding='utf-8').read().split('\n')
fns = {}
for i, l in enumerate(L):
    m = re.match(r'local function proc_p([0-9A-F]+)_([0-9A-F]{8})\(', l)
    if m:
        fns[int(m.group(1), 16)] = (int(m.group(2), 16), i + 1)
# function end lines
order = sorted((v[0], k) for k, v in fns.items())
ends = {}
for i, (ln, k) in enumerate(sorted((v[1], k) for k, v in fns.items())):
    pass
starts_sorted = sorted((v[1], k) for k, v in fns.items())
for i, (ln, k) in enumerate(starts_sorted):
    ends[k] = starts_sorted[i + 1][0] if i + 1 < len(starts_sorted) else len(L)

TE = sorted([p for p in fns if 0x24e <= p <= 0x276])

def chapter_title(pid):
    s = fns[pid][1] - 1
    e = ends[pid]
    for j in range(s, e):
        m = re.search(r'set_window_text\("([^"]*)"', L[j])
        if m:
            return m.group(1)
    return ''

def classify(name):
    if not name:
        return None
    if name.startswith('BK'):
        return 'bg'
    if name.startswith('EV'):
        return 'cg'
    if name.startswith('ST'):
        return 'st'
    if name.startswith('FA'):
        return 'fa'
    return 'fx'

def run():
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    fo = open(OUT, 'w', encoding='utf-8')
    stats = {}
    for pid in TE:
        pc = fns[pid][0]
        title = chapter_title(pid)
        vm = V.VM()
        try:
            vm.run(pc, max_steps=3_000_000)
        except V.Halt:
            pass
        slots = {}
        faces = {}
        face_init_map = {}
        records = []
        for ev in vm.events:
            t = ev['t']
            if t in ('sp_set', 'sp_set_ex'):
                sl = ev['slot']
                slots.pop(sl, None)
                slots[sl] = ev.get('name') or ''
            elif t == 'sp_cls':
                sl = ev['slot']
                if sl == -1:
                    slots.clear()
                else:
                    slots.pop(sl, None)
            elif t == 'face_init':
                face_init_map[ev['face_id']] = ev['sprite_slot']
            elif t == 'face_set':
                faces[ev['face_id']] = ev.get('name') or ''
            elif t == 'face_cls':
                a = ev.get('args') or [0]
                faces.pop(a[0], None)
            elif t == 'text':
                snap = {'bg': [], 'cg': [], 'st': [], 'fa': [], 'fx': []}
                for sl, nm in slots.items():
                    k = classify(nm)
                    if k:
                        snap[k].append({'slot': sl, 'name': nm})
                for fid, nm in faces.items():
                    k = classify(nm)
                    if k:
                        snap[k].append({'face_id': fid, 'name': nm})
                rec = {'chapter': 'p%04X' % pid, 'chapter_pc': pc, 'chapter_title': title,
                       'speaker': ev['name'], 'body': ev['body'], 'voice': ev.get('voice', ''),
                       'snapshot': snap}
                records.append(rec)
        for r in records:
            fo.write(json.dumps(r, ensure_ascii=False) + '\n')
        stats['p%04X' % pid] = len(records)
        print('p%04X %d lines: %s' % (pid, len(records), title[:40]))
    fo.close()
    print('total', sum(stats.values()), '->', OUT)

if __name__ == '__main__':
    run()
