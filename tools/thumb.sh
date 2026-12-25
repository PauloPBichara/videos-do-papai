#!/bin/bash
# usage: thumb.sh input output [focus_x 0..1]
in="$1"; out="$2"; fx="${3:-0.5}"
ffmpeg -v error -y -i "$in" -filter_complex "
[0:v]scale=iw*sar:ih,setsar=1,split[a][b];
[a]scale=960:540:force_original_aspect_ratio=increase,crop=960:540,boxblur=24:2,eq=brightness=-0.06:saturation=0.8[bg];
[b]scale=-2:540:flags=lanczos[fg];
[bg][fg]overlay=(W-w)*${fx}:(H-h)/2,format=yuv420p" -frames:v 1 -q:v 3 "$out"
