"""Download the picked FATE samples (fate-pick.tsv) into <outdir>/<dir>/<file>, with a sha256 manifest.

usage: python -I fate_fetch.py <fate-pick.tsv> <outdir>
Hamed approved this download on 2026-11-30 (522 files, ~58 MB from https://fate-suite.ffmpeg.org/).
Existing files are kept. Writes <outdir>/MANIFEST.tsv (path, bytes, sha256, url).
"""
import concurrent.futures
import hashlib
import os
import sys
import urllib.parse
import urllib.request

BASE = 'https://fate-suite.ffmpeg.org/'
pick, outdir = sys.argv[1:3]
paths = [l.split('\t')[0] for l in open(pick, encoding='utf-8') if l.strip()]


def get(p):
    dst = os.path.join(outdir, *p.split('/'))
    url = BASE + urllib.parse.quote(p)
    if not os.path.exists(dst):
        os.makedirs(os.path.dirname(dst), exist_ok=True)
        req = urllib.request.Request(url, headers={'User-Agent': 'build-recon'})
        err = None
        for _ in range(3):
            try:
                with urllib.request.urlopen(req, timeout=120) as r:
                    data = r.read()
                with open(dst + '.part', 'wb') as f:
                    f.write(data)
                os.replace(dst + '.part', dst)
                err = None
                break
            except Exception as e:  # noqa: BLE001
                err = e
        if err:
            return (p, -1, 'FAIL %s' % err, url)
    h = hashlib.sha256(open(dst, 'rb').read()).hexdigest()
    return (p, os.path.getsize(dst), h, url)


with concurrent.futures.ThreadPoolExecutor(4) as ex:
    res = list(ex.map(get, paths))
with open(os.path.join(outdir, 'MANIFEST.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    for r in res:
        f.write('%s\t%d\t%s\t%s\n' % r)
bad = [r for r in res if r[1] < 0]
print('%d files, %.1f MB, %d failed' % (len(res) - len(bad), sum(r[1] for r in res if r[1] > 0) / 1e6, len(bad)))
for r in bad:
    print('  FAIL', r[0], r[2])
