#!/usr/bin/env python3
"""Extract raw bg/cg/st needed by alloc_out routes into route_assets/raw (full original quality)."""
import os, sys, json, subprocess, shutil, time
from concurrent.futures import ThreadPoolExecutor, as_completed
sys.path.insert(0, 'D:/to'); import pac
ROOT = 'D:/to/v2/root'; DUMP = 'D:/to/ref/target/release/dump-pgd.exe'
OUT = 'D:/to/v2/route_assets/raw'
for d in ('bg','cg','st'): os.makedirs(os.path.join(OUT,d), exist_ok=True)
u = {'bg': set(), 'cg': set(), 'st': set()}
for rt in ('sakura','kadan','sophia','suisen','te'):
    r = json.load(open('D:/to/v2/alloc_out/%s/resources.json' % rt, encoding='utf-8'))
    for k in u: u[k].update(r[k])
# bg from pac
data, entries = pac.read_index('D:/to/v2/root/bk.pac')
bidx = {e['name'].upper().rsplit('.',1)[0]: e for e in entries}
bgjobs = []
for n in sorted(u['bg']):
    out = os.path.join(OUT, 'bg', n + '.jpg')
    if os.path.exists(out) or os.path.exists('D:/to/v2/te_out/raw/bg/%s.jpg' % n): continue
    e = bidx.get(n.upper())
    if not e: print('BG MISSING in pac:', n); continue
    open(out, 'wb').write(data[e['offset']:e['offset']+e['size']]); bgjobs.append(n)
print('bg extracted', len(bgjobs), 'missing-in-pac done', flush=True)
def one(kind, n):
    out = os.path.join(OUT, kind, n + '.png')
    old = 'D:/to/v2/te_out/raw/%s/%s.png' % ('cg' if kind=='cg' else 'st', n)
    if os.path.exists(out) and os.path.getsize(out) > 100: return (kind, n, 'exists')
    if os.path.exists(old) and os.path.getsize(old) > 100:
        shutil.copy2(old, out); return (kind, n, 'copied')
    try:
        r = subprocess.run([DUMP, ROOT, n + '.PGD', out, '--nls', 'gbk'], capture_output=True, timeout=90)
    except Exception as e:
        return (kind, n, 'ERR ' + str(e)[:60])
    if os.path.exists(out) and os.path.getsize(out) > 100: return (kind, n, 'ok')
    return (kind, n, 'FAIL ' + (r.stderr or b'')[-100:].decode('utf-8','replace'))
jobs = [('cg', n) for n in sorted(u['cg'])] + [('st', n) for n in sorted(u['st'])]
t0 = time.time(); ok = 0; fails = []
with ThreadPoolExecutor(max_workers=12) as ex:
    futs = [ex.submit(one, k, n) for k, n in jobs]
    for i, f in enumerate(as_completed(futs), 1):
        k, n, st = f.result()
        if st.startswith(('ok','exists','copied')): ok += 1
        else: fails.append((k, n, st))
        if i % 150 == 0: print('progress %d/%d ok=%d fails=%d %.0fs' % (i, len(jobs), ok, len(fails), time.time()-t0), flush=True)
print('DONE ok=%d fails=%d %.0fs' % (ok, len(fails), time.time()-t0))
for x in fails[:20]: print('FAIL', x)
