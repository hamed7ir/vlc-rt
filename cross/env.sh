#!/bin/sh
# vlc-rt: build environment for one target, to be sourced in the own MSYS2 bash:
#   . /f/vlc-rt/cross/env.sh arm32      (or x86, x64)
# Sets INCLUDE/LIB (MSVC 14.44 + SDK 10.0.19041, read by clang's MSVC driver and lld-link), the tools as
# configure/libtool/cmake/meson want them, and a PATH with the own MSYS2 first and rt2.4 after it.
VLCRT_ARCH=${1:-arm32}
case "$VLCRT_ARCH" in
  arm32) VLCRT_TRIPLE=armv7-w64-mingw32; _lib=arm ;;
  x86)   VLCRT_TRIPLE=i686-w64-mingw32;  _lib=x86 ;;
  x64)   VLCRT_TRIPLE=x86_64-w64-mingw32; _lib=x64 ;;   # the x64 release (12-03): 64-bit Windows 8.1 and later
  *) echo "env.sh: arm32, x86 or x64"; return 1 2>/dev/null || exit 1 ;;
esac
VLCRT=/f/vlc-rt
RT=F:/cr/rt24-cr/bin
M=F:/vlc-rt/tc/msvc
S=F:/vlc-rt/tc/winsdk
V=10.0.19041.0
export INCLUDE="$M/include;$S/Include/$V/ucrt;$S/Include/$V/um;$S/Include/$V/shared;$S/Include/$V/winrt"
export LIB="$M/lib/$_lib;$S/Lib/$V/ucrt/$_lib;$S/Lib/$V/um/$_lib;F:/vlc-rt/compat/lib"
export CC="$RT/clang.exe --config=F:/vlc-rt/cross/$VLCRT_ARCH-clang.cfg"
export CXX="$RT/clang++.exe --config=F:/vlc-rt/cross/$VLCRT_ARCH-clang.cfg"
export AR=$RT/llvm-ar.exe
export RANLIB=$RT/llvm-ranlib.exe
export NM=$RT/llvm-nm.exe
export STRIP=$RT/llvm-strip.exe
export OBJDUMP=$RT/llvm-objdump.exe
export LD=$RT/lld-link.exe
export WINDRES="/f/vlc-rt/cross/windres-$VLCRT_ARCH.sh"
export RC=$WINDRES
export PKG_CONFIG=/usr/bin/pkg-config
# native helper programs (VLC's fourcc_gen): x64, see cross/buildcc.sh
export BUILDCC=/f/vlc-rt/cross/buildcc.sh
export TMP=F:/vlc-rt/tmp TEMP=F:/vlc-rt/tmp
export PATH="/usr/local/bin:/usr/bin:/bin:/f/cr/rt24-cr/bin:/f/vlc-rt/tools/pyenv/Scripts:/d/Program Files/vs22buildtools/Common7/IDE/CommonExtensions/Microsoft/CMake/CMake/bin:/d/Program Files/vs22buildtools/Common7/IDE/CommonExtensions/Microsoft/CMake/Ninja:/c/Windows/System32:/c/Windows"
export VLCRT_ARCH VLCRT_TRIPLE VLCRT
unset _lib
