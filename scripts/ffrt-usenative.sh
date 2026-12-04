#!/bin/sh
# vlc-rt: configure + build + install FFmpeg PGO WITHOUT ThinLTO (arm32 usenative) with a tablet profile: plain
# objects that VLC RT links next to the Qt RT sdk's PGO bitcode (two profiles can't share one ThinLTO link).
# Run through ffrt-run.sh:  D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-usenative.sh <profdata>
export FFPGO_PROFILE=$1
[ -f "$FFPGO_PROFILE" ] || { echo "no profile $FFPGO_PROFILE"; exit 1; }
sh scripts/configure-all.sh arm32 usenative > /f/vlc-rt/logs/ffrt-configure-all-arm32-usenative.log 2>&1 \
  || { tail -20 /f/vlc-rt/logs/ffrt-configure-all-arm32-usenative.log; exit 1; }
tail -26 /f/vlc-rt/logs/ffrt-configure-all-arm32-usenative.log | head -4
sh /f/vlc-rt/scripts/ffrt-make.sh all-arm32-usenative install
