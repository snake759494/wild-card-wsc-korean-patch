#!/bin/bash
# usage: play.sh rom.wsc < commands ; shots named s1..sN automatically via "S" lines
ROM=$1; COLS=${2:-5}
taskkill //F //IM EmuHawk.exe >/dev/null 2>&1
rm -f log.txt s*.png
n=0; : > cmd.txt
while read -r l; do
  if [ "$l" = "S" ]; then n=$((n+1)); echo "shot s$n.png" >> cmd.txt; else echo "$l" >> cmd.txt; fi
done
echo "shot sEND.png" >> cmd.txt
(cd bizhawk; ./EmuHawk.exe --lua=W:/tools/drv.lua W:/tools/$ROM >/dev/null 2>&1 &)
timeout 3000 bash -c "until grep -qE \"shot sEND|done.* exit\" log.txt 2>/dev/null; do sleep 1; done"
python -c "
from PIL import Image
n=$n;C=$COLS;R=(n+C-1)//C
c=Image.new('RGB',(224*C,144*R))
for i in range(n): c.paste(Image.open(f's{i+1}.png'),((i%C)*224,(i//C)*144))
c.save('sheet.png')"
