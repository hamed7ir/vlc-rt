# vlc rt: the plan

vlc 3.0.24 for the 32-bit arm tablets: surface rt (tegra 3, windows rt 8.1) and surface 2 (tegra 4, windows 10 arm32
15035). every plugin that can work there, and the qt 6 interface. built with our toolchain: llvm rt2.4
(F:\cr\rt24-cr, clang + lld-link, msvc abi), msvc 14.44 arm libraries, windows sdk 10.0.19041, and the qt rt widgets
sdk (F:\qt-rt\sdk\qt6-arm32-static).

written 2026-11-30 from the 3.0.24 sources on the github mirror. nothing is downloaded or built yet.
the recon files are in F:\vlc-rt\recon (plugins-class.tsv, contribs.tsv, downloads.tsv, configure-map.tsv).

## 1. what vlc 3.0.24 has

- tag 3.0.24, 2026-09-22. tarball vlc-3.0.24.tar.xz, 27.6 mb, sha256 e7cab503d1d7d5849b89d2cf0e1ee60d0ef6d012407791b644b9cfc0cc225fdf.
- ffmpeg 8.1.2 (vlc pins git release/8.1 71fb6132). qt 6 interface through modules/gui/qt/qt6.pro. vlc's own windows
  contrib still builds qt 5.6.3; we use our qt 6.12.1.
- 498 plugin names in modules/**/Makefile.am. first pass for windows rt (recon/plugins-class.tsv):
  - 278 need no library: demuxers, packetizers, filters, direct3d9/direct3d11 video out, mmdevice/wasapi/directsound/
    waveout audio, stream out, http, smb (windows' own), and so on.
  - 87 need a library from vlc's contribs.
  - 12 are windows modules that can't work on rt: dshow, bda/dtv (no directshow: rt has no quartz.dll),
    gl/glwin32/wgl/glspectrum/projectm/glinterop_dxva2 (rt has no opengl32.dll), sapi (no sapi.dll), crystalhd,
    qsv, amf (x86 hardware).
  - 121 are for other systems (linux, macos, android, os/2, x11, wayland, raspberry pi).
- vlc's contrib system picks 95 packages for armv7-w64-mingw32 (`make list`, recon/contribs.tsv). we don't need 14 of
  them: qt + qtsvg (we have qt rt), wix (msi, and rt refuses msi), the mingw header packages, crystalhd.

## 2. the c runtime (decide first)

vlc's core and its plugins hand each other heap memory, file descriptors and FILE streams. example: access/file.c gets
an fd from the core's vlc_open() and then calls lseek() on it itself. so all of vlc needs one c runtime.

### a. one /MT image (my pick)

- libvlc.dll holds everything: libvlccore, libvlc, all modules, the qt interface and every library, all /MT.
  vlc.exe is vlc's own small launcher (bin/winvlc.c) and only uses the libvlc api.
- why a dll and not one exe: vlc's windows core does its setup in DllMain (src/win32/thread.c: process init, and
  freeing thread-locals when a thread ends). in a dll that code stays as it is.
- vlc already has static modules: --disable-shared builds every module with -DMODULE_NAME=<name>, and the core reads a
  vlc_static_modules[] table (src/modules/bank.c). vlc's ios and android builds work this way. we write the table at
  link time.
- fits the qt rt sdk as it is (static, /MT). the dll imports only windows dlls: no ucrt or vcruntime on rt 8.1.
- no fls trouble: two crts in the process (exe + dll) = 4 of the 128 fls slots.
- no plugin cache to build, quick start on tegra 3.
- other apps can use libvlc.dll (the libvlc api) without a plugins folder.
- later: thinlto + pgo of the one dll, like qt rt and notepad++ rt.
- work it costs: duplicate symbols between modules that share a source file (example: codec/avcodec/chroma.c is in
  the avcodec module and the swscale module) and between libraries. small patches, one by one.
