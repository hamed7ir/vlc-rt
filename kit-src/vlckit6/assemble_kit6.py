r"""vlc-rt: put device kit 6 (NEON 10-bit converter a/b) together; pack it afterwards with scripts\pack7z.sh.

usage: python -I -B assemble_kit6.py <kit dir (new)> [<arch, default arm32>]
bin = vlc.exe + libvlc.dll (build\<arch>\link, with the swscale fast path) + kitrun.exe (prints cpu=) +
test_fast10.exe (kit-src\fast10test\<arch>); clips = the two sintel hevc main10 clips (kit 2's);
run-bench.cmd + README.txt with CRLF line ends. no lua/skins/locale: the bench runs vlc with -I dummy.
"""
import os
import shutil
import sys

kit = sys.argv[1]
arch = sys.argv[2] if len(sys.argv) > 2 else 'arm32'
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
B = 'F:/vlc-rt/build/%s/link' % arch
CL = 'F:/vlc-rt/kit/vlc-rt-kit2-hevc-20261130/clips'
SRC = 'F:/vlc-rt/kit-src/vlckit6'
files = {
    'bin/vlc.exe': B + '/vlc.exe',
    'bin/libvlc.dll': B + '/libvlc.dll',
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % ('x86' if arch == 'x86' else 'arm'),
    'bin/test_fast10.exe': 'F:/vlc-rt/kit-src/fast10test/%s/test_fast10.exe' % arch,
    'clips/hevc-main10_1080p_aac_sintel.mp4': CL + '/hevc-main10_1080p_aac_sintel.mp4',
    'clips/hevc-main10_720p_aac_sintel.mp4': CL + '/hevc-main10_720p_aac_sintel.mp4',
}
for src in files.values():
    if not os.path.isfile(src):
        sys.exit('missing ' + src)
for dst, src in files.items():
    os.makedirs(os.path.dirname(os.path.join(kit, dst)), exist_ok=True)
    shutil.copy2(src, os.path.join(kit, dst))
for name in ('run-bench.cmd', 'README.txt'):
    t = open(os.path.join(SRC, name), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(kit, name), 'w', encoding='utf-8', newline='').write(t)
print('%s: %d files from %s' % (kit, sum(len(fs) for _, _, fs in os.walk(kit)), B))
