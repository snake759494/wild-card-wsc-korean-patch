# title menu sprite tiles (4bpp planar, ROM base 0x1D5C60 + tile*32)
from PIL import Image, ImageDraw, ImageFont
import collections, os
_TB = 0x1D5C60
_FD = os.path.join(ROOT, 'fonts')
def _get(t):
    tb = d0[_TB + t * 32:_TB + t * 32 + 32]
    return [[sum(((tb[y * 4 + p] >> (7 - x)) & 1) << p for p in range(4)) for x in range(8)] for y in range(8)]
def _put(t, px):
    out = bytearray(32)
    for y in range(8):
        for p in range(4):
            v = 0
            for x in range(8): v |= ((px[y][x] >> p) & 1) << (7 - x)
            out[y * 4 + p] = v
    rom[_TB + t * 32:_TB + t * 32 + 32] = out
def _measure(tiles, cols):
    rows = len(tiles) // cols
    can = [[0] * (cols * 8) for _ in range(rows * 8)]
    for i, t in enumerate(tiles):
        g = _get(t)
        for y in range(8):
            for x in range(8): can[(i // cols) * 8 + y][(i % cols) * 8 + x] = g[y][x]
    return can
def _hangul_line(text, gap=1):
    """갈무리9(10px) 비트맵 글꼴을 원본 이탤릭과 같은 기울기(3행당 1px)로 시어링"""
    import numpy as np
    f = ImageFont.truetype(os.path.join(_FD, 'Galmuri9.ttf'), 10)
    im = Image.new('L', (160, 24), 0); d = ImageDraw.Draw(im); x = 2
    for ch in text:
        if ch == ' ':
            x += 3; continue
        bb = d.textbbox((x, 4), ch, font=f)
        d.text((x, 4), ch, font=f, fill=255)
        x = bb[2] + gap
    a = np.asarray(im) > 127
    ys = np.where(a.any(1))[0]; xs = np.where(a.any(0))[0]
    a = a[ys[0]:ys[-1] + 1, xs[0]:xs[-1] + 1]
    h, w = a.shape
    o = np.zeros((h, w + 3), bool)
    for y in range(h):
        s_ = 0   # 획이 1px라 기울이면 끊겨 보여 똑바로 세움(제보 반영)
        o[y, s_:s_ + w] = a[y]
    return o
def _group(tiles, cols, text, ul=10):
    """원본 영문 메뉴 실측: 본체 1~8행, 외곽선 0~9행, 10행 밑줄, 좌우 그라데이션, 3행당 1px 기울임"""
    can = _measure(tiles, cols)
    W = cols * 8
    body = [(y, x) for y in range(1, 9) for x in range(W) if can[y][x] not in (0, 14)]
    x0 = min(x for _, x in body); x1 = max(x for _, x in body)
    ow = x1 - x0 + 1
    # 원본 열별 대표 색(그라데이션)
    import collections
    colc = {}
    for x in range(x0, x1 + 1):
        c = collections.Counter(can[y][x] for y in range(1, 9) if can[y][x] not in (0, 14))
        if c: colc[x - x0] = c.most_common(1)[0][0]
    keys = sorted(colc)
    def color(rx, w):   # 열마다 튀는 안티에일리어싱 색 대신 밑줄과 같은 매끄러운 밝은 그라데이션
        return (3, 3, 6, 6)[min(3, rx * 4 // max(1, w))]
    m = _hangul_line(text)
    for _g in (2, 3):   # 원본 글자 폭에 가깝게 자간 확장(최대 3px)
        _m = _hangul_line(text, _g)
        if _m.shape[1] <= ow: m = _m
    h, w = m.shape
    for y in range(0, ul):
        can[y] = [0] * W
    top = 9 - h   # 원본 본체 하단(8행)에 맞춤, 9행 글자는 0행부터
    sh = lambda yy: 0   # 기울임은 _hangul_line에서 처리
    ww = w
    for yy in range(h):
        for xx in range(w):
            if m[yy][xx]:
                y = top + yy; x = x0 + xx + sh(y)
                can[y][x] = color(xx + sh(y), ww)
    # 외곽선(원본과 같이 8방향, 밑줄 행은 건드리지 않음)
    core = [[can[y][x] not in (0, 14) for x in range(W)] for y in range(ul)]
    for y in range(ul):
        for x in range(W):
            if not core[y][x] and any(0 <= y + a < ul and 0 <= x + b < W and core[y + a][x + b] for a in (-1, 0, 1) for b in (-1, 0, 1)):
                can[y][x] = 14
    for i, t in enumerate(tiles):
        _put(t, [can[(i // cols) * 8 + y][(i % cols) * 8:(i % cols) * 8 + 8] for y in range(8)])
    return x0, ow, w
for _args in ((list(range(0xB4, 0xC4)), 8, '새 게임'), (list(range(0xC4, 0xD4)), 8, '불러오기'),
              (list(range(0xD4, 0xE0)), 6, '이어하기'), (list(range(0xE0, 0xEA)), 5, '앨범')):
    print('title menu', _args[2], _group(*_args))

# --- Korean caption under the logo: tiles 0x96.. (blank in ROM), drawn as extra sprites of the "New Game" object
_CAP = '와일드 카드'
_f = ImageFont.truetype(os.path.join(_FD, 'Galmuri9.ttf'), 10)
_im = Image.new('L', (80, 16), 0); ImageDraw.Draw(_im).text((1, 1), _CAP, font=_f, fill=255)
_bb = _im.getbbox(); _cols = (_bb[2] + 2 + 7) // 8
_m = [[_im.getpixel((x, y)) > 127 for x in range(_cols * 8)] for y in range(16)]
_can = [[0] * (_cols * 8) for _ in range(16)]
for y in range(16):
    for x in range(_cols * 8):
        if _m[y][x]: _can[y][x] = 3
for y in range(16):
    for x in range(_cols * 8):
        if not _m[y][x] and any(0 <= y + a < 16 and 0 <= x + b < _cols * 8 and _m[y + a][x + b] for a in (-1, 0, 1) for b in (-1, 0, 1)):
            _can[y][x] = 14
_tiles = []
for r_ in range(2):
    for c_ in range(_cols):
        t = 0xEA + len(_tiles); _tiles.append((t, r_ * 8, c_ * 8, [_can[r_ * 8 + y][c_ * 8:c_ * 8 + 8] for y in range(8)]))
# build new DMA source block in free space of bank 0x1D: tiles B4..E9 (patched) + caption tiles
_NB = 0x1DA000
rom[_NB:_NB + 54 * 32] = rom[0x1D72E0:0x1D72E0 + 54 * 32]
_TB_save = _TB
for t, y, x, px in _tiles:
    out = bytearray(32)
    for yy in range(8):
        for p in range(4):
            v = 0
            for xx in range(8): v |= ((px[yy][xx] >> p) & 1) << (7 - xx)
            out[yy * 4 + p] = v
    rom[_NB + (t - 0xB4) * 32:_NB + (t - 0xB4) * 32 + 32] = out
_dma = 0
for _a in range(0x1A0000, 0x1B0000):
    if rom[_a:_a + 8] == bytes([0xF0, 0x02, 0xE0, 0x72, 0xFD, 0x00, 0x36, 0x00]):
        rom[_a + 2] = _NB & 0xFF; rom[_a + 3] = (_NB >> 8) & 0xFF; rom[_a + 6] = 0x36 + len(_tiles); _dma += 1
print('title dma patched', _dma)
_old = 0x18FF12
_n = d0[_old + 2]
_ents = bytearray(d0[_old + 3:_old + 3 + _n * 4])
_CY, _CX = 0, 76   # caption offset from the New Game object (right of the menu, under the logo)
for t, y, x, _px in _tiles:
    w = (0x2000 + (t - 0xB4)) & 0xFFFF
    _ents += bytes([w & 0xFF, w >> 8, _CY + y, _CX + x])
_new = 0x180000 + 0x3F8 * 0x38
_def = bytes([1, 0, _n + len(_tiles)]) + bytes(_ents)
assert len(_def) <= 8 * 0x38
rom[_new:_new + len(_def)] = _def
_cnt = 0
for _a in range(0x1A0000, 0x1B0000):
    if rom[_a] == 0xF0 and rom[_a + 1] == 0x29 and rom[_a + 5] == 0x12 and rom[_a + 6] == 0xFF and rom[_a + 7] == 0xF8:
        rom[_a + 5] = _new & 0xFF; rom[_a + 6] = (_new >> 8) & 0xFF; _cnt += 1
print('title menu patched, caption sprites', len(_tiles), 'refs', _cnt)
