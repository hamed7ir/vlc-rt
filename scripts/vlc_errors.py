"""Summarize compiler errors in a VLC make log: by message (numbers and names folded), with example files.

usage: python -I vlc_errors.py <make log> [n]
"""
import collections
import re
import sys

log = open(sys.argv[1], encoding='utf-8', errors='replace').read().splitlines()
n = int(sys.argv[2]) if len(sys.argv) > 2 else 45
by = collections.defaultdict(list)
files = set()
for line in log:
    m = re.match(r'^(.*?):(\d+):\d+: (fatal error|error): (.*)$', line)
    if not m:
        continue
    f, msg = m.group(1).replace('\\', '/'), m.group(4)
    files.add(f)
    key = re.sub(r"'[^']*'", "'X'", msg)
    by[key].append((f.split('vlc-3.0.24/')[-1], m.group(2), msg))
print('%d error lines in %d files, %d kinds' % (sum(len(v) for v in by.values()), len(files), len(by)))
for key, items in sorted(by.items(), key=lambda kv: -len(kv[1]))[:n]:
    ex = items[0]
    print('%5d  %s\n       e.g. %s:%s  %s' % (len(items), key[:110], ex[0], ex[1], ex[2][:100]))
