"""Put the FFmpeg threading test kit together in <dest> (a new folder).

usage: python -I assemble_threads.py <dest> <arm|x86>   (x86 = server dry run with the x86 build)
"""
import hashlib
import os
import shutil
import sys

dest, arch = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(dest):
    sys.exit('%s exists: give a new folder' % dest)
for d in ('bin', 'bin-pgo', 'clips'):
    os.makedirs(os.path.join(dest, d))


def crlf(src, dst, text=None):
    t = (text if text is not None else open(src, encoding='utf-8').read()).replace('\r\n', '\n')
    with open(dst, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(t)


crlf(os.path.join(HERE, 'run-threads.cmd'), os.path.join(dest, 'run-threads.cmd'))
crlf(os.path.join(HERE, 'README-threads.txt'), os.path.join(dest, 'README.txt'))
crlf(None, os.path.join(dest, 'clips', 'README.txt'),
     'every file in this folder is decoded by run-threads.cmd. please add your hevc 10-bit clip here.\n')
if arch == 'arm':
    shutil.copy2('F:/vlc-rt/ffmpeg-rt/dist/all-arm32-use/bin/ffmpeg.exe', os.path.join(dest, 'bin-pgo'))
    shutil.copy2('F:/vlc-rt/kit-src/kitrun/arm/kitrun.exe', os.path.join(dest, 'bin'))
else:
    shutil.copy2('F:/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe', os.path.join(dest, 'bin-pgo'))
    shutil.copy2('F:/vlc-rt/kit-src/kitrun/x86/kitrun.exe', os.path.join(dest, 'bin'))
for src in ('F:/vlc-rt/dl/clips/vp9_720p60_opus_bbb.mkv', 'F:/vlc-rt/dl/clips/vp9_1080p60_opus_bbb.mkv',
            'F:/vlc-rt/kit/ffmpeg-pgo-kit/media/h264-high_1080p_aac_sintel.mp4'):
    shutil.copy2(src, os.path.join(dest, 'clips'))
lines = ['ffmpeg threading test kit (%s)' % arch, '']
for root, _, files in os.walk(dest):
    for f in sorted(files):
        p = os.path.join(root, f)
        lines.append('%s  %10d  %s' % (hashlib.sha256(open(p, 'rb').read()).hexdigest(), os.path.getsize(p),
                                       os.path.relpath(p, dest).replace('\\', '/')))
crlf(None, os.path.join(dest, 'MANIFEST.txt'), '\n'.join(lines) + '\n')
print('\n'.join(lines))
