#!/usr/bin/env python3
"""Assemble 5 standalone route apps: cleaned engine + alloc_out + processed assets + basic dedup (<=1% pixel diff)."""
import os, sys, json, re, shutil
sys.path.insert(0, 'D:/to/v2/pylibs311')
from PIL import Image
import numpy as np

ENGINE = 'D:/引擎'
APPS = 'D:/to/v2/apps'
ALLOC = 'D:/to/v2/alloc_out'
PROC = 'D:/to/v2/route_assets/proc'
DOWNLOADS = 'C:/Users/Administrator/Downloads'
APP_NAME = 'ディメンション凸ラバース!!'
# max mean-absolute pixel difference (%) allowed when merging similar assets
DEDUP_TH = 1.0      # bg / st（既有阈值，不动立绘像素质量）
DEDUP_TH_CG = 5.0   # CG 采用 5% 相似去重（最终方案）
ROUTE_META = {
    'sakura': {'pkg': 'com.yjyawa.dtl.sakura', 'image': '樱.png', 'label': '樱线'},
    'kadan':  {'pkg': 'com.yjyawa.dtl.kadan',  'image': '华淡.jpg', 'label': '华淡线'},
    'sophia': {'pkg': 'com.yjyawa.dtl.sophia', 'image': '索菲亚.png', 'label': '索菲亚线'},
    'suisen': {'pkg': 'com.yjyawa.dtl.suisen', 'image': '水仙.png', 'label': '水仙线'},
    'te':     {'pkg': 'com.yjyawa.dtl.te',     'image': 'te.png', 'label': '真结局'},
}
ABOUT = {
    'title': APP_NAME,
    'subtitle': '小米手环10 简体中文移植版',
    'infoRows': [
        {'label': '原版名称', 'value': 'ディメンション凸ラバース!! / 超次元恋人!!'},
        {'label': '移植制作', 'value': 'github:@YJYAWA  QQ:2104694394'},
        {'label': '汉化来源', 'value': 'DeepSeek v4-flash 初翻 + Qwen3.6-plus 校对 简体中文补丁'},
    ],
    'intro': '本作是 CRYSTALiA（クリスタリア）出品的视觉小说《ディメンション凸ラバース!!》的小米手环10 移植版。故事以第二横滨市为舞台，围绕主人公「槐」与学园中的少女们展开，在反现实与日常交织的剧情中推进各条路线。',
    'disclaimer': '本作品为个人学习交流用的非官方移植，仅供已持有原版游戏的用户使用；原作美术资源、剧本及版权归 CRYSTALiA（クリスタリア）及相关权利方所有。请勿用于任何商业用途，下载后请于 24 小时内删除。移植：github:@YJYAWA（QQ:2104694394）。',
    'r18Warning': '原作包含 R18 内容。请在符合当地法律法规及年龄限制的前提下阅读；未成年人请勿使用。',
}

def js_obj(obj):
    return json.dumps(obj, ensure_ascii=False)

def clean_text(t):
    t = (t or '').replace('<br>', '\n')
    t = re.sub(r'<[^>]+>', '', t)
    return t

def load_route(route):
    lines = [json.loads(l) for l in open(os.path.join(ALLOC, route, 'lines.jsonl'), encoding='utf-8')]
    chapters = json.load(open(os.path.join(ALLOC, route, 'chapters.json'), encoding='utf-8'))
    res = json.load(open(os.path.join(ALLOC, route, 'resources.json'), encoding='utf-8'))
    return lines, chapters, res

def _arr(path, mode):
    return np.array(Image.open(path).convert(mode), dtype=np.int16)

