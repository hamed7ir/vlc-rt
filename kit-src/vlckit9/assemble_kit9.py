r"""vlc-rt: put device kit 9 (the final PGO + ThinLTO build against kit 8) together; pack with scripts\pack7z.sh.

usage: python -I -B assemble_kit9.py <kit dir (new)> [<arch, default arm32> [<new bin dir> <old bin dir>]]
bin     = the final vlc.exe + libvlc.dll (build\arm32-pgo\link), kitrun.exe, and ffmpeg.exe from ffmpeg-rt's
          all-arm32-use build (ThinLTO + PGO with the same merged profile)
bin-old = kit 8's vlc.exe + libvlc.dll, and ffmpeg.exe from all-arm32-usenative (the PGO FFmpeg kit 8's vlc had)
clips   = sintel hevc main10 1080p, sintel h.264 1080p, big buck bunny vp9 480p60, the mp3; run-test.cmd +
          README.txt with CRLF. (x86 dry run: give both bin dirs, e.g. build\x86\link twice)
"""
import os
import shutil
import sys

kit = sys.argv[1]
arch = sys.argv[2] if len(sys.argv) > 2 else 'arm32'
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
NEW = sys.argv[3] if len(sys.argv) > 3 else 'F:/vlc-rt/build/arm32-pgo/link'
OLD = sys.argv[4] if len(sys.argv) > 4 else 'F:/vlc-rt/kit/vlc-rt-kit8-deblock10-20261202/bin'
FF = 'F:/vlc-rt/ffmpeg-rt/dist'
FFNEW = FF + ('/all-arm32-use/bin/ffmpeg.exe' if arch == 'arm32' else '/all-x86-plain/bin/ffmpeg.exe')
FFOLD = FF + ('/all-arm32-usenative/bin/ffmpeg.exe' if arch == 'arm32' else '/all-x86-plain/bin/ffmpeg.exe')
MED = 'F:/vlc-rt/kit/ffmpeg-pgo-kit-20261130/media'
SRC = 'F:/vlc-rt/kit-src/vlckit9'
files = {
    'bin/vlc.exe': NEW + '/vlc.exe',
    'bin/libvlc.dll': NEW + '/libvlc.dll',
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % ('x86' if arch == 'x86' else 'arm'),
    'bin/ffmpeg.exe': FFNEW,
    'bin-old/vlc.exe': OLD + '/vlc.exe',
    'bin-old/libvlc.dll': OLD + '/libvlc.dll',
    'bin-old/ffmpeg.exe': FFOLD,
    'clips/hevc-main10_1080p_aac_sintel.mp4': 'F:/vlc-rt/kit/vlc-rt-kit2-hevc-20261130/clips/hevc-main10_1080p_aac_sintel.mp4',
    'clips/h264-high_1080p_aac_sintel.mp4': MED + '/h264-high_1080p_aac_sintel.mp4',
    'clips/vp9_480p60_opus_bbb.mkv': MED + '/vp9_480p60_opus_bbb.mkv',
    'clips/mp3_320k_gymnopedie2.mp3': MED + '/mp3_320k_gymnopedie2.mp3',
}
for src in files.values():
    if not os.path.isfile(src):
        sys.exit('missing ' + src)
for dst, src in files.items():
    os.makedirs(os.path.dirname(os.path.join(kit, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(kit, dst))
for name in ('run-test.cmd', 'README.txt'):
    t = open(os.path.join(SRC, name), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(kit, name), 'w', encoding='utf-8', newline='').write(t)
print('%s: %d files' % (kit, sum(len(fs) for _, _, fs in os.walk(kit))))
