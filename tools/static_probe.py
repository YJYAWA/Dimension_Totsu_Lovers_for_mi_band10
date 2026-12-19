import re, sys, json
sys.stdout.reconfigure(encoding='utf-8')
L = open('D:/to/v2/lua/cn.lua', encoding='utf-8').read().split('\n')
fns = {}
cur = None
for i, l in enumerate(L):
    m = re.match(r'local function (proc_[A-Za-z0-9_]+)\(', l)
    if m:
        cur = m.group(1); fns[cur] = [i, None]
    elif l.startswith('local function ') and cur:
        fns[cur][1] = i; cur = None
starts = sorted((v[0], k) for k, v in fns.items())
for idx, (s, k) in enumerate(starts):
    fns[k][1] = starts[idx+1][0] if idx+1 < len(starts) else len(L)

text_re = re.compile(r'^\s*(text|text_w)\(\d+, "(.*)", "(.*)", ".*"\)')
call_re = re.compile(r'^(proc_[A-Za-z0-9_]+)\(\)')
# per-fn body scan: list of (kind, data)
body = {}
reach = {}
for name,(s,e) in fns.items():
    evs = []
    has = False
    for k in range(s+1, e):
        ml = text_re.match(L[k])
        if ml:
            evs.append(('T', ml.group(2), ml.group(3), k+1)); has = True; continue
        mc = call_re.match(L[k].strip())
        if mc and mc.group(1) in fns:
            evs.append(('C', mc.group(1), k+1))
    body[name] = evs
    reach[name] = has
changed = True
while changed:
    changed = False
    for name, evs in body.items():
        if not reach[name]:
            for ev in evs:
                if ev[0]=='C' and reach.get(ev[1]):
                    reach[name] = True; changed = True; break

events = []
active = set()
count_calls = 0
def walk(name):
    global count_calls
    count_calls += 1
    if name in active or not reach.get(name): return
    active.add(name)
    for ev in body[name]:
        if ev[0]=='T':
            events.append((ev[1], ev[2], ev[3]))
        else:
            walk(ev[1])
    active.discard(name)

walk('proc_00000334')
print('functions', len(fns), 'reach_text', sum(1 for v in reach.values() if v))
print('events', len(events), 'walk calls', count_calls)
out = []
for i, ev in enumerate(events[:60]):
    out.append('%d %s | %s  (L%d)' % (i+1, ev[0][:70], ev[1], ev[2]))
open('D:/to/v2/logs/static_probe.txt','w',encoding='utf-8').write('\n'.join('%s\t%s\t%s'%ev for ev in events))
print('written logs/static_probe.txt', len(events))
