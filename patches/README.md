# patches

## vlc
five patches on vlc 3.0.24, the release tarball (vlc-3.0.24.tar.xz from download.videolan.org). apply them in
order:

```
tar xf vlc-3.0.24.tar.xz
cd vlc-3.0.24
git apply --whitespace=nowarn ../patches/vlc/0001-contrib-rules-for-clang-msvc.patch
git apply --whitespace=nowarn ../patches/vlc/0002-msvc-abi-fixes.patch
git apply --whitespace=nowarn ../patches/vlc/0003-libvlc-language-with-two-crts.patch
git apply --whitespace=nowarn ../patches/vlc/0004-neon-10bit-to-8bit-converter.patch
git apply --whitespace=nowarn ../patches/vlc/0005-rt-looks.patch
```

- 0001: vlc's own contrib system builds every library with clang for the msvc abi. the changes are inside VLCRT=1
  branches, a normal mingw build doesn't see them.
- 0002: small fixes where vlc leans on mingw (headers, types, a few windows modules).
- 0003: libvlc.dll takes the language from windows. vlc.exe and libvlc.dll each have their own static crt.
- 0004: a neon fast path for 10-bit to 8-bit in the swscale module (plain c on other cpus).
- 0005: the rt looks in the qt interface.

each patch says more at its top. scripts/export-patches.py makes the series from the work tree and checks that it
gives the same tree on a fresh tarball.

## ffmpeg
ffmpeg's patches are in ffmpeg-rt (github.com/hamed7ir/ffmpeg-rt, patches/): the neon 10-bit hevc code and vp9's
skip loop filter came from vlc rt.
