r"""vlc-rt: put the HEVC bench kit together in <dest> (a new folder).

usage: python -I assemble.py <dest> <arm|x86>
  arm = tablet kit: bin-pgo (dist/all-arm32-use, 12-01 HEVC-merged profile), bin-pgo1130 (dist/all-arm32-use-20261201,
        the 11-30 profile), bin-plain (dist/all-arm32-plain), bin\kitrun.exe; clips = the four x265 Sintel clips
  x86 = server dry run: the x86 plain build in all three slots
Text files get CRLF. Writes MANIFEST.txt (sha256 of every file).
"""
import hashlib
import os
import shutil
import sys

dest, arch = sys.argv[1:3]
if os.path.exists(dest):
    sys.exit('%s exists' % dest)
D = 'F:/vlc-rt/ffmpeg-rt/dist'
if arch == 'arm':
    builds = {'pgo': D + '/all-arm32-use', 'pgo1130': D + '/all-arm32-use-20261201', 'plain': D + '/all-arm32-plain'}
else:
    builds = {b: D + '/all-x86-plain' for b in ('pgo', 'pgo1130', 'plain')}
for b, src in builds.items():
    os.makedirs(os.path.join(dest, 'bin-' + b))
    shutil.copy2(src + '/bin/ffmpeg.exe', os.path.join(dest, 'bin-' + b, 'ffmpeg.exe'))
os.makedirs(os.path.join(dest, 'bin'))
shutil.copy2('F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % arch, os.path.join(dest, 'bin', 'kitrun.exe'))
os.makedirs(os.path.join(dest, 'clips'))
M = 'F:/vlc-rt/media/hevc'
for f in sorted(os.listdir(M)):
    if f.endswith('.mp4'):
        shutil.copy2(os.path.join(M, f), os.path.join(dest, 'clips', f))


def crlf(src, dst):
    t = open(src, encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(dst, 'w', encoding='utf-8', newline='').write(t)


S = 'F:/vlc-rt/kit-src/ffbench-hevc'
crlf(S + '/run-bench.cmd', os.path.join(dest, 'run-bench.cmd'))
crlf(S + '/README.txt', os.path.join(dest, 'README.txt'))
open(os.path.join(dest, 'clips', 'README.txt'), 'w', newline='\r\n').write(
    'every file in this folder is decoded by run-bench.cmd. add your own hevc file here if you like.\n')
rows = []
for root, dirs, fs in os.walk(dest):
    for f in sorted(fs):
        p = os.path.join(root, f)
        rows.append('%s  %s' % (hashlib.sha256(open(p, 'rb').read()).hexdigest(), os.path.relpath(p, dest).replace('\\', '/')))
open(os.path.join(dest, 'MANIFEST.txt'), 'w', newline='\r\n').write('\n'.join(rows) + '\n')
print('%s: %d files (%s)' % (dest, len(rows) + 1, arch))
