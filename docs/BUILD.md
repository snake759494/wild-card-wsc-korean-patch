# 빌드

준비물: Python 3, Pillow, numpy, 원본 `Wild Card (Japan).wsc`, 글꼴(NanumSquareNeo-dEb.ttf, Galmuri9.ttf → `tools/fonts/`), 번역 데이터(`tools/tr/`, 저장소에 미포함).

```
python tools/build.py "Wild Card (Korean).wsc"
python tools/verify.py "Wild Card (Korean).wsc"
xdelta3 -e -s "Wild Card (Japan).wsc" "Wild Card (Korean).wsc" WildCard_KO_v1.0.xdelta
```

원본 ROM은 `tools/`의 상위 폴더에 둡니다. 번역 데이터가 없으면 빌드할 수 없으며, 이 저장소는 방법 공개용입니다.
