#!/bin/sh
# vlc-rt: make (and optionally make install) in one ffmpeg-rt build folder. Run through ffrt-run.sh:
#   D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-make.sh <build-folder-name> [install]
# Log: F:/vlc-rt/logs/make-<build-folder-name>.log. Re-running continues where make stopped.
B=/f/vlc-rt/ffmpeg-rt/build/$1
L=/f/vlc-rt/logs/make-$1.log
[ -f "$B/Makefile" ] || { echo "no $B/Makefile"; exit 1; }
cd "$B" || exit 1
export PATH="/f/vlc-rt/ffmpeg-rt/cross/bin:/usr/bin:/usr/local/bin:$PATH"
echo "start $(date '+%F %T') jobs $JOBS" >> "$L"
make -j"$JOBS" >> "$L" 2>&1
rc=$?
echo "make rc=$rc $(date '+%F %T')" >> "$L"
[ $rc -eq 0 ] || { tail -30 "$L"; exit $rc; }
if [ "${2:-}" = install ]; then
  make install >> "$L" 2>&1 || { tail -20 "$L"; exit 1; }
  echo "installed $(date '+%F %T')" >> "$L"
fi
tail -3 "$L"
