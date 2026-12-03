import json, re, os, sys, collections
from fontgen import render, render_box
from fontenc import enc_glyph

ROOT = os.path.dirname(os.path.abspath(__file__))
ORIG = os.path.join(ROOT, '..', 'Wild Card (Japan).wsc')
FONT = os.path.join(ROOT, 'fonts', 'Galmuri11.ttf')
d0 = open(ORIG, 'rb').read()
rom = bytearray(d0)
WARN = []

# ---------------- reserved glyphs (kept from original) ----------------
RES = {' ': 0x00, '1': 1, '2': 2, '3': 3, '4': 4, '5': 5, '6': 6, '7': 7, '8': 8, '9': 9, '0': 0x0A,
       'ー': 0xA6, '―': 0xA8, '、': 0xA9, '・': 0xAA, '?': 0xAB, '？': 0xAB, '!': 0xAC, '！': 0xAC,
       '×': 0xAD, 'A': 0xAE, 'Ａ': 0xAE, 'B': 0xAF, 'Ｂ': 0xAF, '%': 0xB1,
       '「': 0x131, '」': 0x132, '/': 0x133, '／': 0x133, ';': 0x137, '；': 0x137,
       'Y': 0x158, 'Ｙ': 0x158, 'e': 0x159, 's': 0x15A, 'N': 0x15B, 'o': 0x15C,
       '(': 0x284, '（': 0x284, ')': 0x285, '）': 0x285, 'P': 0x338, 'C': 0x339, '~': 0x35C, '～': 0x35C}
ONE_BYTE = list(range(0x0B, 0xA6)) + list(range(0xB2, 0xBC))
BLANK = 0xB0
# 0xBD~0xBF: 폭 4px 글리프(좁은 공백, 마침표, 쉼표) - 출력 루틴 훅이 전진폭을 바꾼다
ZW = 0xBC   # 폭 0 채움 글리프(고정 길이 문자열 뒤)
NS = ' '; RES.update({NS: 0xBD, '.': 0xBE, ',': 0xBF}); NARROW = {NS, '.', ','}
R1 = [0xC4, 0xC7] + list(range(0xCA, 0xDF)) + list(range(0xE0, 0xFF))
TWO_BYTE = R1 + [g for g in range(0xC0, 0x3F8) if g not in RES.values() and g not in R1]
def narrow(s):
    return re.sub(r'(?<=[^\s}{])(?<!\{T..) (?=[^\s{}])', NS, s) if s else s

def load(name):
    src = json.load(open(os.path.join(ROOT, 'src_' + name + '.json'), encoding='utf-8'))
    import glob
    tr = {}
    for p in sorted(glob.glob(os.path.join(ROOT, 'tr', 'ko_' + name + '*.json'))):
        tr.update(json.load(open(p, encoding='utf-8')))
    for it in src:
        it['ko'] = tr.get(it['id'])
        if name != 'sys1f': it['ko'] = narrow(it['ko'])
    return src

S19 = load('script19'); S1A = load('script1a'); D19 = load('data19'); D19X = load('data19x'); F1F = load('sys1f')
NM = json.load(open(os.path.join(ROOT, 'src_names2.json'), encoding='utf-8'))
_nd = {}
import glob as _g
for p in sorted(_g.glob(os.path.join(ROOT, 'tr', 'names_dict_*.json'))):
    _nd.update(json.load(open(p, encoding='utf-8')))
for it in NM:
    it['ko'] = narrow(_nd.get(it['jp']))

TOK = re.compile(r'\{W\}|\{CLR\}|\{T[0-9A-F]{2}\}|\{DF[0-9A-F]{2}\}|\{[0-9A-F]{2}\}|\n|.', re.S)
def chars_of(s):
    for t in TOK.findall(s):
        if len(t) == 1 and t != '\n':
            yield t

