#!/usr/bin/env python3
"""Static story extractor for the decompiled PAL script (cn_all.lua)."""
import re, sys, json

LUA = 'D:/to/v2/lua/cn_all.lua'
TEXT = 'D:/to/v2/refdata/cn/TEXT.DAT'

L = open(LUA, encoding='utf-8').read().split('\n')

# ---------- functions ----------
fns = {}
order = []
for i, l in enumerate(L):
    m = re.match(r'local function (proc_[A-Za-z0-9_]+)\(\)', l)
    if m:
        if order:
            fns[order[-1]][1] = i
        fns[m.group(1)] = [i, None]
        order.append(m.group(1))
fns[order[-1]][1] = len(L)

_by_pid = {}
for name in order:
    m = re.match(r'proc_p([0-9A-F]+)_([0-9A-F]{8})$', name)
    if m:
        _by_pid.setdefault(int(m.group(1), 16), name)

# ---------- TEXT.DAT ----------
_tb = open(TEXT, 'rb').read()
def text_at(off):
    try:
        end = _tb.index(bytes([0]), off + 4)
        enc = "cp932" if off < 2148954 else "gbk"
        return _tb[off + 4:end].decode(enc, "replace")
    except Exception:
        return None

# ---------- lua literal ----------
def lua_str(s):
    """Parse a Lua string literal at start of s; return (value, rest)."""
    assert s[0] == '"', s[:20]
    i = 1; out = []
    while i < len(s):
        c = s[i]
        if c == chr(92):
            n = s[i+1]
            if n == 'n': out.append(chr(10)); i += 2; continue
            if n == 'r': out.append(chr(13)); i += 2; continue
            if n == 't': out.append(chr(9)); i += 2; continue
            if n == chr(92): out.append(chr(92)); i += 2; continue
            if n == '"': out.append('"'); i += 2; continue
            if n.isdigit():
                j = i + 1; num = ''
                while j < len(s) and s[j].isdigit() and len(num) < 3:
                    num += s[j]; j += 1
                out.append(chr(int(num))); i = j; continue
            out.append(n); i += 2; continue
        if c == '"':
            return ''.join(out), i + 1
        out.append(c); i += 1
    return ''.join(out), i

def split_args(inner):
    args = []; cur = ''; depth = 0; i = 0
    while i < len(inner):
        c = inner[i]
        if c == '"':
            j = i + 1
            while j < len(inner):
                if inner[j] == chr(92): j += 2; continue
                if inner[j] == '"': j += 1; break
                j += 1
            cur += inner[i:j]; i = j; continue
        if c in '([': depth += 1
        elif c in ')]': depth -= 1
        if c == ',' and depth == 0:
            args.append(cur.strip()); cur = ''; i += 1; continue
        cur += c; i += 1
    args.append(cur.strip())
    return args

def parse_literal(a):
    if a.startswith('"'):
        return lua_str(a)[0]
    return a

# ---------- walker ----------
class Walker:
    def __init__(self, choices=None, verbose=False):
        self.choices = list(choices or [])
        self.choice_i = 0
        self.events = []
        self.verbose = verbose
        self.choice_log = []
        self.uncovered = None

    def emit_text(self, kind, inner, fn, line_no):
        args = split_args(inner)
        # text(mode, body, name, voice)
        if len(args) < 4:
            return
        body = parse_literal(args[1]); name = parse_literal(args[2])
        if not isinstance(body, str):
            body = '<<' + body + '>>'
        self.events.append({'kind': kind, 'speaker': name, 'text': body,
                            'fn': fn, 'line': line_no, 'args': args})

    def handle_select(self, i, e, fn):
        opts = []; v = {}
        j = i + 1; commit_line = None
        while j < e:
            st = L[j].strip()
            m = re.match(r'^v(\d+) = (0x[0-9A-Fa-f]+|\d+)$', st)
            if m:
                v[int(m.group(1))] = int(m.group(2), 0)
            if st.startswith('select_set('):
                opts.append((v.get(2), v.get(3)))
            if st.startswith('select_commit('):
                commit_line = j; j += 1; break
            j += 1
        if commit_line is None:
            return j
        if not opts:
            # helper-based selection: constant pairs text_off, target_pid assigned to v1
            consts = []
            for k in range(i + 1, commit_line):
                mm = re.match(r'^v1 = (0x[0-9A-Fa-f]+|\d+)$', L[k].strip())
                if mm:
                    consts.append(int(mm.group(1), 0))
            for a in range(0, len(consts) - 1, 2):
                opts.append((consts[a], consts[a + 1]))
        info = {'fn': fn, 'line': i + 1, 'options': []}
        for (toff, tpid) in opts:
            info['options'].append({'text': text_at(toff) if toff else None,
                                    'text_off': toff, 'target_pid': tpid})
        self.choice_log.append(info)
        # choose
        chosen = None
        if self.choice_i < len(self.choices):
            rule = self.choices[self.choice_i]
            self.choice_i += 1
            for k, o in enumerate(info['options']):
                if rule == '*' or (o['text'] and rule in o['text']):
                    chosen = k; break
            if chosen is None:
                raise SystemExit('choice rule %r matches none of %r (fn=%s line=%d)' % (
                    rule, [o['text'] for o in info['options']], fn, i + 1))
        else:
            self.uncovered = (fn, i + 1, [o['text'] for o in info['options']])
            return None
        info['chosen'] = chosen
        tpid = info['options'][chosen]['target_pid']
        if chosen == 0:
            return j  # fallthrough after commit is option 0's block
        target_fn = _by_pid.get(tpid)
        if not target_fn:
            raise SystemExit('no target function for pid %r' % (tpid,))
        self.walk_fn(target_fn)
        return None  # branch returns from the chapter function

    def walk_fn(self, name, depth=0):
        if depth > 40:
            return
        s, e = fns[name]
        i = s + 1
        back_edges = 0
        while i < e:
            st = L[i].strip()
            if st.startswith('-- back-edge to '):
                # loop back to the block marker matching the label pc suffix
                lab = st.rsplit('_', 1)[-1].strip()
                if back_edges < 8:
                    target = None
                    for k in range(s + 1, e):
                        if L[k].strip().startswith('-- @pc 0x' + lab.upper()):
                            target = k + 1; break
                    if target is not None:
                        back_edges += 1
                        i = target
                        continue
                return
            if st.startswith('select('):
                nxt = self.handle_select(i, e, name)
                if nxt is None:
                    return
                i = nxt
                continue
            if st.startswith('text(') or st.startswith('text_w('):
                inner = st[st.index('(') + 1:-1]
                self.emit_text(st.split('(')[0], inner, name, i + 1)
                i += 1
                continue
            m = re.match(r'^(proc_[A-Za-z0-9_]+)\(\)$', st)
            if m and m.group(1) in fns:
                self.walk_fn(m.group(1), depth + 1)
            i += 1

