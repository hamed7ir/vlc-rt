"""Per-command times from a run-pgo.cmd log (the "### id" line, then kitrun's "exit=.. ms=.." line).

usage: python -I log_times.py <results folder>
Prints totals per list (by id prefix), the slowest commands, the failures, and timeouts.
"""
import collections
import re
import sys

d = sys.argv[1]
cur = None
rows = []
for line in open(d + '/log.txt', encoding='utf-8', errors='replace'):
    if line.startswith('### '):
        cur = line[4:].strip()
        continue
    m = re.match(r'kitrun: (?:exit=(-?\d+)|timeout after \d+ s) ms=(\d+)', line)
    if m and cur:
        rows.append((cur, int(m.group(1)) if m.group(1) else 'timeout', int(m.group(2))))
        cur = None
by = collections.defaultdict(lambda: [0, 0, 0])
for tid, code, ms in rows:
    k = tid.split('-', 1)[0]
    by[k][0] += 1
    by[k][1] += ms
    by[k][2] += 1 if code != 0 else 0
tot = sum(ms for _, _, ms in rows)
print('%d commands, %.1f min in all' % (len(rows), tot / 60000.0))
for k, (n, ms, bad) in sorted(by.items(), key=lambda x: -x[1][1]):
    print('  %-12s %5d runs %7.1f min  %4d not ok' % (k, n, ms / 60000.0, bad))
print('slowest:')
for tid, code, ms in sorted(rows, key=lambda r: -r[2])[:15]:
    print('  %7.1f s  %s (exit %s)' % (ms / 1000.0, tid, code))
print('timeouts:', [t for t, c, _ in rows if c == 'timeout'])
