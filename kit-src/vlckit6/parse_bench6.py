r"""vlc-rt: read a kit 6 results folder (run-bench.cmd) and print the old/new comparison.

usage: python -I parse_bench6.py <results-bench folder>
per run: the kitrun line (exit, wall ms, cpu ms) from kit6-bench.log; from vlc's own log the pictures it threw
away ("picture is too late to be displayed"), the ones it showed late ("might be displayed late"), and whether
the NEON fast path was on ("10-bit to 8-bit fast path"). then old vs new per clip, and test_fast10's result.
"""
import os
import re
import sys

R = sys.argv[1]
log = open(os.path.join(R, 'kit6-bench.log'), encoding='utf-8', errors='replace').read().replace('\r', '')
runs = {}
for m in re.finditer(r'^== (\S+)\n(.*?)(?=^== |\Z)', log, re.M | re.S):
    name, body = m.group(1), m.group(2)
    k = re.search(r'kitrun: (?:exit=(-?\d+)|timeout[^\n]*?) ms=(\d+)(?: cpu=(\d+))?', body)
    runs[name] = {
        'exit': k.group(1) if k and k.group(1) is not None else ('timeout' if k else '?'),
        'ms': int(k.group(2)) if k else 0,
        'cpu': int(k.group(3)) if k and k.group(3) else 0,
    }

print('== test_fast10')
tf = os.path.join(R, 'test_fast10.txt')
if os.path.isfile(tf):
    for line in open(tf, encoding='utf-8', errors='replace'):
        if line.startswith(('fast path', 'checked', '1920x1080', 'RESULT', 'swscale')):
            print('  ' + line.rstrip())
else:
    print('  missing')

print()
print('%-12s %-5s %6s %8s %8s %8s %8s' % ('run', 'path', 'exit', 'wall ms', 'cpu ms', 'dropped', 'late'))
by_clip = {}
for name in sorted(runs, key=lambda n: (n.split('-')[0], n.split('-')[2] if n.count('-') > 1 else '', n)):
    if name == 'test_fast10':
        continue
    p = os.path.join(R, name + '.txt')
    dropped = late = 0
    fast = 'none'
    if os.path.isfile(p):
        t = open(p, encoding='utf-8', errors='replace').read()
        dropped = t.count('picture is too late to be displayed')
        late = t.count('picture might be displayed late')
        mm = re.search(r'10-bit to 8-bit fast path \(([^)]*)\)', t)
        fast = mm.group(1) if mm else 'swsc'
    r = runs[name]
    print('%-12s %-5s %6s %8d %8d %8d %8d' % (name, fast[:5], r['exit'], r['ms'], r['cpu'], dropped, late))
    clip, kind = name.split('-')[0], name.split('-')[1]
    by_clip.setdefault(clip, {}).setdefault(kind, []).append((r['cpu'], dropped, late))

print()
for clip, kinds in sorted(by_clip.items()):
    parts = []
    for kind in ('old', 'new'):
        v = kinds.get(kind, [])
        if v:
            parts.append('%s: cpu %d ms, dropped %d, late %d (avg of %d)' % (
                kind, sum(x[0] for x in v) // len(v), sum(x[1] for x in v) // len(v),
                sum(x[2] for x in v) // len(v), len(v)))
    print('%s  %s' % (clip, ' | '.join(parts)))
