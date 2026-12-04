vlc rt kit 10: the release candidate (setup, rt looks, icons)

what it is
- VLC-RT-Setup-3.0.24-arm32.exe: the setup for the release. it installs vlc media player rt for your user, no admin
  needed, with a look to pick (kodi rt purple, seven more colours, or vlc classic).
- VLC-RT-3.0.24-arm32: the same vlc as a folder that runs without setup (the portable package).
- poster-3.0.24.png: the readme poster.
- the build is kit 9b's (pgo + thinlto, lame for mp3) plus the rt looks: the whole interface dark in the colour you
  pick, a little bigger for touch, the cone and the file icons in that colour. vlc classic is vlc's own look and the
  orange cone; vlc falls back to it when vlcrt-icons.dll is missing.

what to try
1. run the setup. pick a look, keep "play with" and "open with" ticked, install, let it start vlc.
2. vlc should be dark in your colour, with bigger buttons, menus and scroll bars than before. play a clip or two.
3. tools > preferences > interface > look: pick another colour, save, close vlc and start it again from the start
   menu. the window, the start menu shortcut, the taskbar pin (if you pinned it) and the file icons in explorer
   should take the new colour.
4. in explorer, right-click a video: "play with vlc media player rt" and "add to vlc media player rt's playlist".
   "open with" should list vlc media player rt for videos, music and playlists. your default apps stay as they were.
5. pick vlc classic the same way: vlc's own look and the orange cone.
6. uninstall it from settings (apps) or control panel. the folder, the shortcut, the menu entries and "open with"
   should be gone; your settings (%appdata%\vlc) stay.
7. if you like, run vlc.exe from the portable folder too.

send me what looks wrong (a screenshot of the vlc window is best) and which tablet it was. surface rt (windows rt
8.1) and surface 2 both matter: rt 8.1 has no dark mode of its own, vlc draws it all itself.
