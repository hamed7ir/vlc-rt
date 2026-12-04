#!/bin/sh
# vlc-rt: protoc 3.4.1 for the build machine (x64 windows), for VLC's chromecast module: it generates
# cast_channel.pb.cc at build time and configure wants protoc x.y matching protobuf-lite x.y (the contrib builds
# protobuf 3.4.1 for the target only; official vlc gets protoc from extras/tools).
#   powershell -File F:\vlc-rt\scripts\run-msys.ps1 'sh /f/vlc-rt/scripts/host-protoc.sh'
# -> F:\vlc-rt\build\host\bin\protoc.exe (log logs\host-protoc.log). static crt, x64 clang (cross/x64-host-clang.cfg).
. /f/vlc-rt/cross/env.sh x86 >/dev/null || exit 1      # PATH (cmake, ninja), tools; INCLUDE is the same headers
M=F:/vlc-rt/tc/msvc
S=F:/vlc-rt/tc/winsdk
V=10.0.19041.0
export LIB="$M/lib/x64;$S/Lib/$V/ucrt/x64;$S/Lib/$V/um/x64"
H=/f/vlc-rt/build/host
L=/f/vlc-rt/logs/host-protoc.log
mkdir -p "$H/src" "$H/bin" || exit 1
cd "$H/src" || exit 1
if [ ! -d protobuf-3.4.1 ]; then
  tar xzf /f/vlc-rt/dl/contrib/protobuf-3.4.1-cpp.tar.gz || exit 1
fi
# hash.h's msvc branch wants std::hash_compare, gone from msvc 14.44 (the same sed as our contrib protobuf rule)
sed -i 's,^#elif defined(_MSC_VER) && !defined(_STLPORT_VERSION)$,#elif 0,' \
  protobuf-3.4.1/src/google/protobuf/stubs/hash.h || exit 1
CFG=F:/vlc-rt/cross/x64-host-clang.cfg
{
  cmake -S protobuf-3.4.1/cmake -B "$H/protoc-build" -G Ninja \
    -DCMAKE_C_COMPILER=F:/cr/rt24-cr/bin/clang.exe -DCMAKE_CXX_COMPILER=F:/cr/rt24-cr/bin/clang++.exe \
    "-DCMAKE_C_FLAGS=--config=$CFG" "-DCMAKE_CXX_FLAGS=--config=$CFG -std=c++14" \
    -DCMAKE_BUILD_TYPE=Release -DCMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded -DCMAKE_POLICY_DEFAULT_CMP0091=NEW \
    -DCMAKE_POLICY_VERSION_MINIMUM=3.5 -Dprotobuf_BUILD_TESTS=OFF -Dprotobuf_MSVC_STATIC_RUNTIME=ON \
    -Dprotobuf_WITH_ZLIB=OFF &&
  cmake --build "$H/protoc-build" --target protoc -j 8
} > "$L" 2>&1
rc=$?
[ $rc = 0 ] && cp -p "$H/protoc-build/protoc.exe" "$H/bin/protoc.exe"
echo "rc=$rc log=$L"
[ -f "$H/bin/protoc.exe" ] && "$H/bin/protoc.exe" --version
exit $rc
