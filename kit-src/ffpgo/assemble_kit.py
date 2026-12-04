"""Put the FFmpeg PGO kit together in <dest> (fresh folder): scripts, readmes, test lists, media, fate, binaries.

usage: python -I assemble_kit.py <generated kit dir> <dest dir> <arm|x86>
  arm = the device kit (instrumented ARM32 ffmpeg.exe + ARM32 kitrun.exe)
  x86 = the server dry run (x86 ffmpeg.exe + x86 kitrun.exe), same lists
Text files get CRLF (Notepad before Windows 10 1809 shows LF-only files as one line). Writes MANIFEST.txt.
"""
import hashlib
import os
import shutil
import sys

src, dest, arch = sys.argv[1:4]
HERE = os.path.dirname(os.path.abspath(__file__))
BIN = {
    'arm': ('F:/vlc-rt/ffmpeg-rt/dist/all-arm32-instr/bin/ffmpeg.exe', 'F:/vlc-rt/kit-src/kitrun/arm/kitrun.exe'),
    'x86': ('F:/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe', 'F:/vlc-rt/kit-src/kitrun/x86/kitrun.exe'),
}[arch]
if os.path.exists(dest):
    sys.exit('%s exists: give a new folder' % dest)
os.makedirs(os.path.join(dest, 'bin'))
os.makedirs(os.path.join(dest, 'tests'))
os.makedirs(os.path.join(dest, 'extra'))


def crlf_copy(a, b):
    t = open(a, encoding='utf-8').read().replace('\r\n', '\n')
    with open(b, 'w', encoding='utf-8', newline='\r\n') as f:
        f.write(t)


crlf_copy(os.path.join(HERE, 'run-pgo.cmd'), os.path.join(dest, 'run-pgo.cmd'))
crlf_copy(os.path.join(HERE, 'README.txt'), os.path.join(dest, 'README.txt'))
crlf_copy(os.path.join(HERE, 'extra-README.txt'), os.path.join(dest, 'extra', 'README.txt'))
for f in os.listdir(os.path.join(src, 'tests')):
    if f.endswith('.txt'):
        crlf_copy(os.path.join(src, 'tests', f), os.path.join(dest, 'tests', f))
shutil.copytree(os.path.join(src, 'media'), os.path.join(dest, 'media'))
# only the FATE files a command uses (the suite's reference .pcm / md5sum files and formats this build can't
# decode stay out), plus their lines of the download manifest
import re
used = set()
for f in os.listdir(os.path.join(dest, 'tests')):
    if f.endswith('.txt'):
        for line in open(os.path.join(dest, 'tests', f), encoding='utf-8'):
            used.update(m.group(1) for m in re.finditer(r'"?(fate\\[^"\s]+)"?', line))
for rel in sorted(used):
    s = os.path.join(src, rel)
    d = os.path.join(dest, rel)
    os.makedirs(os.path.dirname(d), exist_ok=True)
    shutil.copy2(s, d)
man = [l for l in open(os.path.join(src, 'fate', 'MANIFEST.tsv'), encoding='utf-8')
       if 'fate\\' + l.split('\t')[0].replace('/', '\\') in used]
with open(os.path.join(dest, 'fate', 'MANIFEST.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.writelines(man)
for b in BIN:
    shutil.copy2(b, os.path.join(dest, 'bin', os.path.basename(b)))

lines = ['ffmpeg pgo kit (%s)' % arch, '']
for root, _, files in os.walk(dest):
    for f in sorted(files):
        p = os.path.join(root, f)
        rel = os.path.relpath(p, dest).replace('\\', '/')
        if rel.startswith(('bin/', 'run-pgo', 'tests/', 'README')):
            lines.append('%s  %10d  %s' % (hashlib.sha256(open(p, 'rb').read()).hexdigest(), os.path.getsize(p), rel))
nfate = sum(len(fs) for _, _, fs in os.walk(os.path.join(dest, 'fate')))
nmedia = len(os.listdir(os.path.join(dest, 'media')))
lines += ['', 'media: %d files, fate: %d files (fate/MANIFEST.tsv has their sha256 and urls)' % (nmedia, nfate)]
with open(os.path.join(dest, 'MANIFEST.txt'), 'w', encoding='utf-8', newline='\r\n') as f:
    f.write('\n'.join(lines) + '\n')
print('\n'.join(lines))
