# how vlc media player rt is built

vlc 3.0.24 for arm32 windows (and x64, at the end) with llvm-rt 2.4, msvc 14.44 and the windows sdk 10.0.19041.
one libvlc.dll holds vlc, every plugin of the official windows build, the libraries, ffmpeg and qt, with the static
crt (/MT). vlc.exe is vlc's own small launcher.

the scripts carry the build server's paths: the work folder f:\vlc-rt, llvm-rt in f:\cr\rt24-cr, the qt rt sdk in
f:\qt-rt\sdk. change them in cross\env.sh, cross\*.cfg and the scripts for another machine.

## what you need
| what | where it was | for |
|---|---|---|
| llvm-rt 2.4 (clang, lld-link, llvm-ar, llvm-profdata) | f:\cr\rt24-cr | everything |
| msvc 14.44 (the last one with arm32 libraries) | tc\msvc (a junction) | headers, crt |
| windows sdk 10.0.19041 | tc\winsdk (a junction) | headers, import libraries |
| msys2 of its own: autoconf, automake, libtool, m4, pkgconf, make, patch, perl, gperf, bison, flex (scripts\msys2-setup.ps1) | tools\msys64 | vlc's configure and contrib system |
| meson 1.10 (tools\pyenv), cmake 3.31 + ninja (vs 2022 build tools), python 3 | | the libraries |
| nasm 2.15 (x86 and x64 only) | ffmpeg-rt\build\nasm | x264, x265, vpx, aom |
| vlc-3.0.24.tar.xz and the contrib tarballs, checked against vlc's sha512sums (scripts\fetch_contribs.py recon\downloads.tsv) | dl, dl\contrib | |
| ffmpeg-rt (github.com/hamed7ir/ffmpeg-rt) | ffmpeg-rt | ffmpeg 9 |
| the qt rt sdk (github.com/hamed7ir/qt-rt): static qtbase + qtsvg | f:\qt-rt\sdk\qt6-arm32-static | the qt interface |
| roslyn csc and .net framework 4 | | setup |

the arm32 target is thumbv7a-pc-windows-msvc with pe subsystem 6.02 (windows rt 8.1 and windows 10 arm32). check
every arm32 file against surface rt 8.1's dlls with qt rt's tools\check-pe.py:
`python -I check-pe.py <rt>\bin\llvm-readobj.exe <folder of rt 8.1 system32 dlls> <files...>`

## build
the shell steps run in the own msys2: `powershell -File scripts\run-msys.ps1 '<command>'`.

1. toolchain: cross\arm32-clang.cfg and cross\env.sh (include, lib, the tools). `sh /f/vlc-rt/cross/selftest.sh
   arm32` builds and checks a test program.
2. vlc's source: unpack the tarball to src\vlc-3.0.24 and apply patches\vlc (patches\README.md).
3. the libraries, with vlc's own contrib system and our rules from patch 0001:
   `sh /f/vlc-rt/scripts/vlc-contrib.sh arm32 <packages>`. the packages are the official build's
   (recon\contribs.tsv). one log per package in logs\contrib-arm32, they install to prefix\arm32-dev.
4. ffmpeg: ffmpeg-rt's scripts\configure-all.sh arm32 plain (or use, for pgo), run through scripts\ffrt-run.sh.
   then `python -I scripts\make_prefix.py arm32 plain <prefix>` puts it next to the libraries.
5. qt: `python -I scripts\gen_qt_flags.py arm32 qt6-arm32-static` asks the qt rt sdk's qmake and writes
   cross\qt\arm32.
6. vlc: `sh /f/vlc-rt/scripts/vlc-configure.sh arm32 dev`, `sh /f/vlc-rt/scripts/vlc-make.sh arm32 . -k`, then
   `sh /f/vlc-rt/scripts/vlc-link.sh arm32` (scripts\vlc-full.sh does all three). the link writes libvlc.dll and
   vlc.exe to build\arm32\link. scripts\vlc_static_table.py makes the table of the static plugins.
7. icons: `python -I branding\build-icons.py --arch arm32` makes branding\out\icons-arm32\VlcRT-icons.dll, the
   program and file icons in every rt colour.
8. the portable folder: `python -I -B scripts\make-package.py arm32 build\arm32\link <out>` adds the icons,
   lua, skins, locale, hrtfs and the licence.
9. setup: `powershell -File installer\build-installer.ps1 -Package <out> -Version 3.0.24 -Flavor arm32`.
   installer\Setup.cs is made from notepad++ rt's Setup.cs by installer\make-setup-cs.py.
   installer\setup-test.ps1 checks an install and uninstall.

## the release build: pgo + thinlto
1. counting builds: vlc with `sh /f/vlc-rt/scripts/vlc-instr.sh configure`, then make and link. ffmpeg with
   configure-all.sh arm32 instr. qt from qt rt's counting sdk.
2. the kit: kit-src\vlcpgo\assemble_pgo.py puts it together. run-pgo.cmd and run-pgo-ui.cmd run on the tablet
   (kit-src\vlcpgo\README.txt).
3. merge with weights (pgo\README.md).
4. one profile builds all three: ffmpeg with configure-all.sh arm32 use, qt as qt6-arm32-static-vlc (qt rt builds
   it from the same file), vlc with `sh /f/vlc-rt/scripts/vlc-pgo.sh configure`, then make and link.
   configure runs without -flto (autoconf's cross endianness test reads the object file), make adds -flto=thin.

## x64
the same steps with x64 for arm32 (`VLCRT_ARCH=x64` for vlc-instr.sh and vlc-pgo.sh): x86_64-pc-windows-msvc,
pe subsystem 6.02 (windows 8.1 and later), nasm for the x86 asm. the training runs on any x64 pc, for us the
build server:
1. ffmpeg's two kits with the counting ffmpeg.exe: kit-src\vlcpgo\run-ffpgo-x64-server.cmd.
2. the vlc kit and the interface tour: kit-src\vlcpgo\run-vlcpgo-x64-server.cmd (real video windows, no sound
   needed). both pinned to 8 cores: `start /b /wait /affinity FF cmd /c <script>`.
3. `python -I -B scripts\pgo-weights.py <vlc kit> <ffmpeg kits> <qt rt> <out>` merges the three.
traps (docs\TOOLCHAIN-NOTES.md): msvc's own older clang_rt.profile in its lib\x64 must not come first on a
counting link; ffmpeg's x86 inline asm labels and vlc's yadif constants under thinlto.

## what's different from a mingw build
- every library gets compat\include and a forced compat\include\vlc-msvc.h: ssize_t, off_t, pid_t, mode_t and the
  posix bits msvc doesn't have, the same in every library's api.
- the static crt is in libvlc.dll and in vlc.exe, so each has its own environment. patch 0003 gives libvlc.dll the
  language from windows.
- one /MT dll with 345 plugins: as separate dlls every plugin would get its own crt. the core's files and FILE
  streams aren't valid in another crt, and rt 8.1 and 15035 have 128 fls slots per process, two per static crt.
- docs\TOOLCHAIN-NOTES.md has the traps we hit (cmake's /MD default, cmake asm losing --config, meson's env -i,
  autoconf's -std=gnu23 and more).
