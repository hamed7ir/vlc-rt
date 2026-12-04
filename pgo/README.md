# pgo

the arm32 and x64 releases are pgo + thinlto: vlc, ffmpeg and qt, all from one profile per cpu.

## the profile
profiles/vlc-rt-3.0.24-arm32-profile.7z holds vlcall-arm32-20261203.profdata (26.9 mb, sha256
aeb9dad52c86a6de0ab5938dc54c04149394f584fdef508ce444bcd571fbfbc5) and its summary.

it's three runs on a surface 2 merged with weights, so no part takes over:
- 29 x the vlc pgo kit (kit-src/vlcpgo): about 40 minutes of clips and ffmpeg's test samples with picture and
  sound, subtitles, the encoders, the filters, an https stream, then a tour through the qt and skins interfaces.
- 1 x the ffmpeg kits' profile (kit-src/ffpgo and ffpgo-hevc: ffmpeg on its own, decoding, plus the hevc top-up
  run).
- 3 x qt rt's profile of the qt widgets.

```
llvm-profdata merge -o vlcall-arm32-20261203.profdata ^
  -weighted-input=29,vlckit-arm32-20261203.profdata ^
  -weighted-input=1,ffall-arm32-20261202-hevc.profdata ^
  -weighted-input=3,qtrt-arm32-1128-s2.profdata
```

the weights make the kit's ffmpeg counts as big as the ffmpeg kit's, and qt rt's as big as the tour's qt counts.
then it's about 57% ffmpeg, 40% vlc, 3% qt.

## x64
profiles/vlc-rt-3.0.24-x64-profile.7z holds vlcall-x64-20261203.profdata (26.6 mb, sha256
c7935900c8f31e7d1b3692e6c4805a12e8255bd5257829dfbb734834e2049499), made the same way on an x64 pc (our build
server):
- the vlc kit with real video (direct3d 11 on warp) and the sound into nowhere (kit-src/vlcpgo/run-pgo.cmd with
  KIT_SERVER=1), then the interface tour through ui automation (kit-src/vlcpgo/ui-tour-server.ps1: the rt look,
  vlc classic, skins2).
- the two ffmpeg kits with the x64 counting ffmpeg.exe.
- qt rt's x64 profile.

scripts/pgo-weights.py works out the weights by the same rule as arm32 (it gives arm32's 29/1/3 on the arm32
files): 9 x the vlc kit, 1 x the ffmpeg kits, 7 x qt rt. then it's about 86% ffmpeg, 5% vlc, 9% qt: the server has
no hardware decoding and its gpu does vlc's conversions, so ffmpeg does most of the work.

## why one profile
in one thinlto link every bitcode module carries the profile summary it was built with. two different profiles
can't link ("linking module flags 'ProfileSummary': IDs have conflicting values"). so ffmpeg (ffmpeg-rt's
configure-all.sh arm32 use), qt (the qt rt sdk qt6-arm32-static-vlc, built by qt rt from this file) and vlc
(scripts/vlc-pgo.sh) all use the same file.

static functions are named by their source path in a profile: vlc's by the absolute path (f:/vlc-rt/src/...), so
a build that should match the profile needs the same source folder.
