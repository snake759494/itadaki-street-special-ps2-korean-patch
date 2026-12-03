# 한 스테이지: 보드 진입 -> 치트 -> 진행 -> 결과/저장 안 함 -> 다음 스테이지 순서결정까지
T=$1
python tools/emu.py keys o w5 o w5 o w6
python tools/cheat.py
rm -f shots/${T}_*
timeout 300 python tools/auto.py 80 $T "o w1 up up up right right right down down down left left left o"
python tools/auto.py 14 ${T}r "o w3"
python tools/emu.py keys x w3 x w3 o w4
python tools/auto.py 10 ${T}n "o w4"
python tools/sheet.py $T; python tools/sheet.py ${T}r; python tools/sheet.py ${T}n
