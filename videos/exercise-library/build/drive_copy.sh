#!/bin/bash
# Bitrate-capped copy that fits the Drive connector (~6.8 MB): 720p on the short side.
in="$1"; out="$2"; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
IFS=, read w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$in")
[ $w -ge $h ] && sc=1280:720 || sc=720:1280
vb=$(python3 -c "print(int(6.5*8*1024*1024/$d/1000 - 80))")
cd /tmp/claude-0/s/765099093896/scratchpad
ffmpeg -v error -y -i "$in" -vf scale=$sc:flags=lanczos -c:v libx264 -preset slow -b:v ${vb}k -maxrate $((vb*3/2))k -bufsize $((vb*2))k -c:a aac -b:a 80k -movflags +faststart "$out"
echo "$out ${vb}k $(stat -c %s "$out")"
