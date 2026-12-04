#!/bin/sh
# vlc-rt: after patch 0002 (VP9 skip_loop_filter): rebuild the PGO build incrementally, then make the plain
# (no PGO, no LTO) ARM32 build of the same source for the tablet A/B benchmark.
# Run through ffrt-run.sh: D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-bench-builds.sh
sh /f/vlc-rt/scripts/ffrt-make.sh all-arm32-use install || exit 1
if [ ! -e build/all-arm32-plain ]; then
  sh scripts/configure-all.sh arm32 plain > /f/vlc-rt/logs/ffrt-configure-all-arm32-plain.log 2>&1 \
    || { tail -20 /f/vlc-rt/logs/ffrt-configure-all-arm32-plain.log; exit 1; }
fi
sh /f/vlc-rt/scripts/ffrt-make.sh all-arm32-plain install
