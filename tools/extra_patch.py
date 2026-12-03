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
