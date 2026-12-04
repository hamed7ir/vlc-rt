#!/bin/sh
# vlc-rt: link the one-dll VLC (PLAN.md 2a/2d) from a finished make in build/<arch>/vlc:
#   libvlc.dll = static module table + the official modules that are built + libvlc + libvlccore + compat + contribs,
#                exports the libvlc API (lib/libvlc.sym)
#   vlc.exe    = VLC's own launcher (bin/winvlc.c + its icon/manifest resource), imports libvlc.dll only
# Run from Git Bash: sh /f/vlc-rt/scripts/vlc-link.sh <arch>. Output build/<arch>/link (logs link-*.log there).
ARCH=${1:-x86}
. /f/vlc-rt/cross/env.sh "$ARCH" >/dev/null || exit 1
S=/f/vlc-rt/src/vlc-3.0.24
# build variants (12-03, the PGO kit; see vlc-configure.sh): VLCRT_TAG=-instr -> build/<arch>-instr/{vlc,link};
# VLCRT_QT_SDK_TAG picks cross/qt/<arch><tag> (e.g. -instr: the Qt RT counting sdk); VLCRT_EXTRA_LDFLAGS goes on the
# libvlc.dll and vlc.exe links (e.g. -fprofile-generate: clang adds its profile runtime)
BT=$ARCH${VLCRT_TAG:-}
B=/f/vlc-rt/build/$BT/vlc
O=/f/vlc-rt/build/$BT/link
XL=${VLCRT_EXTRA_LDFLAGS:-}
PY=/f/vlc-rt/tools/pyenv/Scripts/python.exe
L="-Xlinker -subsystem:windows,6.02"
# VLCRT_LINK_VERBOSE=1: lld -verbose for libvlc.dll, for the arm32 range-thunk line ("Added N thunks with margin M":
# M must stay under 1 MB, PLAN/TOOLCHAIN-NOTES: msvc's __rt_sdiv)
LV=; [ -n "${VLCRT_LINK_VERBOSE:-}" ] && LV="-Xlinker -verbose"
# wanted = the official windows set; arm32 adds the NEON counterparts of its x86 SIMD modules
mkdir -p "$O" || exit 1
cut -f2 /f/vlc-rt/recon/official-plugins.tsv > "$O/wanted.txt"
[ "$ARCH" = arm32 ] && grep -v '^#' /f/vlc-rt/recon/arm-extra-plugins.txt | cut -f1 >> "$O/wanted.txt"
$PY -I /f/vlc-rt/scripts/vlc_static_table.py "$ARCH" "F:/vlc-rt/build/$BT/vlc" "F:/vlc-rt/build/$BT/link" \
  "F:/vlc-rt/build/$BT/link/wanted.txt" F:/vlc-rt/recon/no-rt-plugins.txt || exit 1
cd "$O" || exit 1
# FFmpeg at link time: VLC compiles against prefix/<arch>-dev; the PGO prefix has the same headers (checked 12-02:
# diff -r include = identical), so the switch is a link-time one. arm32 = his pick 12-02: PGO with the HEVC-merged
# profile, built WITHOUT ThinLTO (prefix/arm32-pgonative): the Qt RT sdk is PGO bitcode with another profile, and two
# profiles can't share one ThinLTO link (PLAN.md 4c). VLCRT_FFMPEG_PREFIX overrides.
# the PGO folder goes FIRST on the library path (not instead of <arch>-dev): FFmpeg's libs resolve there, the contrib
# libraries (built into prefix/<arch>-dev by vlc-contrib.sh) still from <arch>-dev.
FFP=${VLCRT_FFMPEG_PREFIX:-}
[ -z "$FFP" ] && [ "$ARCH" = arm32 ] && FFP=arm32-pgonative
if [ -n "$FFP" ]; then
  { echo "\"-LF:/vlc-rt/prefix/$FFP/lib\""; cat libs.rsp; } > libs.rsp.tmp && mv libs.rsp.tmp libs.rsp
  echo "ffmpeg from prefix/$FFP"
  # an FFmpeg built with libmp3lame (12-03, the mp3 encoder like official VLC's FFmpeg) needs mp3lame.lib, which
  # the modules' .la files (made against <arch>-dev's FFmpeg at configure time) don't list; make_prefix.py copied
  # mp3lame.lib into the prefix with FFmpeg
  if grep -q -- "-lmp3lame" "F:/vlc-rt/prefix/$FFP/lib/pkgconfig/libavcodec.pc" 2>/dev/null; then
    echo "\"-lmp3lame\"" >> libs.rsp
    echo "ffmpeg has libmp3lame: -lmp3lame added"
  fi
