vlc rt kit 2: hevc (x265)

the same vlc as kit 1 (same libvlc.dll and vlc.exe), with hevc clips for the comparison: the sintel clips from
kit 1, encoded with x265 for the same video bitrate as kit 1's h.264 files (x265 came out about 15% under:
860 kb/s at 720p, 1.8 mb/s at 1080p). 8-bit (main) and 10-bit (main10), 720p and 1080p.
the tablets have no hevc hardware decoder, so all of this is software decoding (our ffmpeg, with kodi's neon
10-bit hevc code). for 10-bit, vlc also turns each picture into 8-bit on the cpu before it shows it.

what to do:
1. unpack the whole zip into a folder, for example on the desktop.
2. keep the tablet on its charger and double-click run-kit2.cmd.
3. every clip plays twice in a window: vlc's default first, then software forced. please watch: is the picture
   smooth, is there sound? 10-bit 1080p is the hard one.
4. when it says done, send me the results folder together with kit 1's results.

it takes about 8 minutes. you can put your own clips into clips\ too, for example an hevc 10-bit file you know.
clips: sintel (c) blender foundation, cc by 3.0. encoded with x265 4.1 (preset medium).
