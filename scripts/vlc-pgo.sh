#!/bin/sh
# vlc-rt: the final PGO + ThinLTO build of VLC (12-03, from the whole-VLC PGO kit), one step at a time:
#   powershell -File F:\vlc-rt\scripts\run-msys.ps1 'sh /f/vlc-rt/scripts/vlc-pgo.sh configure|make|link'
# arm32 (default): profile pgo\vlcall-arm32-20261203.profdata = his VLC kit run x29 + the FFmpeg kit profile x1 +
# Qt RT's Qt profile x3. the SAME file builds FFmpeg (ffmpeg-rt dist\all-arm32-use -> prefix\arm32-pgo1203) and Qt
# (the Qt RT session's sdk\qt6-arm32-static-vlc): every bitcode module in the one ThinLTO link carries the same
# profile summary (two profiles fail: "linking module flags 'ProfileSummary': IDs have conflicting values").
# VLCRT_ARCH=x64 (12-03, the x64 release): VLCRT_PROFILE = its merged profile, VLCRT_FFMPEG_PREFIX = its FFmpeg use
# build's prefix, cross/qt/x64-vlc its final Qt; build/x64-pgo.
# VLC's static functions are named by absolute source path (F:/vlc-rt/src/...), so the build folder is free.
# configure runs WITHOUT -flto: autoconf's cross-compile endianness test greps the compiled object for a marker,
# bitcode would hide it. make adds -flto=thin to the CFLAGS/CXXFLAGS configure wrote (a make command-line variable
# wins over the Makefiles' own), so every C/C++ object is bitcode with the profile applied; .S stays native.
ARCH=${VLCRT_ARCH:-arm32}
PROF=${VLCRT_PROFILE:-F:/vlc-rt/pgo/vlcall-arm32-20261203.profdata}
export VLCRT_TAG=-pgo
# -pgso=false: no profile-guided size optimisation of cold code (as FFmpeg's use build and the link's /mllvm)
export VLCRT_EXTRA_CFLAGS="-fprofile-use=$PROF -mllvm -pgso=false -Wno-profile-instr-unprofiled -Wno-profile-instr-out-of-date -Wno-backend-plugin"
export VLCRT_FFMPEG_PREFIX=${VLCRT_FFMPEG_PREFIX:-arm32-pgo1203}
[ -f /f/vlc-rt/cross/qt/$ARCH-vlc/qt-link.rsp ] && export VLCRT_QT_SDK_TAG=-vlc
[ -f "$PROF" ] || { echo "no profile $PROF"; exit 1; }
B=/f/vlc-rt/build/$ARCH-pgo/vlc
step=${1:-}
[ $# -gt 0 ] && shift
case "$step" in
  configure) exec sh /f/vlc-rt/scripts/vlc-configure.sh $ARCH dev ;;
  make)
    CF=$(sed -n 's/^CFLAGS = //p' "$B/Makefile")
    CXF=$(sed -n 's/^CXXFLAGS = //p' "$B/Makefile")
    [ -n "$CF" ] && [ -n "$CXF" ] || { echo "no CFLAGS/CXXFLAGS in $B/Makefile: configure first"; exit 1; }
    exec sh /f/vlc-rt/scripts/vlc-make.sh $ARCH "${1:-.}" -k "CFLAGS=$CF -flto=thin" "CXXFLAGS=$CXF -flto=thin" ;;
  link)
    [ -n "${VLCRT_QT_SDK_TAG:-}" ] || { echo "no cross/qt/$ARCH-vlc yet (gen_qt_flags.py $ARCH-vlc qt6-$ARCH-static-vlc)"; exit 1; }
    [ -d /f/vlc-rt/prefix/$VLCRT_FFMPEG_PREFIX ] || { echo "no prefix/$VLCRT_FFMPEG_PREFIX (make_prefix.py $ARCH use)"; exit 1; }
    export VLCRT_LINK_VERBOSE=1
    echo "qt from cross/qt/$ARCH$VLCRT_QT_SDK_TAG, ffmpeg from prefix/$VLCRT_FFMPEG_PREFIX"
    exec sh /f/vlc-rt/scripts/vlc-link.sh $ARCH ;;
  *) echo "usage: vlc-pgo.sh configure|make [subdir]|link"; exit 2 ;;
esac
