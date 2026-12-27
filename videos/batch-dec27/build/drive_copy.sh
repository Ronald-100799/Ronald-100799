#!/usr/bin/env bash
# Drive connector takes ~7.5 MB per upload: make a 1080x1920 copy that fits (~6.8 MB), two-pass.
# Usage: build/drive_copy.sh IN.mp4 OUT.mp4
set -euo pipefail
IN="$1"; OUT="$2"; D=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$IN")
K=$(python3 -I -c "print(int((6.5*8*1024*1024/$D - 96000)/1000))")
cd "$(dirname "$OUT")"; P=$(basename "$OUT" .mp4)_pass
ffmpeg -v error -y -i "$IN" -c:v libx264 -preset slow -b:v ${K}k -pass 1 -passlogfile "$P" -an -f mp4 /dev/null
ffmpeg -v error -y -i "$IN" -c:v libx264 -preset slow -b:v ${K}k -pass 2 -passlogfile "$P" -c:a aac -b:a 96k -movflags +faststart "$OUT"
rm -f "$P"*; echo "$OUT ${K}k $(stat -c %s "$OUT")"
