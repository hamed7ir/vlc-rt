#!/bin/sh
# vlc-rt: the PGO counting build of VLC (12-03, the whole-VLC PGO kit, PLAN.md 4c), one step at a time:
#   powershell -File F:\vlc-rt\scripts\run-msys.ps1 'sh /f/vlc-rt/scripts/vlc-instr.sh configure|make|link'
# VLCRT_ARCH=x64 (12-03, the x64 release; default arm32): build/<arch>-instr, prefix/<arch>-ffinstr,
# cross/qt/<arch>-instr.
# build/<arch>-instr/{vlc,link}: same depth as build/<arch>, so static functions get the same profile names there.
# instrumentation = what clang's -fprofile-generate turns on (IR, -fprofile-instrument=llvm); the profile runtime is
# named explicitly because the driver looks for lib\<triple>\clang_rt.profile.lib and rt2.4 has the old
# lib\windows\clang_rt.profile-<arch>.lib. (PowerShell 5.1 mangles embedded quotes, hence this file.)
# link: FFmpeg's counting build (prefix/<arch>-ffinstr) and, once cross/qt/<arch>-instr exists, the Qt RT counting sdk.
ARCH=${VLCRT_ARCH:-arm32}
case "$ARCH" in arm32) PRTN=arm ;; x86) PRTN=i386 ;; x64) PRTN=x86_64 ;; *) echo "VLCRT_ARCH: arm32, x86 or x64"; exit 2 ;; esac
export VLCRT_TAG=-instr
export VLCRT_EXTRA_CFLAGS="-Xclang -fprofile-instrument=llvm"
export VLCRT_EXTRA_LDFLAGS="-LF:/cr/rt24-cr/lib/clang/23/lib/windows -lclang_rt.profile-$PRTN"
export VLCRT_FFMPEG_PREFIX=$ARCH-ffinstr
[ -f /f/vlc-rt/cross/qt/$ARCH-instr/qt-link.rsp ] && export VLCRT_QT_SDK_TAG=-instr
step=${1:-}
[ $# -gt 0 ] && shift
case "$step" in
  configure) exec sh /f/vlc-rt/scripts/vlc-configure.sh $ARCH dev ;;
  make)      exec sh /f/vlc-rt/scripts/vlc-make.sh $ARCH "${1:-.}" -k ;;
  # the Qt RT counting sdk (and FFmpeg's counting libs) are built with the driver's -fprofile-generate, so their
  # objects ask for clang_rt.profile.lib (/defaultlib, the new runtime layout rt2.4 lacks): drop that name, the
  # runtime comes from the explicit -lclang_rt.profile-<arch> above (Qt RT session, 12-02)
  link)      export VLCRT_EXTRA_LDFLAGS="$VLCRT_EXTRA_LDFLAGS -Xlinker /nodefaultlib:clang_rt.profile.lib"
             echo "qt from cross/qt/$ARCH${VLCRT_QT_SDK_TAG:-}"; exec sh /f/vlc-rt/scripts/vlc-link.sh $ARCH ;;
  *)         echo "usage: vlc-instr.sh configure|make [subdir]|link"; exit 2 ;;
esac
