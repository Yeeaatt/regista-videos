#!/bin/bash
# render every audio that has no video yet
cd "$(dirname "$0")"
for a in ../audio/*.mp3; do
  b=$(basename "$a" .mp3)
  [ -f "../videos/$b.mp4" ] && continue
  echo "$b"
done | xargs -P 2 -I{} sh -c 'python3 build.py ../specs/{}.json ../audio/{}.mp3 ../videos/{}.mp4 > /tmp/log_{}.txt 2>&1 && echo "OK {}" || echo "FAIL {}"'
