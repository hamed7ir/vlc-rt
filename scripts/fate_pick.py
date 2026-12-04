"""Pick a FATE sample subset for the PGO training kit: the codecs FFmpeg can decode but not encode itself.

usage: python -I fate_pick.py <fate-files.tsv> <out.tsv>
Rules per directory: (max bytes per file, max files, name filter). Reference/checksum files are skipped.
"""
import re
import sys

src, out = sys.argv[1:3]
SKIP_EXT = ('.md5', '.txt', '.sha1', '.sha256', '.yuv', '.ref', '.log', '.crc', '.html', '.pl', '.sh', '.res', '.json')
K, M = 1024, 1024 * 1024
# dir: (max size per file, max files, preferred-name regex or None)
RULES = {
    'hevc-conformance': (700 * K, 70, r'MAIN10|RExt|10b|WPP|TILES|PICS|RAP|DBLK|SAO|TSCL|NUT|POC|CAINIT|PMERGE|SLIST|STRUCT|VPSID|INITQP|AMP|MVCLIP'),
    'hevc': (1 * M, 25, None),
    'h264-conformance': (500 * K, 60, r'FRext|CAMA|CVMA|CAPAMA|CVPA|CAMP|cama|cvma|MR|HPCV|Hi422|Hi10|CABAST|CABASTBR|CAFI|sp1|CVFC'),
    'h264': (500 * K, 20, None),
    'h264-high-depth': (2 * M, 10, None),
    'lossless-audio': (2 * M, 14, None),
    'dts': (1 * M, 10, None),
    'mov': (300 * K, 12, None),
    'eac3': (1500 * K, 5, None),
    'vp8': (1 * M, 8, None),
    'vp8-test-vectors-r1': (1 * M, 17, None),
    'vp9-test-vectors': (400 * K, 80, r'vp9[0-3]-|10bit|12bit|422|444|resize|tiling|intra|lf|motion|frame_parallel|sharpness'),
    'av1-test-vectors': (2 * M, 11, None),
    'av1': (2 * M, 8, None),
    'vc1': (2 * M, 9, None),
    'wmv8': (1 * M, 2, None),
    'real': (1500 * K, 9, None),
    'realaudio': (1 * M, 5, None),
    'wmapro': (1500 * K, 4, None),
    'wmavoice': (1 * M, 4, None),
    'atrac1': (1 * M, 2, None),
    'atrac3': (1 * M, 4, None),
    'atrac3p': (2 * M, 2, None),
    'amrnb': (200 * K, 6, None),
    'amrwb': (300 * K, 6, None),
    'sipr': (1 * M, 3, None),
    'musepack': (1 * M, 3, None),
    'imc': (1 * M, 2, None),
    'qdm2': (1 * M, 2, None),
    'qdmc': (1 * M, 1, None),
    'g728': (1 * M, 2, None),
    'cavs': (700 * K, 3, None),
    'vvc-conformance': (300 * K, 10, None),
    'evc': (1 * M, 1, None),
    'apv': (1 * M, 2, None),
    'ac4': (200 * K, 6, None),
    'iamf': (2 * M, 1, None),
    'mpegh3da': (1 * M, 2, None),
    'jxl': (300 * K, 7, None),
    'avif': (300 * K, 7, None),
    'heif-conformance': (500 * K, 4, None),
    'isom': (1 * M, 2, None),
    'mkv': (500 * K, 10, None),
    'mpegts': (300 * K, 6, None),
    'mpegps': (300 * K, 1, None),
    'mpeg2': (1500 * K, 6, None),
    'vp3': (1 * M, 3, None),
    'ogg': (300 * K, 4, None),
    'sub': (200 * K, 42, None),
    'truehd': (1 * M, 3, None),
}
rows = [l.rstrip('\n').split('\t') for l in open(src, encoding='utf-8')]
by = {}
for p, s in rows:
    s = int(s)
    if p.lower().endswith(SKIP_EXT) or s <= 0:
        continue
    by.setdefault(p.split('/')[0], []).append((p, s))
pick = []
for d, files in sorted(by.items()):
    maxsz, maxn, pref = RULES.get(d, (0, 0, None))
    ok = [f for f in files if f[1] <= maxsz]
    if pref:
        r = re.compile(pref)
        ok.sort(key=lambda f: (0 if r.search(f[0]) else 1, f[1]))
    else:
        # spread over extensions first (different formats), then smallest
        seen, a, b = set(), [], []
        for f in sorted(ok, key=lambda f: f[1]):
            ext = f[0].rsplit('.', 1)[-1].lower()
            (b if ext in seen else a).append(f)
            seen.add(ext)
        ok = a + b
    pick += ok[:maxn]
with open(out, 'w', encoding='utf-8', newline='\n') as fo:
    for p, s in pick:
        fo.write('%s\t%d\n' % (p, s))
tot = sum(s for _, s in pick)
print(len(pick), 'files, %.1f MB' % (tot / 1e6))
for d in sorted({p.split('/')[0] for p, _ in pick}):
    n = [s for p, s in pick if p.split('/')[0] == d]
    print('  %-20s %3d  %6.1f MB' % (d, len(n), sum(n) / 1e6))
