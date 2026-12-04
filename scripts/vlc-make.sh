#!/bin/sh
# vlc-rt: make in build/<arch>/vlc (or a subdir) with our environment. Log logs/vlc-make-<arch>[-<tag>].log
#   sh /f/vlc-rt/scripts/vlc-make.sh <arch> [subdir|.] [extra make args...]
ARCH=${1:-x86}; SUB=${2:-.}; shift 2 2>/dev/null
. /f/vlc-rt/cross/env.sh "$ARCH" || exit 1
# VLCRT_TAG: build variant (vlc-configure.sh), e.g. -instr -> build/<arch>-instr/vlc
B=/f/vlc-rt/build/$ARCH${VLCRT_TAG:-}/vlc
TAG=$(echo "$SUB" | tr '/.' '__')
L=/f/vlc-rt/logs/vlc-make-$ARCH${VLCRT_TAG:-}-$TAG.log
cd "$B/$SUB" || exit 1
sh /f/vlc-rt/scripts/deps-fix.sh "$B"     # clang's Windows-path .Plo files -> MSYS paths, or make can't read them
echo "start $(date '+%F %T') make -j8 $*" > "$L"
make -j8 "$@" >> "$L" 2>&1
rc=$?
echo "make rc=$rc $(date '+%F %T')" >> "$L"
echo "rc=$rc errors=$(grep -c 'error:' "$L") log=$L"
exit $rc
