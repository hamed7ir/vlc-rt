#!/bin/sh
# vlc-rt: stands in for qmake6 in VLC 3.0.24's configure (QMAKE6=/f/vlc-rt/cross/qmake6-vlc.sh, vlc-configure.sh).
# configure runs "qmake6 -query <var>" and "qmake6 <srcdir>/modules/gui/qt/{qt6,private-gui}.pro -o <file>", then GNU
# make on <file> to print DEFINES/INCPATH/LIBS. the Qt RT qmake writes nmake files, so we hand out GNU make files made
# once from that real qmake (scripts/gen_qt_flags.py -> cross/qt/<arch>/). arch from VLCRT_QT_ARCH (default arm32).
D=/f/vlc-rt/cross/qt/${VLCRT_QT_ARCH:-arm32}
case "$1" in
  -query)
    v=$(grep "^$2=" "$D/query.txt" | cut -d= -f2-)
    [ -n "$v" ] || exit 1
    echo "$v" ;;
  -qtconf)
    echo "qmake6-vlc: -qtconf not supported" >&2; exit 1 ;;
  *)
    pro=$1; out=
    [ "$2" = "-o" ] && out=$3
    [ -n "$out" ] || { echo "qmake6-vlc: usage <pro> -o <out>" >&2; exit 1; }
    case "$(basename "$pro")" in
      qt6.pro)         cp "$D/qt6.mk" "$out" ;;
      private-gui.pro) cp "$D/private-gui.mk" "$out" ;;
      *) echo "qmake6-vlc: unknown project $pro" >&2; exit 1 ;;
    esac ;;
esac
