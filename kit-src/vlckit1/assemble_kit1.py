"""vlc-rt: put device kit 1 together and zip it for C:\\handoff.

usage: python -I assemble_kit1.py <kit dir (new)> <zip path>
takes build/arm32/link/{vlc.exe,libvlc.dll}, kit-src/kitrun/arm/kitrun.exe, three clips, run-kit1.cmd and README.txt
(written with CRLF line ends for the tablet's Notepad); refuses an existing kit dir; prints sha256 of the zip.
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
SRC = 'F:/vlc-rt/kit-src/vlckit1'
files = {
    'bin/vlc.exe': 'F:/vlc-rt/build/arm32/link/vlc.exe',
    'bin/libvlc.dll': 'F:/vlc-rt/build/arm32/link/libvlc.dll',
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/arm/kitrun.exe',
    'clips/h264-high_720p_aac_sintel.mp4': 'F:/vlc-rt/kit/ffmpeg-pgo-kit/media/h264-high_720p_aac_sintel.mp4',
    'clips/h264-high_1080p_aac_sintel.mp4': 'F:/vlc-rt/kit/ffmpeg-pgo-kit/media/h264-high_1080p_aac_sintel.mp4',
    'clips/vp9_720p60_opus_bbb.mkv': 'F:/vlc-rt/dl/clips/vp9_720p60_opus_bbb.mkv',
}
for dst, src in files.items():
    if not os.path.isfile(src):
        sys.exit('missing ' + src)
for dst, src in files.items():
    os.makedirs(os.path.dirname(os.path.join(kit, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(kit, dst))
for name in ('run-kit1.cmd', 'README.txt'):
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
