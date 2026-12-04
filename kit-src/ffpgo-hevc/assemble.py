"""vlc-rt: put the HEVC PGO top-up kit together in <dest> (fresh folder).

usage: python -I assemble.py <dest dir> <arm|x86>
  arm = device kit: the 11-30 INSTRUMENTED ARM32 ffmpeg.exe (dist/all-arm32-instr, sha256 4e3ea61c...) + ARM32 kitrun
  x86 = server dry run: x86 ffmpeg.exe (dist/all-x86-plain) + x86 kitrun, same lists and clips
media = the four x265 Sintel clips (F:/vlc-rt/media/hevc); tests from gen_tests.py; text files with CRLF; MANIFEST.txt.
"""
import hashlib
import os
import shutil
import subprocess
import sys

dest, arch = sys.argv[1], sys.argv[2]
if os.path.exists(dest):
    sys.exit('%s exists' % dest)
SRC = 'F:/vlc-rt/kit-src/ffpgo-hevc'
FF = {'arm': 'F:/vlc-rt/ffmpeg-rt/dist/all-arm32-instr/bin/ffmpeg.exe',
      'x86': 'F:/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe'}[arch]
KR = 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % arch
MEDIA = 'F:/vlc-rt/media/hevc'
os.makedirs(os.path.join(dest, 'bin'))
shutil.copy2(FF, os.path.join(dest, 'bin', 'ffmpeg.exe'))
shutil.copy2(KR, os.path.join(dest, 'bin', 'kitrun.exe'))
os.makedirs(os.path.join(dest, 'media'))
for f in sorted(os.listdir(MEDIA)):
    if f.endswith('.mp4'):
        shutil.copy2(os.path.join(MEDIA, f), os.path.join(dest, 'media', f))
subprocess.run([sys.executable, '-I', os.path.join(SRC, 'gen_tests.py'), os.path.join(dest, 'media'),
                os.path.join(dest, 'tests')], check=True)
os.makedirs(os.path.join(dest, 'extra'))
os.makedirs(os.path.join(dest, 'fate'))


def crlf(src, dst):
    t = open(src, encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(dst, 'w', encoding='utf-8', newline='').write(t)


crlf(os.path.join(SRC, 'run-pgo.cmd'), os.path.join(dest, 'run-pgo.cmd'))
crlf(os.path.join(SRC, 'README.txt'), os.path.join(dest, 'README.txt'))
crlf('F:/vlc-rt/kit-src/ffpgo/extra-README.txt', os.path.join(dest, 'extra', 'README.txt'))
for f in os.listdir(os.path.join(dest, 'tests')):
    p = os.path.join(dest, 'tests', f)
    crlf(p, p)
rows = []
for root, dirs, fs in os.walk(dest):
    for f in sorted(fs):
        p = os.path.join(root, f)
        rows.append('%s  %s' % (hashlib.sha256(open(p, 'rb').read()).hexdigest(), os.path.relpath(p, dest).replace('\\', '/')))
open(os.path.join(dest, 'MANIFEST.txt'), 'w', newline='\r\n').write('\n'.join(rows) + '\n')
print('%s: %d files (%s)' % (dest, len(rows) + 1, arch))
