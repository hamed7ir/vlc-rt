ffmpeg pgo kit: one run on a tablet makes the profile for all our ffmpeg builds
================================================================================

what it is
- bin\ffmpeg.exe is ffmpeg 9.0.2 for arm32 (the kodi rt / ffmpeg-rt source and patches, with the neon 10-bit
  hevc patch), built with everything on: every decoder, encoder, demuxer, muxer, parser, bitstream filter and
  filter, gpl, d3d11va and dxva2. it is a counting build: it writes down which code runs.
- run-pgo.cmd makes it work through every command in tests\: all encoders, then decoding of every file they
  wrote, the clips in media\, ffmpeg's own test samples in fate\ (hevc 8/10-bit, av1, vp8, vp9, vc-1, h.264
  10-bit and interlaced, realmedia, wma pro, atrac, dts, truehd, e-ac3, amr, lossless audio, subtitles),
  hardware decoding (d3d11va and dxva2), pixel and sample format conversions, filters and remuxing.
- the counts end up in results\prof\*.profraw. from them i make the pgo profile for vlc rt's ffmpeg, kodi rt's
  ffmpeg and the ffmpeg-rt release.

how to run it
1. unpack the whole zip to a short plain path with about 2 gb free, for example c:\ffpgo (not inside the zip;
   no non-english letters in the path: the counting code writes its files with plain file names).
2. optional: put your own video and audio files into extra\ (for example the hevc 10-bit clips you played in
   kodi). they get decoded too, also through the hardware decoders.
3. plug in the charger and double-click run-pgo.cmd. no admin needed.
4. wait. it takes an hour or more on the surface 2, longer on the surface rt. the window title shows how far
   it is. the screen stays on by itself while it runs.
5. when it says done: zip the results folder (right-click, send to, compressed folder) and send it to me.
   the work folder only holds test files and can be deleted.

good to know
- failures are fine: some formats don't fit every command, and the hardware decoders only take some codecs.
  failed.txt lists them, log.txt has the details.
- if it stops halfway (window closed, tablet off), run it again: it starts a new results-2 folder. send all
  results folders, every count helps.
- a crashing command doesn't stop the run and shows no error window (bin\kitrun.exe runs each command, ends it
  after its time limit, and keeps the screen awake). nothing is installed and no setting is changed.
- the clips in media\: sintel and big buck bunny trailers (c) blender foundation, cc by 3.0; gymnopedie no. 2
  by kevin macleod, cc by 3.0; an opus speech sample from firefox's media tests. fate\ holds samples from
  ffmpeg's test suite (fate-suite.ffmpeg.org).
