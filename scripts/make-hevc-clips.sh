#!/bin/sh
# vlc-rt: HEVC (x265) versions of kit 1's Sintel clips for kit 2: same picture, same video bitrate as the H.264
# files (1080p 2108 kb/s, 720p 1033 kb/s), 8-bit Main and 10-bit Main10, x265 preset medium, the H.264 file's AAC
# track copied in. decode = our x86 ffmpeg, encode = our x265 host build (scripts/x265-host.sh), 8 threads.
#   sh /f/vlc-rt/scripts/make-hevc-clips.sh <out dir>
O=${1:-/f/vlc-rt/tmp/hevc}
F=/f/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe
SRC=/f/vlc-rt/kit/ffmpeg-pgo-kit/media
mkdir -p "$O" || exit 1
enc() { # <res> <bits> <kbps>
  in=$SRC/h264-high_$1_aac_sintel.mp4
  name=hevc-main$( [ $2 = 10 ] && echo 10 )_$1_aac_sintel
  pf=yuv420p; [ $2 = 10 ] && pf=yuv420p10le
  [ -f "$O/$name.mp4" ] && { echo "$name.mp4 exists"; return 0; }
  $F -hide_banner -loglevel error -i "$in" -map 0:v -f yuv4mpegpipe -pix_fmt $pf -strict -1 - | \
    /f/vlc-rt/tmp/x265host/build-$2/x265.exe --input - --y4m --preset medium --bitrate $3 --pools 8 \
      -o "$O/$name.hevc" > "$O/$name.x265.log" 2>&1 || { echo "x265 failed: $name"; return 1; }
  $F -hide_banner -loglevel error -framerate 24 -i "$O/$name.hevc" -i "$in" -map 0:v -map 1:a -c copy \
    -tag:v hvc1 -movflags +faststart "$O/$name.mp4" || { echo "mux failed: $name"; return 1; }
  echo "$name.mp4 $(tail -1 "$O/$name.x265.log")"
}
enc 720p 8 1033
enc 1080p 8 2108
enc 720p 10 1033
enc 1080p 10 2108
