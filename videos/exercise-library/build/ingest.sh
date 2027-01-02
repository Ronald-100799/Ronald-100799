#!/bin/bash
# Download each clip, record its metadata, make a small preview (proxy), delete the original.
cd "$(dirname "$0")/../renders"
while IFS=$'\t' read -r id name; do
  n=${name:19:4}; [ -f proxy/$n.mp4 ] && continue
  t0=$(date +%s); bash ../../../tools/drive_get.sh $id raw/$name </dev/null >/dev/null 2>&1
  meta=$(ffprobe -v error -select_streams v:0 -show_entries stream=width,height:stream_side_data=rotation:format=duration,size -of compact=p=0:nk=1 raw/$name | tr '\n' ' ')
  ffmpeg -v error -y -i raw/$name -map 0:v:0 -map 0:a:0? -vf "scale='if(gt(iw,ih),426,240)':-2,fps=10" -c:v libx264 -crf 30 -preset veryfast -c:a aac -b:a 48k -ac 1 proxy/$n.mp4 </dev/null
  echo "$n $name $meta dl=$(( $(date +%s)-t0 ))s"
  rm -f raw/$name
done < ../build/files.tsv
