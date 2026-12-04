#!/bin/sh
# vlc-rt: configure VLC 3.0.24 for one target with our toolchain. Run in the own MSYS2 bash:
#   F:/vlc-rt/tools/msys64/usr/bin/bash.exe -lc 'sh /f/vlc-rt/scripts/vlc-configure.sh x86 dev'
# <arch> arm32|x86, <prefix variant> dev (plain FFmpeg) | pgo (PGO FFmpeg). Build dir F:/vlc-rt/build/<arch>/vlc.
# Static modules (--disable-shared): everything ends up in one libvlc.dll (PLAN.md section 2a).
ARCH=${1:-x86}; VAR=${2:-dev}
. /f/vlc-rt/cross/env.sh "$ARCH" || exit 1
# build variants (12-03, the PGO kit): VLCRT_TAG=-instr -> build/<arch>-instr/vlc (the same depth as build/<arch>/vlc,
# so the relative source paths and the profile names of static functions match the final build);
# VLCRT_EXTRA_CFLAGS goes into CFLAGS and CXXFLAGS (e.g. -fprofile-generate); VLCRT_QT_SDK_TAG picks cross/qt/<arch><tag>
B=/f/vlc-rt/build/$ARCH${VLCRT_TAG:-}/vlc
P=F:/vlc-rt/prefix/$ARCH-$VAR
mkdir -p "$B" && cd "$B" || exit 1
export PKG_CONFIG_LIBDIR="$P/lib/pkgconfig"
export PKG_CONFIG_PATH=
# MSVC compat: unistd.h, dirent.h, strings.h, sys/types.h, sys/stat.h, iphlpapi.h, ksmedia.h and the forced
# vlc-msvc.h (64-bit off_t, POSIX names, ssize_t ...). cache values below: timespec_get is a UCRT inline (the
# link test can't see it), MSVC's search.h has no tsearch (VLC's compat/tfind.c builds only without search.h),
# strcasecmp is an inline in compat strings.h. an empty m.lib sits in compat/lib (on LIB, cross/env.sh), and an
# empty ssp.lib (12-01): configure appends -lssp for every mingw32 build, which broke the later AC_CHECK_LIB link
# probes (mad, png); the msvc crt has the stack protector itself.
# depmode gcc3 forced: automake's own check fails on clang's Windows-path dep files and picks "none" (no header
# tracking); scripts/deps-fix.sh (run by vlc-make.sh) rewrites those files for MSYS make before every make.
export CPPFLAGS="-IF:/vlc-rt/compat/include -include F:/vlc-rt/compat/include/vlc-msvc.h"
export CFLAGS="-O2 -g ${VLCRT_EXTRA_CFLAGS:-}"
export CXXFLAGS="-O2 -g ${VLCRT_EXTRA_CFLAGS:-}"
# what "vlc --version" shows: never this server's user name or host name
export VLC_COMPILE_BY="vlc-rt"
export VLC_COMPILE_HOST="vlc-rt"
# Qt 6 interface: the Qt RT widgets sdks (arm32: qt6-arm32-static; x86: qt6-x86-static, made 12-02 for server tests).
# configure asks qmake6, so it gets our stand-in, which hands out the flags the real Qt RT qmake made
# (scripts/gen_qt_flags.py -> cross/qt/<arch>)
case "$ARCH" in
  x86)   EXTRA="--disable-mmx --disable-sse --enable-qt" ;;
  arm32) EXTRA="--enable-qt" ;;
  x64)   EXTRA="--enable-qt" ;;   # 12-03 the x64 release: VLC's own SSE/MMX modules stay on (official set)
esac
export QMAKE6=/f/vlc-rt/cross/qmake6-vlc.sh VLCRT_QT_ARCH=$ARCH${VLCRT_QT_SDK_TAG:-}
# lua (12-01, with the contribs): liblua from the contrib build, luac is the build machine's (x64, 32-bit bytecode:
# luac-32bits.patch), built by vlc-contrib.sh into build/<arch>/bin; configure only looks in <contrib>/../bin
export LUAC="/f/vlc-rt/build/$ARCH/bin/$VLCRT_TRIPLE-luac.exe"
# translations (kit 5, like official): libintl from the gettext contrib (intl.lib), msgfmt from our msys2 makes the
# .mo files; make install puts them in share/locale (the kit's bin\locale). libintl's langprefs.c reads the registry:
# advapi32, which mingw links by default and msvc does not (12-02: the gettext probe failed on RegOpenKeyExA -> NLS
# off). harmless for the other probes; libvlc.dll links advapi32 anyway
export LIBS="-ladvapi32"
# build variants: VLCRT_EXTRA_LDFLAGS for configure's link tests and libtool too. the PGO counting build (12-03):
# VLCRT_EXTRA_CFLAGS="-Xclang -fprofile-instrument=llvm" (what -fprofile-generate turns on, IR instrumentation)
# + VLCRT_EXTRA_LDFLAGS="-LF:/cr/rt24-cr/lib/clang/23/lib/windows -lclang_rt.profile-arm": the clang driver's
# -fprofile-generate wants lib\thumbv7a-pc-windows-msvc\clang_rt.profile.lib, rt2.4 has the old lib\windows layout
[ -n "${VLCRT_EXTRA_LDFLAGS:-}" ] && export LDFLAGS="${LDFLAGS:-} $VLCRT_EXTRA_LDFLAGS"
# chromecast: protoc 3.4 for the build machine (scripts/host-protoc.sh); configure only looks in <contrib>/../bin
[ -x /f/vlc-rt/build/host/bin/protoc.exe ] && export PROTOC=/f/vlc-rt/build/host/bin/protoc.exe
# --disable-maintainer-mode (12-03): VLC enables maintainer mode, so make reran aclocal/autoconf/automake in the
# source tree when configure.ac got newer (the x64 image-base fix) and rewrote every Makefile.in with our autotools
/f/vlc-rt/src/vlc-3.0.24/configure \
  --build=x86_64-pc-msys --host="$VLCRT_TRIPLE" \
  --prefix="F:/vlc-rt/install/$ARCH" \
  --with-contrib="$P" \
  --disable-shared --enable-static \
  --enable-nls --disable-update-check --enable-skins2 --disable-vlc \
  --enable-avcodec --enable-avformat --enable-swscale --enable-postproc \
  --enable-merge-ffmpeg --disable-telx \
  --disable-maintainer-mode \
  ac_cv_func_timespec_get=yes ac_cv_header_search_h=no ac_cv_func_strcasecmp=yes \
  am_cv_CC_dependencies_compiler_type=gcc3 am_cv_CXX_dependencies_compiler_type=gcc3 \
  am_cv_OBJC_dependencies_compiler_type=gcc3 \
  $EXTRA > "/f/vlc-rt/logs/vlc-configure-$ARCH${VLCRT_TAG:-}.log" 2>&1
rc=$?
# VLC_COMPILER = the last line of "$CC -v", which with --config is "Configuration file: F:\...cfg" (a path, with
# backslashes): name the compiler instead
[ $rc = 0 ] && sed -i 's|^#define VLC_COMPILER .*|#define VLC_COMPILER "clang 23 (llvm rt2.4), msvc abi"|' "$B/config.h"
echo "configure rc=$rc"
tail -40 "/f/vlc-rt/logs/vlc-configure-$ARCH${VLCRT_TAG:-}.log"
exit $rc
