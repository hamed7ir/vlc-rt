#!/bin/sh
# vlc-rt: native (x64) C compiler for build-time helper programs, gcc-style (VLC's BUILDCC, the contribs'
# CC_FOR_BUILD). The target build's LIB points at ARM32/x86 libraries, so this sets the x64 ones for its own call;
# INCLUDE is the same headers.
# the compat layer too (unistd.h, POSIX names...): contrib helpers like libgpg-error's mkheader.c are POSIX code.
# vlc-msvc.h has an include guard, a second -include from CPPFLAGS is harmless; the empty m.lib (compat/lib) on LIB
# for -lm (nettle's eccdata).
M=F:/vlc-rt/tc/msvc
S=F:/vlc-rt/tc/winsdk
V=10.0.19041.0
INCLUDE="$M/include;$S/Include/$V/ucrt;$S/Include/$V/um;$S/Include/$V/shared" \
LIB="$M/lib/x64;$S/Lib/$V/ucrt/x64;$S/Lib/$V/um/x64;F:/vlc-rt/compat/lib" \
exec F:/cr/rt24-cr/bin/clang.exe --config=F:/vlc-rt/cross/x64-host-clang.cfg \
  -IF:/vlc-rt/compat/include -include F:/vlc-rt/compat/include/vlc-msvc.h "$@"
