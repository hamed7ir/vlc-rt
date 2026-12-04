vlc rt kit 8: neon for 10-bit hevc deblocking

kit 7 (sao and weighted prediction in neon) cut the 1080p 10-bit drops by more than half. the last part of
the 10-bit hevc decoder that still ran as plain scalar c is deblocking. this kit has it in neon too, in our
ffmpeg, giving the same pictures as the c code; ffmpeg's own checks (checkasm) test that on your tablet first.

what to do:
1. unpack the whole folder. keep the tablet on its charger.
2. double-click run-test.cmd (about 12 minutes). first ffmpeg's checks (a black window), then the old and new
   ffmpeg decode the two clips as fast as they can, then the 1080p clip plays full screen four times, old and
   new vlc taking turns. please don't touch the tablet until it says done.
3. send me the results-kit8 folder.

bin is the new vlc and ffmpeg, bin-old is kit 7's vlc and ffmpeg.

clips: sintel (c) blender foundation, cc by 3.0.
