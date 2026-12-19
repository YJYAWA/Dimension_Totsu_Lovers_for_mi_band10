"""全量验证：脚本里的文本值 = TEXT.DAT 记录的字节偏移。
判据：CN 追加记录的 key 应等于 JP 中“按偏移”取到的记录的 key。"""
import sys, struct
sys.stdout.reconfigure(encoding='gbk', errors='replace')
def records(path):
    b = open(path, 'rb').read()
    count = struct.unpack('<I', b[12:16])[0]
    recs = []; off = 16
    while off + 4 <= len(b):
        rid = struct.unpack('<I', b[off:off+4])[0]
        end = b.index(b'\0', off + 4)
        recs.append((rid, off)); off = end + 1
        if len(recs) > 3_000_000: break
    return b, count, recs
jb, jc, jp = records('D:/to/data/TEXT.DAT')
cb, cc, cn = records('D:/to/v2/refdata/cn/TEXT.DAT')
jp_off_key = dict((o, k) for k, o in jp)
cn_off_key = dict((o, k) for k, o in cn)
b = open('D:/to/v2/refdata/base_jp/SCRIPT.SRC', 'rb').read()
c = open('D:/to/v2/refdata/cn/SCRIPT.SRC', 'rb').read()
ws = sorted(set(i // 4 for i in range(len(b)) if b[i] != c[i]))
as_off = as_key = neither = 0
for w in ws:
    jv = struct.unpack('<I', b[w*4:w*4+4])[0]; cv = struct.unpack('<I', c[w*4:w*4+4])[0]
    k_cn = cn_off_key.get(cv)
    if jp_off_key.get(jv) == k_cn: as_off += 1
    elif jv == k_cn: as_key += 1
    else: neither += 1
print('改动点 %d 个：按偏移匹配 %d，按编号匹配 %d，都不匹配 %d' % (len(ws), as_off, as_key, neither))
# 全脚本角度：JP 脚本里每个 push + text 类 extcall 的值是否都落在记录边界上？
starts = set(o for _, o in jp)
vals = [struct.unpack('<I', b[w*4:w*4+4])[0] for w in ws]
print('JP 值落在记录边界: %d / %d' % (sum(1 for v in vals if v in starts), len(vals)))
print('CN 值落在记录边界: %d / %d' % (sum(1 for w in ws if struct.unpack("<I", c[w*4:w*4+4])[0] in cn_off_key), len(ws)))
