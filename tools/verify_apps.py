#!/usr/bin/env python3
"""Pre-build verification for route apps: references, missing/extra files, counts, sizes."""
import os, sys, json, re, glob
APPS='D:/to/v2/apps'
ROUTES=('sakura','kadan','sophia','suisen','te')
ok_all=True
for rt in ROUTES:
    app=os.path.join(APPS,rt); src=os.path.join(app,'src')
    errs=[]
    # files count/size excluding node_modules
    files=[]
    for dp,dn,fn in os.walk(app):
        rel=os.path.relpath(dp,app)
        if rel.startswith('node_modules') or rel=='dist' or rel.startswith('build'): continue
        dn[:]=[d for d in dn if d!='node_modules' and d!='dist' and d!='build']
        for f in fn:
            p=os.path.join(dp,f); files.append((os.path.relpath(p,app), os.path.getsize(p)))
    total=sum(s for _,s in files)
    if len(files)>3000: errs.append('file count %d >3000'%len(files))
    if total>25*1048576: errs.append('unpacked size %.2fMB >25MB'%(total/1048576))
    # no engine test leftovers
    common=os.path.join(src,'common')
    for bad in ('test-assets','resource-manifest.js','character-map.js','character-face-map.js','images/logo.png','images/cover.png'):
        if os.path.exists(os.path.join(common,bad)): errs.append('leftover '+bad)
    # scene index
    idx=json.load(open(os.path.join(common,'runtime','scene-index.txt'),encoding='utf-8'))
    scenes=[]
    for cat,arr in idx.items():
        for e in arr: scenes.append(e)
    used_bg=set(); used_ev=set(); used_st=set(); used_files=set()
    for e in scenes:
        sid=e['id']; path=e['path']
        scnp=os.path.join(common,'scn',path)
        if not os.path.exists(scnp): errs.append('missing scn '+path); continue
        ops=json.load(open(scnp,encoding='utf-8'))
        sap=os.path.join(common,'runtime','scene-assets',sid+'.txt')
        if not os.path.exists(sap): errs.append('missing asset '+sid); continue
        asset=json.load(open(sap,encoding='utf-8'))
        cmap=asset.get('characterMap',{}); paths=asset.get('resourceManifest',{}).get('paths',{})
        for op in ops:
            t=op[0]
            if t==2:
                bg=op[1]
                if bg not in paths.get('bg',{}): errs.append('bg not in manifest '+sid+' '+bg)
                else:
                    p=os.path.join(src, paths['bg'][bg].lstrip('/'))
                    if not os.path.exists(p): errs.append('missing bg file '+paths['bg'][bg])
                    used_bg.add(bg); used_files.add(os.path.relpath(p,src))
            elif t==5 and op[1]:
                ev=op[1]
                if ev not in paths.get('ev',{}): errs.append('ev not in manifest '+sid+' '+ev)
                else:
                    p=os.path.join(src, paths['ev'][ev].lstrip('/'))
                    if not os.path.exists(p): errs.append('missing ev file '+paths['ev'][ev])
                    used_ev.add(ev); used_files.add(os.path.relpath(p,src))
            elif t==3:
                chars=op[3] if len(op)>3 else []
                if len(chars)>1: errs.append('more than 1 char '+sid)
                for c in chars:
                    nm=c[0]; key='%s|%s|%s'%(nm,c[2] or '',c[3] or '')
                    if key not in cmap: errs.append('char unmapped '+sid+' '+key)
                    else:
                        p=os.path.join(src, cmap[key].lstrip('/'))
                        if not os.path.exists(p): errs.append('missing sd file '+cmap[key])
                        used_st.add(nm); used_files.add(os.path.relpath(p,src))
    # extra files in bg/ev/sd
    for folder in ('bg','ev','sd'):
        d=os.path.join(common,folder)
        for f in os.listdir(d):
            rp=os.path.relpath(os.path.join(d,f),src)
            if rp not in used_files: errs.append('extra asset '+rp)
    # images only cover.jpg icon.png
    imgs=set(os.listdir(os.path.join(common,'images')))
    if imgs!={'cover.jpg','icon.png'}: errs.append('unexpected images '+str(imgs))
    # index/about checks
    idxux=open(os.path.join(src,'pages','index','index.ux'),encoding='utf-8').read()
    if 'home-logo' in idxux or 'game-title' in idxux: errs.append('index still has logo/title')
    if 'cover.jpg' not in idxux: errs.append('index cover not jpg')
    about=open(os.path.join(src,'pages','about','about.ux'),encoding='utf-8').read()
    if 'YJYAWA' not in about or '2104694394' not in about: errs.append('about author missing')
    det=open(os.path.join(src,'pages','detail','detail.ux'),encoding='utf-8').read()
    if 'object-fit: contain' not in det: errs.append('detail sprite fit not contain')
    man=json.load(open(os.path.join(src,'manifest.json'),encoding='utf-8'))
    print('%-6s pkg=%s files=%d size=%.2fMB scenes=%d bg=%d ev=%d sd=%d errs=%d' % (
        rt, man['package'], len(files), total/1048576, len(scenes), len(used_bg), len(used_ev), len(used_st), len(errs)))
    for x in errs[:15]: print('   ERR', x)
    if errs: ok_all=False
print('ALL OK' if ok_all else 'HAS ERRORS')