- you can't drop extra plugin dlls in. lua scripts, lua extensions and skins still work.
- size: one dll, about 60-100 mb (my estimate), mapped on demand.

### b. shared crt (/MD)

- the usual vlc layout: libvlc.dll, libvlccore.dll and about 340 plugin dlls.
- needs a /MD qt sdk: a new build by the qt rt session.
- windows 10 15035 has the ucrt, but no arm32 vcruntime140.dll: app-local copy (vs onecore\arm has one).
- rt 8.1 has no ucrt. the sdk has an app-local arm32 ucrt (Redist\10.0.19041.0\ucrt\DLLs\arm: ucrtbase.dll, 26
  api-ms-win-core forwarders, 15 api-ms-win-crt forwarders). check-pe: ucrtbase.dll imports 25 api sets that rt
  8.1's system32 doesn't have, so it depends on those forwarders. nobody has run that on rt 8.1 yet: one device test
  first.
- first start without a plugin cache loads every plugin dll (slow on tegra 3). vlc-cache-gen at install fixes that.
- plus: plugin dlls can be added or replaced one by one.

### c. /MT plugin dlls: no

every dll gets its own crt. fds and FILE streams from the core are not valid inside the plugin, and the 128 fls slots
(2 per /MT dll) run out after about 60 plugins.

### d. which plugins we ship (your call, 11-30)

- the same set official vlc 3.0.24 for windows ships, built into libvlc.dll (pick a). no extra plugins repo, no
  plugin manager: you dropped that plan.
- the official list comes from the file list of vlc-3.0.24-win32.zip (read with one range request, not the whole
  81 mb zip): 360 plugin dlls, recon/official-plugins.tsv. against our recon: 270 need no library, 71 need a contrib,
  8 are x86-only or off for now (mmx/sse2 chroma: on arm the neon ones do that job; lua and skins2: we turn them on
  later), 11 can't work on rt (dshow, dtv, the opengl ones, sapi, crystalhd, qsv).
- the official zip also carries the lua scripts (youtube and other playlist parsers, the web interface), skins,
  about 100 translations and the hrtf file for spatialaudio. we ship those too, so lua, skins2 and nls come back on.
- side note from the same day: a plugin dll can share libvlc.dll's crt (libvlc.dll exports its static crt, the
  plugin imports it). a toy test passed on x86 (files, FILE*, errno, malloc/free, c++ exceptions). not used now,
  the notes are in RESUME.md if we ever need plugin dlls.

## 3. how vlc gets built with our toolchain

vlc builds with autotools (configure, Makefile.am, libtool) and its contrib makefiles. both are made for mingw. we keep
vlc's own build and give it our compiler:

- autotools parts (vlc itself, about 40 contribs): rt2.4 `clang.exe --target=thumbv7a-pc-windows-msvc`. same
  compiler and same abi as clang-cl, but with gcc-style options, so configure and libtool understand it. it links with
  lld-link. msvc and sdk paths come from INCLUDE and LIB.
- cmake and meson contribs (about 40): clang-cl with a toolchain file and a cross file, like qt rt and kodi rt.
- ffmpeg: kodi rt's ffmpeg 9.0.2 instead of vlc's 8.1.2 (see 4a).
- the qt interface: flags from the qt rt sdk's qmake (vlc's configure runs qmake on qt6.pro). our own lto cache
  folder (QTRT_LTO_CACHE), never F:\qt-rt\ltocache.
- every compile: /MT, `-mllvm -disable-loop-idiom-strlen -mllvm -disable-loop-idiom-wcslen` (the rt2.4 trap),
  _WIN32_WINNT 0x0603 (rt 8.1). every link: subsystem version 6.02.
- a small msvc compat folder: unistd.h, dirent.h (vlc's win32 code uses mingw's _wopendir), sys/time.h, ssize_t,
  64-bit off_t with _lseeki64, and so on. about 20 core files a windows build compiles include unistd.h, and the
  public header vlc_fs.h includes dirent.h.
