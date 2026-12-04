r"""Put the FFmpeg benchmark kit together in <dest> (a new folder).

usage: python -I assemble_bench.py <dest> <arm|x86>
  arm = the tablet kit: bin-pgo (all-arm32-use), bin-plain (all-arm32-plain), bin-release (the published ffmpeg-rt
        9.0.2 arm32 zip, its sha256 checked), bin\kitrun.exe
  x86 = server dry run of the script: the x86 plain build in all three slots
Text files get CRLF. Writes MANIFEST.txt (sha256 of every file).
"""
import hashlib
import os
import shutil
import sys
import zipfile

dest, arch = sys.argv[1:3]
HERE = os.path.dirname(os.path.abspath(__file__))
if os.path.exists(dest):
    sys.exit('%s exists: give a new folder' % dest)
for d in ('bin', 'bin-pgo', 'bin-plain', 'bin-release', 'clips'):
    os.makedirs(os.path.join(dest, d))


def crlf(a, b, text=None):
    t = (text if text is not None else open(a, encoding='utf-8').read()).replace('\r\n', '\n')
    with open(b, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(t)


def sha(p):
    return hashlib.sha256(open(p, 'rb').read()).hexdigest()


crlf(os.path.join(HERE, 'run-bench.cmd'), os.path.join(dest, 'run-bench.cmd'))
crlf(os.path.join(HERE, 'README.txt'), os.path.join(dest, 'README.txt'))
crlf(None, os.path.join(dest, 'clips', 'README.txt'),
     'every file in this folder is decoded by run-bench.cmd. add your own clips here (for example a hevc 10-bit\n'
     'file); 15 seconds of each are decoded, so short clips are fine.\n')
FF = 'F:/vlc-rt/ffmpeg-rt/dist'
if arch == 'arm':
    shutil.copy2(FF + '/all-arm32-use/bin/ffmpeg.exe', os.path.join(dest, 'bin-pgo'))
    shutil.copy2(FF + '/all-arm32-plain/bin/ffmpeg.exe', os.path.join(dest, 'bin-plain'))
    z = 'F:/kodi-rt/release/ffmpeg-rt-release/ffmpeg-9.0.2-rt-arm32.zip'
    want = open(z + '.sha256', encoding='utf-8').read().split()[0]
    if sha(z) != want:
        sys.exit('release zip sha256 mismatch')
    with zipfile.ZipFile(z) as zf:
        for n in zf.namelist():
            if n.startswith('ffmpeg-9.0.2-rt-arm32/bin/') and n.endswith(('.dll', '.exe')):
                with zf.open(n) as s, open(os.path.join(dest, 'bin-release', os.path.basename(n)), 'wb') as o:
                    shutil.copyfileobj(s, o)
    shutil.copy2('F:/vlc-rt/kit-src/kitrun/arm/kitrun.exe', os.path.join(dest, 'bin'))
else:
    for b in ('bin-pgo', 'bin-plain', 'bin-release'):
        shutil.copy2(FF + '/all-x86-plain/bin/ffmpeg.exe', os.path.join(dest, b))
    shutil.copy2('F:/vlc-rt/kit-src/kitrun/x86/kitrun.exe', os.path.join(dest, 'bin'))
for src in ('F:/vlc-rt/kit/ffmpeg-pgo-kit/media/vp9_480p60_opus_bbb.mkv', 'F:/vlc-rt/dl/clips/vp9_720p60_opus_bbb.mkv',
            'F:/vlc-rt/dl/clips/vp9_1080p60_opus_bbb.mkv', 'F:/vlc-rt/kit/ffmpeg-pgo-kit/media/h264-high_720p_aac_sintel.mp4',
            'F:/vlc-rt/kit/ffmpeg-pgo-kit/media/h264-high_1080p_aac_sintel.mp4'):
    shutil.copy2(src, os.path.join(dest, 'clips'))
lines = ['ffmpeg benchmark kit (%s)' % arch, '']
for root, _, files in os.walk(dest):
    for f in sorted(files):
        p = os.path.join(root, f)
        lines.append('%s  %10d  %s' % (sha(p), os.path.getsize(p), os.path.relpath(p, dest).replace('\\', '/')))
crlf(None, os.path.join(dest, 'MANIFEST.txt'), '\n'.join(lines) + '\n')
print('\n'.join(lines))
