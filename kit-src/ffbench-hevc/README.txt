ffmpeg hevc bench kit

does the new hevc profile help? three ffmpeg builds decode the hevc clips in clips\ as fast as they can:
  pgo      pgo with the 11-30 profile plus your hevc run from 12-01
  pgo1130  pgo with the 11-30 profile only
  plain    no profile
all threads and one thread; for 10-bit files also with vlc's 10-bit to 8-bit step.

what to do:
1. unpack the whole zip into a folder, for example on the desktop.
2. keep the tablet on its charger, double-click run-bench.cmd and leave the tablet alone while it runs.
3. when it says done, zip the results folder and send it back.

it takes about 15 minutes on a surface 2. you can put your own hevc file into clips\ too (the tulsa king episode
from the pgo run is a good one: real 10-bit content).
clips: sintel (c) blender foundation, cc by 3.0, encoded with x265 4.1.
