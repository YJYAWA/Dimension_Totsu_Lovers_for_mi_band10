import sys, json
sys.path.insert(0, 'D:/to')
import pac
res = json.load(open('D:/to/v2/te_out/resources.json', encoding='utf-8'))
GAME = 'E:/gal/旅行箱/[PC]ディメンション凸ラバース/'
def index(pacname):
    data, entries = pac.read_index(GAME + pacname)
    idx = {}
    for e in entries:
        nm = e['name'].upper()
        stem, _, ext = nm.rpartition('.')
        idx.setdefault(stem, []).append((e['name'], e['size']))
    return idx, data, entries

need = {}
for key, fn, root_stem in (('bg', 'bk.pac', ''), ('cg', 'ev.pac', ''), ('st', 'st.pac', '')):
    idx, _, _ = index(fn)
    missing = []
    found = {}
    for n in res[key]:
        up = n.upper()
        if up in idx:
            found[n] = idx[up]
        else:
            missing.append(n)
    print(key, 'need', len(res[key]), 'found', len(found), 'missing', missing[:20])
    need[key] = found
json.dump({k: {n: v for n, v in d.items()} for k, d in need.items()}, open('D:/to/v2/te_out/pac_map.json', 'w'), indent=1)