- vlc patches i expect: configure.ac (mingw linker flags, msvc libs, qmake's msvc makefiles, static module table),
  compat bits vlc_fixups.h doesn't cover, win32 code that expects mingw, duplicate symbols. the arm neon .S files
  already know _WIN32 (modules/arm_neon/asm.S); they must assemble as thumb-2 with clang (to check).
- build tools in an own msys2 (F:\vlc-rt\tools\msys64, from the base installer already in F:\dl), so the shared
  D:\MSYS2 stays as it is.
- an x86 build of the same thing (same toolchain, the qt rt x86 test sdk) for tests on the server.
- every arm32 binary through D:\repo\qt-rt\tools\check-pe.py against the rt 8.1 dlls.

## 4. libraries (contribs)

versions and patches as vlc 3.0.24 pins them (contrib/src/<pkg>).

- tier 1, first playback: ffmpeg 9.0.2 from kodi rt (4a), zlib, dav1d.
- tier 2, plain libraries (most build with msvc as they are): a52, dca, faad2, flac, ogg, vorbis, theora, opus, speex,
  speexdsp, mpg123, mad, twolame, libmpeg2, modplug, gme, mpcdec, sidplay2, samplerate, spatialaudio + mysofa, png,
  jpeg, libxml2, taglib, ebml, matroska, dvbpsi, kate, aribb24, aribb25, lua + luac, freetype2, fribidi, harfbuzz,
  libass, iconv, gettext, dvdread, dvdnav, dvdcss, bluray, libarchive, chromaprint, goom, caca, cddb, regex, lame,
  postproc, fluidlite, utfcpp, zvbi, aom, vpx, x264, x265, SDL3 + SDL_image.
- tier 3, network: live555 (rtsp), upnp, microdns, nfs, ssh2 (sftp), srt, librist, shout, vncclient, protobuf
  (chromecast).
- tier 4, crypto: gpg-error, gcrypt, gmp, nettle, gnutls. gnu code that expects mingw, the hardest part. used by
  https/tls, chromecast, hls aes decryption, sftp and the update check. another way for later: a schannel tls module
  and windows' bcrypt instead of gcrypt (qt rt uses schannel for tls on 8.1 too). your call when we get there.
- not useful on rt: libplacebo (opengl), projectM.

reuse: the kodi rt recipes (libass, freetype, harfbuzz, fribidi, iconv, taglib, dvdread, dvdnav, dav1d, zlib). read
only: own builds here.

### 4a. ffmpeg: kodi rt's 9.0.2, not vlc's 8.1.2 (your idea, 11-30)

what kodi rt has (F:\kodi-rt\prefix\arm32-ffpgo, built 11-13 by scripts\s7-ffmpeg-pgo.sh):
- ffmpeg 9.0.2, static, /MT (libcmt), gpl. avcodec 63, avformat, avutil 61, swscale, swresample, avfilter and
  libpostproc 59 (kodi's patch brings postproc back).
- the c code is thinlto bitcode from the same rt2.4 (f6e5f8e0) with kodi's tablet profile (kodi-20261113.profdata)
  in it. the neon .S code is native. so it links into our one dll as it is, and the pgo stays.
- the neon 10-bit hevc patch is in it (hevcdsp_mc10_neon.o): the smooth 10-bit hevc you saw in kodi.
- d3d11va is on, and it decodes on the tablets: kodi played 720p and 1080p h.264 with d3d11 dxva on the surface rt
  (kodi rt stage 5 report). zlib and libdav1d are in.

does vlc 3.0.24 work with ffmpeg 9? i checked vlc's ffmpeg code (avcodec, avformat, swscale, avparser, postproc,
avio modules) against the 9.0.2 headers: every ffmpeg name or field that 9.0 no longer has sits behind a version
check that already picks the new api (for example interlaced_frame, ticks_per_frame, the old channel layout api).
av_init_packet() is still there until avcodec 64. so i expect no or only small patches. the real compile tells.

what kodi's build leaves out, for vlc:
- dxva2 (d3d9 decoding) is off. vlc's dxva2 module can't work with it. d3d11va is the path kodi proved anyway.
- only kodi's encoders (ac3, eac3, aac, wmav2, png, mjpeg) and muxers (spdif, adts, asf, ipod). vlc's convert/stream
  then has no mkv/webm output and no mpeg-4/mpeg-2 encoders from ffmpeg. plain playback doesn't need them.
- kodi's profile has no software h.264 (kodi used dxva for h.264 in that run).

so:
- not needed any more: ffmpeg 8.1.2, libgsm, openjpeg (ffmpeg has its own gsm and jpeg2000 decoders) and the
  libpostproc snapshot.

### 4b. done 11-30: our own ffmpeg for vlc (your call: "proper ffmpeg with pgo for all encoder/decoders")

- source: ffmpeg 9.0.2 with ffmpeg-rt's patches (kodi 001-008, the neon 10-bit hevc patch) plus a new one: 0002
  makes the vp9 decoder honour skip-loop-filter (h.264 and hevc already do). our clone: F:\vlc-rt\ffmpeg-rt,
  scripts\configure-all.sh.
- build: static, gpl (not version3), everything on (509 decoders, 174 encoders, 359 demuxers, 183 muxers, 475
  filters), d3d11va + dxva2, network, postproc, libdav1d, zlib. so none of kodi's gaps above.
- pgo: one tablet run of the kit (surface 2, 23 min, 2449 commands: every encoder, 470 ffmpeg test samples, the
  clips, hardware decoding, conversions, filters) -> F:\vlc-rt\pgo\ffall-arm32-20261201-s2.profdata.
- vlc links dist\all-arm32-use (thinlto bitcode with the profile in it). vlc's final link gets /mllvm:-pgso=false.
- measured on the surface 2 (fps, all cores): h.264 1080p 91 (plain build 84, released ffmpeg-rt 78); vp9 1080p60
  61 (71 with skip-loop-filter nokey); vp9 720p60 131. h.264 also decodes in hardware there (d3d11va and dxva2,
  ~135 fps at 1080p); hevc and vp9 don't (software).
- threading: frame threading (ffmpeg's default) stays. tile threading helps vp9 720p (+14%) but not 1080p (+1%),
  and files without tiles or slices fall to one core (-59%).

### 4c. the whole of vlc with one profile (your plan, 12-02)

- why: two pgo builds made with different profiles can't share one thinlto link. qt rt's pgo qt and our pgo ffmpeg
  hit it on 12-02 ("linking module flags 'ProfileSummary': IDs have conflicting values"). a profile summary is
  the same in every module built from the same .profdata file, so one file for everything fixes it.
- until then: ffmpeg pgo without thinlto (plain objects, your 12-01 hevc profile), next to qt rt's pgo bitcode.
- the kit: one libvlc.dll where everything counts: vlc built with -fprofile-generate, ffmpeg's counting build,
  qt rt's counting sdk (qt6-arm32-static-instr), later the contribs too. one script plays a wide set through
  vlc.exe: the official plugins' formats (video and audio codecs, containers, subtitles, filters, visualizations,
  stream output) and the qt interface (main window, playlist, dialogs through vlc's hotkeys), like the ffmpeg kit.
- the profile: that run merged with the ffmpeg all-codec run (+ the hevc run) and qt rt's qt profile, so the qt
  tour, the widgets gallery and ffmpeg's encoders keep their counts. one .profdata.
- the builds: ffmpeg, qt (qt rt's pgo build with that file: we ask the qt rt session), the contribs and vlc, all
  thinlto + pgo with the same file, then one thinlto link of libvlc.dll.

## 5. steps and cost

days = working days of this session. the server builds at -j8.

1. toolchain bring-up: wrappers, compat folder, cmake and meson files, own msys2, arm32 and x86. 1-2 days.
2. zlib + dav1d (done in the ffmpeg-rt clone) and our ffmpeg (done, 4b).
3. vlc core and the ~278 modules that need no library: configure patches, compat, compile fixes. 3-5 days.
4. the qt interface on the qt rt sdk. 1-2 days.
5. the one-dll link, vlc.exe, the static module table. x86 smoke test on the server: play a file with dummy output,
   qt starts. 1-2 days.
6. device kit 1 in C:\handoff: vlc, sample clips, run scripts, logs, crash dumps. your tablets, then fixes and kit 2.
   2-4 days, depends on the device rounds.
7. the plugin list: what works on the tablets and what doesn't.

stage 1 is about 2-3 weeks. stage 2: tier 2 about 1 week, tier 3 about 1 week, tier 4 1-2 weeks (3-4 days the
schannel/bcrypt way). then pgo + thinlto (one profiling run on a tablet), installer, translations, release.

## 6. device notes

- video out: direct3d11 (vlc 3.0.24 compiles its shaders for feature level 9_1, d3d11_shaders.c, as its old winrt app
  needed on the surface rt) and direct3d9. both tegras are fl 9_1, ps 2.0. d3dcompiler_47.dll is on rt 8.1.
- hardware decode: dxva2 (d3d9) is the hope: chromium's dxva h.264 path works on tegra 4 (venetium). d3d11va on fl
  9_1 is unknown. vlc's mft module (media foundation) could use rt's msmpeg2vdec.
- software decode on tegra 3 (4x cortex-a9) gets slow above 480p-720p h.264. tegra 4 is about 2x faster.
- audio: mmdevice/wasapi (default), directsound, waveout. their dlls are all on rt 8.1.

## 7. downloads (one set)

every file, size and vlc's sha512: recon/downloads.tsv.

1. vlc 3.0.24 source: https://download.videolan.org/pub/videolan/vlc/3.0.24/vlc-3.0.24.tar.xz (27.6 mb).
2. contrib sources, the versions vlc pins, each checked against vlc's SHA512SUMS:
   - 61 files from vlc's mirror http://downloads.videolan.org/pub/contrib (117 mb; ffmpeg 8.1.2, libgsm, openjpeg
     and zlib are out: our ffmpeg build brings zlib 1.3.2 and dav1d 1.5.3, 4b).
   - libmysofa 1.2.1 from the same mirror: 200 mb, mostly test data. only spatialaudio's hrtf needs it. can wait.
   - 12 from upstream (vlc's own urls): libaom 3.15.0 (storage.googleapis.com), libbluray 1.4.1
     (downloads.videolan.org), libarchive 3.8.9, microdns 0.2.0, SDL3 3.4.10, SDL3_image 3.4.4, srt 1.5.6,
     pupnp 1.14.31, zvbi 0.2.45, game-music-emu 0.6.5 (github), mingw-w64 14.0.0 (sourceforge: winpthreads source
     and the dxva/d3d headers vlc's patches use), librist 0.2.20 (code.videolan.org; may block bots, then a mirror).
     about 56 mb.
   - 2 git snapshots vlc pins: x264 e067ab0b (code.videolan.org git, or a github mirror) and FluidLite b0f187b4
     (github). about 2 mb.
   - ffmpeg 9.0.2 itself is done (4b): no download.
3. build tools: msys2 packages into the own msys2: autoconf, automake, libtool, m4, pkgconf, make, patch, perl,
   gperf, bison, flex, plus the update of the 2026-09-27 base. about 60-100 mb from repo.msys2.org.
4. meson 1.10.0 (vlc's version) from pypi into F:\vlc-rt\tools\pyenv.
5. no test media: the cc-by clips already on the server (sintel trailer, big buck bunny vp9 480p/720p/1080p, opus,
   mp3) and the ffmpeg test samples from the pgo kit.

about 270 mb, or 470 mb with libmysofa.