def compute_dedup(route, res):
    """Greedy similarity dedup: merge assets whose normalized mean-abs pixel diff is <= DEDUP_TH."""
    report = {}
    maps = {}
    def run_kind(kind, names, folder, ext, mode, group_fn, th):
        cache = {}
        def load(n):
            if n not in cache:
                cache[n] = _arr(os.path.join(PROC, folder, n + ext), mode)
            return cache[n]
        mapping = {}
        groups = {}
        for n in sorted(names):
            groups.setdefault(group_fn(n), []).append(n)
        merged = 0; max_mae = 0.0
        for _, glist in groups.items():
            reps = []; rep_arr = {}
            for n in glist:
                a = load(n); best = None; bd = None
                for r in reps:
                    b = rep_arr[r]
                    if b.shape != a.shape: continue
                    d = float(abs(a - b).mean() / 255 * 100)
                    if d <= th and (bd is None or d < bd):
                        best = r; bd = d
                if best is None:
                    reps.append(n); rep_arr[n] = a; mapping[n] = n
                else:
                    mapping[n] = best; merged += 1; max_mae = max(max_mae, bd)
        maps[kind] = mapping
        report[kind] = {'total': len(names), 'kept': len(set(mapping.values())), 'merged': merged, 'max_mae_pct': round(max_mae, 3), 'threshold_pct': th}
    run_kind('bg', res['bg'], 'bg', '.jpg', 'RGB', lambda n: 'all', DEDUP_TH)
    run_kind('cg', res['cg'], 'ev', '.jpg', 'RGB', lambda n: 'all', DEDUP_TH_CG)
    run_kind('st', res['st'], 'sd', '.png', 'RGBA', lambda n: n[:5], DEDUP_TH)
    json.dump({'threshold_pct': DEDUP_TH, 'report': report}, open(os.path.join(ALLOC, route, 'dedup.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    return maps, report

def build_scn(route, app_src, dedup):
    lines, chapters, res = load_route(route)
    scn_dir = os.path.join(app_src, 'common', 'scn')
    rt_dir = os.path.join(app_src, 'common', 'runtime')
    sa_dir = os.path.join(rt_dir, 'scene-assets')
    os.makedirs(scn_dir, exist_ok=True); os.makedirs(sa_dir, exist_ok=True)
    d_bg = dedup['bg']; d_cg = dedup['cg']; d_st = dedup['st']
    grouped = []
    for r in lines:
        if not grouped or grouped[-1][0] != r['chapter']:
            grouped.append([r['chapter'], []])
        grouped[-1][1].append(r)
    title_by_pid = {}
    for pid, title, cnt in chapters:
        title_by_pid.setdefault(pid, title)
    idx = {'main': []}
    all_bg = set(); all_ev = set(); all_st = set()
    for n, (pid, rows) in enumerate(grouped, 1):
        sid = '%03d' % n
        title = title_by_pid.get(pid) or pid
        ops = [[1, title]]
        cur_bg = None; cur_cg = None; last_bg = None
        scene_bg = set(); scene_ev = set(); scene_st = set()
        for r in rows:
            bg = r.get('use_bg') or ''
            cg = r.get('use_cg') or ''
            if cg:
                if cg != cur_cg:
                    ops.append([5, cg]); cur_cg = cg; scene_ev.add(cg)
                if bg: last_bg = bg
            else:
                if cur_cg:
                    ops.append([5, '']); cur_cg = None
                if bg: last_bg = bg
                if last_bg and last_bg != cur_bg:
                    ops.append([2, last_bg]); cur_bg = last_bg; scene_bg.add(last_bg)
            st = r.get('single_st') or ''
            chars = [[st, '中', '', '']] if st else []
            if st: scene_st.add(st)
            ops.append([3, r.get('speaker') or '', clean_text(r.get('body') or ''), chars])
        all_bg.update(scene_bg); all_ev.update(scene_ev); all_st.update(scene_st)
        with open(os.path.join(scn_dir, sid + '.txt'), 'w', encoding='utf-8') as f:
            json.dump(ops, f, ensure_ascii=False)
        idx['main'].append({'id': sid, 'path': sid + '.txt'})
        asset = {
            'characterMap': {('%s||' % s): '/common/sd/%s.png' % d_st.get(s, s) for s in sorted(scene_st)},
            'characterFaceMap': {},
            'resourceManifest': {'paths': {
                'bg': {b: '/common/bg/%s.jpg' % d_bg.get(b, b) for b in sorted(scene_bg)},
                'ev': {e: '/common/ev/%s.jpg' % d_cg.get(e, e) for e in sorted(scene_ev)},
                'sd': {},
                'overlay': {},
            }},
        }
        with open(os.path.join(sa_dir, sid + '.txt'), 'w', encoding='utf-8') as f:
            json.dump(asset, f, ensure_ascii=False)
    json.dump(idx, open(os.path.join(rt_dir, 'scene-index.txt'), 'w', encoding='utf-8'), ensure_ascii=False)
    reps = sorted({d_cg.get(n, n) for n in res['cg']})
    items = [{'id': n.lower(), 'title': n, 'src': '/common/ev/%s.jpg' % n, 'size': None} for n in reps]
    cat = '// Generated for DTL port.\nconst ITEMS = ' + json.dumps(items, ensure_ascii=False, indent=2) + "\n" + '''const GROUP = { id: 'all', title: '全部CG' }
export function getCgGroups() {
  return [{ id: GROUP.id, title: GROUP.title, items: ITEMS.map((it) => ({ id: it.id, title: it.title, src: it.src, size: it.size })) }]
}
export function getCgGroup(groupId) {
  return getCgGroups().find((g) => g.id === groupId) || null
}
export function getCgItem(groupId, index) {
  const group = getCgGroup(groupId)
  const i = Number(index)
  return group && Number.isInteger(i) && group.items[i] ? group.items[i] : null
}
export default { getCgGroups, getCgGroup, getCgItem }
'''
    open(os.path.join(app_src, 'common', 'cg-catalog.js'), 'w', encoding='utf-8').write(cat)
    return res, len(grouped)

def make_images(route, app_src):
    meta = ROUTE_META[route]
    imgdir = os.path.join(app_src, 'common', 'images')
    os.makedirs(imgdir, exist_ok=True)
    for f in os.listdir(imgdir): os.remove(os.path.join(imgdir, f))
    src = os.path.join(DOWNLOADS, meta['image'])
    im = Image.open(src).convert('RGB')
    w, h = im.size
    cw = round(h * 0.7)
    if cw > w:
        ch = round(w / 0.7); t = max(0, (h - ch) // 2); box = (0, t, w, min(h, t + ch))
    else:
        l = max(0, (w - cw) // 2); box = (l, 0, min(w, l + cw), h)
    cover = im.crop(box).resize((336, 480), Image.LANCZOS)
    cover.save(os.path.join(imgdir, 'cover.jpg'), 'JPEG', quality=20, optimize=True)
    s = min(w, h); l = (w - s) // 2; t = (h - s) // 2
    icon = im.crop((l, t, l + s, t + s)).resize((160, 160), Image.LANCZOS)
    icon.save(os.path.join(imgdir, 'icon.png'), 'PNG', optimize=True)

def copy_assets(route, app_src, res, dedup):
    for folder, srckey, ext in (('bg', 'bg', '.jpg'), ('ev', 'cg', '.jpg'), ('sd', 'st', '.png')):
        d = os.path.join(app_src, 'common', folder)
        os.makedirs(d, exist_ok=True)
        mapping = dedup[srckey]
        copied = set()
        for n in res.get(srckey, []):
            canon = mapping.get(n, n)
            if canon in copied: continue
            sp = os.path.join(PROC, folder, canon + ext)
            if not os.path.exists(sp):
                print('MISSING processed asset', route, folder, canon)
                continue
            shutil.copy2(sp, os.path.join(d, canon + ext)); copied.add(canon)

def patch_engine_files(route, app_dir):
    src = os.path.join(app_dir, 'src')
    meta = ROUTE_META[route]
    mp = os.path.join(src, 'manifest.json')
    m = json.load(open(mp, encoding='utf-8'))
    m['package'] = meta['pkg']; m['name'] = APP_NAME; m['versionName'] = '1.0'; m['versionCode'] = 1
    m['icon'] = '/common/images/icon.png'
    json.dump(m, open(mp, 'w', encoding='utf-8'), ensure_ascii=False, indent=2)
    open(os.path.join(src, 'common', 'game-config.js'), 'w', encoding='utf-8').write(
        "export default {\n  title: %s,\n  about: %s\n}\n" % (js_obj(APP_NAME), js_obj(ABOUT['intro'])))
    ip = os.path.join(src, 'pages', 'index', 'index.ux')
    s = open(ip, encoding='utf-8').read()
    s = s.replace('src="/common/images/cover.png"', 'src="/common/images/cover.jpg"')
    s = re.sub(r'\s*<image[^>]*class="home-logo"[^>]*></image>', '', s, count=1)
    s = re.sub(r'\s*<text class="game-title">\{\{title\}\}</text>', '', s, count=1)
    s = chr(10).join(l for l in s.split(chr(10)) if '.home-logo' not in l and '.game-title' not in l)
    open(ip, 'w', encoding='utf-8').write(s)
    ap = os.path.join(src, 'pages', 'about', 'about.ux')
    s = open(ap, encoding='utf-8').read()
    priv = "  private: {\n    title: %s,\n    subtitle: %s,\n    infoRows: %s,\n    intro: %s,\n    disclaimer: %s,\n    r18Warning: %s\n  },\n" % (
        js_obj(ABOUT['title']), js_obj(ABOUT['subtitle']), json.dumps(ABOUT['infoRows'], ensure_ascii=False, indent=6),
        js_obj(ABOUT['intro']), js_obj(ABOUT['disclaimer']), js_obj(ABOUT['r18Warning']))
    s2, n = re.subn(r'  private: \{.*?\n  \},\n  back\(\)', priv + '  back()', s, count=1, flags=re.S)
    if n != 1: print('WARN about.ux private replace failed', route)
    open(ap, 'w', encoding='utf-8').write(s2)
    dp = os.path.join(src, 'pages', 'detail', 'detail.ux')
    s = open(dp, encoding='utf-8').read()
    s = s.replace("storyId: 'vela-vn-shell'", "storyId: 'dimtotsu-%s'" % route)
    s = s.replace('.person-layer { position: absolute; top: 0px; left: 0px; width: 100%; height: 100%; object-fit: fill; }',
                  '.person-layer { position: absolute; top: 0px; left: 0px; width: 100%; height: 100%; object-fit: contain; }')
    s = s.replace('.person-single { top: 3px; left: -18px; width: 248px; height: 308px; }',
                  '.person-single { top: 0px; left: -18px; width: 248px; height: 303px; }')
    open(dp, 'w', encoding='utf-8').write(s)
    for f in ('character-map.js', 'character-face-map.js', 'resource-manifest.js'):
        p = os.path.join(src, 'common', f)
        if os.path.exists(p): os.remove(p)

def assemble(route):
    app_dir = os.path.join(APPS, route)
    if os.path.isdir(app_dir): shutil.rmtree(app_dir)
    os.makedirs(app_dir)
    shutil.copytree(os.path.join(ENGINE, 'src'), os.path.join(app_dir, 'src'))
    shutil.copy2(os.path.join(ENGINE, 'package.json'), os.path.join(app_dir, 'package.json'))
    src = os.path.join(app_dir, 'src')
    for sub in ('test-assets',):
        p = os.path.join(src, 'common', sub)
        if os.path.isdir(p): shutil.rmtree(p)
    for sub in ('scn', 'runtime'):
        p = os.path.join(src, 'common', sub)
        if os.path.isdir(p): shutil.rmtree(p)
    for sub in ('bg', 'ev', 'sd', 'overlay'):
        p = os.path.join(src, 'common', sub)
        if os.path.isdir(p): shutil.rmtree(p)
    patch_engine_files(route, app_dir)
    make_images(route, src)
    lines, chapters, res = load_route(route)
    dedup, report = compute_dedup(route, res)
    build_scn(route, src, dedup)
    copy_assets(route, src, res, dedup)
    nm = os.path.join(app_dir, 'node_modules')
    target = 'C:\\Users\\Administrator\\WorkBuddy\\2026-11-01-14-28-00\\app\\node_modules'
    os.system('cmd /c mklink /J "%s" "%s" >nul' % (nm, target))
    print(route, 'assembled chapters', len(chapters), 'dedup', report, flush=True)

if __name__ == '__main__':
    os.makedirs(APPS, exist_ok=True)
    for rt in ('sakura', 'kadan', 'sophia', 'suisen', 'te'):
        assemble(rt)
