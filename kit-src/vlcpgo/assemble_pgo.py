r"""vlc-rt: put the whole-VLC PGO training kit together (PLAN.md 4c); pack it afterwards with scripts\pack7z.sh.

usage: python -I -B assemble_pgo.py <kit dir (new)> [<arch, default arm32> [<bin source dir>]]
bin      = the counting build: vlc.exe + libvlc.dll (build\<arch>-instr\link: VLC, FFmpeg and, when built with it,
           the Qt RT counting sdk), kitrun.exe, and VLC's data from install\<arch> like the normal kits (lua, skins,
           hrtfs, locale)
clips    = kit 4 and kit 5 clips + the two sintel hevc main10 clips
media, fate = the media files and the 470 FFmpeg test samples of the FFmpeg PGO kit (ffmpeg-pgo-kit-20261130)
lists    = playlists of those (relative URI references, which VLC resolves against the playlist): main-*.m3u (8 s
           each), fate-NN.m3u (2 s each, 40 per list: one crash costs one list, a process writes its counts at exit)
run-pgo.cmd, run-pgo-ui.cmd, README.txt with CRLF.
"""
import os
import shutil
import sys
import urllib.parse

kit = sys.argv[1]
arch = sys.argv[2] if len(sys.argv) > 2 else 'arm32'
if os.path.exists(kit):
    sys.exit('%s exists' % kit)
# 3rd argument: another bin source (the server dry run: python -I -B assemble_pgo.py <dir> x86 F:/vlc-rt/build/x86/link)
B = sys.argv[3] if len(sys.argv) > 3 else 'F:/vlc-rt/build/%s-instr/link' % arch
# VLC's data is the same for both targets (lua: 32-bit little-endian bytecode, skins, translations); install\arm32
# is the complete one (install\x86 has no skins2)
INST = 'F:/vlc-rt/install/arm32'
FK = 'F:/vlc-rt/kit/ffmpeg-pgo-kit-20261130'
SRC = 'F:/vlc-rt/kit-src/vlcpgo'
files = {
    'bin/vlc.exe': B + '/vlc.exe',
    'bin/libvlc.dll': B + '/libvlc.dll',
    # x64: the x86 kitrun (it only starts vlc.exe and waits; WOW64 starts the 64-bit vlc.exe)
    'bin/kitrun.exe': 'F:/vlc-rt/kit-src/kitrun/%s/kitrun.exe' % ('x86' if arch in ('x86', 'x64') else 'arm'),
}
trees = {
    'bin/lua': [INST + '/lib/vlc/lua', INST + '/share/vlc/lua'],
    'bin/skins': [INST + '/share/vlc/skins2'],
    'bin/hrtfs': ['F:/vlc-rt/src/vlc-3.0.24/share/hrtfs'],
    'bin/locale': [INST + '/share/locale'],
    'clips': ['F:/vlc-rt/kit/clips4', 'F:/vlc-rt/kit/clips5'],
    'media': [FK + '/media'],
    'fate': [FK + '/fate'],
}
hevc = ['hevc-main10_1080p_aac_sintel.mp4', 'hevc-main10_720p_aac_sintel.mp4']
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
for h in hevc:
    shutil.copy2('F:/vlc-rt/kit/vlc-rt-kit2-hevc-20261130/clips/' + h, os.path.join(kit, 'clips', h))

# playlists: VLC resolves relative entries against the playlist's folder
lists = os.path.join(kit, 'lists')
os.makedirs(lists)
# side files (picked up next to their video, or shown over a clip by run-pgo.cmd) and the samples' manifest
skip = ('.txt', '.md', '.tsv', '.srt', '.sub', '.vtt', '.ass', '.ssa', '.idx')
# samples VLC 3.0.24 never finishes (a busy loop until kitrun's time limit; the whole list's counts would be lost):
# found by the server dry run, every sample alone (kit-src\vlcpgo\HANGS.txt has the timings)
hang = {
    'fate/mov/frag-recording-negative-cts.mov',   # mp4 demux spins at 100% cpu after "invalid sized 0 box mdat"
}


def media_of(folder):
    out = []
    for root, _, fs in os.walk(os.path.join(kit, folder)):
        for f in sorted(fs):
            if os.path.relpath(os.path.join(root, f), kit).replace(os.sep, '/') in hang:
                continue
            if not f.lower().endswith(skip):
                # a relative URI reference (forward slashes, percent-encoded): VLC's m3u reader resolves those
                # against the playlist; a Windows path with backslashes would only work by accident
                rel = os.path.relpath(os.path.join(root, f), lists).replace(os.sep, '/')
                out.append(urllib.parse.quote(rel, safe='/'))
    return sorted(out)


def write_list(name, entries):
    with open(os.path.join(lists, name), 'w', encoding='utf-8', newline='\r\n') as fp:
        fp.write('#EXTM3U\n')
        for e in entries:
            fp.write(e + '\n')


main = media_of('clips') + media_of('media')
for i in range(0, len(main), 12):
    write_list('main-%02d.m3u' % (i // 12 + 1), main[i:i + 12])
fate = media_of('fate')
for i in range(0, len(fate), 40):
    write_list('fate-%02d.m3u' % (i // 40 + 1), fate[i:i + 40])
# the subtitle files of the fate set: run-pgo.cmd shows each over clip 01 (--sub-file)
for name in ('run-pgo.cmd', 'run-pgo-ui.cmd', 'README.txt'):
    t = open(os.path.join(SRC, name), encoding='utf-8').read().replace('\r\n', '\n').replace('\n', '\r\n')
    open(os.path.join(kit, name), 'w', encoding='utf-8', newline='').write(t)
print('%s: %d files, %d main entries, %d fate entries (%d lists)' % (
    kit, sum(len(fs) for _, _, fs in os.walk(kit)), len(main), len(fate), len(os.listdir(lists))))
