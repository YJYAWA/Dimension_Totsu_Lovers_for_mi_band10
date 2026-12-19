#!/usr/bin/env python3
"""Minimal SoftPAL bytecode interpreter used only to read sprite/text "
"events statically (no rendering, no game loop)."""
import sys, struct, math, json, random

INS = 'D:/to/v2/tmp/insn.txt'
SIGS = 'D:/to/v2/tmp/extsigs.txt'
POINT = 'D:/to/v2/refdata/cn/POINT.DAT'
MEM = 'D:/to/v2/refdata/cn/MEM.DAT'
TEXT = 'D:/to/v2/refdata/cn/TEXT.DAT'
FILE = 'D:/to/v2/refdata/cn/FILE.DAT'

# ---------- data ----------
_pb = open(POINT, 'rb').read()
_arr = list(struct.unpack('<%dI' % ((len(_pb) - 16) // 4), _pb[16:16 + ((len(_pb) - 16) // 4) * 4]))
_NPT = len(_arr)
def resolve(pid):
    if not pid or pid > _NPT:
        return None
    return 12 + _arr[_NPT - pid]

_tb = open(TEXT, 'rb').read()
def text_at(off):
    if off in (0, 0x0FFFFFFF, -1) or off & 0xFFFFFFFF == 0x0FFFFFFF:
        return ''
    if off & 0x10000000:
        return '<dyn:%08X>' % (off & 0xFFFFFFFF)
    try:
        end = _tb.index(b'\0', off + 4)
        enc = 'cp932' if off < 2148954 else 'gbk'
        return _tb[off + 4:end].decode(enc, 'replace')
    except Exception:
        return None

_fb = open(FILE, 'rb').read()
def file_slot_name(v):
    v = v & 0xFFFFFFFF
    if v == 0x0FFFFFFF:
        return ''
    n = (len(_fb) - 16) // 32
    if 0 <= v < n:
        off = 16 + v * 32
        raw = _fb[off:off + 32].split(b'\0')[0]
        try:
            return raw.decode('cp932')
        except Exception:
            return raw.decode('gbk', 'replace')
    return None

_sig_pop = {}
_obs_pop = {}
for l in open(SIGS, encoding='utf-8'):
    p = l.split(None, 3)
    if len(p) >= 3:
        try:
            cat, idx, pop = int(p[0]), int(p[1]), int(p[2])
        except Exception:
            continue
        nm = p[3].strip() if len(p) > 3 else ''
        k = (cat, idx)
        if nm.startswith('observed_'):
            _obs_pop[k] = pop
        else:
            _sig_pop[k] = max(_sig_pop.get(k, 0), pop)
_sigs = {}
for k in set(_sig_pop) | set(_obs_pop):
    v = _sig_pop.get(k, 0)
    if v <= 0:
        v = _obs_pop.get(k, 0)
    _sigs[k] = v

_FORCE_POP = {(3, 19): 5, (3, 20): 4, (3, 23): 1}
try:
    _rep = json.load(open('D:/to/v2/lua/cn_report.json', encoding='utf-8'))
    _ARGC = {int(x['pc'], 16): x.get('arg_count', 0) for x in _rep.get('sequence', [])}
except Exception:
    _ARGC = {}

# instructions
insns = {}
_pcs = []
for l in open(INS, encoding='utf-8'):
    p = l.split()
    if not p:
        continue
    pc = int(p[0], 16)
    if p[1] == 'D':
        insns[pc] = ('D', int(p[2], 16))
    else:
        insns[pc] = ('P', int(p[2], 16), p[3:])
    _pcs.append(pc)
_pcs.sort()
_nextpc = {}
for i, p in enumerate(_pcs):
    _nextpc[p] = _pcs[i + 1] if i + 1 < len(_pcs) else None

def i32(x):
    x &= 0xFFFFFFFF
    return x - 0x100000000 if x & 0x80000000 else x

_mem_bytes = open(MEM, 'rb').read()
_mem_words = list(struct.unpack('<%di' % (len(_mem_bytes) // 4), _mem_bytes[:(len(_mem_bytes) // 4) * 4]))

class Halt(Exception):
    pass

class VM:
    def __init__(self, trace_text=False):
        self.vars = [0] * 0x10000
        self.user_mem = [0] * 0x10000
        self.system_mem = [0] * 0x10000
        self.temp_mem = [0] * 0x10000
        self.mem_dat = list(_mem_words)
        self.stack = []
        self.argument_stack = []
        self.argument_base = 0
        self.call_stack = []
        self.pc = 0
        self.steps = 0
        self.events = []
        self.trace_text = trace_text
        self.unknown_ext = {}
        self.texts = []
        self.select_rules = []
        self.select_index = 0
        self.select_options = []
        self.pending_pc = None

    # ----- operands -----
    def _dec(self, raw):
        return raw & 0xF0000000, raw & 0xFFFF, (raw >> 16) & 0xFFF, raw

    def read_operand(self, raw):
        tag, lo, bank, _ = self._dec(raw)
        if tag == 0x00000000 or tag >= 0xA0000000:
            return i32(raw)
        if tag == 0x40000000:
            return self.vars[lo]
        if tag == 0x30000000:
            return self.stack[lo] if lo < len(self.stack) else 0
        if tag == 0x80000000:
            idx = len(self.argument_stack) - lo
            if idx < 0 or idx >= len(self.argument_stack):
                return 0
            return self.argument_stack[idx]
        if tag == 0x90000000:
            return self.argument_base
        if tag == 0x10000000:
            idx = self.vars[lo]
            return self.user_mem[idx] if 0 <= idx < len(self.user_mem) else 0
        if tag == 0x20000000:
            idx = self.vars[lo]
            return self.system_mem[idx] if 0 <= idx < len(self.system_mem) else 0
        if tag == 0x50000000:
            base = bank + self.argument_base if bank != 0 else 0
            idx = i32(base + self.vars[lo])
            if idx < 0 or idx >= len(self.temp_mem):
                return 0
            return self.temp_mem[idx]
        if tag == 0x60000000:
            idx = i32(bank + self.vars[lo] + 4)
            if idx < 0:
                return 0
            if idx >= len(self.mem_dat):
                self.mem_dat.extend([0] * (idx + 1 - len(self.mem_dat)))
            return self.mem_dat[idx]
        if tag == 0x70000000:
            pi = bank + 4
            loaded = self.mem_dat[pi] if 0 <= pi < len(self.mem_dat) else 0
            inner = ((loaded & 0xFFFFFFFF) >> 16) & 0xFFF
            idx = i32(inner + self.vars[lo] + 4)
            if idx < 0:
                return 0
            if idx >= len(self.mem_dat):
                self.mem_dat.extend([0] * (idx + 1 - len(self.mem_dat)))
            return self.mem_dat[idx]
        return 0

    def write_operand(self, raw, value):
        value = i32(value)
        tag, lo, bank, _ = self._dec(raw)
        if tag == 0x40000000:
            self.vars[lo] = value
        elif tag == 0x30000000:
            while len(self.stack) <= lo:
                self.stack.append(0)
            self.stack[lo] = value
        elif tag == 0x90000000:
            self.argument_base = value
        elif tag == 0x10000000:
            idx = self.vars[lo]
            if 0 <= idx < len(self.user_mem):
                self.user_mem[idx] = value
        elif tag == 0x20000000:
            idx = self.vars[lo]
            if 0 <= idx < len(self.system_mem):
                self.system_mem[idx] = value
        elif tag == 0x50000000:
            base = bank + self.argument_base if bank != 0 else 0
            idx = i32(base + self.vars[lo])
            if idx < 0:
                return
            if idx >= len(self.temp_mem):
                self.temp_mem.extend([0] * (idx + 1 - len(self.temp_mem)))
            self.temp_mem[idx] = value
        elif tag == 0x60000000:
            idx = i32(bank + self.vars[lo] + 4)
            if idx < 0:
                return
            if idx >= len(self.mem_dat):
                self.mem_dat.extend([0] * (idx + 1 - len(self.mem_dat)))
            self.mem_dat[idx] = value
        elif tag == 0x70000000:
            pi = bank + 4
            loaded = self.mem_dat[pi] if 0 <= pi < len(self.mem_dat) else 0
            inner = ((loaded & 0xFFFFFFFF) >> 16) & 0xFFF
            idx = i32(inner + self.vars[lo] + 4)
            if idx < 0:
                return
            if idx >= len(self.mem_dat):
                self.mem_dat.extend([0] * (idx + 1 - len(self.mem_dat)))
            self.mem_dat[idx] = value
        elif tag == 0x80000000:
            idx = len(self.argument_stack) - lo
            if 0 <= idx < len(self.argument_stack):
                self.argument_stack[idx] = value

    # ----- execution -----
    def run(self, pc, max_steps=5_000_000, stop_ret_depth=0):
        self.pc = pc
        while True:
            if self.steps >= max_steps:
                raise RuntimeError('step limit at pc=%x' % self.pc)
            self.steps += 1
            ins = insns.get(self.pc)
            if ins is None:
                raise RuntimeError('bad pc %x' % self.pc)
            if ins[0] == 'D':
                self.pc = _nextpc[self.pc]
                continue
            op = ins[1]; args = ins[2]; cur = self.pc
            nxt = _nextpc[cur]
            if op == 1:  # mov
                self.write_operand(int(args[0][1:], 16), self.read_operand(int(args[1][1:], 16)))
                self.pc = nxt
            elif op in (2, 3, 4, 5, 6, 7, 8, 12, 13, 14, 15, 16, 17, 18, 19, 26, 27, 28):
                d = int(args[0][1:], 16); s = int(args[1][1:], 16)
                lhs = self.read_operand(d); rhs = self.read_operand(s)
                if op == 2: v = lhs + rhs
                elif op == 3: v = lhs - rhs
                elif op == 4: v = lhs * rhs
                elif op == 5:
                    if rhs == 0: raise RuntimeError('div0')
                    v = int(math.trunc(lhs / rhs))
                elif op == 6: v = i32(lhs & rhs)
                elif op == 7: v = i32(i32(lhs) | i32(rhs))
                elif op == 8: v = i32(lhs ^ rhs)
                elif op == 12: v = 1 if lhs == rhs else 0
                elif op == 13: v = 1 if lhs != rhs else 0
                elif op == 14: v = 1 if lhs <= rhs else 0
                elif op == 15: v = 1 if lhs >= rhs else 0
                elif op == 16: v = 1 if lhs < rhs else 0
                elif op == 17: v = 1 if lhs > rhs else 0
                elif op == 18: v = 1 if (lhs != 0 or rhs != 0) else 0
                elif op == 19: v = 1 if (lhs != 0 and rhs != 0) else 0
                elif op == 26:
                    if rhs == 0: raise RuntimeError('mod0')
                    v = int(math.fmod(lhs, rhs))
                elif op == 27: v = i32((lhs << (rhs & 31)) & 0xFFFFFFFF)
                elif op == 28: v = i32((lhs & 0xFFFFFFFF) >> (rhs & 31))
                self.write_operand(d, v)
                self.pc = nxt
            elif op == 20 or op == 29:  # lnot_slot / neg_slot: RawSlot arg r<raw>
                raw = int(args[0][1:], 16)
                slot = raw & 0xFFFF
                v = self.vars[slot]
                self.vars[slot] = (1 if v == 0 else 0) if op == 20 else i32(-v)
                self.pc = nxt
            elif op == 9:  # jmp_point operand q<raw>
                raw = int(args[0][1:], 16)
                pid = self.read_operand(raw) & 0xFFFFFFFF
                tgt = resolve(pid)
                if tgt is None: raise RuntimeError('jmp bad point %x at %x' % (pid, cur))
                self.pc = tgt
            elif op == 10:  # jf_point point, cond
                pid = int(args[0][1:], 16)
                cond = int(args[1][1:], 16)
                if self.read_operand(cond) == 0:
                    tgt = resolve(pid)
                    if tgt is None: raise RuntimeError('jf bad point %x at %x' % (pid, cur))
                    self.pc = tgt
                else:
                    self.pc = nxt
            elif op == 11:  # gosub_point (registered_softpal/totsulover: operand is evaluated)
                raw = int(args[0][1:], 16)
                pid = self.read_operand(raw) & 0xFFFFFFFF
                tgt = resolve(pid)
                if tgt is None: raise RuntimeError('gosub bad point %x at %x' % (pid, cur))
                self.call_stack.append(nxt)
                self.pc = tgt
            elif op == 21:  # end
                raise Halt()
            elif op == 22:  # nop
                self.pc = nxt
            elif op == 23:  # extcall
                cat, idx = args[0][1:].split(':')
                cat = int(cat, 16); idx = int(idx, 16)
                dst = int(args[1][1:], 16)
                res = self.extcall(cat, idx, cur)
                if res is None:
                    raise Halt()
                if dst < len(self.vars):
                    self.vars[dst] = i32(res)
                if self.pending_pc is not None:
                    self.pc = self.pending_pc
                    self.pending_pc = None
                else:
                    self.pc = nxt
            elif op == 24:  # ret
                if self.call_stack:
                    self.pc = self.call_stack.pop()
                else:
                    raise Halt()
            elif op == 25:  # reset_adv
                self.pc = nxt
            elif op == 30:  # pop dst
                v = self.stack.pop() if self.stack else 0
                self.write_operand(int(args[0][1:], 16), v)
                self.pc = nxt
            elif op == 31:  # push src
                self.stack.append(self.read_operand(int(args[0][1:], 16)))
                self.pc = nxt
            elif op == 32:  # pack_args count-operand
                count = self.read_operand(int(args[0][1:], 16))
                packed = []
                for _ in range(count):
                    packed.append(self.stack.pop() if self.stack else 0)
                self.argument_stack.extend(packed)
                self.stack.append(len(self.argument_stack))
                self.pc = nxt
            elif op == 33:  # drop_args
                count = self.read_operand(int(args[0][1:], 16))
                if count > 0:
                    del self.argument_stack[len(self.argument_stack) - count:]
                if self.stack:
                    self.stack.pop()
                self.pc = nxt
            else:
                raise RuntimeError('unsupported opcode %d at pc=%x' % (op, cur))

    def extcall(self, cat, idx, pc):
        if (cat, idx) == (9, 62):
            # observed: random-number helper (callers use '& 63' and loop until 0)
            return random.randint(0, 63)
        pop = _ARGC.get(pc)
        if pop is None:
            pop = _FORCE_POP.get((cat, idx), _sigs.get((cat, idx)))
        if pop is None:
            key = (cat, idx)
            self.unknown_ext[key] = self.unknown_ext.get(key, 0) + 1
            pop = 0
        args = []
        for _ in range(pop):
            args.append(self.stack.pop() if self.stack else 0)
        if (cat, idx) == (6, 2):  # select_set: args pop order [text_off, target_pid, ...]
            self.select_options.append({'text_off': args[0] if args else 0,
                                        'target_pid': (args[1] if len(args) > 1 else 0) & 0xFFFFFFFF})
            return 0
        if (cat, idx) == (6, 3):  # select_commit: choose option and jump to its resolved point
            opts = self.select_options or []
            chosen = 0
            if self.select_rules and self.select_index < len(self.select_rules):
                rule = self.select_rules[self.select_index]
                self.select_index += 1
                for k, o in enumerate(opts):
                    txt = text_at(o['text_off']) or ''
                    if rule == '*' or rule in txt:
                        chosen = k; break
            if opts and 0 <= chosen < len(opts):
                tgt = resolve(opts[chosen]['target_pid'])
                if tgt is not None:
                    self.pending_pc = tgt
            self.select_options = []
            return 0
        if (cat, idx) == (2, 2) or (cat, idx) == (2, 15):
            ordered = list(reversed(args))
            text_id = ordered[1] if len(ordered) > 1 else 0
            name_id = ordered[2] if len(ordered) > 2 else 0
            voice_id = ordered[3] if len(ordered) > 3 else 0
            body = text_at(text_id)
            name = text_at(name_id) if name_id not in (0, 0x0FFFFFFF) else ''
            voice = ''
            if voice_id not in (0, 0x0FFFFFFF):
                vn = file_slot_name(voice_id)
                voice = vn if vn else ''
            ev = {'t': 'text', 'pc': pc, 'name': name, 'body': body, 'voice': voice}
            self.events.append(ev)
            if self.trace_text:
                print('TEXT', repr(name), repr(body)[:80])
            return 1
        if (cat, idx) == (3, 3):  # sp_set_ex: pop order [name, slot, x, y, z]
            name_val, slot, x, y, z = (args + [0, 0, 0, 0, 0])[:5]
            nm = file_slot_name(name_val)
            self.events.append({'t': 'sp_set_ex', 'pc': pc, 'slot': i32(slot), 'name': nm,
                                'name_val': name_val & 0xFFFFFFFF, 'x': i32(x), 'y': i32(y), 'z': i32(z)})
            return 1
        if (cat, idx) == (3, 2):  # sp_set: pop [name, slot, x, y]
            name_val, slot, x, y = (args + [0, 0, 0, 0])[:4]
            nm = file_slot_name(name_val)
            self.events.append({'t': 'sp_set', 'pc': pc, 'slot': i32(slot), 'name': nm,
                                'name_val': name_val & 0xFFFFFFFF, 'x': i32(x), 'y': i32(y)})
            return 1
        if (cat, idx) == (3, 19):  # face_init(face_id, sprite_slot, cx, cy, prio)
            a = (args + [0, 0, 0, 0, 0])[:5]
            self.events.append({'t': 'face_init', 'pc': pc, 'face_id': i32(a[0]), 'sprite_slot': i32(a[1]),
                                'cx': i32(a[2]), 'cy': i32(a[3]), 'prio': i32(a[4])})
            return 1
        if (cat, idx) == (3, 20):  # face_set(name, face_id, dx, dy)
            a = (args + [0, 0, 0, 0])[:4]
            nm = file_slot_name(a[0])
            self.events.append({'t': 'face_set', 'pc': pc, 'name': nm, 'name_val': a[0] & 0xFFFFFFFF,
                                'face_id': i32(a[1]), 'dx': i32(a[2]), 'dy': i32(a[3])})
            return 1
        if (cat, idx) == (3, 23):  # face_cls
            self.events.append({'t': 'face_cls', 'pc': pc, 'args': list(args)})
            return 1
        if (cat, idx) in ((3, 5), (3, 11), (3, 13)):
            self.events.append({'t': 'sp_cls', 'pc': pc, 'slot': i32(args[0]) if args else 0})
            return 1
        if (cat, idx) == (3, 6):  # sp_set_alpha: pop [alpha, slot]? check sig order below
            a0 = args[0] if args else 0
            a1 = args[1] if len(args) > 1 else 0
            self.events.append({'t': 'sp_alpha', 'pc': pc, 'a0': i32(a0), 'a1': i32(a1)})
            return 1
        if (cat, idx) == (3, 21) or (cat, idx) == (3, 26) or (cat, idx) == (3, 29) or (cat, idx) == (3, 30):
            self.events.append({'t': 'sp_other', 'pc': pc, 'cat': cat, 'idx': idx, 'args': list(args)})
            return 1
        # default
        return 0


if __name__ == '__main__':
    start = int(sys.argv[1], 16) if len(sys.argv) > 1 else 0x633F40
    maxs = int(sys.argv[2]) if len(sys.argv) > 2 else 2_000_000
    vm = VM()
    try:
        vm.run(start, max_steps=maxs)
    except Halt:
        pass
    print('steps', vm.steps, 'events', len(vm.events), 'texts', sum(1 for e in vm.events if e['t'] == 'text'))
    print('unknown extcalls', sorted(vm.unknown_ext.items(), key=lambda kv: -kv[1])[:20])
    for e in vm.events[:20]:
        print(e)
