vlc rt kit 3: the qt interface

our vlc 3.0.24 with its qt 6 interface (built with the qt rt sdk), the 10-bit display fix (10-bit video now goes to
an 8-bit yuv surface and the gpu does the colour step, instead of two cpu conversions) and the pgo ffmpeg with
your 12-01 hevc profile.

what to do:
1. unpack the whole folder, for example on the desktop. keep the tablet on its charger.
2. double-click run-auto.cmd (about 6 minutes): every clip plays once in a plain window, logged, so we can
   compare with kits 1 and 2. watch the 10-bit 1080p one: is it smoother than in kit 2?
3. double-click run-ui.cmd: vlc opens with its interface and the clips as the playlist. try what you like
   (pause, seek, full screen, volume, the playlist, media > open file, tools > preferences, tools > media
   information, touch), then close vlc.
4. send me the results-auto and results-ui folders, and tell me what worked and what did not.

you can put your own clips into clips\ too.
clips: sintel (c) blender foundation, cc by 3.0. big buck bunny (c) blender foundation, cc by 3.0.
