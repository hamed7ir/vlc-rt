#!/bin/sh
# vlc-rt: configure + build + install the plain all-components FFmpeg (<arch> plain: arm32 or x86; x86 = the server
# test build). Run through ffrt-run.sh:
#   D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-plain.sh <arch>
A=${1:?arch}
sh scripts/configure-all.sh "$A" plain > "/f/vlc-rt/logs/ffrt-configure-all-$A-plain.log" 2>&1 \
  || { tail -20 "/f/vlc-rt/logs/ffrt-configure-all-$A-plain.log"; exit 1; }
grep -E "CONFIG_LIBMP3LAME|ENCODER on" "/f/vlc-rt/logs/ffrt-configure-all-$A-plain.log"
sh /f/vlc-rt/scripts/ffrt-make.sh "all-$A-plain" install
