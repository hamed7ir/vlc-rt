#!/bin/sh
# vlc-rt: every object in the prefix's libraries must be for the target (12-01: CMake assembled .S files for x64
# because its ASM compiler lost the --config=... of CMAKE_C_COMPILER), and none may want the DLL crt (/MD:
# __imp_ references to crt functions, /DEFAULTLIB:msvcrt; CMake's default before the toolchain fix).
#   sh /f/vlc-rt/scripts/check-lib-machine.sh <arch> [<prefix variant, default dev>]
ARCH=${1:-arm32}; VAR=${2:-dev}
case "$ARCH" in
  arm32) WANT="coff-arm" ;;
  x86)   WANT="coff-i386" ;;
  x64)   WANT="coff-x86-64" ;;   # 12-03, the x64 release
  *) echo "arm32, x86 or x64"; exit 2 ;;
esac
T=/f/cr/rt24-cr/bin
cd /f/vlc-rt/prefix/$ARCH-$VAR/lib || exit 2
bad=0
for f in *.lib *.a; do
  [ -f "$f" ] || continue
  # import libraries (bcrypt etc. never land here, but a contrib could install one) have no objects to check
  fmts=$($T/llvm-objdump.exe -f "$f" 2>/dev/null | sed -n 's/.*file format //p' | sort | uniq -c | tr -s ' ' | tr '\n' ',')
  other=$($T/llvm-objdump.exe -f "$f" 2>/dev/null | sed -n 's/.*file format //p' | grep -v "^$WANT\$" | grep -v "^$" | sort -u | tr '\n' ' ')
  md=$($T/llvm-readobj.exe --coff-directives "$f" 2>/dev/null | grep -ciE "defaultlib:\"?msvcrt")
  if [ -n "$other" ] || [ "$md" != 0 ]; then
    echo "BAD  $f: formats [$fmts] other [$other] msvcrt-directives $md"
    bad=$((bad+1))
  fi
done
echo "$bad bad libraries in prefix/$ARCH-$VAR/lib"
exit $bad
