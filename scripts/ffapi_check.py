"""Which FFmpeg identifiers used by VLC's FFmpeg modules are missing from a given FFmpeg's installed headers.

usage: python -I ffapi_check.py <ffmpeg include dir> <vlc file> ...
Prints each missing identifier with the VLC lines that use it, so version-guarded old code can be told apart from
real breaks by reading the guard.
"""
import os
import re
import sys

inc, files = sys.argv[1], sys.argv[2:]
hdr = ''
for root, _, fs in os.walk(inc):
    for f in fs:
        if f.endswith('.h'):
            hdr += open(os.path.join(root, f), encoding='utf-8', errors='replace').read() + '\n'
known = set(re.findall(r'\b\w+\b', hdr))
pat = re.compile(r'\b((?:av|avcodec|avformat|avio|avutil|sws|swr|pp|ff)_\w+|'
                 r'(?:AV|SWS|PP|FF|AVERROR|AVFMT|AVSEEK|AVMEDIA|AVIO|AVCOL|AVCHROMA|AVPALETTE|AVDISCARD|AVSTREAM|'
                 r'AVFMTCTX|AVPROBE|CODEC|LIBAV|LIBSW|LIBPOSTPROC)_\w+|AV[A-Z][A-Za-z0-9]+)\b')
# names VLC defines itself (macros/helpers in its own headers) are not FFmpeg API
own = set()
for f in files:
    t = open(f, encoding='utf-8', errors='replace').read()
    own |= set(re.findall(r'#\s*define\s+(\w+)', t))
    own |= set(re.findall(r'^\s*(?:static\s+)?(?:inline\s+)?[\w\s\*]+?\b(\w+)\s*\(', t, re.M))
miss = {}
for f in files:
    for n, line in enumerate(open(f, encoding='utf-8', errors='replace'), 1):
        for m in pat.finditer(line):
            name = m.group(1)
            if name in known or name in own:
                continue
            miss.setdefault(name, []).append('%s:%d: %s' % (os.path.relpath(f).replace('\\', '/'), n, line.strip()[:110]))
for name in sorted(miss):
    print('MISSING', name)
    for u in miss[name][:4]:
        print('    ', u)
print(len(miss), 'identifiers not in', inc)