# ---------------- glyph assignment ----------------
freq = collections.Counter(); fixed = collections.Counter()
for group, weight in ((S19, 0), (S1A, 0), (D19, 0), (D19X, 1), (NM, 0), (F1F, 1)):
    for it in group:
        if it['ko']:
            for c in chars_of(it['ko']):
                if c in RES: continue
                freq[c] += 1
                if weight or it.get('len', 99) < 5: fixed[c] += 1
rfreq = collections.Counter()
for group in (D19, D19X, F1F):
    for it in group:
        if it['ko']:
            for c in chars_of(it['ko']):
                if c not in RES: rfreq[c] += 1
for c in '어떻게든뭔가한다': fixed[c] += 60   # D80E6(10바이트)에 들어가도록 1바이트 코드 우선
newchars = [c for c in freq]
if len(newchars) > len(ONE_BYTE) + len(TWO_BYTE):
    print('TOO MANY GLYPHS', len(newchars)); sys.exit(1)
o1 = sorted(newchars, key=lambda c: -(freq[c] + 20 * fixed[c]))[:len(ONE_BYTE)]
rest = [c for c in newchars if c not in set(o1)]
o2 = sorted(rest, key=lambda c: -(fixed[c] * 1000 + rfreq[c] * 10 + freq[c]))
order = o1 + o2
CODE = dict(RES)
for c, g in zip(order, ONE_BYTE + TWO_BYTE):
    CODE[c] = g
print('glyphs used', len(order), 'one-byte', min(len(order), len(ONE_BYTE)))

# ---------------- font ----------------
PUNCT_SRC = {'.': '.', ',': ',', '…': '…', '♥': '♥', '\'': '\'', '"': '"', '-': '-', ':': ':', '♪': '♪'}
rom[0x180000 + BLANK * 0x38:0x180000 + BLANK * 0x38 + 0x38] = d0[0x180000:0x180038]
for c in order:
    g = CODE[c]
    glyph = render_box(c, FONT, 12)
    rom[0x180000 + g * 0x38:0x180000 + g * 0x38 + 0x38] = enc_glyph(glyph)

def _dot(px):
    import numpy as np
    g = np.zeros((14, 16), int)
    for y, x in px: g[y][x] = 1
    for y, x in px:
        for a in (-1, 0, 1):
            for b in (-1, 0, 1):
                if 0 <= y + a < 14 and 0 <= x + b < 4 and g[y + a][x + b] == 0: g[y + a][x + b] = 3
    return g
_DOT = [(9, 1), (9, 2), (10, 1), (10, 2)]
for _g, _px in ((0xBC, []), (0xBD, []), (0xBE, _DOT), (0xA8, _DOT), (0xBF, [(9, 1), (9, 2), (10, 1), (10, 2), (11, 1)])):
    rom[0x180000 + _g * 0x38:0x180000 + _g * 0x38 + 0x38] = enc_glyph(_dot(_px))
RENDER = False
def gbytes(g):
    if g < 0xC0 or (RENDER and g in R1): return bytes([g])
    return bytes([0xC0 + (g >> 8), g & 0xFF])

# ---------------- text encoding ----------------
def wrap(text, w):
    out = []
    for para in re.split(r'(\{W\}|\{CLR\})', text):
        if para in ('{W}', '{CLR}'):
            out.append(para); continue
        lines = para.split('\n')
        nl = []
        for line in lines:
            vis = re.sub(r'\{T..\}|\{DF..\}', '', line)
            if len(vis) <= w or ' ' not in line.strip():
                nl.append(line); continue
            words = re.split('[ ' + NS + ']', line); cur = ''
            for wd in words:
                cand = (cur + ' ' + wd) if cur else wd
                if len(re.sub(r'\{T..\}|\{DF..\}', '', cand)) <= w:
                    cur = cand
                else:
                    if cur: nl.append(cur)
                    cur = wd
            nl.append(cur)
        out.append('\n'.join(nl))
    return ''.join(out)

