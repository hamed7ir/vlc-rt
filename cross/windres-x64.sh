#!/bin/sh
# vlc-rt: windres for x64 resources (llvm-windres), MSVC + SDK 10.0.19041 headers.
# compat/include last: headers mingw has and the SDK lacks (afxres.h for libgpg-error's versioninfo.rc, 12-02)
M=F:/vlc-rt/tc/msvc
S=F:/vlc-rt/tc/winsdk/Include/10.0.19041.0
exec F:/cr/rt24-cr/bin/llvm-windres.exe --target=x86_64 \
  --preprocessor-arg=--target=x86_64-pc-windows-msvc \
  "--preprocessor-arg=-I$M/include" "--preprocessor-arg=-I$S/ucrt" \
  "--preprocessor-arg=-I$S/um" "--preprocessor-arg=-I$S/shared" \
  "--preprocessor-arg=-IF:/vlc-rt/compat/include" "$@"
