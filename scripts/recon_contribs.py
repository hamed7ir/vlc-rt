"""Table of the VLC 3.0.24 contribs that VLC's contrib system selects for armv7-w64-mingw32.

usage: python -I recon_contribs.py <vlc-src> <list.log> <vars.txt> <out.tsv>
Columns: package, version, build system (from rules.mak), url, DEPS line.
"""
import re
import sys

src, listlog, varsf, out = sys.argv[1:5]
text = open(listlog, encoding='utf-8', errors='replace').read()
m = re.search(r'To-be-built packages:\n((?:  .*\n)+)', text)
pkgs = m.group(1).split()
vars_ = {}
for line in open(varsf, encoding='utf-8', errors='replace'):
    if '=' in line:
        k, v = line.rstrip('\n').split('=', 1)
        vars_[k] = v


def bs(rules):
    if re.search(r'MESONBUILD|MESON\)|meson', rules):
        return 'meson'
    if re.search(r'CMAKEBUILD|CMAKECONFIGURE|CMAKE\)|HOSTVARS_CMAKE|cmake', rules):
        return 'cmake'
    if re.search(r'MAKECONFIGURE|HOSTCONF\)|configure', rules):
        return 'autotools'
    if re.search(r'\$\(MAKE\)', rules):
        return 'make'
    return 'headers/other'


rows = []
for p in pkgs:
    rules_path = '%s/contrib/src/%s/rules.mak' % (src, p)
    try:
        rules = open(rules_path, encoding='utf-8', errors='replace').read()
    except FileNotFoundError:
        # sub-packages defined inside another rules.mak (luac in lua, dxva* in mingw64, ...)
        rules = ''
    key = re.sub(r'[^A-Za-z0-9]', '', p).upper()
    ver = ''
    url = ''
    for k in (key, key.replace('LIB', '')):
        ver = ver or vars_.get(k + '_VERSION', '') or vars_.get(k + '_GITVERSION', '') or vars_.get(k + '_HASH', '')
        url = url or vars_.get(k + '_URL', '') or vars_.get(k + '_GITURL', '')
    if not ver:
        mv = re.search(r'^([A-Z0-9_]+)_VERSION\s*:?=\s*(\S+)', rules, re.M)
        if mv:
            ver = vars_.get(mv.group(1) + '_VERSION', mv.group(2))
            url = url or vars_.get(mv.group(1) + '_URL', '') or vars_.get(mv.group(1) + '_GITURL', '')
    deps = ' '.join(re.findall(r'^DEPS_%s\s*\+?=\s*(.*)$' % re.escape(p), rules, re.M))
    deps = re.sub(r'\$\(DEPS_[^)]*\)', '', deps).split()
    rows.append((p, ver, bs(rules), url, ' '.join(dict.fromkeys(deps))))
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('package\tversion\tbuild\turl\tdeps\n')
    for r in rows:
        f.write('\t'.join(r) + '\n')
print(len(rows), 'packages')
