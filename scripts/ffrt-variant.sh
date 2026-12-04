#!/bin/sh
# vlc-rt: configure + build + install one all-components FFmpeg variant (ffrt-plain.sh / ffrt-use.sh for any arch).
# Run through ffrt-run.sh:
#   D:/MSYS2/usr/bin/bash.exe /f/vlc-rt/scripts/ffrt-run.sh /f/vlc-rt/scripts/ffrt-variant.sh <arch> <variant> [<profdata>]
#   <arch> arm32|x64 (x86: plain only), <variant> instr|use|usenative|plain; use/usenative need the profile.
# Logs: logs\ffrt-configure-all-<arch>-<variant>.log, logs\make-all-<arch>-<variant>.log. Output dist\all-<arch>-<variant>.
A=${1:?arch}; V=${2:?variant}
case "$V" in
  use|usenative) export FFPGO_PROFILE=${3:?profdata}; [ -f "$FFPGO_PROFILE" ] || { echo "no profile $FFPGO_PROFILE"; exit 1; } ;;
esac
L=/f/vlc-rt/logs/ffrt-configure-all-$A-$V.log
sh scripts/configure-all.sh "$A" "$V" > "$L" 2>&1 || { tail -20 "$L"; exit 1; }
grep -E "CONFIG_LIBMP3LAME|ENCODER on" "$L"
sh /f/vlc-rt/scripts/ffrt-make.sh "all-$A-$V" install
