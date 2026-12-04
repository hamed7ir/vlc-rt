ffmpeg hevc pgo kit (top-up)

the 11-30 pgo run had hevc only from ffmpeg's tiny conformance samples, so the pgo build treats the hevc decoder as
cold code. this kit adds real hevc: the x265 sintel clips from vlc kit 2 (8-bit and 10-bit, 720p and 1080p),
played the way vlc plays them on the tablet: decode with all threads, 10-bit turned into 8-bit, and into rgb for the
d3d9 display. same instrumented ffmpeg.exe as the 11-30 kit, so the counts add to that profile.

what to do:
1. unpack the whole zip into a folder, for example on the desktop.
2. keep the tablet on its charger and double-click run-pgo.cmd. the screen stays on while it runs.
3. when it says done, zip the results folder and send it back.

it takes about 15 minutes on a surface 2 (the counting makes ffmpeg slower than normal, so no video plays).
put your own hevc files into extra\ too if you like, for example a 10-bit file you play in kodi.
clips: sintel (c) blender foundation, cc by 3.0, encoded with x265 4.1.
