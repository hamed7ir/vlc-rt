ffmpeg threading test: can the tablets decode faster when each frame is split over the cores?
==============================================================================================

what it measures
- the new ffmpeg (bin-pgo, the one from the benchmark kit) decodes the clips in clips\ with all threads in two
  modes: "frame" (ffmpeg's default: frames in parallel, but each waits for the frames it predicts from) and "slice"
  (each frame split over the cores: vp9 tile columns, hevc wavefront rows, h.264 slices, when the file has them).
  each with the loop filter on and skipped except on keyframes (nokey). three tries each, the fastest counts.
- on the server, 4 threads: vp9 1080p decoded 17% faster split by tiles, 44% with nokey too. the tablet decides.
- clips\: big buck bunny vp9 720p60 and 1080p60 (4 tile columns each), sintel h.264 1080p.

please add your hevc 10-bit clip
- put the hevc 10-bit file you played in kodi into clips\ (any length, 15 seconds are decoded). x265 files have
  wavefront rows by default, so the slice mode may help 10-bit hevc too. any other file you care about is welcome.

how to run it
1. unpack the whole zip to a short plain path, for example c:\ffthreads.
2. put your clip(s) into clips\.
3. plug in the charger, close other programs, double-click run-threads.cmd. no admin needed.
4. about 10 minutes on the surface 2 (more with your clips). the surface rt too if you can.
5. zip the results folder and send it to me.

nothing is installed and no setting is changed. clips: big buck bunny and sintel (c) blender foundation, cc by 3.0.
