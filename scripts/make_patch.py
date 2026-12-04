"""Write a git-style patch (one file) from an original and a changed copy.

usage: python -I make_patch.py <original> <changed> <path inside the tree, e.g. libavcodec/vp9.c> <out.patch> <subject>
       (message body lines come from stdin)
Refuses to overwrite an existing patch unless it is empty of hunks.
"""
import difflib
import os
import sys

orig, new, rel, out, subject = sys.argv[1:6]
body = sys.stdin.read().strip('\n')
a = open(orig, encoding='utf-8', newline='').read().splitlines(keepends=True)
b = open(new, encoding='utf-8', newline='').read().splitlines(keepends=True)
diff = list(difflib.unified_diff(a, b, 'a/' + rel, 'b/' + rel, n=3))
if not diff:
    sys.exit('no difference')
if os.path.exists(out) and '@@' in open(out, encoding='utf-8').read():
    sys.exit('%s exists with hunks' % out)
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('From: vlc-rt\nSubject: [PATCH] %s\n\n%s\n---\n' % (subject, body))
    f.write('diff --git a/%s b/%s\n' % (rel, rel))
    for line in diff:
        f.write(line if line.endswith('\n') else line + '\n\\ No newline at end of file\n')
print('wrote %s (%d hunks)' % (out, sum(1 for l in diff if l.startswith('@@'))))
