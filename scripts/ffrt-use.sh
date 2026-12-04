#!/bin/sh
# vlc-rt: configure + build + install the PGO all-components FFmpeg (arm32 use) with the tablet profile.
# Run through ffrt-run.sh:  D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-use.sh <profdata>
export FFPGO_PROFILE=$1
[ -f "$FFPGO_PROFILE" ] || { echo "no profile $FFPGO_PROFILE"; exit 1; }
sh scripts/configure-all.sh arm32 use > /f/vlc-rt/logs/ffrt-configure-all-arm32-use.log 2>&1 \
  || { tail -20 /f/vlc-rt/logs/ffrt-configure-all-arm32-use.log; exit 1; }
tail -26 /f/vlc-rt/logs/ffrt-configure-all-arm32-use.log | head -4
sh /f/vlc-rt/scripts/ffrt-make.sh all-arm32-use install
