#!/bin/sh
# vlc-rt: VLC 3.0.24's own contrib system with our toolchain (PLAN.md 4, tier 2). Run in the own MSYS2:
#   powershell -File F:\vlc-rt\scripts\run-msys.ps1 'sh /f/vlc-rt/scripts/vlc-contrib.sh <arch> <pkg> [<pkg>...]'
#   (or 'list' for the contrib system's package list)
# packages build one after another (each with -j8 inside), one log each: logs/contrib-<arch>/<pkg>.log, and a summary
# line per package in logs/contrib-<arch>/summary.txt. build dir build/<arch>/contrib, installs into prefix/<arch>-dev
# (VLC's --with-contrib, next to our FFmpeg), tarballs from dl/contrib (checked against VLC's SHA512SUMS by the
# contrib system itself).
# off: what we have already (ffmpeg, dav1d, postproc), Qt (the Qt RT sdk), the mingw header/fix packages the
# Windows SDK makes useless, wix/msi, crystalhd, libplacebo (GL); tier 3 network and tier 4 crypto come later.
# zlib: --disable-zlib does not stop it, it is a dependency (png, freetype2...); the contrib one replaces ours.
# the libraries get VLC's compat headers and forced vlc-msvc.h too (off_t/ssize_t match across their APIs) and
# PATH_MAX like mingw's limits.h.
# CMake packages use Ninja (CMAKE_GENERATOR=Ninja): with "MSYS Makefiles", MSYS converts the MSVC-style /pdb:...
# arguments CMake passes to the linker. MSYS=winsymlinks:native (below): tarballs with a symlink to a parent folder
# (fluidlite) can't be deep-copied.
# VLCRT=1: the vlc-rt branches in our copy of the contrib rules (lua, caca, dvbpsi, goom, gen-meson-crossfile.py).
ARCH=${1:-arm32}; shift
. /f/vlc-rt/cross/env.sh "$ARCH" >/dev/null || exit 1
# x86/x64 asm (x264, x265, vpx, aom): nasm 2.15.05 from our FFmpeg build (ffmpeg-rt/scripts/build-nasm.sh)
case "$ARCH" in x86|x64) export PATH="/f/vlc-rt/ffmpeg-rt/build/nasm:$PATH" ;; esac   # x64 too (12-03)
C=/f/vlc-rt/build/$ARCH/contrib
P=F:/vlc-rt/prefix/$ARCH-dev
# not LD: env.sh exports LD (lld-link), configure scripts read it (12-01: LD was this log dir, theora's libtool
# took the folder for the linker)
LOGD=/f/vlc-rt/logs/contrib-$ARCH
# the two -Wno-error flags also here: some configures replace CFLAGS outright (12-02: libshout sets CFLAGS=-O)
export CPPFLAGS="-IF:/vlc-rt/compat/include -include F:/vlc-rt/compat/include/vlc-msvc.h -DPATH_MAX=260 -Wno-error=incompatible-pointer-types -Wno-error=incompatible-function-pointer-types"
# clang 16+ makes these errors, msvc and gcc < 14 warn (flac's _BitScanReverse(&uint32_t))
export CFLAGS="-O2 -Wno-error=incompatible-pointer-types -Wno-error=incompatible-function-pointer-types"
export CXXFLAGS="-O2"
# what mingw links by default and msvc does not: shell32, advapi32, user32 (12-01: fontconfig's fc-cache.exe,
# SHGetFolderPathA). autotools packages only (CMake does not read LIBS, meson gets its flags from the cross file)
export LIBS="-lshell32 -ladvapi32 -luser32"
# native NTFS symlinks (we run as Administrator): native tools follow them. 12-02: winsymlinks:lnk made gmp's
# configure links (mpn/*.c, gmp-mparam.h) shortcut files clang can't read; deep copy loops on fluidlite's link
# to a parent folder
export MSYS=winsymlinks:native
export VLCRT=1
# autoconf cache answers our compat layer gets wrong:
# - gnulib's GL_CFLAG_GNULIB_WARNINGS preprocesses a file and keeps every word: with the forced vlc-msvc.h that is
#   the whole preprocessed header (iconv, gettext). it runs only when gl_cv_cc_wallow found an option (-Wno-error,
#   which only matters with -Werror, not used here)
# - libdvdcss's posix mkdir check passes (msvc's sys/stat.h has no mkdir), its code then calls 1-arg _mkdir with 2
export gl_cv_cc_wallow=none
export css_cv_mkdir_posix=no
# strcasecmp/strncasecmp are inlines in our compat string.h: link tests miss them, packages then add their own
# definition next to ours (12-02 libgcrypt missing-string.c), like VLC's configure (vlc-configure.sh). the gnulib
# packages below don't see the compat string.h: they get mingw's macros instead
export ac_cv_func_strcasecmp=yes ac_cv_func_strncasecmp=yes
# old libtool (theora, kate) can't measure the command line limit here ("expr: non-integer argument"), then splits
# every link into one-object pieces
export lt_cv_sys_max_cmd_len=24576
# autoconf 2.72+ (ours regenerates the RECONF packages) adds -std=gnu23; C23 dropped K&R function definitions,
# which old generated parsers still use (12-01: goom's goomsl_yacc.c). clang's default (gnu17) instead
export ac_cv_prog_cc_c23=no
# x264's configure reads the endianness from an object with ${cross_prefix}strings
export STRINGS=F:/cr/rt24-cr/bin/llvm-strings.exe
# autopoint (zvbi's autoreconf) needs gettext's infrastructure archive; msys2 lacks gettext-devel, the
# archive comes from the gettext 0.26 source (tools/gettext-data/README.txt)
export gettext_datadir=/f/vlc-rt/tools/gettext-data
# the build machine's compiler for autotools packages that build and run helpers (gmp's table generators):
# x64 clang with x64 libraries (cross/buildcc.sh)
export CC_FOR_BUILD=/f/vlc-rt/cross/buildcc.sh
# meson's build machine compiler (fribidi's table generator), passed by our main.mak through its env -i:
# x64 clang, x64 libraries before the target's LIB
TL=F:/vlc-rt/tc/msvc/lib/x64
TS=F:/vlc-rt/tc/winsdk/Lib/10.0.19041.0
export VLCRT_CC_FOR_BUILD="F:/cr/rt24-cr/bin/clang.exe --config=F:/vlc-rt/cross/x64-host-clang.cfg -Xlinker /libpath:$TL -Xlinker /libpath:$TS/ucrt/x64 -Xlinker /libpath:$TS/um/x64"
# meson: windres as a real program (gen-meson-crossfile.py)
M=F:/vlc-rt/tc/msvc
S=F:/vlc-rt/tc/winsdk/Include/10.0.19041.0
case "$ARCH" in
  arm32) WRT="--target=arm --preprocessor-arg=--target=thumbv7a-pc-windows-msvc"
         ASMU="-U_MSC_VER -U_M_ARM -U_M_ARMT" ;;
  x86)   WRT="--target=i686 --preprocessor-arg=--target=i686-pc-windows-msvc"
         ASMU="" ;;
  x64)   WRT="--target=x86_64 --preprocessor-arg=--target=x86_64-pc-windows-msvc"
         ASMU="" ;;
