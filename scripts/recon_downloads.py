"""List the source tarballs of the VLC 3.0.24 contribs we need, with VideoLAN mirror URL, size and VLC's SHA512.

usage: python -I recon_downloads.py <vlc-src> <contribs.tsv> <out.tsv>
For each package: the files named in contrib/src/<pkg>/SHA512SUMS, the mirror URL
http://downloads.videolan.org/pub/contrib/<dir>/<file> (<dir> from the download_pkg call in rules.mak) and its size
from a HEAD request (recon only: nothing is downloaded). Packages we do not need are skipped (SKIP below).
"""
import concurrent.futures
import re
import sys
import urllib.request

src, contribs, out = sys.argv[1:4]
SKIP = {'qt', 'qtsvg', 'wix', 'wixlzx', 'crystalhd', 'd3d9', 'd3d11', 'dxva', 'dxvahd', 'mft10', 'mingw11-fixes',
        'mingw12-fixes', 'winpthreads', 'luac'}
pkgs = [l.split('\t')[0] for l in open(contribs, encoding='utf-8')][1:]
pkgs = [p for p in pkgs if p not in SKIP] + ['mingw64']  # winpthreads + D3D headers come from the mingw-w64 tarball
MIRROR = 'http://downloads.videolan.org/pub/contrib'
jobs = []
for p in pkgs:
    d = '%s/contrib/src/%s' % (src, p)
    try:
        sums = open(d + '/SHA512SUMS', encoding='utf-8', errors='replace').read().split('\n')
    except FileNotFoundError:
        sums = []
    rules = open(d + '/rules.mak', encoding='utf-8', errors='replace').read()
    m = re.search(r'download_pkg,[^,]+,([\w.+-]+)\)', rules)
    mdir = m.group(1) if m else p
    for line in sums:
        parts = line.split()
        if len(parts) != 2:
            continue
        sha, fn = parts
        fn = fn.lstrip('*')
        jobs.append((p, fn, sha, '%s/%s/%s' % (MIRROR, mdir, fn)))


def head(job):
    p, fn, sha, url = job
    try:
        req = urllib.request.Request(url, method='HEAD', headers={'User-Agent': 'build-recon'})
        with urllib.request.urlopen(req, timeout=60) as r:
            return job + (r.headers.get('Content-Length', '?'), str(r.status))
    except Exception as e:  # noqa: BLE001
        return job + ('?', 'ERR %s' % getattr(e, 'code', e))


with concurrent.futures.ThreadPoolExecutor(6) as ex:
    res = list(ex.map(head, jobs))
tot = 0
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('package\tfile\tsize\tstatus\tmirror_url\tsha512\n')
    for p, fn, sha, url, size, st in res:
        f.write('\t'.join((p, fn, size, st, url, sha)) + '\n')
        if size.isdigit():
            tot += int(size)
print(len(res), 'files,', '%.1f MB on the mirror;' % (tot / 1e6), sum(1 for r in res if r[5] != '200'), 'not found')
for r in res:
    if r[5] != '200':
        print('  missing:', r[0], r[1], r[5])
