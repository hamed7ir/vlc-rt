# vlc rt: toolchain notes

what the vlc port hit in our toolchain (llvm rt2.4: F:\cr\rt24-cr, clang + lld-link + llvm tools). newest first.

## 2026-12-01 (evening): the contribs (kit 4)

no new rt2.4 bug. 47 libraries built with clang + lld-link, msvc abi, through vlc's own contrib system. what bit
us were the build systems around the compiler:

- cmake, clang with an msvc target: the default crt is /MD (-D_DLL, msvcrt.lib). 12 libraries came out wanting
  the dll crt before we noticed (__imp_malloc in ogg.lib). fix: CMAKE_MSVC_RUNTIME_LIBRARY=MultiThreaded plus
  the per-config flags as cache values for old projects (policy CMP0091 unset).
- cmake: CMAKE_C_COMPILER "clang.exe --config=x.cfg" works for c, but the asm compiler is the bare clang.exe:
  .S files got assembled for x64. fix: CMAKE_ASM_FLAGS_INIT with the --config.
- cmake 3.31: with clang's msvc mode it adds llvm-rc's depfile flags (-MD -MF) even when the rc compiler is
  windres; llvm-windres rejects them. fix: llvm-rc as the rc compiler.
- meson: the cross file wants compilers as arrays; vlc's makefile starts meson with env -i, so INCLUDE and LIB
  (our msvc + sdk paths) were gone and every header check said no; b_vscrt defaults to /MD too.
- autoconf 2.72+ adds -std=gnu23; c23 has no k&r function definitions (old bison output). ac_cv_prog_cc_c23=no.
- old libtool (1.5/2.2) with a non-gnu linker archives with "lib -OUT:"; llvm-lib reads that.
- asm in sources: on _M_ARM they pick armasm syntax (EXPORT); clang's assembler wants the gnu branch:
  -U_MSC_VER -U_M_ARM -U_M_ARMT for .S files, like llvm-mingw.

## 2026-12-02: the qt interface

### new, clang (x86 only, wrong code): lambda invokers in a precompiled header get the wrong calling convention

- found by vlc's interface on the server: QIcon::fromTheme crashed at start (0xC0000005). a 30-line app built only
  with the qt rt x86 sdk's own qmake + nmake crashed the same way. the qt rt session found the cause:
  a lambda converted to a function pointer, instantiated inside a pch, gets its static invoker emitted with
  x86_vectorcallcc under the cdecl name. callers push the arguments (cdecl), the invoker reads them from registers.
  in qt: QVariant's destructor calls QMetaTypeForType<QString>'s dtor invoker; the copy the linker kept came from the
  qwindows plugin's pch-built unity object, so it read "addr" from edx = the interface pointer (0x00040001 =
  revision 1 | alignment 4).
