"""vlc-rt: test list for the HEVC PGO top-up kit (same harness and instrumented ffmpeg.exe as the 11-30 PGO kit).

The 11-30 tablet profile had HEVC only from FATE conformance snippets, far under PGO's hot line (the total is ruled
by encoders and swscale). This list plays real HEVC the way VLC does on the tablet (kit 2, Surface 2):
  hevc-     decode video + audio, auto threads (VLC: avcodec with frame threads)
  hevc8-    10-bit only: decode + swscale to yuv420p (VLC's I0AL -> I420 before the display)
  hevcrgb-  decode + swscale to bgra; for 10-bit through yuv420p first (VLC's D3D9 X8R8G8B8 fallback: I420 -> RV32)
usage: python -I gen_tests.py <media dir> <out tests dir>
"""
import os
import sys

media, out = sys.argv[1], sys.argv[2]
os.makedirs(out, exist_ok=True)
lines = []
for f in sorted(os.listdir(media)):
    if not f.lower().endswith(('.mp4', '.mkv')):
        continue
    n = os.path.splitext(f)[0]
    ten = 'main10' in n
    lines.append('hevc-%s~900~-i media\\%s -f null -' % (n, f))
    if ten:
        lines.append('hevc8-%s~900~-i media\\%s -map 0:v:0 -vf format=yuv420p -f null -' % (n, f))
        lines.append('hevcrgb-%s~600~-t 20 -i media\\%s -map 0:v:0 -vf format=yuv420p,format=bgra -f null -' % (n, f))
    else:
        lines.append('hevcrgb-%s~600~-t 20 -i media\\%s -map 0:v:0 -vf format=bgra -f null -' % (n, f))
with open(os.path.join(out, 'decode.txt'), 'w', newline='\n') as fh:
    fh.write('# decode: %d commands. id, device time limit (s), ffmpeg arguments, split by tildes\n' % len(lines))
    fh.write('\n'.join(lines) + '\n')
for name in ('encode', 'hw', 'swscale', 'swresample', 'filters', 'remux'):
    with open(os.path.join(out, name + '.txt'), 'w', newline='\n') as fh:
        fh.write('# %s: 0 commands in this kit\n' % name)
print('%d commands -> %s' % (len(lines), out))
