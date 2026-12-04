# vlc media player rt

![vlc media player rt 3.0.24](branding/poster-3.0.24.png)

vlc media player for arm32 windows: surface rt and surface 2 on windows rt 8.1, and surface 2 on windows 10 arm32
(15035). and for x64 windows 8.1 and later, for pcs that want the rt look. it's an unofficial port of videolan's
vlc, they don't make or support it. upstream ships x86, x64 and arm64 only.

## what is in it
- vlc 3.0.24, built for arm32 (thumb-2) with llvm-rt 2.4, pgo + thinlto. vlc, ffmpeg and qt were profiled
  together on a real surface 2, then all three were built from that one profile in one thinlto link (pgo/README.md).
- every plugin the official windows build has, 345 of them, in one libvlc.dll: the qt interface, skins, lua and
  the translations too.
- ffmpeg 9 from ffmpeg-rt, with lame for mp3 encoding like official vlc.
- 10-bit hevc on the tablets: neon code for hevc's sao, deblocking and weighted prediction (in ffmpeg-rt), and a
  neon 10-bit to 8-bit converter in vlc (2.5x faster than ffmpeg's c one). 1080p main10 plays on a surface 2.
- the rt look: kodi rt purple, or blue, teal, green, orange, red, pink, gray. the whole interface is dark in that
  colour, with slightly bigger buttons, menus and scroll bars for touch. the cone and the file icons in explorer
  take the colour too. rt 8.1 and 15035 have no dark mode of their own, so vlc draws it itself.
- vlc classic is vlc's own look and the orange cone. it's also what you get when vlcrt-icons.dll is missing.
- setup like notepad++ rt's: per user, no admin, look choice, "play with vlc media player rt" in the explorer menu,
  "open with" for video, audio and playlist files (your default apps stay), clean uninstall.
- tested on a surface rt with rt 8.1 and on a surface 2.
- x64: the same vlc rt with the rt looks and every plugin of the official 64-bit build (349), pgo + thinlto too,
  trained on an x64 pc.

## install
download VLC-RT-Setup-<version>-arm32.exe from the releases page and run it.
rt refuses msi files and the nsis loader is x86, so setup is a .net 4 program that runs everywhere.

no setup: VLC-RT-<version>-arm32-portable.7z, unpack it anywhere and run vlc.exe. the settings go to
%appdata%\vlc, like official vlc.

x64: VLC-RT-Setup-<version>-x64.exe or VLC-RT-<version>-x64-portable.7z.

hardware decoding: the tegra chips can't start direct3d 11 video, so vlc uses direct3d 9 with dxva2. h.264
decodes in hardware, hevc and vp9 in software (with the neon code above).

## this repository
it holds our changes and the build, not vlc's source.
- patches/vlc: five patches on the vlc 3.0.24 release tarball (patches/README.md).
- scripts, cross, compat: the build. how to build it: RECIPE.md.
- branding: the rt colours, the icons (vlcrt-icons.dll) and the poster.
- installer: setup.
- pgo: the release's profiles (arm32 and x64).
- kit-src: the test kits we ran on the tablets.
- recon: what the official 3.0.24 windows build has (plugins, libraries). we built to that list.
- docs: the plan and the toolchain notes.

ffmpeg comes from github.com/hamed7ir/ffmpeg-rt and qt from github.com/hamed7ir/qt-rt.

## licence
gpl-2.0-or-later, like vlc. LICENSE is vlc's copying file. the libraries in libvlc.dll keep their own licences.
