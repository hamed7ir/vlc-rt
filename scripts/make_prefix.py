"""Make a VLC contrib prefix from our FFmpeg build (+ the zlib and dav1d it was built with).

usage: python -I make_prefix.py <arm32|x86> <ffmpeg dist variant: plain|use> <out prefix dir>
       python -I make_prefix.py fixpc <prefix dir>      (only the .pc rewrite, on an existing prefix)
Copies include/, lib/*.lib|*.a and lib/pkgconfig/*.pc from F:/vlc-rt/ffmpeg-rt/dist/all-<arch>-<variant> and
F:/vlc-rt/ffmpeg-rt/build/prefix-<arch> (zlib, dav1d) into <out>, and rewrites every .pc so that its prefix is
<out> written F:/... (MSYS tools and native tools both read that), and bare "z.lib ws2_32.lib" in Libs become
"-lz -lws2_32": libtool puts a bare name into the module archive as a member (llvm-ar: no such file). Refuses an
existing <out>.
"""
import os
import re
import shutil
import sys


def rewrite_pc(p, out):
    t = open(p, encoding='utf-8').read()
    t = re.sub(r'^prefix=.*$', 'prefix=' + out, t, flags=re.M)
    t = re.sub(r'^(exec_prefix|libdir|includedir)=(?!\$\{).*$',
               lambda m: m.group(1) + '=' + {'exec_prefix': '${prefix}', 'libdir': '${prefix}/lib',
                                             'includedir': '${prefix}/include'}[m.group(1)], t, flags=re.M)
    t = re.sub(r'^(Libs(?:\.private)?:)(.*)$',
               lambda m: m.group(1) + re.sub(r'(?<!\S)([A-Za-z0-9_+.-]+)\.lib(?!\S)', r'-l\1', m.group(2)),
               t, flags=re.M)
    # -lX means X.lib to clang's msvc driver; meson names dav1d's static lib libdav1d.lib (dav1d.pc says -ldav1d)
    libdir = os.path.join(out, 'lib')

    def fix_l(m):
        n = m.group(1)
        if not os.path.exists(os.path.join(libdir, n + '.lib')) and os.path.exists(os.path.join(libdir, 'lib' + n + '.lib')):
            return '-llib' + n
        return m.group(0)
    t = re.sub(r'^(Libs(?:\.private)?:.*)$',
               lambda m: re.sub(r'(?<!\S)-l([A-Za-z0-9_+.-]+)(?!\S)', fix_l, m.group(1)), t, flags=re.M)
    open(p, 'w', encoding='utf-8', newline='\n').write(t)


if sys.argv[1] == 'fixpc':
    out = os.path.abspath(sys.argv[2]).replace('\\', '/')
    d = os.path.join(out, 'lib', 'pkgconfig')
    for f in sorted(os.listdir(d)):
        rewrite_pc(os.path.join(d, f), out)
    print('prefix %s: .pc files rewritten' % out)
    sys.exit(0)

arch, variant, out = sys.argv[1:4]
out = os.path.abspath(out).replace('\\', '/')
if os.path.exists(out):
    sys.exit('%s exists' % out)
srcs = ['F:/vlc-rt/ffmpeg-rt/build/prefix-%s' % arch, 'F:/vlc-rt/ffmpeg-rt/dist/all-%s-%s' % (arch, variant)]
for s in srcs:
    if not os.path.isdir(s):
        sys.exit('no ' + s)
    for sub in ('include', 'lib'):
        for root, dirs, files in os.walk(os.path.join(s, sub)):
            rel = os.path.relpath(root, s)
            if 'cmake' in rel.split(os.sep):
                continue
            os.makedirs(os.path.join(out, rel), exist_ok=True)
            for f in files:
                shutil.copy2(os.path.join(root, f), os.path.join(out, rel, f))
n = 0
for f in os.listdir(os.path.join(out, 'lib', 'pkgconfig')):
    rewrite_pc(os.path.join(out, 'lib', 'pkgconfig', f), out)
    n += 1
print('prefix %s: %d .pc files rewritten' % (out, n))
for f in sorted(os.listdir(os.path.join(out, 'lib'))):
    if f.endswith(('.lib', '.a')):
        print('  lib/%s %d' % (f, os.path.getsize(os.path.join(out, 'lib', f))))
