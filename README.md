# 드래곤 퀘스트 & 파이널 판타지 in 이타다키 스트리트 Special PS2 한글패치

PS2 일본판 **ドラゴンクエスト&ファイナルファンタジー in いただきストリートSpecial (SLPM-65797)**용 비공식 한국어 패치입니다. 캐릭터 대사 10,432줄, 메뉴·안내·규칙 설명 등 시스템 문자열 약 2,500개, 맵의 가게·장소 이름, UI 이미지와 보드 텍스처, 규칙 설명 동영상을 한국어로 바꿨습니다. 현재 배포판은 **v1.5 (2026-12-03)**입니다.

[패치 다운로드](https://github.com/snake759494/itadaki-street-special-ps2-korean-patch/releases/latest) · [기술 설명](docs/TECHNICAL.md) · [재빌드](docs/BUILD.md) · [변경 기록](CHANGELOG.md) · [권리 안내](RIGHTS.md)

릴리즈 첨부 파일은 **Itadaki_Street_Special_KO_v1.5.xdelta 하나**입니다. 저장소에는 제작 소스·번역·검증 자료를 공개합니다. 원본 및 완성 ISO, 추출한 실행파일·아카이브·이미지·동영상, 글꼴 파일, 외부 실행 파일은 포함하지 않습니다. GitHub 가 자동 생성하는 Source code ZIP/TAR 는 저장소 소스의 압축본이며 게임 파일이 아닙니다.

![타이틀](docs/images/01_title.jpg)

## 게임 소개 및 대상 버전

「이타다키 스트리트 Special」은 스퀘어 에닉스가 2004년 PS2로 낸 보드 게임입니다. 드래곤 퀘스트와 파이널 판타지 캐릭터 36명이 등장해 주사위를 굴려 칸을 돌며 가게를 사고, 주식을 사고팔아 목표 금액을 먼저 모은 뒤 은행(성)으로 돌아오면 이깁니다. 토너먼트, 프리 플레이, 스피어 배틀, 카지노(슬롯·초코보 레이스·트레저 헌트), 캐릭터 컬렉션을 갖추고 있습니다.

이 패치는 **PS2 일본판 SLPM-65797** 에만 적용합니다. 파일 이름보다 아래 크기와 해시가 일치하는지가 중요합니다.

## 적용할 원본

| 항목 | 값 |
| --- | --- |
| 게임 ID | SLPM-65797 |
| 원본 형식 | 수정되지 않은 일본판 ISO (2,048 바이트 섹터) |
| 원본 크기 | 1,608,712,192 바이트 |
| **원본 MD5** | `ae3989e5d7a0c9881268ca9dcbeba1b6` |
| 원본 SHA-1 | `92b5f5983112aaaf64f71cbdd9173e7b90a08c11` |
| 원본 SHA-256 | `9e8f94b2fc8303e67d6b11afc34567233cbf8b1d70f97d99b200acdcaddb3279` |
| xdelta 파일 크기 | 68,152,990 바이트 |
| xdelta SHA-256 | `5d18569194d49022d47a407794f1bcecad5e2ff103bf6141aa02250f4c159571` |
| 적용 결과 ISO 크기 | 1,608,712,192 바이트 (원본과 같음) |
| 적용 결과 ISO MD5 | `59d4a305fd47c3dc76dd2e8db9be4f7e` |
| 적용 결과 ISO SHA-256 | `95a226e7cbcb7431518d3cd088d462ff0b7513045354ae5f7ff6e4db7dc007e3` |

원본 게임 파일은 사용자가 별도로 준비해야 합니다. 다른 패치가 적용된 ISO 에 덧씌우지 말고 항상 위 원본에 적용하세요.

## 패치 적용 방법

### Windows 에서 원본 확인

```powershell
Get-FileHash -Algorithm MD5 -LiteralPath '.\Dragon Quest & Final Fantasy in Itadaki Street Special (Japan).iso'
```

위 표와 다르면 적용을 중단하고 원본 버전 및 파일 상태를 확인하세요. CHD·CSO·BIN/CUE 를 ISO 처럼 이름만 바꿔서는 사용할 수 없습니다.

### xdelta UI 사용

1. 릴리즈에서 `Itadaki_Street_Special_KO_v1.5.xdelta` 를 받습니다.
2. xdelta3 패치를 지원하는 도구의 **Apply Patch** 기능을 엽니다.
3. **Patch** 에 xdelta 파일, **Source File** 에 해시가 일치하는 원본 ISO 를 선택합니다.
4. **Output File** 에 새 파일명, 예를 들어 `Dragon Quest & Final Fantasy in Itadaki Street Special (Korean).iso` 를 지정합니다.
5. 적용 완료 후 결과 ISO 의 해시를 위 표와 비교합니다.

외부 도구 실행 파일은 이 릴리즈에 포함하지 않습니다. xdelta 의 소스와 배포 안내는 [공식 프로젝트](https://github.com/jmacd/xdelta)를 참고하세요.

### 명령줄 사용

```powershell
.\xdelta3.exe -d -s '.\Dragon Quest & Final Fantasy in Itadaki Street Special (Japan).iso' '.\Itadaki_Street_Special_KO_v1.5.xdelta' '.\Dragon Quest & Final Fantasy in Itadaki Street Special (Korean).iso'
```

원본·패치·결과 해시를 자동 검사하는 도구도 있습니다(Python 3 필요).

```powershell
python tools/apply_release.py --xdelta '.\xdelta3.exe' --source '.\Dragon Quest & Final Fantasy in Itadaki Street Special (Japan).iso' --patch '.\Itadaki_Street_Special_KO_v1.5.xdelta' --output '.\Dragon Quest & Final Fantasy in Itadaki Street Special (Korean).iso'
```

이 도구는 기존 출력 파일을 덮어쓰지 않으며, 적용 실패나 결과 해시 불일치를 성공으로 처리하지 않습니다.

### PCSX2 에서 실행

게임을 완전히 종료한 뒤 새 ISO 를 여세요. 실행파일이 원본과 다르므로 **원본판의 세이브 스테이트를 불러오지 마세요.** 이어 하기는 게임 안 메모리 카드 저장으로 하세요. 원본판 메모리 카드 세이브는 그대로 쓸 수 있습니다.

## 작업 내용과 범위

| 구분 | 작업량 및 내용 |
| --- | --- |
| 캐릭터 대사 | 36명 전원 10,432줄. 승부·가게·주식·이벤트 반응 포함. 캐릭터마다 말투를 살려 직접 번역 |
| 시스템 문자열 | 약 2,500개. 메뉴, 안내·튜토리얼, 규칙 설명, 맵·캐릭터 소개, 스피어·찬스 카드, 결과·기록 화면, 메모리 카드 메시지 |
| 맵 데이터 | 가게·장소 이름 약 900개, 칸 설명 표, 호칭(씨/군/님 등) |
| 이름 입력 | 히라가나 판을 한글 음절판으로 교체 |
| 글꼴 | 실행파일 글리프 표의 한자·가나 자리에 한글 1,165자를 NanumSquare Neo Bold 로 그려 넣음 |
| 이미지 | 화면 헤더·메뉴·이름표·카지노 라벨 등 UI 이미지, 보드 칸 텍스처(「휴」「주식」), 슬롯 카드·배당표, 찬스 카드 그림 속 작은 글자(갈무리11) |
| 동영상 | 규칙 설명 튜토리얼 5편의 말풍선 대사, 캡션 영상 2편, 오프닝 끝 한글 제목 자막 |
| 번역하지 않은 것 | 디버그 메뉴, 영문 크레디트 영상, 타이틀 로고(아래쪽 빈 곳에 작은 한글 제목만 추가), 맵 배경의 장식용 한자 간판 |

번역 규칙은 [translation/conventions.md](translation/conventions.md), 용어집은 [translation/glossary.md](translation/glossary.md)에 있습니다. 원문과 번역 전체는 `work/trans/src`, `work/trans/ko` 에 있습니다.

## 스크린샷

| | |
| --- | --- |
| ![메인 메뉴](docs/images/02_menu.jpg) | ![이름 입력](docs/images/03_name.jpg) |
| ![코스 선택](docs/images/04_course.jpg) | ![순서 결정](docs/images/05_order.jpg) |
| ![보드 대사](docs/images/07_board_talk.jpg) | ![게임 메뉴](docs/images/08_gamemenu.jpg) |
| ![주식 화면](docs/images/10_stock.jpg) | ![초코보 레이스](docs/images/11_chocobo.jpg) |

## 검증 범위와 제한

- 원본 ISO → xdelta → 결과 ISO 의 바이트 단위 일치.
- 번역문 전체에 대해 줄 폭·줄 수·제어 코드·허용 문자 자동 검사(`work/tools/check.py`).
- 이미지 533장을 전부 덤프해 원문이 남은 이미지를 찾아 한글화. 원본 글자 영역을 실측해 같은 위치·크기로 다시 그림.
- PCSX2 에서 치트(소지금·파산·CPU 조작)를 써 가며 토너먼트 3스테이지까지 진행. 캐릭터·맵 선택, 순서 결정, 보드 진행, 대사, 게임 메뉴, 상태 화면, 찬스 카드, 주식 매매, 증자, 레벨 업, 파산, 배틀 콜로세움, 카지노, 결과·그래프 화면, 컬렉션, 옵션을 확인.

**토너먼트 전 구간·엔딩과 실기 PS2 검증은 하지 않았습니다.** 띄어쓰기는 원본 글꼴 구조상 전각 공백이라 간격이 넓게 보입니다.

오류 제보에는 패치 버전, 결과 ISO 해시, PCSX2 버전, 화면·재현 순서와 스크린샷을 적어 주세요. 게임 ISO 나 추출 바이너리는 이슈에 첨부하지 마세요.

## 저장소 구성 및 권리

- `work/tools/`: 빌드 소스. ISO·AFS·TIM2 처리(`iso.py`, `afs.py`, `tm2.py`, `img.py`), 문자열·포인터 분석(`scan.py`, `strings.py`, `coderefs.py`), 글꼴(`font.py`), 이미지(`imgbuild.py`, `gtex.py`), 동영상(`movie.py`, `sfd.py`), 전체 빌드(`build.py`), 검사(`check.py`), PCSX2 검증 보조(`emu.py`, `auto.py`, `cheat.py`).
- `work/trans/`: 원문(`src`), 번역(`ko`), 추가 번역(`extra_text.py`), 이미지 명세(`images.py`), 동영상 자막(`movie_subs.py`).
- `translation/`: 번역 규칙과 용어집.
- `tools/`: 배포 패치 적용(`apply_release.py`).
- `validation/`: 릴리즈 해시 기록.
- `docs/`, `LICENSES/`: 기술 설명, 재빌드 절차, 글꼴 출처 및 라이선스.

원작 게임의 권리는 스퀘어 에닉스 등 각 권리자에게 있습니다. 이 프로젝트는 공식 한국어판이 아니며 권리자의 지원·승인을 뜻하지 않습니다. [글꼴 출처](docs/FONT_CREDITS.md)와 [권리 안내](RIGHTS.md)를 참고하세요.
