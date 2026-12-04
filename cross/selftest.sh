#!/bin/sh
# vlc-rt: check the compiler setup for one target: C and C++ (exceptions, STL), a static lib, a link.
#   sh /f/vlc-rt/cross/selftest.sh arm32|x86|x64
. /f/vlc-rt/cross/env.sh "$1" || exit 1
T=/f/vlc-rt/tmp/selftest-$1
mkdir -p "$T" && cd "$T" || exit 1
cat > a.c <<'EOF'
#include <stdio.h>
#include <stdatomic.h>
#include <windows.h>
extern int b(int);
int main(void) { atomic_int x = 1; atomic_fetch_add(&x, 1); printf("c ok %d %d\n", (int)x, b(3)); return 0; }
EOF
cat > b.cpp <<'EOF'
#include <string>
#include <stdexcept>
#include <vector>
extern "C" int b(int v) {
  try { if (v > 2) throw std::runtime_error(std::string("x") + std::to_string(v)); }
  catch (const std::exception &e) { std::vector<int> w(4, v); return (int)(w.size() + std::string(e.what()).size()); }
  return 0;
}
EOF
$CC -O2 -c a.c -o a.o && $CXX -O2 -c b.cpp -o b.o && $AR rcs libb.a b.o && $CXX a.o libb.a -o t.exe \
  -Xlinker -subsystem:console,6.02 && echo "built $1: $(ls -la t.exe | awk '{print $5}') bytes" || { echo "BUILD FAILED $1"; exit 1; }
F:/cr/rt24-cr/bin/llvm-readobj.exe --file-headers --coff-imports t.exe | grep -E 'Machine:|MajorSubsystemVersion|MinorSubsystemVersion|Name: ' | sort -u
case "$1" in x86|x64) ./t.exe ;; esac
exit 0
