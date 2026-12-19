"""TEXT.DAT 解析：头 16 字节（magic[12]+count u32），记录 = [u32 id][字符串\0]。"""
import struct

def load(path, enc):
    b = open(path, 'rb').read()
    assert b[:12] in (b'_TEXT_LIST__', b'$TEXT_LIST__'), b[:12]
    count = struct.unpack('<I', b[12:16])[0]
    recs = []          # (id, str_offset, string)   str_offset = id 字段所在偏移
    off = 16
    while off + 4 <= len(b):
        rid = struct.unpack('<I', b[off:off + 4])[0]
        end = b.index(b'\0', off + 4)
        s = b[off + 4:end].decode(enc, 'replace')
        recs.append((rid, off, s))
        off = end + 1
    return b, count, recs

def has_cn(s):
    return any('\u4e00' <= c <= '\u9fff' and c not in '亜唖娃阿哀愛挨悪扱宛嵐安案暗以衣位囲医依委威為畏胃尉異移萎偉椅彙意違維慰遺' for c in s)

if __name__ == '__main__':
    jb, jc, jp = load('D:/to/data/TEXT.DAT', 'cp932')
    cb, cc, cn = load('D:/to/data/TEXT.DAT.cn', 'gbk')
    print('JP: count field %d, records %d, file %d, last off %d' % (jc, len(jp), len(jb), jp[-1][1]))
    print('CN: count field %d, records %d, file %d, last off %d' % (cc, len(cn), len(cb), cn[-1][1]))
    ids = [r[0] for r in jp]
    print('JP ids sorted unique:', ids == sorted(set(ids)), 'min', min(ids), 'max', max(ids))
    cids = [r[0] for r in cn]
    print('CN ids sorted unique:', cids == sorted(set(cids)), 'min', min(cids), 'max', max(cids))
    print('JP first 2.1MB == CN first 2.1MB?', jb[:2148942] == cb[:2148942], jb[:2148954] == cb[:2148954])
    # CN 文件里哪里开始出现中文
    first_cn = next(i for i, r in enumerate(cn) if has_cn(r[2]))
    print('CN: first CJK-simplified-only record idx', first_cn, 'off', hex(cn[first_cn][1]), 'id', cn[first_cn][0], cn[first_cn][2][:40])
    print('CN records whose offset < len(jb):', sum(1 for r in cn if r[1] < len(jb)))
    for i, r in enumerate(cn):
        if r[1] in (0x20cb4f, 0x20cbb3, 0x20cbbe, 0x20cbeb):
            print('CN rec idx', i, 'off', hex(r[1]), 'id', r[0], repr(r[2][:50]))
