#!/usr/bin/env python3
"""Full-route VM snapshots: common chapters + route chapters, with select choices and mem_sys[14]=1 (include H-scene text)."""
import sys, re, json, os, time
sys.path.insert(0, 'D:/to/v2/tools')
import vm_trace as V

LUA = 'D:/to/v2/lua/cn_all.lua'
OUTDIR = 'D:/to/v2/full_snapshots'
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

def chapters(lo, hi):
    return [p for p in sorted(fns) if lo <= p <= hi and title(p)]

COMMON = chapters(0x69, 0x6f) + chapters(0x75, 0xd1)
ROUTES = {
    'sakura': chapters(0xdc, 0x137),
    'kadan':  chapters(0x13a, 0x190),
    'sophia': chapters(0x192, 0x1ee),
    'suisen': chapters(0x1f0, 0x24c),
    'te':     chapters(0x24e, 0x276),
}
RULES = {
    'sakura': ['想见夜乃学姐', '学生会室', '完成血的使命'],
    'kadan':  ['因为对学生会有兴趣', '*', '探寻爱情', '关于探索委员会的活动', '关于探索委员会的活动'],
    'sophia': ['因为对学生会有兴趣', '教室', '培养友情', '友情很重要', '我是这么想的'],
    'suisen': ['因为对学生会有兴趣', '家中', '保护妹妹', '水仙'],
    'te': [],
}

def classify(name):
    if not name: return None
    if name.startswith('BK'): return 'bg'
    if name.startswith('EV'): return 'cg'
    if name.startswith('ST'): return 'st'
    if name.startswith('FA'): return 'fa'
    return 'fx'

def run_chapter(pid, rules, idx_state):
    pc = fns[pid][0]; vm = V.VM()
    vm.system_mem[14] = 1  # include H-scene conditional blocks
    vm.select_rules = list(rules); vm.select_index = idx_state[0]
    try: vm.run(pc, max_steps=8_000_000)
    except V.Halt: pass
    except Exception as e:
        print('  ERR p%04X %r' % (pid, e), flush=True)
    idx_state[0] = vm.select_index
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
    for route in ('sakura', 'kadan', 'sophia', 'suisen', 'te'):
        t0 = time.time()
        chs = (ROUTES[route] if route == 'te' else (COMMON + ROUTES[route]))
        fo = open(os.path.join(OUTDIR, route + '.jsonl'), 'w', encoding='utf-8')
        idx_state = [0]; total = 0
        for pid in chs:
            recs = run_chapter(pid, RULES[route], idx_state)
            for r in recs: fo.write(json.dumps(r, ensure_ascii=False) + '\n')
            total += len(recs)
        fo.close()
        # compare text sequence with static story_raw
        vm_texts = []
        for l in open(os.path.join(OUTDIR, route + '.jsonl'), encoding='utf-8'):
            r = json.loads(l); vm_texts.append(((r['speaker'] or ''), (r['body'] or '')))
        raw = []
        for l in open('D:/to/v2/story_raw/%s.jsonl' % route, encoding='utf-8'):
            r = json.loads(l); raw.append(((r.get('speaker') or ''), (r.get('text') or '')))
        # compare sets & LCS-ish first mismatch
        same = sum(1 for a, b in zip(vm_texts, raw) if a == b)
        print('%-6s chapters=%d lines=%d static=%d exact_prefix=%d choices_used=%d/%d %.1fs' % (
            route, len(chs), total, len(raw), same, idx_state[0], len(RULES[route]), time.time() - t0), flush=True)
        # report first diff indices
        n = min(len(vm_texts), len(raw))
        diffs = [i for i in range(n) if vm_texts[i] != raw[i]]
        if len(vm_texts) != len(raw) or diffs:
            print('   len_diff', len(vm_texts) - len(raw), 'first_diffs', diffs[:5], flush=True)
            if diffs:
                i = diffs[0]; print('   vm:', vm_texts[i], 'raw:', raw[i], flush=True)

if __name__ == '__main__':
    main()
