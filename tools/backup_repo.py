#!/usr/bin/env python3
"""Full-repo zip backup of D:/to/v2 -> backups/repo_<timestamp>_<tag>.zip (skips backups/ and symlinks)."""
import os, sys, zipfile, time
ROOT = 'D:/to/v2'
def make_backup(tag='change'):
    bdir = os.path.join(ROOT, 'backups'); os.makedirs(bdir, exist_ok=True)
    ts = time.strftime('%Y%m%d_%H%M%S')
    safe = ''.join(c if c.isalnum() or c in '-_' else '_' for c in tag)[:40]
    zpath = os.path.join(bdir, 'repo_%s_%s.zip' % (ts, safe))
    n = 0; t0 = time.time()
    with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED, compresslevel=1) as z:
        for dirpath, dirnames, filenames in os.walk(ROOT):
            rel = os.path.relpath(dirpath, ROOT)
            if rel == 'backups' or rel.startswith('backups' + os.sep):
                dirnames[:] = []; continue
            dirnames[:] = [d for d in dirnames if not os.path.islink(os.path.join(dirpath, d))]
            for f in filenames:
                p = os.path.join(dirpath, f)
                if os.path.islink(p): continue
                z.write(p, os.path.relpath(p, ROOT)); n += 1
    print('BACKUP', zpath, n, 'files', '%.1fMB' % (os.path.getsize(zpath) / 1048576), 'in %.1fs' % (time.time() - t0))
    return zpath
if __name__ == '__main__':
    make_backup(sys.argv[1] if len(sys.argv) > 1 else 'change')
