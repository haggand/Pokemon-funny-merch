#!/bin/bash
# src T overlay cta cover out
src=$1; T=$2; ov=$3; cta=$4; cov=$5; out=$6
S=$(python3 -c "print($T-2.6)"); F=$(python3 -c "print($T-0.2)")
ffmpeg -loglevel error -y -t $T -i $src -i $ov -i $cta -loop 1 -t 1 -framerate 30 -i $cov -f lavfi -t 1 -i anullsrc=r=44100:cl=stereo -filter_complex "[0:v]format=yuv420p,setsar=1[b];[b][1:v]overlay=0:0:enable='between(t,$S,$T)',format=yuv420p,fps=30[v0];[0:a]aresample=44100,aformat=channel_layouts=stereo,afade=t=out:st=$F:d=0.2[a0];[2:v]format=yuv420p,setsar=1,fps=30[v1];[2:a]aresample=44100,aformat=channel_layouts=stereo[a1];[3:v]scale=1080:1920,format=yuv420p,setsar=1[cv];[v0][a0][v1][a1][cv][4:a]concat=n=3:v=1:a=1[v][a]" -map "[v]" -map "[a]" -c:v libx264 -crf 20 -preset fast -c:a aac -b:a 160k -movflags +faststart $out && echo "$out $(ffprobe -v error -show_entries format=duration -of csv=p=0 $out)"
