#!/bin/sh
# vlc-rt: run one ffmpeg-rt harness step in our clone (F:/vlc-rt/ffmpeg-rt) with this server's paths.
# Usage (from any shell): D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh <script> [args...]
#   <script> = a file in ffmpeg-rt/scripts without .sh (fetch-deps, gen-rsp, build-deps, configure, build, ...),
#   or a path to another script (our own steps).
# MSYS2's bash started from Git Bash gets no command-prefix variables, so everything is set here.
export PATH="/usr/bin:/usr/local/bin:$PATH"
export RT2=F:/cr/rt24-cr/bin                       # rt2.4 f6e5f8e0, the binaries ffmpeg-rt pins
export MESON=F:/kodi-rt/tools/pyenv/Scripts/meson.exe   # read-only use of the Kodi RT venv (meson 1.9.1)
export PYTHON=C:/Python313/python.exe
export JOBS=${JOBS:-8}
# native tools (llvm-rc, cmake) need a TEMP they can write: Git Bash hands MSYS2 a /tmp they can't use
mkdir -p /f/vlc-rt/tmp
export TMP=F:/vlc-rt/tmp TEMP=F:/vlc-rt/tmp TMPDIR=/f/vlc-rt/tmp
cd /f/vlc-rt/ffmpeg-rt || exit 1
s=$1; shift
case "$s" in
  */*) exec sh "$s" "$@" ;;
  *)   exec sh "scripts/$s.sh" "$@" ;;
esac
