vlc rt kit 6: the neon 10-bit converter

10-bit video (hevc main10, vp9 profile 2, av1 10-bit) has to become 8-bit before the screen gets it. vlc did
that with swscale's c code. this vlc does it with a neon loop instead: the same pictures to the last byte,
checked on the server against swscale itself. this kit measures what it changes on your tablet.

what to do:
1. unpack the whole folder. keep the tablet on its charger.
2. double-click run-bench.cmd (about 8 minutes). first a converter test (about a minute, a black window),
   then the two sintel 10-bit clips play full screen with sound, four times each. old and new take turns.
   please don't touch the tablet until it says done.
3. send me the results-bench folder. if some runs stuttered and others did not, tell me which.

the new converter is on by default in this vlc. vlc.exe --no-swscale-fast10 switches it off.

clips: sintel (c) blender foundation, cc by 3.0.