esac
WRI="--preprocessor-arg=-I$M/include --preprocessor-arg=-I$S/ucrt --preprocessor-arg=-I$S/um --preprocessor-arg=-I$S/shared"
export VLCRT_MESON_WINDRES="F:/cr/rt24-cr/bin/llvm-windres.exe $WRT $WRI"
# python3 for bootstrap and gen-meson-crossfile.py (cross/bin/python3 = the Windows python, POSIX paths)
export PATH="/f/vlc-rt/cross/bin:$PATH"
mkdir -p "$C" "$LOGD" && cd "$C" || exit 1
if [ ! -f Makefile ]; then
  # --build: bootstrap would take it from $CC (our arm32 compiler) otherwise
  sh /f/vlc-rt/src/vlc-3.0.24/contrib/bootstrap --build=x86_64-pc-msys --host="$VLCRT_TRIPLE" --prefix="$P" \
    --disable-ffmpeg --disable-dav1d --disable-zlib --disable-postproc \
    --disable-qt --disable-qtsvg --disable-libplacebo --disable-crystalhd \
    --disable-d3d11 --disable-d3d9 --disable-dxva --disable-dxvahd --disable-mft10 \
    --disable-mingw11-fixes --disable-mingw12-fixes --disable-winpthreads --disable-wix --disable-wixlzx \
    --disable-net --disable-gnutls --disable-gcrypt --disable-gpg-error --disable-gmp --disable-nettle \
    > "$C/bootstrap.out" 2>&1 || { tail -20 "$C/bootstrap.out"; exit 1; }
