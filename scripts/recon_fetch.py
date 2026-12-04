"""Fetch single VLC source files from the GitHub mirror for reading (recon only, no build use).

usage: python -I recon_fetch.py <tag> <outdir> <pattern-file-or-'-'> [regex ...]
Paths come from <outdir>/../paths.txt (the tree listing); every path matching one of the regexes is fetched
into <outdir>/<path>. Existing files are kept.
"""
import concurrent.futures
import os
import re
import sys
import urllib.request

tag, outdir = sys.argv[1], sys.argv[2]
regexes = [re.compile(r) for r in sys.argv[3:]]
paths = open(os.path.join(os.path.dirname(outdir.rstrip('/\\')), 'paths.txt'), encoding='utf-8').read().split()
want = [p for p in paths if any(r.search(p) for r in regexes)]


def get(p):
    dst = os.path.join(outdir, *p.split('/'))
    if os.path.exists(dst):
        return p, 'kept'
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    url = 'https://raw.githubusercontent.com/videolan/vlc/%s/%s' % (tag, p)
    req = urllib.request.Request(url, headers={'User-Agent': 'build-recon'})
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=60) as r:
                data = r.read()
            with open(dst + '.part', 'wb') as f:
                f.write(data)
            os.replace(dst + '.part', dst)
            return p, 'ok'
        except Exception as e:  # noqa: BLE001
            err = e
    return p, 'FAIL %s' % err


with concurrent.futures.ThreadPoolExecutor(8) as ex:
    res = list(ex.map(get, want))
bad = [r for r in res if r[1].startswith('FAIL')]
print('%d wanted, %d ok/kept, %d failed' % (len(want), len(res) - len(bad), len(bad)))
for p, s in bad:
    print(p, s)