- repro (12 lines): F:\qt-rt\clang-x86-pch-lambda-repro (the qt rt session's).
- only x86 has more than one convention for pointer arguments: arm32 is all aapcs (the arm32 sdk's invoker is
  arm_aapcs_vfpcc, the same code with and without pch), x64 has one convention too.
- workaround: no pch for x86 builds (qt rt rebuilt its x86 sdk with BUILD_WITH_PCH=OFF). vlc's autotools build has
  no pch, so vlc's own code is not exposed.
- worth a look in the toolchain: a pch path that picks the wrong default convention for lambda static invokers.
- 12-02, from the rt22 server handoff session: root cause found and fixed in rt25 (patch 0037 = 9be67bfd2, not in
  a release yet; upstream pr llvm/llvm-project#247895). in c++20 mode the pch reader merges declarations, and the
  lambda's per-convention __invoke functions all used the call operator's type as written, so they merged into one.
  correction to the lines above: x64 is affected too (the optimizer deletes calls through such a pointer as
  undefined behaviour; in the repro call() became one nop). only c++20 and later pch builds hit it. arm32 is safe.
  until rt2.5: no pch for x86 and x64 c++20 builds.
- the lld /def export quirk below is confirmed from lld's code; rt22 asks him about a fix for rt2.5.

### the two-profile thinlto wall (not a bug, a rule)

- two pgo builds made with different .profdata files can't share one thinlto link: importing across them fails with
  "linking module flags 'ProfileSummary': IDs have conflicting values" (qt rt's pgo qt + our pgo ffmpeg, 12-02).
  one profile file for everything fixes it (PLAN.md 4c); until then ffmpeg is pgo without thinlto.

## 2026-11-30: vlc 3.0.24 built for arm32 and x86

no new rt2.4 bug in the arm32 build. about 2,500 c and c++ files compiled without a compiler crash or a wrong-code
sign so far, the neon .S files assembled as thumb-2, and lld linked libvlc.dll (17.9 mb, 281 modules) in one go.
the device test (kit 1) is still to come, so "no wrong code" is not proven yet.

### new, lld-link (upstream behaviour too, low priority)

- an export in a .def can bind to the wrong symbol. lld resolves /def exports before the default libraries
  (/defaultlib from the objects) are loaded. if the plain c name is not in the symbol table yet, lld's
  mangleMaybe/findMangle takes a "similar" c++ symbol from an archive that is already loaded and makes the export
  a weak alias to it. seen on x86: exporting the ucrt (`_wopen`, `_wsopen`, `_set_invalid_parameter_handler`) from a
  /MT dll picked the c++ overloads in libcmt.lib's `almap\*_32.obj` (`?_wopen@@YAHPBGHH@Z`), whose objects then
  need symbols nobody has: link fails with undefined c++ overloads.
  repro: F:\vlc-rt\tmp\crtshare (build.sh, the host.dll line without `-Xlinker libucrt.lib`).
  workaround: name libucrt.lib and libvcruntime.lib on the link line yourself.
  where it matters: only the shelved "plugin dlls share libvlc.dll's crt" idea; vlc rt does not use it now.

- llvm-lib has no /extract. use `llvm-ar x --output=<dir> <lib> <member path>` instead.

### known, worked around again here

- lld-link writes subsystem version 6.00 by default, also for arm. windows rt needs 6.02 (link.exe's arm default).
  every exe and dll: `-Xlinker -subsystem:windows,6.02` (or console). check-pe catches a miss.
- rt2.4 strlen/wcslen loop idiom in catch funclets (trap 0x80000003): `-mllvm -disable-loop-idiom-strlen` and
  `-disable-loop-idiom-wcslen` are in cross\arm32-clang.cfg and x86-clang.cfg.

### watch

- lld range-extension thunks: none yet. libvlc.dll's .text is 13.1 mb, under thumb-2's 16 mb branch range. with qt
  and all contribs it will grow past 16 mb. then lld adds thunks, and if its margin goes over 1 mb, msvc's
  `__rt_sdiv` (libcmt divide.obj, keeps signs in r12) breaks: the venetium bug. check every arm32 link with
  `-Xlinker -verbose` for "Added N thunks with margin M": M must stay under 1 mb, or we need the __rt_* shim.

### not toolchain bugs (they look like ones)

- clang's -MD dependency files have windows paths (F:\vlc-rt\...). msys make reads "F:" as a target, so automake
  falls back to no header tracking at all. we force depmode gcc3 and rewrite the files (scripts\deps-fix.sh).
- `clang -v` ends with "Configuration file: ...cfg" when --config is used. vlc's configure takes that last line as
  the compiler name.
- `-Wl,a,b` splits at every comma (gcc behaviour): use -Xlinker for "-subsystem:windows,6.02".
- the ucrt ends the process (0xC0000409) on a bad crt argument, where mingw's msvcrt.dll returns EINVAL. that is
  the c runtime, not the compiler: compat\src\vlcrt-init.c installs a handler that returns.
- 12-02 contribs: clang in msvc mode predefines only _WIN32, not WIN32 (gcc/mingw and cmake's msvc flags define
  both). but the sdk's minwindef.h defines WIN32 itself, so after <windows.h> a library's "#ifdef WIN32" flips to
  its msvc branch (libshout wanted its old os.h). libraries that test WIN32 before any windows header (libnfs,
  libvncserver) need -DWIN32.
- 12-02, kit 5 on the tablet: "--language de" stayed english. not the compiler: vlc.exe and libvlc.dll each link a
  static crt, so each has its own copy of the environment. winvlc.c's putenv("LANG=de") reaches vlc.exe's copy and
  the process environment, never libvlc.dll's, which libintl reads (msvcrt.dll builds share one copy). fix in
  src/libvlc.c: copy LANG/LANGUAGE/LC_ALL/LC_MESSAGES from the process environment before vlc_bindtextdomain.
  proven with a two-crt exe+dll test on x86 (scratchpad envtest). any setting passed through the environment
  between the two images has the same trap.
- cmake reads CFLAGS and CXXFLAGS but never CPPFLAGS: cmake builds in a contrib run don't see compat\include or
  the forced vlc-msvc.h. public headers they include must stand on their own (gnutls.h ssize_t, 12-02).

### x64 (12-03, not toolchain bugs either)

- gnu ld's `--image-base,0x140000000`: lld-link ignores the switch and reads the address as an input file, so the
  link fails ("could not open 0x140000000"). vlc's configure adds it for every x86_64 mingw build, and then every
  link test fails and config.h says getpid, lldiv, nanf are missing. x264's configure does the same. both are left
  out for vlc rt. lld-link takes a 64-bit image base and high-entropy aslr by itself.
- vlc configures maintainer mode on. after the configure.ac edit above, make reran aclocal, autoconf and automake
  in the source tree and rewrote every Makefile.in with our autotools. vlc-configure.sh passes
  --disable-maintainer-mode now.
- libvpx's configure adds yasm's `-g cv8` with --enable-debug. nasm takes cv8 for a second input file.
- 64-bit windows has a 64-bit pid_t in mingw-w64, and winpthreads checks it. our compat sys/types.h had int.
  gcrypt.h (without __GNUC__) and libvncserver's rfbconfig.h typedef their own pid_t and ssize_t: they get the
  same guard and width now.
- msvc 14.44's lib\x64 and lib\x86 carry their own clang_rt.profile-x86_64.lib / -i386.lib, from vs's clang 19.
  its __llvm_profile_data has the older layout (no field before the function pointer). when a link finds it first,
  the runtime takes the function pointer for the value-profile array, and the counting ffmpeg.exe crashed on its
  first indirect call. rt2.4's lib\windows has to come first on the link (ffmpeg-rt configure-all.sh does it now;
  vlc-link.sh had -L first already).
- x64 thinlto ffmpeg: libavcodec/x86/mlpdsp_init.c defines its jump labels (ff_mlp_firorder_*) inside a
  function's inline asm. the bitcode symbol table can't see them, so the thinlto link says "undefined symbol"
  (llvm issue 76046). ffmpeg's own --enable-lto turns inline_asm_nonlocal_labels and inline_asm_direct_symbol_refs
  off on windows clang; we pass -flto=thin ourselves, so configure-all.sh turns them off for x86/x64 use builds.
- x64 thinlto vlc: the yadif deinterlacer's sse asm names its constants pb_1/pw_1 directly on x86-64
  ("pw_1(%rip)"). yadif.h marks them used only for __GNUC__, which clang in msvc mode doesn't define, so the
  thinlto link dropped them ("undefined symbol: pw_1"). yadif.h now marks them for clang too (patch 0002).
