"""vlc-rt: put device kit 2 (HEVC) together and zip it for C:\\handoff.

usage: python -I assemble_kit2.py <kit dir (new)> <zip path>
the SAME vlc.exe/libvlc.dll/kitrun.exe as kit 1 (copied from the shipped kit 1 folder, so both kits compare), the four
x265 Sintel clips (scripts/make-hevc-clips.sh, kept in F:/vlc-rt/media/hevc), run-kit2.cmd and README.txt with CRLF
line ends. refuses an existing kit dir or zip; prints the zip's sha256.
"""
import hashlib
import os
import shutil
import sys
import zipfile

kit, zpath = sys.argv[1], sys.argv[2]
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
if os.path.exists(zpath):
    sys.exit('%s exists' % zpath)
SRC = 'F:/vlc-rt/kit-src/vlckit2'
K1 = 'F:/vlc-rt/kit/vlc-rt-kit1-20261130/bin'
M = 'F:/vlc-rt/media/hevc'
files = {'bin/vlc.exe': K1 + '/vlc.exe', 'bin/libvlc.dll': K1 + '/libvlc.dll', 'bin/kitrun.exe': K1 + '/kitrun.exe'}
for n in ('hevc-main_720p_aac_sintel.mp4', 'hevc-main_1080p_aac_sintel.mp4',
          'hevc-main10_720p_aac_sintel.mp4', 'hevc-main10_1080p_aac_sintel.mp4'):
    files['clips/' + n] = M + '/' + n
for dst, src in files.items():
    if not os.path.isfile(src):
        sys.exit('missing ' + src)
for dst, src in files.items():
    os.makedirs(os.path.dirname(os.path.join(kit, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(kit, dst))
for name in ('run-kit2.cmd', 'README.txt'):
    t = open(os.path.join(SRC, name), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(kit, name), 'w', encoding='utf-8', newline='').write(t)
top = os.path.basename(os.path.normpath(kit))
with zipfile.ZipFile(zpath, 'w', zipfile.ZIP_DEFLATED) as z:
    for root, dirs, fs in os.walk(kit):
        for f in sorted(fs):
            p = os.path.join(root, f)
            z.write(p, os.path.join(top, os.path.relpath(p, kit)))
h = hashlib.sha256(open(zpath, 'rb').read()).hexdigest()
n = sum(len(fs) for _, _, fs in os.walk(kit))
print('%s: %d files, %.1f MB, sha256 %s' % (zpath, n, os.path.getsize(zpath) / 1e6, h))
