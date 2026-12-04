#!/bin/sh
# vlc-rt: reconfigure VLC for <arch> and build with -k (keep going), then summarize the errors.
#   sh /f/vlc-rt/scripts/vlc-reconf-make.sh <arch> [noconf]
ARCH=${1:-x86}
if [ "${2:-}" != noconf ]; then
  sh /f/vlc-rt/scripts/vlc-configure.sh "$ARCH" dev > /dev/null || { echo "configure failed"; exit 1; }
fi
grep -E '^#define (HAVE_UNISTD_H|HAVE_DIRENT_H|HAVE_STRINGS_H|HAVE_STRCASECMP|HAVE_DIRFD|HAVE_FDOPENDIR|HAVE_OPENAT|HAVE_TIMESPEC_GET|HAVE_GETPID|HAVE_STRDUP|HAVE_STRNLEN|HAVE_SWAB|HAVE_FSYNC) ' \
  /f/vlc-rt/build/$ARCH/vlc/config.h
sh /f/vlc-rt/scripts/vlc-make.sh "$ARCH" . -k
python -I /f/vlc-rt/scripts/vlc_errors.py /f/vlc-rt/logs/vlc-make-$ARCH-_.log
