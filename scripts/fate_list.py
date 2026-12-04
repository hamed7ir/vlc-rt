"""List files (name, size) in FFmpeg's FATE sample suite directories, from its HTTP index pages (recon only).

usage: python -I fate_list.py <out.tsv> <dir> [<dir> ...]
Follows sub-directories one level down. Sizes are the index's rounded values (K/M/G) turned into bytes.
"""
import re
import sys
import urllib.request

BASE = 'https://fate-suite.ffmpeg.org/'
out, dirs = sys.argv[1], sys.argv[2:]
row = re.compile(r'<a href="([^"?][^"]*)">[^<]*</a>\s+(\d{4}-\d\d-\d\d \d\d:\d\d)\s+([\d.]+[KMG]?|-)\s')


def size(s):
    if s == '-':
        return -1
    m = {'K': 1024, 'M': 1024 ** 2, 'G': 1024 ** 3}
    return int(float(s[:-1]) * m[s[-1]]) if s[-1] in m else int(s)


def listing(d):
    req = urllib.request.Request(BASE + d, headers={'User-Agent': 'build-recon'})
    with urllib.request.urlopen(req, timeout=60) as r:
        html = r.read().decode('utf-8', 'replace')
    return [(m.group(1), size(m.group(3))) for m in row.finditer(html)]


rows = []
for d in dirs:
    d = d.strip('/') + '/'
    try:
        items = listing(d)
    except Exception as e:  # noqa: BLE001
        print('ERR', d, e)
        continue
    for name, sz in items:
        if name.endswith('/'):
            try:
                for n2, s2 in listing(d + name):
                    if not n2.endswith('/'):
                        rows.append((d + name + n2, s2))
            except Exception as e:  # noqa: BLE001
                print('ERR', d + name, e)
        else:
            rows.append((d + name, sz))
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    for p, s in rows:
        f.write('%s\t%d\n' % (p, s))
print(len(rows), 'files,', '%.1f MB' % (sum(max(s, 0) for _, s in rows) / 1e6))
