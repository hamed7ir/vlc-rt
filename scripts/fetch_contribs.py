"""Fetch the VLC 3.0.24 contrib tarballs Hamed approved (PLAN.md section 7, his "Yes, go ahead" on 2026-11-30).

usage: python -I fetch_contribs.py <downloads.tsv> <outdir>
Each file: VideoLAN's contrib mirror, or the upstream URL VLC's rules use when the mirror lacks it; the SHA512
must equal VLC's contrib/src/<pkg>/SHA512SUMS (downloads.tsv carries it). A failed check keeps the file as
<name>.bad and reports it. Existing good files are kept. Writes <outdir>/MANIFEST.tsv.
"""
import concurrent.futures
import hashlib
import os
import sys
import time
import urllib.request

tsv, outdir = sys.argv[1:3]
os.makedirs(outdir, exist_ok=True)
SKIP = {'ffmpeg', 'gsm', 'openjpeg', 'zlib', 'dav1d', 'mysofa', 'libplacebo'}
UPSTREAM = {
    'libaom-3.15.0.tar.gz': 'https://storage.googleapis.com/aom-releases/libaom-3.15.0.tar.gz',
    'libbluray-1.4.1.tar.xz': 'http://downloads.videolan.org/pub/videolan/libbluray/1.4.1/libbluray-1.4.1.tar.xz',
    'libarchive-3.8.9.tar.xz': 'https://github.com/libarchive/libarchive/releases/download/v3.8.9/libarchive-3.8.9.tar.xz',
    'microdns-0.2.0.tar.xz': 'https://github.com/videolabs/libmicrodns/releases/download/0.2.0/microdns-0.2.0.tar.xz',
    'SDL3-3.4.10.tar.gz': 'https://github.com/libsdl-org/SDL/releases/download/release-3.4.10/SDL3-3.4.10.tar.gz',
    'SDL3_image-3.4.4.tar.gz': 'https://github.com/libsdl-org/SDL_image/releases/download/release-3.4.4/SDL3_image-3.4.4.tar.gz',
    'srt-1.5.6.tar.gz': 'https://github.com/Haivision/srt/archive/v1.5.6.tar.gz',
    'pupnp-release-1.14.31.tar.gz': 'https://github.com/pupnp/pupnp/archive/refs/tags/release-1.14.31.tar.gz',
    'zvbi-0.2.45.tar.gz': 'https://github.com/zapping-vbi/zvbi/archive/refs/tags/v0.2.45.tar.gz',
    'game-music-emu-0.6.5.tar.gz': 'https://github.com/libgme/game-music-emu/archive/refs/tags/0.6.5.tar.gz',
    'mingw-w64-v14.0.0.tar.bz2': 'https://downloads.sourceforge.net/project/mingw-w64/mingw-w64/mingw-w64-release/mingw-w64-v14.0.0.tar.bz2',
    'librist-v0.2.20.tar.gz': 'https://code.videolan.org/rist/librist/-/archive/v0.2.20/librist-v0.2.20.tar.gz',
}
rows = [l.rstrip('\n').split('\t') for l in open(tsv, encoding='utf-8')][1:]
jobs = []
for pkg, fn, size, status, mirror, sha in rows:
    if pkg in SKIP:
        continue
    url = mirror if status == '200' else UPSTREAM.get(fn)
    if not url:
        print('NO URL for', pkg, fn)
        continue
    jobs.append((pkg, fn, url, sha))


def get(job):
    pkg, fn, url, sha = job
    dst = os.path.join(outdir, fn)
    if os.path.exists(dst) and hashlib.sha512(open(dst, 'rb').read()).hexdigest() == sha:
        return pkg, fn, 'kept', os.path.getsize(dst), url
    req = urllib.request.Request(url, headers={'User-Agent': 'build-recon/1.0 (contrib fetch)'})
    err = None
    for attempt in range(3):
        try:
            with urllib.request.urlopen(req, timeout=300) as r:
                data = r.read()
            break
        except Exception as e:  # noqa: BLE001
            err = e
            time.sleep(5 * (attempt + 1))
    else:
        return pkg, fn, 'FAIL %s' % err, 0, url
    if hashlib.sha512(data).hexdigest() != sha:
        open(dst + '.bad', 'wb').write(data)
        return pkg, fn, 'SHA512 MISMATCH (kept as .bad)', len(data), url
    open(dst + '.part', 'wb').write(data)
    os.replace(dst + '.part', dst)
    return pkg, fn, 'ok', len(data), url


with concurrent.futures.ThreadPoolExecutor(3) as ex:
    res = list(ex.map(get, jobs))
with open(os.path.join(outdir, 'MANIFEST.tsv'), 'w', encoding='utf-8', newline='\n') as f:
    f.write('package\tfile\tresult\tbytes\turl\n')
    for r in res:
        f.write('%s\t%s\t%s\t%d\t%s\n' % r)
good = [r for r in res if r[2] in ('ok', 'kept')]
print('%d of %d files ok, %.1f MB' % (len(good), len(res), sum(r[3] for r in good) / 1e6))
for r in res:
    if r not in good:
        print('  ', r[0], r[1], r[2])
