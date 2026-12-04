r"""vlc-rt: put device kit 5 (the rest of the libraries) together; pack it afterwards with scripts\pack7z.sh.

usage: python -I -B assemble_kit5.py <kit dir (new)> [<arch, default arm32>]
bin = vlc.exe + libvlc.dll (build\<arch>\link) + kitrun.exe + VLC's data the way the official zip has it: lua\
(lib\vlc\lua + share\vlc\lua), skins\ (share\vlc\skins2), hrtfs\ (the source's share\hrtfs, spatialaudio's default),
locale\ (share\locale: <lang>\LC_MESSAGES\vlc.mo), all from "make install" into install\<arch>. clips =
kit\clips5 (gen_clips5.py). run-auto.cmd, run-ui.cmd, run-lang.cmd, README.txt with CRLF line ends.
"""
import os
import shutil
import sys

kit = sys.argv[1]
arch = sys.argv[2] if len(sys.argv) > 2 else 'arm32'
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
B = 'F:/vlc-rt/build/%s/link' % arch
INST = 'F:/vlc-rt/install/%s' % arch
SRC = 'F:/vlc-rt/kit-src/vlckit5'
files = {
    'bin/vlc.exe': B + '/vlc.exe',
    'bin/libvlc.dll': B + '/libvlc.dll',
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % ('x86' if arch == 'x86' else 'arm'),
}
trees = {
    'bin/lua': [INST + '/lib/vlc/lua', INST + '/share/vlc/lua'],
    'bin/skins': [INST + '/share/vlc/skins2'],
    # make install does not install it (EXTRA_DIST only); official package.mak copies share/hrtfs from the source
    'bin/hrtfs': ['F:/vlc-rt/src/vlc-3.0.24/share/hrtfs'],
    'bin/locale': [INST + '/share/locale'],
    'clips': ['F:/vlc-rt/kit/clips5'],
}
for src in files.values():
    if not os.path.isfile(src):
        sys.exit('missing ' + src)
for srcs in trees.values():
    for s in srcs:
        if not os.path.isdir(s):
            sys.exit('missing ' + s)
for dst, src in files.items():
    os.makedirs(os.path.dirname(os.path.join(kit, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(kit, dst))
for dst, srcs in trees.items():
    for s in srcs:
        shutil.copytree(s, os.path.join(kit, dst), dirs_exist_ok=True)
for must in ('bin/lua/intf/dumpmeta.luac', 'bin/skins/default.vlt', 'bin/hrtfs/dodeca_and_7channel_3DSL_HRTF.sofa',
             'bin/locale/de/LC_MESSAGES/vlc.mo'):
    if not os.path.isfile(os.path.join(kit, must)):
        sys.exit('kit lacks ' + must)
for name in ('run-auto.cmd', 'run-ui.cmd', 'run-lang.cmd', 'README.txt'):
    t = open(os.path.join(SRC, name), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(kit, name), 'w', encoding='utf-8', newline='').write(t)
print('%s: %d files from %s' % (kit, sum(len(fs) for _, _, fs in os.walk(kit)), B))
