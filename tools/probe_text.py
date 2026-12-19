import sys, struct
sys.stdout.reconfigure(encoding='gbk', errors='replace')
sys.path.insert(0, 'D:/to/v2/tools')
from textdat import load
jb, jc, jp = load('D:/to/data/TEXT.DAT', 'cp932')
# 找日文“緊急速報”
for i, (rid, off, s) in enumerate(jp):
    if '緊急速報' in s or '荒川区' in s:
        print('JP rec idx %d key %d (%#x) off %#x : %s' % (i, rid, rid, off, s[:50]))
b = open('D:/to/v2/refdata/base_jp/SCRIPT.SRC', 'rb').read()
c = open('D:/to/v2/refdata/cn/SCRIPT.SRC', 'rb').read()
by_key = {r[0]: (r[1], r[2]) for r in jp}
by_off = {r[1]: r[2] for r in jp}
ws = sorted(set(i // 4 for i in range(len(b)) if b[i] != c[i]))
cb, cc, cn = load('D:/to/v2/refdata/cn/TEXT.DAT', 'gbk')
cn_off = {r[1]: r[2] for r in cn}
print('--- 开篇函数内 前 12 个改动点：JP 值的两种解释 vs CN ---')
for w in ws[:12]:
    jv = struct.unpack('<I', b[w*4:w*4+4])[0]; cv = struct.unpack('<I', c[w*4:w*4+4])[0]
    as_key = by_key.get(jv, (None, '<无此 key>'))[1]
    o = jv
    as_off = jb[o+4:jb.index(b'\0', o+4)].decode('cp932', 'replace') if o + 4 < len(jb) else '<越界>'
    print('%#x JP=%#x' % (w*4, jv))
    print('    按key : %s' % as_key[:60])
    print('    按偏移: %s' % as_off[:60])
    print('    CN   : %s' % cn_off.get(cv, '?')[:40])