fi
$CC -c -O2 static-modules.c -o static-modules.o || exit 1
# compat objects: COM GUIDs the MS SDK only declares (scripts/gen_guids.py -> compat/src/vlcrt-guids.c), and the
# CRT start hook that makes bad CRT arguments fail with EINVAL like msvcrt.dll instead of ending the process
$CC -c -O2 F:/vlc-rt/compat/src/vlcrt-guids.c -o vlcrt-guids.o || exit 1
$CC -c -O2 F:/vlc-rt/compat/src/vlcrt-init.c -o vlcrt-init.o || exit 1
{ echo "LIBRARY libvlc.dll"; echo "EXPORTS"; sed -e 's/\r$//' -e '/^$/d' -e 's/^/    /' "$S/lib/libvlc.sym"; } > libvlc.def
# ThinLTO: the Qt RT libs (and the PGO FFmpeg) are bitcode, so lld runs LTO. the rt2.4 loop-idiom trap flags must
# reach that code generator too; our own cache (never F:\qt-rt\ltocache); 8 jobs (shared server).
LTO="-Xlinker /opt:lldltojobs=8 -Xlinker /lldltocache:F:/vlc-rt/ltocache \
 -Xlinker /lldltocachepolicy:cache_size_bytes=8g:prune_after=336h \
 -Xlinker /mllvm:-disable-loop-idiom-strlen -Xlinker /mllvm:-disable-loop-idiom-wcslen -Xlinker /mllvm:-pgso=false"
# the Qt 6 interface (arm32): qmake's link list (scripts/gen_qt_flags.py) and its static-plugin import file
QT=
if grep -q "^qt	.*	linked$" modules.tsv; then
  QD=F:/vlc-rt/cross/qt/$ARCH${VLCRT_QT_SDK_TAG:-}
  QTFLAGS=$(sed -n 's/^\(DEFINES\|INCPATH\) = //p' "$QD/qt6.mk" | tr '\n' ' ')
  $CXX -c -O2 $QTFLAGS "$QD/qt_plugin_import.cpp" -o qt_plugin_import.o || exit 1
  QT="qt_plugin_import.o @$QD/qt-link.rsp -LF:/cr/rt24-cr/lib/clang/23/lib/windows"
  echo "qt interface: linked with $(grep -c . "$QD/qt-link.rsp") Qt link items"
fi
# extra system libs mingw's headers/libs cover implicitly: sensorsapi (vout rotation sensor GUIDs), shell32
# (SHGetFolderPathW, ExtractIconW), normaliz (IdnToAscii; check-pe says if RT 8.1 has it)
# mpg123: VLC's 64-bit off_t (_FILE_OFFSET_BITS=64) makes mpg123.h call mpg123_decode_frame_64; the msvc-built
# library (no off64_t) has only the explicit int64 API, mpg123_decode_frame64 = the same arguments (int64_t *num).
# decode_frame is the only renamed function the module uses (12-01).
# (x86 decorates C names with a leading underscore)
U=; [ "$ARCH" = x86 ] && U=_
ALIAS="-Xlinker /alternatename:${U}mpg123_decode_frame_64=${U}mpg123_decode_frame64"
# x86 (server test build only): the contribs' .S objects (mpg123's sse/mmx) have no @feat.00 safeseh marker,
# lld then refuses /safeseh for the image (12-02)
[ "$ARCH" = x86 ] && ALIAS="$ALIAS -Xlinker /safeseh:no"
$CC -shared -o libvlc.dll static-modules.o vlcrt-guids.o vlcrt-init.o @modules.rsp "$B/lib/.libs/vlc.lib" "$B/src/.libs/vlccore.lib" \
  "$B/compat/.libs/compat.lib" @libs.rsp $QT -lsensorsapi -lshell32 -lnormaliz $ALIAS $LTO $LV $XL \
  -Xlinker -def:libvlc.def -Xlinker -implib:libvlc.lib $L > link-libvlc.log 2>&1
rc=$?
echo "libvlc.dll rc=$rc errors=$(grep -c 'error:' link-libvlc.log) (link-libvlc.log)"
[ $rc = 0 ] || exit $rc
# the launcher: winvlc.c needs config.h; its resource carries the icon and the manifest
$CC -c -O2 -DHAVE_CONFIG_H -I"$B" -I"$S/include" -IF:/vlc-rt/compat/include \
  -include F:/vlc-rt/compat/include/vlc-msvc.h "$S/bin/winvlc.c" -o winvlc.o > link-vlc.log 2>&1 || { cat link-vlc.log; exit 1; }
# bin/vlc_win32_rc.rc comes from config.status (bin/Makefile makes it only with VLC's own exe on: --disable-vlc here)
[ -f "$B/bin/vlc_win32_rc.rc" ] || (cd "$B" && sh ./config.status --file=bin/vlc_win32_rc.rc >> "$O/link-vlc.log" 2>&1)
# VLC RT: vlc.exe's own icon is the purple cone (branding/make-icon-sets.py -> out/exeicon/vlc.ico, found before
# share/icons/vlc.ico); the window takes the look's colour from VlcRT-icons.dll at run time
EI=; [ -f /f/vlc-rt/branding/out/exeicon/vlc.ico ] && EI="--include-dir F:/vlc-rt/branding/out/exeicon"
$WINDRES $EI --include-dir "$S/share/icons" --include-dir "$S/extras/package/win32" -i "$B/bin/vlc_win32_rc.rc" \
  -o vlc_win32_rc.o >> link-vlc.log 2>&1 || { cat link-vlc.log; exit 1; }
$CC -o vlc.exe winvlc.o vlc_win32_rc.o libvlc.lib -lshell32 -ladvapi32 -luser32 $XL $L >> link-vlc.log 2>&1
rc=$?
echo "vlc.exe rc=$rc (link-vlc.log)"
ls -la libvlc.dll vlc.exe 2>/dev/null
exit $rc
