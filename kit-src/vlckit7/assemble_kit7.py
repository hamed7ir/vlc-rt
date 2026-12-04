r"""vlc-rt: put device kit 7 (NEON 10-bit HEVC: SAO + weighted prediction) together; pack with scripts\pack7z.sh.

usage: python -I -B assemble_kit7.py <kit dir (new)> [<arch, default arm32>]
bin     = new vlc.exe + libvlc.dll (build\<arch>\link, FFmpeg with the new NEON), kitrun.exe, checkasm.exe and
          ffmpeg.exe from ffmpeg-rt's all-<arch>-plain build (same source)
bin-old = kit 6's vlc.exe + libvlc.dll, and the ffmpeg.exe from before the change (kit-src\hevc10neon\old)
clips   = the two sintel hevc main10 clips; run-test.cmd + README.txt with CRLF.
"""
import os
import shutil
import sys

kit = sys.argv[1]
arch = sys.argv[2] if len(sys.argv) > 2 else 'arm32'
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
B = 'F:/vlc-rt/build/%s/link' % arch
FB = 'F:/vlc-rt/ffmpeg-rt/build/all-%s-plain' % arch
OLD = 'F:/vlc-rt/kit/vlc-rt-kit6-neon10-20261202/bin' if arch == 'arm32' else 'F:/vlc-rt/tmp/kit6-x86/bin'
OLDFF = 'F:/vlc-rt/kit-src/hevc10neon/old/ffmpeg.exe' if arch == 'arm32' else FB + '/ffmpeg.exe'
CL = 'F:/vlc-rt/kit/vlc-rt-kit2-hevc-20261130/clips'
SRC = 'F:/vlc-rt/kit-src/vlckit7'
files = {
    'bin/vlc.exe': B + '/vlc.exe',
    'bin/libvlc.dll': B + '/libvlc.dll',
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % ('x86' if arch == 'x86' else 'arm'),
    'bin/checkasm.exe': FB + '/tests/checkasm/checkasm.exe',
    'bin/ffmpeg.exe': FB + '/ffmpeg.exe',
    'bin-old/vlc.exe': OLD + '/vlc.exe',
    'bin-old/libvlc.dll': OLD + '/libvlc.dll',
    'bin-old/ffmpeg.exe': OLDFF,
    'clips/hevc-main10_1080p_aac_sintel.mp4': CL + '/hevc-main10_1080p_aac_sintel.mp4',
    'clips/hevc-main10_720p_aac_sintel.mp4': CL + '/hevc-main10_720p_aac_sintel.mp4',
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
