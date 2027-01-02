#!/bin/bash
# Contact sheet of a rendered exercise: 12 evenly spaced frames with timestamps.
in="$1"; out="$2"; d=$(ffprobe -v error -show_entries format=duration -of csv=p=0 "$in")
IFS=, read w h < <(ffprobe -v error -select_streams v:0 -show_entries stream=width,height -of csv=p=0 "$in")
[ $w -ge $h ] && { s=320:180; t=6x2; } || { s=160:284; t=12x1; }
ffmpeg -v error -y -i "$in" -vf "fps=12/$d,scale=$s,drawtext=text='%{pts\:hms}':x=4:y=4:fontsize=14:fontcolor=yellow,tile=$t" -frames:v 1 "$out"
