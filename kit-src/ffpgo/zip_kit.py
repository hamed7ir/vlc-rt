"""Zip an assembled kit folder (top folder name kept) and print the zip's sha256.

usage: python -I zip_kit.py <kit folder> <out.zip>
Refuses to overwrite an existing zip. Unpacking and checking the result is part of the caller's job.
"""
import hashlib
import os
import sys
import zipfile

src, out = sys.argv[1:3]
if os.path.exists(out):
    sys.exit('%s exists' % out)
top = os.path.basename(os.path.normpath(src))
n = 0
with zipfile.ZipFile(out + '.part', 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
    for root, dirs, files in os.walk(src):
        dirs.sort()
        rel_root = os.path.relpath(root, src)
        if rel_root == '.':
            z.write(root, top + '/')
        for f in sorted(files):
            p = os.path.join(root, f)
            arc = top + '/' + os.path.relpath(p, src).replace('\\', '/')
            z.write(p, arc)
            n += 1
        for d in dirs:
            # keep empty folders (extra\ has a README, work\ is made by the script)
            p = os.path.join(root, d)
            if not os.listdir(p):
                z.write(p, top + '/' + os.path.relpath(p, src).replace('\\', '/') + '/')
os.replace(out + '.part', out)
h = hashlib.sha256(open(out, 'rb').read()).hexdigest()
print('%s: %d files, %.1f MB, sha256 %s' % (out, n, os.path.getsize(out) / 1e6, h))
