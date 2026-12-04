r"""vlc-rt: put device kit 3 (the Qt interface) together; pack it afterwards with scripts\pack7z.sh (7z, solid, max).

usage: python -I assemble_kit3.py <kit dir (new)> [<bin dir, default F:/vlc-rt/build/arm32/link>]
bin = vlc.exe + libvlc.dll (Qt interface, D3D9 10-bit fix, PGO FFmpeg) + ARM32 kitrun.exe; five clips; run-auto.cmd,
run-ui.cmd, README.txt with CRLF line ends. refuses an existing kit dir.
"""
import os
import shutil
import sys

kit = sys.argv[1]
B = sys.argv[2] if len(sys.argv) > 2 else 'F:/vlc-rt/build/arm32/link'
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
SRC = 'F:/vlc-rt/kit-src/vlckit3'
MEDIA = 'F:/vlc-rt/kit/ffmpeg-pgo-kit/media'
files = {
    'bin/vlc.exe': B + '/vlc.exe',
    'bin/libvlc.dll': B + '/libvlc.dll',
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % ('x86' if '/x86/' in B else 'arm'),
    'clips/h264-high_720p_aac_sintel.mp4': MEDIA + '/h264-high_720p_aac_sintel.mp4',
    'clips/h264-high_1080p_aac_sintel.mp4': MEDIA + '/h264-high_1080p_aac_sintel.mp4',
    'clips/hevc-main_1080p_aac_sintel.mp4': 'F:/vlc-rt/media/hevc/hevc-main_1080p_aac_sintel.mp4',
    'clips/hevc-main10_1080p_aac_sintel.mp4': 'F:/vlc-rt/media/hevc/hevc-main10_1080p_aac_sintel.mp4',
    'clips/vp9_720p60_opus_bbb.mkv': 'F:/vlc-rt/dl/clips/vp9_720p60_opus_bbb.mkv',
}
for dst, src in files.items():
    if not os.path.isfile(src):
        sys.exit('missing ' + src)
for dst, src in files.items():
    os.makedirs(os.path.dirname(os.path.join(kit, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(kit, dst))
for name in ('run-auto.cmd', 'run-ui.cmd', 'README.txt'):
    t = open(os.path.join(SRC, name), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(kit, name), 'w', encoding='utf-8', newline='').write(t)
print('%s: %d files from %s' % (kit, sum(len(fs) for _, _, fs in os.walk(kit)), B))
