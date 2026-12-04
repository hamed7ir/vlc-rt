#!/bin/sh
# vlc-rt: make given targets in one ffmpeg-rt build folder (e.g. single objects, or checkasm). Run through ffrt-run.sh:
#   D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-target.sh <build-folder> <target>...
# Log: F:/vlc-rt/logs/target-<build-folder>.log (appended); prints its tail.
B=/f/vlc-rt/ffmpeg-rt/build/$1
L=/f/vlc-rt/logs/target-$1.log
shift
[ -f "$B/Makefile" ] || { echo "no $B/Makefile"; exit 1; }
cd "$B" || exit 1
export PATH="/f/vlc-rt/ffmpeg-rt/cross/bin:/usr/bin:/usr/local/bin:$PATH"
echo "start $(date '+%F %T') make -j$JOBS $*" >> "$L"
make -j"$JOBS" "$@" >> "$L" 2>&1
rc=$?
echo "make rc=$rc $(date '+%F %T')" >> "$L"
tail -25 "$L"
exit $rc
