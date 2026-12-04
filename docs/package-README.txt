vlc media player rt

this is vlc media player 3.0.24 built for surface rt and surface 2 (windows rt 8.1 and windows 10 arm32), with every
plugin the official windows build has, the qt interface, and the rt looks.

- vlc.exe starts vlc. libvlc.dll holds vlc, all its plugins, ffmpeg and qt in one file.
- the look: tools > preferences > interface > look. an rt colour draws vlc dark in that colour, a little bigger
  for touch, with the icons in the colour. vlc classic is vlc's own look and the orange cone. vlc takes a new look
  when it starts again. vlcrt-icons.dll holds the icons; without it vlc keeps its own cone.
- built with pgo and thinlto: the profile came from real playback on a surface 2.
- setup (vlc-rt-setup-*.exe) installs it for your user, no admin needed: start menu, "open with" for video, audio
  and playlist files, and "play with vlc media player rt" in the explorer menu. this folder also runs as it is,
  without setup.
- your settings live in %appdata%\vlc, like official vlc.

vlc media player is free software by videolan and the vlc authors, gpl-2.0-or-later (copying.txt, authors.txt).
vlc rt is an unofficial port: github.com/hamed7ir/vlc-rt
