r"""vlc-rt: fill the source repo (D:\repo\vlc-rt, github.com/hamed7ir/vlc-rt) from the work folder, sources only.

usage: python -I -B stage-repo.py <repo folder> <patch series folder (export-patches.py output)>
copies what is new or changed, never deletes: a file in the repo that the work folder no longer has is listed at
the end (move it out by hand). the repo's own texts (README.md, RECIPE.md, pgo/README.md, patches/README.md,
.gitignore) are written there by hand, this script does not touch them.
"""
import filecmp
import fnmatch
import os
import shutil
import sys

WORK = 'F:/vlc-rt'
repo, series = sys.argv[1], sys.argv[2]

# (folder in the work folder, folder in the repo, patterns relative to it, patterns to leave out)
SETS = [
    ('scripts', 'scripts', ['*.py', '*.sh', '*.ps1'], []),
    # not cross\qt: gen_qt_flags.py makes it from the Qt RT sdk
    ('cross', 'cross', ['*.cfg', '*.sh', 'bin/*'], []),
    # m.lib, ssp.lib: empty archives for -lm / -lssp that configure scripts add
    ('compat', 'compat', ['include/*', 'include/*/*', 'include-gnulib/*', 'src/*', 'lib/*.lib'], []),
    # not out\ (build-icons.py makes it)
    ('branding', 'branding', ['*.py', '*.cpp', '*.ps1', 'poster/*', 'poster-*.png'], []),
    ('installer', 'installer', ['*'], []),
    # the device kits' scripts and readmes; their programs (kitrun, test_fast10) build from the .c files
    ('kit-src', 'kit-src', ['*.py', '*.cmd', '*.txt', '*.c', '*.ps1', '*/*.py', '*/*.cmd', '*/*.txt', '*/*.c',
                            '*/*.ps1', '*/*/*.py', '*/*/*.cmd', '*/*/*.txt', '*/*/*.c'], []),
    ('docs', 'docs', ['*.md', '*.txt'], []),
    # the 3.0.24 recon tables (official plugin list, contribs, modules); not the copied sources or downloaded pages
    ('recon', 'recon', ['*.tsv', '*.txt', 'contrib-list'], ['paths.txt']),
]


def files_of(root, pats, skip):
    out = []
    for d, dirs, names in os.walk(root):
        dirs[:] = [x for x in dirs if x != '__pycache__']
        for n in names:
            rel = os.path.relpath(os.path.join(d, n), root).replace('\\', '/')
            if any(fnmatch.fnmatch(rel, p) and rel.count('/') == p.count('/') for p in pats) and \
                    not any(fnmatch.fnmatch(rel, p) for p in skip):
                out.append(rel)
    return sorted(out)


want = {}
for src, dst, pats, skip in SETS:
    for rel in files_of(os.path.join(WORK, src), pats, skip):
        want[dst + '/' + rel] = os.path.join(WORK, src, rel)
for n in sorted(os.listdir(series)):
    if n.endswith('.patch'):
        want['patches/vlc/' + n] = os.path.join(series, n)
# VLC's licence text, for the repo's LICENSE
want['LICENSE'] = os.path.join(WORK, 'src/vlc-3.0.24/COPYING')

new = changed = same = 0
for rel, src in sorted(want.items()):
    dst = os.path.join(repo, rel)
    if os.path.exists(dst):
        if filecmp.cmp(src, dst, shallow=False):
            same += 1
            continue
        changed += 1
        print('changed', rel)
    else:
        new += 1
    os.makedirs(os.path.dirname(dst), exist_ok=True)
    shutil.copyfile(src, dst)
print('%d new, %d changed, %d the same' % (new, changed, same))

OWN = {'README.md', 'RECIPE.md', '.gitignore', 'pgo/README.md', 'patches/README.md'}
extra = []
for d, dirs, names in os.walk(repo):
    dirs[:] = [x for x in dirs if x not in ('.git', 'profiles')]
    for n in names:
        rel = os.path.relpath(os.path.join(d, n), repo).replace('\\', '/')
        if rel not in want and rel not in OWN:
            extra.append(rel)
if extra:
    print('in the repo but not in the work folder (not touched):')
    for rel in extra:
        print('  ' + rel)
big = [(os.path.getsize(os.path.join(repo, r)), r) for r in want if os.path.getsize(want[r]) > 1 << 20]
for size, rel in sorted(big, reverse=True):
    print('big file: %s %.1f MB' % (rel, size / 1048576))
