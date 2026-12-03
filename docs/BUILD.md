# 재빌드

준비물: Python 3(numpy, Pillow, scipy, av, imageio-ffmpeg), 원본 ISO, NanumSquare Neo·갈무리11 글꼴 파일, xdelta3.
`work/tools` 와 `work/trans` 를 작업 폴더의 `tools`, `trans` 로 두고, 원본 ISO 와 글꼴 파일을 같은 폴더에 넣은 뒤 실행합니다.

```powershell
python tools/iso.py SLPM_657.97 ITASUTO.AFS GAME.AFS CASINO.AFS XOE.AFS     # extract/ 에 원본 추출
python tools/scan.py; python tools/strings.py; python tools/coderefs.py     # 문자열·포인터·코드 참조 표
python tools/check.py d00 s07                                                # 번역 검사 (청크 이름)
python tools/movie.py 001 002 003 004 005 cap36 cap37 paon                  # 동영상 → extract/mov/enc
python tools/build.py --fresh                                                # (Korean).iso 생성
xdelta3 -e -0 -f -s '...(Japan).iso' '...(Korean).iso' Itadaki_Street_Special_KO_v1.5.xdelta
```
