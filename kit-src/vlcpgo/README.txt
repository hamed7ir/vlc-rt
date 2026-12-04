vlc rt pgo kit: one run on a tablet makes the profile for the faster vlc rt build

what it is
- bin\vlc.exe and bin\libvlc.dll are vlc rt as in kit 8 (all official plugins, the qt interface, the neon
  10-bit code), built as a counting build: it writes down which code runs. it is slower than kit 8, that is
  normal.
- run-pgo.cmd is the automatic part, about 40 minutes. vlc plays the clips in clips\ and media\ and ffmpeg's
  test samples in fate\ with picture and sound, shows the subtitle samples over a clip, encodes with the
  encoders (x264, x265, vp8, theora, mpeg-2, flac, opus, speex, ac-3), plays an https stream, and runs the
  filters, the visualizations, lua and the binaural renderer.
- run-pgo-ui.cmd is the part by hand, about 10 minutes: a tour through the qt interface, then the skins2
  interface.
- the counts end up in results-pgo\*.profraw and results-ui\*.profraw. from them and the ffmpeg kits'
  profiles i make the pgo build of vlc rt.

how to run it
1. unpack the whole folder to a short plain path with about 1 gb free, for example c:\vlcpgo. no non-english
   letters in the path: the counting code writes its files with plain file names.
2. plug in the charger. double-click run-pgo.cmd and leave the tablet alone until it says done. video windows
   come and go, and there is sound. no admin needed.
3. double-click run-pgo-ui.cmd and do the tour below. it shows the steps too.
4. send me the results-pgo and results-ui folders (7z or zip). the work folder only holds test files and can
   be deleted.

the interface tour (run-pgo-ui.cmd)
 1. play 01_h264-aac_mp4 (double-click it). pause, play, drag the time bar, change the volume.
 2. double-click the video for full screen, then double-click again to go back.
 3. tools, effects and filters: move some equalizer sliders, tick adjust image under video effects. close.
 4. tools, media information: look at every tab. close.
 5. tools, preferences: click every icon at the top, then all at the bottom left and a few items. press
    cancel.
 6. media, open file: cancel. media, open network stream: cancel.
 7. playback, speed: faster, then normal speed. video, take snapshot.
 8. view: playlist off and on again. view, minimal interface, then back: ctrl+h, or press and hold on the
    window, view, minimal interface.
 9. play some other clips from the playlist, the subtitle ones too: 09 and 10.
10. close vlc. then the skins2 interface opens with clip 01: play, pause, drag its time bar, open its playlist
    and equalizer if the skin has buttons for them, close it.

good to know
- one tablet is enough. the surface 2 is faster.
- failures are fine: some samples don't fit vlc. every playlist and step is its own vlc. one that crashes or
  hangs is ended after its time limit (bin\kitrun.exe) and the next one goes on.
- if it stops halfway (window closed, tablet off), run it again: it makes a new results-pgo-2 folder. send all
  results folders, every count helps.
- nothing is installed. vlc's settings are not read or saved; in preferences press cancel, not save.
- the clips: sintel and big buck bunny (c) blender foundation, cc by 3.0. gymnopedie no. 2 by kevin macleod,
  cc by 3.0. an opus speech sample from firefox's media tests. the tracker tune and the chip tune in clips\
  are made by the kit's own script. fate\ holds samples from ffmpeg's test suite (fate-suite.ffmpeg.org).