def chapter_procs(pid_lo, pid_hi):
    return [n for p, n in sorted(_by_pid.items()) if pid_lo <= p <= pid_hi]

ROUTES = {
    'common':  [(0x69, 0x6f), (0x75, 0xd1)],
    'sakura':  [(0x69, 0x6f), (0x75, 0xd1), (0xdc, 0x137)],
    'kadan':   [(0x69, 0x6f), (0x75, 0xd1), (0x13a, 0x190)],
    'sophia':  [(0x69, 0x6f), (0x75, 0xd1), (0x192, 0x1ee)],
    'suisen':  [(0x69, 0x6f), (0x75, 0xd1), (0x1f0, 0x24c)],
    'te':      [(0x69, 0x6f), (0x75, 0xd1), (0x24e, 0x276)],
}
ROUTE_CHOICES = {
    'sakura': ['想见夜乃学姐', '学生会室', '完成血的使命'],
    'kadan':  ['因为对学生会有兴趣', '*', '探寻爱情', '关于探索委员会的活动'],
    'sophia': ['因为对学生会有兴趣', '教室', '培养友情', '友情很重要', '我是这么想的'],
    'suisen': ['因为对学生会有兴趣', '家中', '保护妹妹', '水仙'],
    'te':     [],
}
TE_CHAPTERS = [(0x24e, 0x276)]

if __name__ == '__main__':
    mode = sys.argv[1] if len(sys.argv) > 1 else 'test'
    if mode == 'prologue':
        w = Walker([])
        for n in chapter_procs(0x69, 0x6f):
            w.walk_fn(n)
        print('prologue events', len(w.events))
        with open('D:/to/v2/logs/static_prologue.tsv', 'w', encoding='utf-8') as f:
            for ev in w.events:
                f.write('%s\t%s\n' % (ev['speaker'].replace(chr(9),' '), ev['text'].replace(chr(9),' ')))
        # print choice log if any
        for c in w.choice_log: print(c)
    elif mode == 'routes':
        out_dir = 'D:/to/v2/story_raw'
        import os
        os.makedirs(out_dir, exist_ok=True)
        for route in ('sakura', 'kadan', 'sophia', 'suisen', 'te'):
            w = Walker(ROUTE_CHOICES[route])
            ranges = TE_CHAPTERS if route == 'te' else ROUTES[route]
            for lo, hi in ranges:
                for n in chapter_procs(lo, hi):
                    w.walk_fn(n)
            print(route, 'events', len(w.events), 'choices', len(w.choice_log))
            for c in w.choice_log:
                print('   ', c['fn'], [(o['text'], o['target_pid']) for o in c['options']], '->', c.get('chosen'))
            with open(out_dir + '/' + route + '.jsonl', 'w', encoding='utf-8') as f:
                for ev in w.events:
                    f.write(json.dumps(ev, ensure_ascii=False) + chr(10))
            with open(out_dir + '/' + route + '_choices.json', 'w', encoding='utf-8') as f:
                json.dump(w.choice_log, f, ensure_ascii=False, indent=1)
    else:
        print('use: extract_story.py prologue|routes')
