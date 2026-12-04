r"""vlc-rt: the portable VLC media player RT folder (what Setup embeds, and the zip for people who do not install).

usage: python -I -B make-package.py <arch arm32|x86|x64> <bin dir with vlc.exe + libvlc.dll> <out dir (new)>
  vlc.exe, libvlc.dll          the final build (arm32: build\arm32-pgo\link)
  VlcRT-icons.dll              the program and file type icons in every RT colour (branding\out\icons-<arch>)
  lua, skins, locale, hrtfs    VLC's data, as the official zip has it (install\arm32: the same for every target)
  COPYING.txt, AUTHORS.txt     VLC's licence (GPL-2.0-or-later) and authors
  README.txt                   short notes (VLC RT)
"""
import os
import shutil
import sys

arch, bindir, out = sys.argv[1], sys.argv[2], sys.argv[3]
if os.path.exists(out):
    sys.exit('%s exists' % out)
SRC = 'F:/vlc-rt/src/vlc-3.0.24'
INST = 'F:/vlc-rt/install/arm32'
icons = 'F:/vlc-rt/branding/out/icons-%s/VlcRT-icons.dll' % ('x86' if arch == 'x86' else arch)
files = {
    'vlc.exe': os.path.join(bindir, 'vlc.exe'),
    'libvlc.dll': os.path.join(bindir, 'libvlc.dll'),
    'VlcRT-icons.dll': icons,
}
trees = {
    'lua': [INST + '/lib/vlc/lua', INST + '/share/vlc/lua'],
    'skins': [INST + '/share/vlc/skins2'],
    'hrtfs': [SRC + '/share/hrtfs'],
    'locale': [INST + '/share/locale'],
}
for p in list(files.values()) + [x for v in trees.values() for x in v]:
    if not os.path.exists(p):
        sys.exit('missing ' + p)
os.makedirs(out)
for dst, src in files.items():
    shutil.copy2(src, os.path.join(out, dst))
for dst, srcs in trees.items():
    for s in srcs:
        shutil.copytree(s, os.path.join(out, dst), dirs_exist_ok=True)


def text(dst, t):
    open(os.path.join(out, dst), 'w', encoding='utf-8', newline='').write(t.replace('\r\n', '\n').replace('\n', '\r\n'))


text('COPYING.txt', open(os.path.join(SRC, 'COPYING'), encoding='utf-8', errors='replace').read())
text('AUTHORS.txt', open(os.path.join(SRC, 'AUTHORS'), encoding='utf-8', errors='replace').read())
text('README.txt', open('F:/vlc-rt/docs/package-README.txt', encoding='utf-8').read())
n = sum(len(fs) for _, _, fs in os.walk(out))
size = sum(os.path.getsize(os.path.join(dp, f)) for dp, _, fs in os.walk(out) for f in fs)
print('%s: %d files, %.1f MB' % (out, n, size / 1e6))