CTRL_RE = re.compile(r'\{W\}|\{DF..\}|\{[0-9A-F]{2}\}')
def vlen(line):
    line = CTRL_RE.sub('', line)
    n = 0
    for m in re.finditer(r'\{T(..)\}|.', line):
        if m.group(1):
            t = int(m.group(1), 16)
            n = (int(n + 1e-6) // t + 1) * t if t else n
        else:
            n += 1 / 3 if m.group(0) in NARROW else 1
    return n

def wrap_line(line, w):
    if w == 13: w = 12.34   # 148px를 넘으면 엔진이 자동 줄바꿈
    if vlen(line) <= w: return [line]
    out = []; cur = ''
    for wd in re.split('[ ' + NS + ']', line):
        cand = (cur + NS + wd) if cur else wd
        if vlen(cand) <= w:
            cur = cand; continue
        if cur: out.append(cur)
        cur = wd
        while vlen(cur) > w:  # hard break long word
            k = len(cur)
            while vlen(cur[:k]) > w: k -= 1
            out.append(cur[:k]); cur = cur[k:]
    out.append(cur)
    return out

def layout(text, w, h1, h, paging, ident=''):
    pages = re.split(r'(\{W\}\{CLR\}|\{CLR\})', text)
    res = []; first = True; over = False
    for p in pages:
        if p in ('{W}{CLR}', '{CLR}'):
            res.append(p); first = False; continue
        lines = []
        for k, ln in enumerate(p.split('\n')):
            lines += wrap_line(ln, w - 1 if (first and k == 0 and paging) else w)
        cap = h1 if first else h
        chunks = []
        while len(lines) > cap:
            if not paging:
                over = True; break
            # do not break right before a line that is only a wait
            chunks.append('\n'.join(lines[:cap])); lines = lines[cap:]; cap = h
        chunks.append('\n'.join(lines))
        res.append('{W}{CLR}'.join(chunks))
        first = False
    if over: WARN.append('OVERFLOW %s: %r' % (ident, text))
    return ''.join(res)

def encode_tokens(s):
    """returns list of (bytes, kind) kind: 'g1' 1-byte glyph, 'g2', 'ctl'"""
    out = []
    for t in TOK.findall(s):
        if t == '\n': out.append((b'\xC8', 'ctl'))
        elif t == '{W}': out.append((b'\xE3', 'ctl'))
        elif t == '{CLR}': out.append((b'\xC6', 'ctl'))
        elif t.startswith('{T'): out.append((bytes([0xC9, int(t[2:4], 16)]), 'ctl'))
        elif t.startswith('{DF'): out.append((bytes([0xDF, int(t[3:5], 16)]), 'ctl'))
        elif len(t) == 4 and t[0] == '{': out.append((bytes([int(t[1:3], 16)]), 'ctl'))
        else:
            if t not in CODE:
                WARN.append('no glyph for %r' % t); continue
            g = CODE[t]
            if t == ' ' and RENDER: g = BLANK
            b = gbytes(g)
            out.append((b, 'g1' if len(b) == 1 else 'g2'))
    return out

def inflate(toks, need):
    """convert 1-byte glyph tokens to 2-byte form to grow by `need` bytes"""
    toks = list(toks)
    for i in range(len(toks) - 1, -1, -1):
        if need == 0: break
        b, k = toks[i]
        if k == 'g1':
            toks[i] = (bytes([0xC0, b[0]]), 'g2x'); need -= 1
    return toks, need

def tb(toks): return b''.join(b for b, _ in toks)

# bank 1E allocator
B1E = 0x1E0000; b1e_ptr = 0
def alloc1e(data):
    global b1e_ptr
    a = B1E + b1e_ptr
    rom[a:a + len(data)] = data
    b1e_ptr += len(data)
    if b1e_ptr > 0x10000: raise Exception('bank 1E overflow')
    return a

def fix_choice(s):
    out = []
    for i, part in enumerate(s.split('{T04}・')):
        if i > 0 and out and out[-1] and not out[-1].endswith('\n'):
            out[-1] += '\n'
        out.append(part)
    return '{T04}・'.join(out)

PROFILES = {'S194AC1','S194B1A','S194B6F','S194BC8','S194C1D','S194C65','S194CBC','S194D0F','S194D5A','S194DB8','S194E0E','S194E50','S194E8E','S194EE0','S194F2D','S194F84','S194FDB','S19502E','S195069','S1950AF'}
OVERRIDE = {'S196D1B': (11, 5, 5, False), 'S196D7D': (5, 5, 5, False), 'S196D99': (5, 5, 5, False)}
def jmaxline(s):
    m = 0
    for page in s.replace('{CLR}', '{W}').split('{W}'):
        for line in page.split(NL):
            m = max(m, vlen(line))
    return m
NL = chr(10)
CHOICE_RE = re.compile('(^|' + NL + r')(\{T..\})?・')
def params(it):
    i = it['id']; jp = it['jp']
    if i in OVERRIDE: return OVERRIDE[i]
    if 'S196EBE' <= i <= 'S1970B5':
        return (13, 9, 9, False)
    if i in PROFILES: return (16, 4, 4, False)
    if CHOICE_RE.search(jp): return (16, 4, 4, False)
    ml = jmaxline(jp)
    if i.startswith('A') and '{W}' not in jp:
        return (99, 9, 9, False)   # 앞뒤 문구와 이어지는 조각: 자동 줄바꿈 안 함
    return (13, 3, 4, True)

def put_script(it, bank):
    a, L = it['addr'], it['len']
    txt = fix_choice(it['ko'])
    w, h1, h, pg = params(it)
    txt = layout(txt, w, h1, h, pg, it['id'])
    toks = encode_tokens(txt)
    n = len(tb(toks))
    if n <= L:
        diff = L - n
        if diff >= 3:
            data = tb(toks) + bytes([0xCB, (a + L) & 0xFF, ((a + L) >> 8) & 0xFF])
            data = data
        else:
            toks2, rest = inflate(toks, diff)
            if rest:
                toks2 += [(b'\x00', 'g1')] * rest
            data = tb(toks2)
        if len(data) > L:
            # CB variant longer than L? only if diff>=3 so cannot happen
            raise Exception('fit error')
        rom[a:a + L] = data.ljust(L, b'\x00')
        return 'inplace'
    if L < 5:
        WARN.append('%s: too long and span<5 (%d>%d) %r' % (it['id'], n, L, it['ko'])); return 'fail'
    # trampoline
    for k in range(len(toks), -1, -1):
        pre = toks[:k]; pl = len(tb(pre))
        if pl > L - 5: continue
        r = L - 5 - pl
        if r == 0 or r >= 3:
            break
        pre2, rest = inflate(pre, r)
        if rest == 0:
            pre = pre2; r = 0; break
    else:
        if L - 5 <= 2:
            k = 0; pre = [(b'\x00', 'g1')] * (L - 5); r = 0
            WARN.append('%s: leading-space pad' % it['id'])
        else:
            WARN.append('%s: trampoline split fail' % it['id']); return 'fail'
    tail = tb(toks[k:]) + b'\xC7'
    t = alloc1e(tail)
    off = t & 0xFFFF
    data = tb(pre) + bytes([0xE4, off & 0xFF, off >> 8, 0xFE, 0x00])
    if r >= 3:
        data += bytes([0xCB, (a + L) & 0xFF, ((a + L) >> 8) & 0xFF])
    assert len(data) == L, (it['id'], len(data), L)
    rom[a:a + L] = data
    return 'tramp'

stats = collections.Counter()
for it in S19 + S1A:
    if it['ko'] is None: continue
    stats[put_script(it, 0x19)] += 1
print('script', dict(stats), 'bank1E used', hex(b1e_ptr))

# ---------------- data strings (bank 19, F0 11 table) ----------------
RENDER = True
holes = [(0x19EFB8, 0x1A0000)]
reloc = {}
pending = []
for it in D19 + D19X:
    if it['ko'] is None: continue
    toks = encode_tokens(it['ko'])
    data = tb(toks)
    if len(data) <= it['len']:
        # keep the single 00 terminator at the original position (strings are also read sequentially)
        rom[it['addr']:it['addr'] + it['len'] + 1] = data + bytes([ZW]) * (it['len'] - len(data)) + b'\x00'
    else:
        WARN.append('DATA LONG %s %d>%d %r | %r' % (it['id'], len(data), it['len'], it['ko'], it['jp']))
for it, data in sorted(pending, key=lambda x: -len(x[1])):
    # clear old
    rom[it['addr']:it['addr'] + it['len'] + 1] = b'\x00' * (it['len'] + 1)
    holes.append((it['addr'], it['addr'] + it['len'] + 1))
    holes.sort(key=lambda h: h[1] - h[0])
    for hi, (s, e) in enumerate(holes):
        if e - s >= len(data) + 1:
            rom[s:s + len(data) + 1] = data + b'\x00'
            reloc[it['addr']] = s
            holes[hi] = (s + len(data) + 1, e)
            break
    else:
        WARN.append('data no space %s' % it['id'])
for k in range(0x1970d1, 0x197815, 2):
    p = 0x190000 + (rom[k] | rom[k + 1] << 8)
    if p in reloc:
        q = reloc[p] & 0xFFFF
        rom[k] = q & 0xFF; rom[k + 1] = q >> 8
print('data relocated', len(reloc))

# ---------------- names (10-byte records: [flag][4 chars][flag][4 chars]) ----------------
def put_name2(it):
    gl = []
    for c in it['ko']:
        if c not in CODE:
            WARN.append('no glyph %r' % c); return
        gl.append(BLANK if c == ' ' else CODE[c])
    if len(gl) > 8:
        WARN.append('name too long %s %r (%d)' % (it['id'], it['ko'], len(gl))); return
    gl += [0] * (8 - len(gl))
    a = it['addr']; out = bytearray()
    for g in range(2):
        f = 0
        for i in range(4):
            f |= ((gl[g * 4 + i] >> 8) & 3) << (2 * i)
        out.append(f)
        out += bytes(x & 0xFF for x in gl[g * 4:g * 4 + 4])
    rom[a:a + 10] = out
miss = set()
for it in NM:
    if it['ko'] is not None: put_name2(it)
    elif not it['id'].startswith('E') or int(it['id'][1:]) < 48: miss.add(it['jp'])
if miss: WARN.append('names untranslated: %r' % sorted(miss))

# ---------------- system strings bank 1F ----------------
for it in F1F:
    if it['ko'] is None: continue
    data = tb(encode_tokens(it['ko']))
    if len(data) > it['len']:
        WARN.append('sys too long %s %r (%d>%d)' % (it['id'], it['ko'], len(data), it['len'])); continue
    rom[it['addr']:it['addr'] + it['len']] = data.ljust(it['len'], bytes([BLANK]))

# extra patches (name entry grid etc.)
ex = os.path.join(ROOT, 'extra_patch.py')
if os.path.exists(ex):
    exec(open(ex, encoding='utf-8').read())

# ---------------- checksum ----------------
s = sum(rom[:-2]) & 0xFFFF
rom[-2] = s & 0xFF; rom[-1] = s >> 8
out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, '..', 'tools', 'test.wsc')
open(out, 'wb').write(rom)
json.dump({c: g for c, g in CODE.items()}, open(os.path.join(ROOT, 'codes.json'), 'w', encoding='utf-8'), ensure_ascii=False)
for w in WARN: print('WARN', w)
print('warnings', len(WARN))
