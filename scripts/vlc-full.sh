#!/bin/sh
# vlc-rt: reconfigure + make -k + link for one arch, in the own MSYS2 (run-msys.ps1). Logs in F:\vlc-rt\logs and
# build/<arch>/link. The link step needs the Windows python (tools\pyenv), which the minimal MSYS PATH lacks: it is
# called by its full path inside vlc-link.sh.
#   powershell -File F:\vlc-rt\scripts\run-msys.ps1 'sh /f/vlc-rt/scripts/vlc-full.sh x86 [noconf]'
ARCH=${1:-x86}
if [ "${2:-}" != noconf ]; then
  sh /f/vlc-rt/scripts/vlc-configure.sh "$ARCH" dev > /dev/null || { echo "configure failed"; exit 1; }
fi
sh /f/vlc-rt/scripts/vlc-make.sh "$ARCH" . -k
echo "make errors: $(grep -c 'error:' /f/vlc-rt/logs/vlc-make-$ARCH-_.log)"
sh /f/vlc-rt/scripts/vlc-link.sh "$ARCH"