fi
# pkg-config is the msys one: its search path must be /f/... (it splits at ':', F:/... breaks); only our prefix
PCD=/f/vlc-rt/prefix/$ARCH-dev/lib/pkgconfig
# libmodplug's rule forces -std=gnu++98, the SDK headers need C++11 (constexpr in winnt.h)
MK="make -j8 TARBALLS=/f/vlc-rt/dl/contrib CMAKE_GENERATOR=Ninja VLCRT=1 PKG_CONFIG_PATH=$PCD PKG_CONFIG_LIBDIR=$PCD"
MODPLUG="MODPLUG_CXXFLAGS=$CXXFLAGS -std=gnu++14"
# the CMake toolchain file from the contrib system, plus what our toolchain needs (appended once, later set() wins):
# - resources: llvm-rc (Ninja can't start the windres-*.sh wrapper; with llvm-windres CMake 3.31 still adds the
#   -MD -MF depfile flags of its llvm-rc path, which llvm-windres rejects)
# - .S files: CMake's ASM compiler is the bare clang.exe (the --config=... part of CMAKE_C_COMPILER is dropped),
#   so it assembled for x64 (12-01: mpg123's dct36_neon.S). arm32: without _MSC_VER/_M_ARM, the GNU-syntax branch
#   of the sources' asm macros (mpg123's mangle.h picks armasm's EXPORT on _M_ARM), like llvm-mingw
# - the static crt: CMake's default is /MD (-D_DLL, msvcrt.lib) for clang with an msvc target; 12-01 ogg, zlib,
#   png, taglib... were built that way. CMAKE_MSVC_RUNTIME_LIBRARY for projects with CMP0091 NEW, the per-config
#   flags (cache, set before CMake's defaults) for older projects. Debug too: CMake's compiler test (try_compile)
#   builds in Debug, with /MDd flags x86 then needs vcruntimed (__except_handler4_common; 12-01 x86 ogg)
# - pkg-config: the msys one by its windows path, our prefix in the /f/... form
$MK toolchain.cmake > /dev/null 2>&1 || { echo "toolchain.cmake failed"; exit 1; }
if ! grep -q "^# vlc-rt" toolchain.cmake; then
  cat >> toolchain.cmake <<EOF
