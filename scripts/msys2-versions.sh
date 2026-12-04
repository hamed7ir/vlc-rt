#!/bin/sh
# print the versions of the build tools in the own MSYS2
for t in autoconf automake libtoolize m4 pkg-config make patch perl gperf bison flex xz tar cmp diff; do
  printf '%-11s ' "$t"
  if command -v "$t" >/dev/null 2>&1; then "$t" --version 2>&1 | head -1; else echo MISSING; fi
done
