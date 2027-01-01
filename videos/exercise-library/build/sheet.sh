#!/bin/bash
# One row per clip: 6 frames evenly spread, labelled with clip number and duration.
cd "$(dirname "$0")/../renders"; out=$1; shift
rows=()
for n in "$@"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 proxy/$n.mp4)
  ffmpeg -v error -y -i proxy/$n.mp4 -vf "fps=6/$d,scale=-2:150,pad=ceil(iw/2)*2:150,tile=6x1:padding=2,drawtext=fontfile=$(fc-match -f '%{file}' sans):text='$n ${d%.*}s':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black" -frames:v 1 /tmp/claude-0/s/765099093896/scratchpad/ex/r_$n.png </dev/null
  rows+=(-i /tmp/claude-0/s/765099093896/scratchpad/ex/r_$n.png)
done
k=$(( ${#rows[@]} / 2 )); ffmpeg -v error -y "${rows[@]}" -filter_complex "$(for i in $(seq 0 $((k-1))); do printf "[$i]scale=1200:-2,pad=1200:ih[p$i];"; done)$(for i in $(seq 0 $((k-1))); do printf "[p$i]"; done)vstack=$k" $out
