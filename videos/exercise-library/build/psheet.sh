#!/bin/bash
# Portrait contact sheet: one row per clip, 8 frames.
cd "$(dirname "$0")/../renders"; out=$1; shift; args=(); f=""; i=0
for n in "$@"; do d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 proxy/$n.mp4)
 ffmpeg -v error -y -i proxy/$n.mp4 -vf "fps=8/$d,scale=-2:200,tile=8x1:padding=2,drawtext=fontfile=$(fc-match -f '%{file}' sans):text='$n ${d%.*}s':x=4:y=4:fontsize=18:fontcolor=yellow:box=1:boxcolor=black,scale=900:-2" -frames:v 1 /tmp/claude-0/s/765099093896/scratchpad/ex/pr_$n.png </dev/null
 args+=(-i /tmp/claude-0/s/765099093896/scratchpad/ex/pr_$n.png); f+="[$i]"; i=$((i+1)); done
ffmpeg -v error -y "${args[@]}" -filter_complex "${f}vstack=$i" $out
