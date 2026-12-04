#!/bin/sh
# vlc-rt: make clang's dependency files readable for MSYS make. clang (a native Windows program) writes them with
# Windows paths, "F:\vlc-rt\compat\include\sys\types.h"; MSYS make reads "F:" as a target and stops. automake's
# configure check then falls back to depmode=none (no header tracking at all), so vlc-configure.sh forces gcc3 and
# this script rewrites the files before every make: backslashes -> /, "F:/" -> "/f/". The " \" line ends stay.
# Only files that still have a Windows path are touched; sed runs in batches (xargs), not once per file.
#   sh /f/vlc-rt/scripts/deps-fix.sh <build dir>
D=${1:?build dir}
grep -rlE --include='*.Plo' --include='*.Po' '[A-Za-z]:[\\/]|\\[^[:space:]]' "$D" 2>/dev/null | \
  xargs -r -d '\n' sed -i -e 's#\\\([^[:space:]]\)#/\1#g' -e 's#\(^\|[[:space:]]\)\([A-Za-z]\):/#\1/\L\2/#g'
