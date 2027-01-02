#!/bin/bash
# edges.sh OUT.jpg N A : 2 fps, 12 s strip of proxy N from A (12x2 tiles), labelled with source time.
n=$2; a=$3
w=$(ffprobe -v error -select_streams v:0 -show_entries stream=width -of csv=p=0 renders/proxy/$n.mp4)
[ $w -gt 300 ] && s=150:84 || s=60:106
ffmpeg -v error -y -ss $a -i renders/proxy/$n.mp4 -t 12 -vf "fps=2,scale=$s,drawtext=text='%{eif\:t+$a\:d}.%{eif\:mod((t+$a)*10\,10)\:d}':x=1:y=1:fontsize=10:fontcolor=yellow:box=1:boxcolor=black@0.6,tile=12x2" -frames:v 1 "$1"
