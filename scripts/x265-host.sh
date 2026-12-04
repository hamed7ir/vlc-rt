#!/bin/sh
# vlc-rt: build the x265 4.1 encoder (CLI) for THIS server (x64), only to make HEVC test clips for device kits.
# our clang (cross/x64-host-clang.cfg), CMake + Ninja from the VS build tools, no assembly (no nasm here).
#   sh /f/vlc-rt/scripts/x265-host.sh <8|10>      -> F:/vlc-rt/tmp/x265host/build-<bits>/x265.exe
BITS=${1:-8}
T=/f/vlc-rt/tmp/x265host
VS="/d/Program Files/vs22buildtools/Common7/IDE/CommonExtensions/Microsoft/CMake"
export PATH="$VS/CMake/bin:$VS/Ninja:$PATH"
M=F:/vlc-rt/tc/msvc; S=F:/vlc-rt/tc/winsdk; V=10.0.19041.0
export INCLUDE="$M/include;$S/Include/$V/ucrt;$S/Include/$V/um;$S/Include/$V/shared"
export LIB="$M/lib/x64;$S/Lib/$V/ucrt/x64;$S/Lib/$V/um/x64"
export TMP=F:/vlc-rt/tmp TEMP=F:/vlc-rt/tmp
case "$BITS" in 10) HB=ON ;; *) HB=OFF ;; esac
# x265 adds -std=gnu++98 with add_definitions for gcc-like compilers, so C files get it too (clang: error). the MSVC
# STL needs C++14 and C++17 drops "register" (md5.cpp): drop that line, give C++ only -std=gnu++14.
# (scratch copy of the contrib tarball, host tool only). release flags set by hand: x265's cmake_minimum_required
# 2.8.8 = old CMP0091, so CMake puts -D_DLL --dependent-lib=msvcrt into them, against our static-CRT link.
sed -i -e 's/^\( *\)add_definitions(-std=gnu++[0-9]*)/\1# vlc-rt: -std via CMAKE_CXX_FLAGS/' "$T/x265_4.1/source/CMakeLists.txt"
B=$T/build-$BITS
cmake -G Ninja -S "$T/x265_4.1/source" -B "$B" \
  -DCMAKE_C_COMPILER=F:/cr/rt24-cr/bin/clang.exe -DCMAKE_CXX_COMPILER=F:/cr/rt24-cr/bin/clang++.exe \
  -DCMAKE_C_FLAGS="--config=F:/vlc-rt/cross/x64-host-clang.cfg -DHAVE_STRING_H=1" \
  -DCMAKE_CXX_FLAGS="--config=F:/vlc-rt/cross/x64-host-clang.cfg -std=gnu++14" \
  -DCMAKE_RC_COMPILER=F:/cr/rt24-cr/bin/llvm-rc.exe \
  -DCMAKE_C_FLAGS_RELEASE="-O2 -DNDEBUG" -DCMAKE_CXX_FLAGS_RELEASE="-O2 -DNDEBUG" \
  -DCMAKE_BUILD_TYPE=Release -DENABLE_ASSEMBLY=OFF -DENABLE_SHARED=OFF -DENABLE_CLI=ON \
  -DHIGH_BIT_DEPTH=$HB > "$T/cmake-$BITS.log" 2>&1 || { tail -30 "$T/cmake-$BITS.log"; exit 1; }
ninja -C "$B" -j8 > "$T/ninja-$BITS.log" 2>&1
rc=$?
tail -5 "$T/ninja-$BITS.log"
ls -la "$B/x265.exe" 2>/dev/null
exit $rc
