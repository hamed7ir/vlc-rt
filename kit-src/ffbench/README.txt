ffmpeg benchmark kit: how fast the tablets decode, with and without the new pgo, and with the loop filter skipped
=================================================================================================================

what it measures
- three ffmpeg builds decode the clips in clips\ (video only, nothing is shown or saved):
  pgo      ffmpeg 9.0.2, everything on, with the profile from your surface 2 run (pgo + thinlto), plus the new vp9
           skip-loop-filter patch
  plain    the same source, no profile: pgo vs plain is what the profile gives
  release  the published ffmpeg-rt 9.0.2 (kodi rt's ffmpeg, the older profile)
- each clip: all threads and one thread, three tries each (the fastest counts). then pgo and plain with the loop
  filter skipped, two tries: "nokey" (keyframes keep it) and "all" (fastest, most blocking).
- clips\: big buck bunny vp9 480p60, 720p60, 1080p60 and the sintel trailer h.264 720p and 1080p.

how to run it
1. unpack the whole zip to a short plain path, for example c:\ffbench.
2. optional: put one or two of your own clips into clips\ (for example the hevc 10-bit file from kodi). every file
   there gets the same runs. short clips are fine, 15 seconds of each are decoded.
3. plug in the charger, close other programs, double-click run-bench.cmd. no admin needed.
4. about 40 minutes on the surface 2, longer on the surface rt. please run it on both tablets if you can.
5. zip the results folder and send it to me.

good to know
- leave the tablet alone while it runs: other programs and the screen turning off change the numbers. the screen
  stays on by itself (bin\kitrun.exe keeps it awake, stops a stuck run after 15 minutes, shows no crash window).
- nothing is installed and no setting is changed.
- clips: big buck bunny and sintel (c) blender foundation, cc by 3.0. the vp9 clips are 30 s cut from wikimedia
  commons' vp9 versions of big buck bunny, without re-encoding.
