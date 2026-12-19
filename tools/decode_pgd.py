import subprocess, os, json, time
EXE = 'D:/to/ref/target/release/dump-pgd.exe'
ROOT = 'D:/to/v2/root'
res = json.load(open('D:/to/v2/te_out/resources.json', encoding='utf-8'))
jobs = []
for n in res['cg']:
    jobs.append((n, 'D:/to/v2/te_out/raw/cg/%s.png' % n))
for n in res['st']:
    jobs.append((n, 'D:/to/v2/te_out/raw/st/%s.png' % n))
ok = 0; fail = []
t0 = time.time()
for i, (n, out) in enumerate(jobs):
    if os.path.exists(out) and os.path.getsize(out) > 1000:
        ok += 1; continue
    try:
        r = subprocess.run([EXE, ROOT, n + '.PGD', out, '--nls', 'gbk'],
                           capture_output=True, timeout=60)
        if r.returncode != 0 or not os.path.exists(out):
            fail.append((n, (r.stderr or b'')[-200:].decode('utf-8', 'replace')))
        else:
            ok += 1
    except subprocess.TimeoutExpired:
        fail.append((n, 'timeout'))
    if i % 20 == 0:
        print('progress %d/%d ok=%d fail=%d elapsed=%.0fs' % (i, len(jobs), ok, len(fail), time.time() - t0), flush=True)
print('DONE ok=%d fail=%d elapsed=%.0fs' % (ok, len(fail), time.time() - t0))
for f in fail[:20]: print('FAIL', f)
