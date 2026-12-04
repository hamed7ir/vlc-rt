vlc rt kit 9b: the final build (whole vlc with pgo + thinlto, now with mp3 encoding) against kit 8

what it is
- bin\ is the final build: vlc, its plugins, ffmpeg and qt optimized together with the profile from your pgo
  kit run (one thinlto link, one profile for all three). new in 9b: lame inside ffmpeg, so vlc can convert to
  mp3 like the official build (media > convert / save, profile "audio - mp3").
- bin-old\ is kit 8 (vlc without pgo, ffmpeg with the older ffmpeg-only profile, no mp3 encoder).
- run-test.cmd plays four clips full screen with old and new taking turns (hevc 10-bit 1080p, h.264 1080p
  decoded in software, vp9 480p60, an mp3), converts 15 s of the mp3 to a new mp3 with both (kit 8 should fail,
  the new build should make the file), opens and closes vlc a few times (without a window and with the qt
  interface), then lets old and new ffmpeg.exe decode the same clips as fast as they can. about 15 minutes.
- if you already ran kit 9: 9b's playback numbers are the same build plus lame, run 9b anyway for the mp3 check.

how to run it
1. unpack the whole folder. plug in the charger.
2. double-click run-test.cmd and don't touch the tablet until it says done. there is sound.
3. send me the results-kit9b folder.

good to know
- old and new take turns, so heat and background work hit both the same.
- the qt start-up runs show the vlc window for a few seconds each, that is part of the test.
- the converted mp3 lands in the results folder (enc-mp3-new-1.mp3). you can play it.
- the clips: sintel and big buck bunny (c) blender foundation, cc by 3.0. gymnopedie no. 2 by kevin macleod,
  cc by 3.0.
