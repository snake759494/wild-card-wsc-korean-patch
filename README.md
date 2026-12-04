# 와일드 카드 Wild Card (원더스완 컬러) 비공식 한글패치

원더스완 컬러 일본판 **와일드 카드(Wild Card, 스퀘어 2001)** 비공식 한국어 패치입니다. 이 저장소에는 제작 도구와 기술 문서만 있고, 패치 파일(xdelta)은 [Releases](../../releases)에서 받을 수 있습니다. 게임 원본과 일본어 원문은 포함하지 않습니다.

![타이틀](docs/images/01_title.png)

## 적용 방법
1. 아래 해시와 일치하는 **원본 `Wild Card (Japan).wsc`**를 준비합니다.
   - PowerShell: `Get-FileHash -Algorithm MD5 -LiteralPath '.\Wild Card (Japan).wsc'`
2. xdeltaUI 같은 도구로 원본에 `WildCard_KO_v1.2.xdelta`를 적용합니다. (Patch = xdelta, Source File = 원본 ROM, Output File = 새 파일명)
   - 명령줄: `xdelta3 -d -s "Wild Card (Japan).wsc" WildCard_KO_v1.2.xdelta "Wild Card (Korean).wsc"`
3. 만들어진 ROM을 BizHawk·Mednafen·Oswan 등 원더스완 컬러 에뮬레이터에서 실행합니다.

| 항목 | 값 |
| --- | --- |
| 원본 ROM 크기 | 2,097,152 바이트 |
| 원본 ROM CRC32 | `d9401f0a` |
| 원본 ROM MD5 | `3da84c8d458cb9ef07b923dadb209990` |
| 원본 ROM SHA-256 | `a1e11189ae0c15494379ae1611b285997d302a451f3233270c4ce9d8ad126c11` |
| xdelta SHA-256 | `f4b0c034dcc4e94ca437eac82bcf726f1869b762b5336c4bec9ae603037a436c` |
| 결과 ROM 크기 | 2,097,152 바이트 |
| 결과 ROM SHA-256 | `15af2fb3f440215eba6f08a246745b722948065dfbc62a96acc96e4930e4820d` |

## 주의
- 원본에서 만든 **상태저장(세이브 스테이트)**은 쓰지 마세요. 글자가 깨지거나 멈출 수 있습니다. 일반 세이브(SRAM)는 이어서 쓸 수 있지만, 일본어로 입력한 이름은 다른 글자로 보입니다.
- v1.0에서 직접 입력한 주인공 이름은 v1.1 이후 버전에서 다른 글자로 보일 수 있습니다. 세이브 자체는 이어서 쓸 수 있습니다.
- 실기·플래시 카트리지에서는 동작을 확인하지 않았습니다.

## 한글화 내용
- 대사 스크립트 771구간, 카드 설명문 930개, 카드·지명 이름 987개, 미션 장소·목적 문자열 282개, 메뉴·시스템 문구 전체
- 게임 글꼴에 한글 820자(원본 글자 영역을 실측해 크기·기준선 맞춤), 한글 이름 입력판(가나다순)
- 타이틀 메뉴(새 게임·불러오기·이어하기·앨범) 스프라이트를 원본 위치·밑줄에 맞춰 다시 그림
- 타이틀 로고는 그대로 두고 오른쪽 아래에 작은 한글 부제 「와일드 카드」 추가
- 글꼴: **갈무리11**(게임 글꼴), **갈무리9**(타이틀 메뉴·부제)

## 그대로 둔 것
- 타이틀 로고 「WILD CARD」, SQUARE·BANDAI 로고, 카드 그림 속 영문, 음악·효과음

## 검증 범위
BizHawk에서 원본과 패치 ROM에 같은 입력을 넣어 화면을 비교하며 타이틀, 오프닝, 성격 진단, 불러오기, 마을 구역·장소 이동, 대화·선택지, 상점, 퀴즈, 앨범을 확인했고, 남은 일본어 문자열을 ROM 전체에서 정적 검사했습니다. **미션(던전) 안의 지형·전투·엔딩 화면은 직접 확인하지 못했습니다**(텍스트는 번역됨). 실기에서는 확인하지 않았습니다. 문제를 발견하면 Issues에 알려 주세요.

## 스크린샷
| | |
| --- | --- |
| ![성격 진단](docs/images/02_quiz.png) | ![인물 소개](docs/images/03_profile_intro.png) |
| ![불러오기](docs/images/04_load.png) | ![프로필](docs/images/05_profile.png) |
| ![마을](docs/images/06_town.png) | ![대화](docs/images/07_dialog.png) |
| ![선택지](docs/images/08_choice.png) | ![앨범](docs/images/09_album.png) |

## 문서
- [CHANGELOG.md](CHANGELOG.md) — 변경 기록
- [docs/TECHNICAL.md](docs/TECHNICAL.md) — ROM 구조와 한글화 방법
- [docs/BUILD.md](docs/BUILD.md) — 직접 빌드하는 방법
- [docs/FONT_CREDITS.md](docs/FONT_CREDITS.md) — 글꼴
- [RIGHTS.md](RIGHTS.md) — 권리 및 외부 자료
