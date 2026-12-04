r"""vlc-rt: our changes to the VLC 3.0.24 tree as a patch series for the source repo (hamed7ir/vlc-rt), checked.

usage: python -I -B export-patches.py <out folder (new)>
The VLC tree src\vlc-3.0.24 is a git repo whose one commit (7508256) is the official release tarball; our changes
are not committed there. Every changed or new file goes into exactly one patch of SERIES (the script stops when a
file fits none or two). Then the series is applied with git apply to a fresh copy of the tarball commit and the
result must equal our tree, file by file.
"""
import fnmatch
import os
import shutil
import subprocess
import sys

TREE = 'F:/vlc-rt/src/vlc-3.0.24'
BASE = '7508256'
out = sys.argv[1]
if os.path.exists(out):
    sys.exit('%s exists' % out)

# (file name, subject, text in his voice, path patterns)
SERIES = [
    ('0001-contrib-rules-for-clang-msvc.patch', 'contrib: build vlc\'s libraries with clang for the msvc abi',
     'vlc\'s own contrib system builds every library vlc rt has, with llvm-rt 2.4 clang and the msvc static crt\n'
     'instead of mingw. the changes are inside VLCRT=1 branches (contrib/src/vlcrt/rules.mak sets it up), so a\n'
     'normal mingw build is not touched. the small source patches next to the rules are vlcrt-*.patch: ssize_t,\n'
     'asprintf, localtime_r and the like that msvc does not have.',
     ['contrib/*']),
    ('0002-msvc-abi-fixes.patch', 'core, modules: build with clang for the msvc abi',
     'small fixes where vlc leans on mingw: headers, types and functions msvc names differently, and a few\n'
     'windows modules (dshow, wasapi, dmo, dxva, direct3d9) that use mingw\'s versions of sdk headers. configure\n'
     'leaves out gnu ld\'s x64 image base for vlc rt: lld-link reads the address for a file.',
     ['configure', 'configure.ac', 'include/*', 'src/win32/*', 'src/stream_output/*', 'modules/access/*',
      'modules/codec/*', 'modules/logger/*',
      'modules/misc/*', 'modules/services_discovery/*', 'modules/video_chroma/d3d9_fmt.h', 'modules/video_filter/*',
      'modules/video_output/*']),
    ('0003-libvlc-language-with-two-crts.patch', 'libvlc: take the language from windows, not from the crt',
     'vlc.exe and libvlc.dll each have their own static crt, so each has its own copy of the environment. vlc.exe\n'
     'put the language there, but the translations are read in libvlc.dll. libvlc.dll now copies LANG, LANGUAGE,\n'
     'LC_ALL and LC_MESSAGES from windows before it loads the translations.',
     ['src/libvlc.c']),
    ('0004-neon-10bit-to-8bit-converter.patch', 'swscale: a neon fast path for 10-bit to 8-bit',
     'the 10-bit planar formats to their 8-bit ones, with the same dither as ffmpeg\'s swscale, bit-exact. neon on\n'
     'arm32, plain c elsewhere; 2.5x faster than swscale on a surface 2. --no-swscale-fast10 turns it off.',
     ['modules/video_chroma/swscale.c', 'modules/video_chroma/vlcrt_10to8.h']),
    ('0005-rt-looks.patch', 'qt: the rt looks',
     'the rt colours of 7-zip rt and notepad++ rt (kodi rt purple first), or vlc classic. an rt colour draws the\n'
     'whole interface dark in that colour with fusion, slightly bigger for touch, with the toolbar glyphs, the seek\n'
     'bar and the cone in the colour (vlcrt-icons.dll). vlc classic is vlc\'s own look; it is also the fallback\n'
     'when vlcrt-icons.dll is missing. tools > preferences > interface > look; setup\'s choice is the default.\n'
     'in a setup install the shortcuts, taskbar pins and file icons follow the colour.',
     ['modules/gui/qt/*']),
]


def git(*a, cwd=TREE):
    return subprocess.run(['git', *a], cwd=cwd, capture_output=True, text=True, check=True).stdout


changed = [l[3:] for l in git('status', '--porcelain', '--untracked-files=all').splitlines() if l.strip()]
new = {l[3:] for l in git('status', '--porcelain', '--untracked-files=all').splitlines() if l.startswith('??')}
groups = {s[0]: [] for s in SERIES}
for f in changed:
    hits = [s[0] for s in SERIES if any(fnmatch.fnmatch(f, p) for p in s[3])]
    if f.startswith('modules/video_chroma/swscale.c') or f.startswith('modules/video_chroma/vlcrt_10to8.h'):
        hits = ['0004-neon-10bit-to-8bit-converter.patch']
    if len(hits) != 1:
        sys.exit('%s fits %d patches: %s' % (f, len(hits), hits))
    groups[hits[0]].append(f)

os.makedirs(out)
for name, subject, text, _ in SERIES:
    files = sorted(groups[name])
    if not files:
        sys.exit(name + ' has no files')
    body = ''
    for f in files:
        if f in new:
            r = subprocess.run(['git', 'diff', '--no-index', '--binary', '--', '/dev/null', f], cwd=TREE,
                               capture_output=True, text=True)
            d = r.stdout.replace('b//dev/null', 'b/' + f)
        else:
            d = git('diff', '--binary', BASE, '--', f)
        body += d
    head = 'From: VLC RT\nSubject: [PATCH] %s\n\n%s\n\nfiles: %d\n---\n' % (subject, text, len(files))
    open(os.path.join(out, name), 'w', encoding='utf-8', newline='\n').write(head + body)
    print('%s: %d files' % (name, len(files)))

# check: the series on a fresh copy of the tarball commit gives our tree
chk = os.path.join(os.environ.get('TEMP', 'F:/vlc-rt/tmp'), 'vlcrt-patch-check')
if os.path.exists(chk):
    shutil.move(chk, chk + '.old-%d' % os.getpid())
os.makedirs(chk)
subprocess.run('git archive %s | tar -x -C "%s"' % (BASE, chk.replace('\\', '/')), cwd=TREE, shell=True, check=True)
for name, *_ in SERIES:
    r = subprocess.run(['git', 'apply', '--whitespace=nowarn', os.path.join(os.path.abspath(out), name)], cwd=chk,
                       capture_output=True, text=True)
    if r.returncode:
        sys.exit('%s does not apply: %s' % (name, r.stderr[:500]))
bad = []
for f in changed:
    a = open(os.path.join(TREE, f), 'rb').read()
    p = os.path.join(chk, f)
    b = open(p, 'rb').read() if os.path.exists(p) else None
    if a != b:
        bad.append(f)
if bad:
    sys.exit('differs after applying: %s' % bad[:10])
print('check: the series on the 3.0.24 tarball gives our tree (%d files)' % len(changed))
