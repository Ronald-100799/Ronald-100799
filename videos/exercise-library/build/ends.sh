#!/bin/bash
# ends.sh OUT.jpg IN... : per video one row: frames at 0,1,2,3 s, the angle cut, and last 3,2,1,0 s.
out=$1; shift; rows=()
for f in "$@"; do
  d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$f")
  IFS=, read w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$f")
  [ $w -ge $h ] && s=200:112 || s=84:150
  t=$(mktemp -d); i=0
  for ts in 0 1 2 3 $(python3 -c "d=$d;print(' '.join(f'{d-x:.2f}' for x in (3,2,1,0.15)))"); do
    ffmpeg -v error -y -ss $ts -i "$f" -frames:v 1 -vf "scale=$s,drawtext=text='$ts':x=1:y=1:fontsize=10:fontcolor=yellow:box=1:boxcolor=black@0.6" $t/$i.png; i=$((i+1)); done
  ffmpeg -v error -y -i $t/%d.png -vf "tile=8x1:padding=2" $t/row.png; rows+=(-i $t/row.png)
done
n=$(( ${#rows[@]}/2 )); fc=""; for i in $(seq 0 $((n-1))); do fc="$fc[$i]pad=1620:ih+3:0:0:white[p$i];"; done
ffmpeg -v error -y "${rows[@]}" -filter_complex "$fc$(for i in $(seq 0 $((n-1))); do printf '[p%d]' $i; done)vstack=$n" "$out"
