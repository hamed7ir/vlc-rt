vlc rt kit 5b: kit 5 with the language fix

the same vlc as kit 5, with one fix: vlc now starts in the language you pick (vlc.exe --language de, or
tools > preferences > interface > language, then restart vlc). kit 5 always stayed in english.
why: vlc.exe and libvlc.dll each carry their own c runtime, so each has its own copy of the environment. vlc.exe
put the language there, but the translations are read in libvlc.dll. libvlc.dll now takes it from windows.
two test steps in kit 5 were wrong (my mistake, not vlc): 03 now really sends the 5.1 clip to headphones, and
the chromaprint fingerprint moved into run-ui.

what is in it: everything the official windows build has. kit 4's libraries plus libvpx (vp8, vp9), libaom
(av1), x264 and x265 (h.264/hevc encoders, for convert and stream), zvbi (teletext), arib (japanese tv),
spatialaudio (ambisonics, headphones), chromaprint, dcp, the network ones (live555 for rtsp, upnp, mdns, nfs,
smb, sftp, srt, rist, shout, vnc), tls (gnutls, for https), and the translations.
no faad: vlc itself leaves it out on arm (slower than avcodec there), so aac stays with avcodec.

what to do:
1. unpack the whole folder. keep the tablet on its charger.
2. double-click run-lang.cmd: vlc should come up in german now (menus: medien, wiedergabe, audio, video...).
   close it.
3. double-click run-auto.cmd (about 10 minutes), with headphones on: 03 should sound around your head.
4. double-click run-ui.cmd: play 04, open tools > media information, press fingerprint (needs internet). if
   you have a network share or stream, try media > open network stream. close vlc.
5. send me the results-lang, results-auto and results-ui folders.

clips: sintel (c) blender foundation, cc by 3.0. big buck bunny (c) blender foundation, cc by 3.0.
gymnopedie no. 2 by kevin macleod, cc by 3.0.