# vlc-rt
set(CMAKE_RC_COMPILER F:/cr/rt24-cr/bin/llvm-rc.exe)
set(CMAKE_ASM_FLAGS_INIT "--config=F:/vlc-rt/cross/$ARCH-clang.cfg $ASMU")
set(CMAKE_MSVC_RUNTIME_LIBRARY MultiThreaded)
set(CMAKE_C_FLAGS_RELWITHDEBINFO "-O2 -g -DNDEBUG" CACHE STRING "vlc-rt: /MT")
set(CMAKE_CXX_FLAGS_RELWITHDEBINFO "-O2 -g -DNDEBUG" CACHE STRING "vlc-rt: /MT")
set(CMAKE_C_FLAGS_RELEASE "-O2 -DNDEBUG" CACHE STRING "vlc-rt: /MT")
set(CMAKE_CXX_FLAGS_RELEASE "-O2 -DNDEBUG" CACHE STRING "vlc-rt: /MT")
set(CMAKE_C_FLAGS_MINSIZEREL "-Os -DNDEBUG" CACHE STRING "vlc-rt: /MT")
set(CMAKE_CXX_FLAGS_MINSIZEREL "-Os -DNDEBUG" CACHE STRING "vlc-rt: /MT")
set(CMAKE_C_FLAGS_DEBUG "-O0 -g" CACHE STRING "vlc-rt: /MT")
set(CMAKE_CXX_FLAGS_DEBUG "-O0 -g" CACHE STRING "vlc-rt: /MT")
set(CMAKE_TRY_COMPILE_CONFIGURATION RelWithDebInfo)
set(PKG_CONFIG_EXECUTABLE F:/vlc-rt/tools/msys64/usr/bin/pkg-config.exe)
set(ENV{PKG_CONFIG_LIBDIR} $PCD)
set(ENV{PKG_CONFIG_PATH} "")
EOF
fi
if [ "${1:-}" = list ]; then $MK list; exit $?; fi
# libraries installed as libX.a (meson's static libraries: freetype, harfbuzz, fribidi; own makefiles: gsm, lua)
# or libX.lib (CMake's libxml2, old libtool's msvc branch: theora, kate): clang's -lX looks for X.lib. a copy
# after every package, so the next package's link finds it (12-01: fontconfig's tools, -lfreetype -lxml2)
fixlibs() {
  for a in "$P"/lib/lib*.a "$P"/lib/lib*.lib; do
    [ -f "$a" ] || continue
    n=$(basename "$a"); n=${n%.a}; n=${n%.lib}; n=${n#lib}
    [ -f "$P/lib/$n.lib" ] && [ ! "$a" -nt "$P/lib/$n.lib" ] && continue
    cp -p "$a" "$P/lib/$n.lib" && echo "copied $(basename "$a") to $n.lib"
  done
  # cmake projects that name the static library X_static on msvc (srt: srt_static.lib, its srt.pc says -lsrt)
  for a in "$P"/lib/*_static.lib; do
    [ -f "$a" ] || continue
    n=$(basename "$a" _static.lib)
    [ -f "$P/lib/$n.lib" ] && [ ! "$a" -nt "$P/lib/$n.lib" ] && continue
    cp -p "$a" "$P/lib/$n.lib" && echo "copied $(basename "$a") to $n.lib"
  done
  fixpc
  fixonce
}
# gettext built before winpthreads was in the prefix: its gnulib brings its own pthread_once (libgnu pthread-once.o,
# nothing in intl.lib calls it). libvlc.dll links winpthreads too (upnp, zvbi, aom...), and whichever archive comes
# first gets pulled -> duplicate pthread_once (12-02). rename gnulib's, then that member is never pulled
fixonce() {
  a="$P/lib/intl.lib"
  [ -f "$a" ] || return 0
  F:/cr/rt24-cr/bin/llvm-nm.exe --defined-only "$a" 2>/dev/null | grep -q " T _\{0,1\}pthread_once$" || return 0
  F:/cr/rt24-cr/bin/llvm-objcopy.exe --redefine-sym=pthread_once=vlcrt_gl_pthread_once \
    --redefine-sym=_pthread_once=_vlcrt_gl_pthread_once "$a" && echo "renamed gnulib's pthread_once in intl.lib"
}
# pkg-config Libs with a bare or full-path X.lib -> -lX: libtool puts a .lib argument into the plugin's archive as a
# member (12-02: srt.pc's "ws2_32.lib" -> llvm-ar "no such file"; libssh2.pc's F:/.../gcrypt.lib would nest gcrypt)
fixpc() {
  for f in "$P"/lib/pkgconfig/*.pc; do
    grep -qE '^Libs(\.private)?:.*[^ ]\.lib( |$)' "$f" || continue
    sed -i -E '/^Libs(\.private)?:/{:a;s,( )[^ ]*/([A-Za-z0-9_+-]+)\.lib( |$),\1-l\2\3,;ta;:b;s,( )([A-Za-z0-9_+-]+)\.lib( |$),\1-l\2\3,;tb}' "$f" &&
      echo "fixed .lib names in $(basename "$f")"
  done
}
fixlibs
fails=0
for p in "$@"; do
  if [ -e ".$p" ]; then echo "$p: already built" | tee -a "$LOGD/summary.txt"; continue; fi
  start=$(date +%s)
  case "$p" in
    # gnulib packages carry their own msvc replacement headers; our forced vlc-msvc.h, read before their config.h,
    # defeats them (12-01 iconv: gnulib's stdint.h came in without _GNU_SOURCE, no UINTPTR_WIDTH)
    # strcasecmp: what mingw's string.h does (_stricmp), with the "exists" answer so gnulib adds no copy of its own
    iconv|gettext) CPPFLAGS="-DPATH_MAX=260 -idirafter F:/vlc-rt/compat/include-gnulib -Dstrcasecmp=_stricmp -Dstrncasecmp=_strnicmp" $MK "$MODPLUG" ".$p" > "$LOGD/$p.log" 2>&1 ;;
    # gnutls the same, plus ASN1_STATIC: with _MSC_VER libtasn1.h makes its functions dllimport, but the bundled
    # minitasn1 is in gnutls.lib itself (12-02: 176 __imp_asn1_* undefined in the libvlc.dll link)
    gnutls) CPPFLAGS="-DPATH_MAX=260 -idirafter F:/vlc-rt/compat/include-gnulib -Dstrcasecmp=_stricmp -Dstrncasecmp=_strnicmp -DASN1_STATIC" $MK "$MODPLUG" ".$p" > "$LOGD/$p.log" 2>&1 ;;
    # libnfs tests WIN32 (gcc/mingw predefine it, clang in msvc mode does not); cmake reads CFLAGS
    nfs|vncclient) CFLAGS="$CFLAGS -DWIN32" $MK "$MODPLUG" ".$p" > "$LOGD/$p.log" 2>&1 ;;
    # pupnp defines a global gettimeofday for msvc (ThreadPool.c; mingw's libmingwex has one), and vlc's compat
    # has one too (the msvc crt has none): duplicate in libvlc.dll (12-02). renamed inside pupnp
    upnp) CFLAGS="$CFLAGS -Dgettimeofday=upnp_gettimeofday" $MK "$MODPLUG" ".$p" > "$LOGD/$p.log" 2>&1 ;;
    # libshout timing.c includes windows.h and then winsock2.h: with the full windows.h that is winsock.h twice
    shout) CPPFLAGS="$CPPFLAGS -DWIN32_LEAN_AND_MEAN" $MK "$MODPLUG" ".$p" > "$LOGD/$p.log" 2>&1 ;;
    *) $MK "$MODPLUG" ".$p" > "$LOGD/$p.log" 2>&1 ;;
  esac
  rc=$?
  secs=$(( $(date +%s) - start ))
  # (the count outside the pipeline: a pipeline runs in a subshell)
  [ $rc = 0 ] || fails=$((fails+1))
  if [ $rc = 0 ]; then echo "$p: ok (${secs}s)"; else echo "$p: FAILED rc=$rc (${secs}s, log $LOGD/$p.log)"; fi | tee -a "$LOGD/summary.txt"
  fixlibs >> "$LOGD/$p.log"
done
fixlibs
echo "done: $# packages, $fails failed"
exit $fails
