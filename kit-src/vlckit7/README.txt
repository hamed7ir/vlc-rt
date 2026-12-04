vlc rt kit 7: neon for 10-bit hevc

kit 6 made the 10-bit to 8-bit step fast. what is left at 1080p 10-bit is the decoder itself. on your tablet's
profile, two parts of the 10-bit hevc decoder still ran in plain c: the sao filter and weighted prediction
(x265 uses it). this kit has neon versions of both in our ffmpeg. they give the same pictures as the c code;
ffmpeg's own checks (checkasm) test that on your tablet first.

what to do:
1. unpack the whole folder. keep the tablet on its charger.
2. double-click run-test.cmd (about 12 minutes). first ffmpeg's checks (a black window), then the old and new
   ffmpeg decode the two clips as fast as they can, then the 1080p clip plays full screen four times, old and
   new vlc taking turns. please don't touch the tablet until it says done.
3. send me the results-kit7 folder.

bin is the new vlc and ffmpeg, bin-old is kit 6's vlc and the ffmpeg before this change.

clips: sintel (c) blender foundation, cc by 3.0.
