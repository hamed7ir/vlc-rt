"""Merge the tablet's FFmpeg PGO results into one profile and report how much code it covers.

usage: python -I merge_profiles.py <out.profdata> <results folder or .profraw> [...]
Every *.profraw under the given folders goes into llvm-profdata merge (rt2.4, the binary ffmpeg-rt pins).
Then: functions with counts vs. all instrumented functions, per FFmpeg library (from the stripped source path
in the names, e.g. "libavcodec/h264_cabac.c;decode_cabac_residual_nondc"), the top functions, and
the result's sha256. The report goes next to the profile as <out>.txt.
"""
import collections
import hashlib
import os
import re
import subprocess
import sys

PROFDATA = 'F:/cr/rt24-cr/bin/llvm-profdata.exe'
out, ins = sys.argv[1], sys.argv[2:]
raws = []
for i in ins:
    if os.path.isdir(i):
        for root, _, fs in os.walk(i):
            raws += [os.path.join(root, f) for f in fs if f.endswith('.profraw')]
    else:
        raws.append(i)
if not raws:
    sys.exit('no .profraw files')
subprocess.run([PROFDATA, 'merge', '-o', out] + raws, check=True)
txt = subprocess.run([PROFDATA, 'show', '--all-functions', '--counts', out], capture_output=True, text=True).stdout
funcs = []
name = None
for line in txt.splitlines():
    m = re.match(r'^  (\S.*):$', line)
    if m:
        name = m.group(1)
        continue
    # rt2.4's llvm-profdata prints the counters as "Block counts: [..]": a function ran if any is above 0
    m = re.match(r'^    (?:Function count: (\d+)|Block counts: \[(.*)\])', line)
    if m and name:
        if m.group(1) is not None:
            funcs.append((name, int(m.group(1))))
        else:
            funcs.append((name, max([int(x) for x in m.group(2).split(',') if x.strip()] or [0])))
        name = None
# global functions have no file in their name: guess the library from the prefix
PREFIX = [('avcodec_', 'libavcodec'), ('av_packet', 'libavcodec'), ('ff_h26', 'libavcodec'), ('ff_hevc', 'libavcodec'),
          ('ff_vvc', 'libavcodec'), ('ff_cbs', 'libavcodec'), ('avformat_', 'libavformat'), ('avio_', 'libavformat'),
          ('ff_rtp', 'libavformat'), ('avfilter_', 'libavfilter'), ('ff_vf_', 'libavfilter'), ('ff_af_', 'libavfilter'),
          ('sws_', 'libswscale'), ('ff_sws', 'libswscale'), ('swr_', 'libswresample'), ('ff_swr', 'libswresample'),
          ('pp_', 'libpostproc'), ('av_', 'libavutil')]
lib_all, lib_hit = collections.Counter(), collections.Counter()
for name, count in funcs:
    m = re.match(r'(lib[a-z]+|fftools|compat)/', name)
    if m:
        lib = m.group(1)
    else:
        lib = next((l for p, l in PREFIX if name.startswith(p)), '(other global names)')
    lib_all[lib] += 1
    if count:
        lib_hit[lib] += 1
top = subprocess.run([PROFDATA, 'show', '--topn=40', out], capture_output=True, text=True).stdout
rep = ['merged %d profraw files -> %s' % (len(raws), out),
       'sha256 %s' % hashlib.sha256(open(out, 'rb').read()).hexdigest(),
       'functions with counts: %d of %d' % (sum(lib_hit.values()), sum(lib_all.values())), '']
for lib in sorted(lib_all):
    rep.append('  %-16s %6d of %6d (%3.0f%%)' % (lib, lib_hit[lib], lib_all[lib], 100.0 * lib_hit[lib] / lib_all[lib]))
rep += ['', top]
open(out + '.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(rep) + '\n')
print('\n'.join(rep[:40]))
