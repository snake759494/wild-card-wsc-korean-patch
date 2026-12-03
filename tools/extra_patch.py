# executed inside build.py namespace (rom, CODE, ONE_BYTE, BLANK available)
# Name-entry character grid (bank 1F): replace kana cells with 1-byte Hangul syllables in 가나다 order
_cells = [a for a in range(0x1fe897, 0x1fe9f0) if d0[a] != 0]
_hangul = sorted(c for c, g in CODE.items() if g in ONE_BYTE and '가' <= c <= '힣')
for _i, _a in enumerate(_cells):
    rom[_a] = CODE[_hangul[_i]] if _i < len(_hangul) else BLANK
print('name grid cells', len(_cells), 'hangul', len(_hangul))

# Album header line at 0x1FEDFC is copied in fixed byte slices (9/6 @+0, 7 @+9, 12 or 9 @+16)
def _fit(txt, n):
    b = tb(encode_tokens(txt))
    if len(b) > n: raise Exception('album fit %r' % txt)
    return b + bytes([BLANK]) * (n - len(b))
_line = _fit('카드', 3) + d0[0x1fedff:0x1fee05] + _fit('카드명;', 7) + _fit('미확인 카드', 9) + _fit('', 2) + bytes([0xC8])
rom[0x1fedfc:0x1fedfc + len(_line)] = _line

exec(open(os.path.join(ROOT, 'title_patch.py'), encoding='utf-8').read())

# Debug/error strings after the system text (bank 1F, 0x1FF006..0x1FF0B8)
for _a, _n, _t in ((0x1ff006, 7, '카드 뷰어'), (0x1ff00f, 4, '이벤트'), (0x1ff014, 3, '테스트'), (0x1ff018, 4, '실행'),
                   (0x1ff01e, 4, '이벤트'), (0x1ff023, 3, '실제'), (0x1ff027, 4, '실행'), (0x1ff02d, 16, '흑백 스완 표시 확인'),
                   (0x1ff03f, 8, '카드 목록'), (0x1ff048, 7, '작성 중'), (0x1ff050, 23, '이벤트 코드로 실행 중입니다'),
                   (0x1ff084, 4, '부탁'), (0x1ff089, 15, '세이브 영역 쓰기 위반이'), (0x1ff099, 5, '있었다'),
                   (0x1ff09f, 12, '세이브 데이터를'), (0x1ff0ac, 11, '보내 주세요')):
    try: rom[_a:_a + _n] = _fit(_t, _n)
    except Exception as e: print('DBGFIT', _t, len(tb(encode_tokens(_t))), _n)

# ---- 사용자 제보 수정 (v1.1) ----
# 캐릭터별 어미 루틴(だ/です/ね/よ…) → 존댓말로 통일. 루틴 자리에 문자열을 두고 C7로 반환
RENDER = False   # 스크립트 안의 글자: 0xC4 이상 1바이트 코드는 명령으로 읽힘
def _txt(a, s, lim):
    b = tb(encode_tokens(s)) + b'\xC7'
    assert len(b) <= lim, (s, len(b)); rom[a:a + len(b)] = b
_txt(0x1A9D33, '입니다', 9); _txt(0x1A9D3C, '합니다', 9); _txt(0x1A9D45, '입니다.', 10)
_txt(0x1A9D60, '습니다', 45); _txt(0x1A9D8D, '까요', 45); _txt(0x1A9DBA, '습니다', 45)
_txt(0x1A9DE7, '인가요', 45); _txt(0x1A9E14, '인가요', 45)
RENDER = True
def _call(a, t):
    assert rom[a] == 0xC4 and d0[a + 1:a + 3] == b'\x33\x9d', hex(a)
    rom[a + 1] = t & 255; rom[a + 2] = t >> 8
for _a in (0x1A26A3, 0x1A83FE, 0x1AAEC2, 0x1AAED3, 0x1AAEDE, 0x1AAEE6, 0x1AAEF1, 0x1AAEFC, 0x1AAF07, 0x1AAF12): _call(_a, 0x9D3C)
for _a in (0x1A83E7, 0x1A93BF): _call(_a, 0x9D45)
# 「장소」에 / 가? → "장소에 갈까요?" 한 줄 (선택지 줄 위치는 그대로)
rom[0x1A94F1:0x1A94F3] = b'\xC0\xBD'
assert rom[0x1A9501:0x1A9504] == b'\xCB\x09\x95'; rom[0x1A9502] = 0x08
# 유성 이벤트 하트 위치를 한국어 문장 끝으로
assert rom[0x1A0B8E] == 0x5C and rom[0x1A1E67] == 0x80
rom[0x1A0B8E] = 0x80; rom[0x1A1E67] = 0x84
# 글자 전진폭 훅: 글리프 0xBC는 0px, 0xBD~0xBF는 4px, 나머지 12px
_H = 0x1FF3A0
assert d0[_H:_H + 32] == b'\xff' * 32 and d0[0x1F79AC:0x1F79B1] == bytes.fromhex('3e8046200c')
# mov cl,12 / cmp si,0xBC*56 / jb add / cmp si,0xC0*56 / jae add / mov cl,4 / cmp si,0xBD*56 / jae add / mov cl,0 / add: add [bp+20],cl / ret
_c = bytes.fromhex('b10c 81fe2029 7210 81fe002a 730a b104 81fe5829 7302 b100 3e004e20 c3')
rom[_H:_H + len(_c)] = _c
_r = (0xF3A0 - 0x79AF) & 0xFFFF
rom[0x1F79AC:0x1F79B1] = bytes([0xE8, _r & 255, _r >> 8, 0x90, 0x90])
