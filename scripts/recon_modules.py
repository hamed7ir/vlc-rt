"""List VLC 3.0 plugins from modules/**/Makefile.am with their automake conditions.

usage: python -I recon_modules.py <vlc-src> <out.tsv>
Rows: makefile, plugin, how (cond = automake if-block, ltlib = configure-chosen $(LTLIBx), extra = EXTRA_LTLIBRARIES),
conditions, libadd/cflags vars (dependency hints).
"""
import os
import re
import sys

src, out = sys.argv[1], sys.argv[2]
rows = []


def logical_lines(text):
    buf = ''
    for line in text.splitlines():
        if line.rstrip().endswith('\\'):
            buf += line.rstrip()[:-1] + ' '
            continue
        yield buf + line
        buf = ''
    if buf:
        yield buf


for root, _, files in os.walk(os.path.join(src, 'modules')):
    for fn in files:
        if not fn.endswith('.am'):
            continue
        path = os.path.join(root, fn)
        rel = os.path.relpath(path, src).replace('\\', '/')
        text = open(path, encoding='utf-8', errors='replace').read()
        vars_ = {}
        conds = []
        adds = []  # (plugin, how, conds)
        for line in logical_lines(text):
            s = line.strip()
            if s.startswith('#') or not s:
                continue
            m = re.match(r'^if\s+(!?\w+)', s)
            if m:
                conds.append(m.group(1))
                continue
            if s == 'else' or s.startswith('else '):
                if conds:
                    c = conds.pop()
                    conds.append(c[1:] if c.startswith('!') else '!' + c)
                continue
            if s.startswith('endif'):
                if conds:
                    conds.pop()
                continue
            m = re.match(r'^(\w+)\s*(\+?=)\s*(.*)$', s)
            if not m:
                continue
            name, op, val = m.groups()
            vars_.setdefault(name, []).append(val)
            if name.endswith('_LTLIBRARIES'):
                how = 'extra' if name == 'EXTRA_LTLIBRARIES' else 'cond'
                for tok in val.split():
                    if tok.endswith('_plugin.la'):
                        adds.append((tok, how, list(conds)))
                    for lt in re.findall(r'\$\(LTLIB(\w+)\)', tok):
                        adds.append(('lib%s_plugin.la' % lt, 'ltlib', list(conds)))
        for plugin, how, cs in adds:
            base = plugin[:-3].replace('.', '_').replace('-', '_')
            hints = []
            for suf in ('_LIBADD', '_CFLAGS', '_CPPFLAGS', '_CXXFLAGS', '_LDFLAGS'):
                for v in vars_.get(base + '_la' + suf, []):
                    hints += [t for t in v.split() if t.startswith('$(') or t.startswith('-l')]
            hints = [h for h in hints if h not in ('$(AM_CFLAGS)', '$(AM_CPPFLAGS)', '$(AM_CXXFLAGS)', '$(AM_LDFLAGS)',
                                                   '$(LIBM)', '$(LIBDL)', '$(LIBPTHREAD)')]
            nsrc = sum(len(v.split()) for v in vars_.get(base + '_la_SOURCES', []))
            rows.append((rel, plugin[3:-10], how, '&'.join(cs) or '-', str(nsrc), ' '.join(dict.fromkeys(hints))))

# a plugin may be added in several places; keep each distinct (plugin, how, cond)
seen = set()
uniq = []
for r in sorted(rows, key=lambda r: (r[0], r[1])):
    k = (r[1], r[2], r[3])
    if k in seen:
        continue
    seen.add(k)
    uniq.append(r)
with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('makefile\tplugin\thow\tconditions\tnsrc\tdeps\n')
    for r in uniq:
        f.write('\t'.join(r) + '\n')
print(len(uniq), 'rows,', len({r[1] for r in uniq}), 'distinct plugins')
