vlc rt kit 4: the libraries

our vlc 3.0.24 with the libraries the official windows build has for files and subtitles: ogg, vorbis, theora,
flac, opus, speex, mp3 (mpg123, mad), mkv (ebml, matroska), mpeg-ts (dvbpsi), subtitles (freetype, fribidi,
harfbuzz, libass, fontconfig), tags (taglib), zip and other archives (libarchive), dvd and blu-ray (dvdread,
dvdnav, dvdcss, bluray), tracker music (modplug), game music (gme, sid), midi (fluidlite), images (png, jpeg),
xml, iconv, goom, caca, and lua (vlc's scripts and its web interface). the skins2 interface is in too.
not in yet: the network ones (live555, upnp, smb, nfs, sftp, srt, rist and others), tls, and faad, vpx, aom,
x264, x265, zvbi, arib, spatialaudio. they come in kit 5.

what to do:
1. unpack the whole folder, for example on the desktop. keep the tablet on its charger.
2. double-click run-auto.cmd (about 8 minutes): every clip plays once in a plain window, logged. each clip's
   name says what it checks. watch and listen: picture, sound, subtitles.
   the first clip with subtitles (09) can wait a while the first time: fontconfig builds its font cache.
3. double-click run-ui.cmd: the qt interface with the clips. play 09, 10 and 11 and look at the subtitles:
   arabic and hebrew should run right to left, chinese and japanese should show (or boxes, if the tablet has no
   font for them). then try what you like and close vlc.
4. double-click run-skins.cmd: the skins2 interface with the clips. play, pause, seek, then close it.
5. send me the results-auto, results-ui and results-skins folders, and tell me what worked and what did not.

you can put your own clips into clips\ too.
clips: sintel (c) blender foundation, cc by 3.0. big buck bunny (c) blender foundation, cc by 3.0.
gymnopedie no. 2 by kevin macleod, cc by 3.0. an opus speech sample from firefox's media tests.
the tracker tune (15) and the chip tune (16) are made by the kit's own script.
