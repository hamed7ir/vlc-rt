"""Map configure-chosen VLC plugins (EXTRA_LTLIBRARIES / $(LTLIBx)) to the configure.ac checks that enable them.

usage: python -I recon_configure_map.py <vlc-src> <modules.tsv> <out.tsv>
For each plugin: the configure.ac line numbers + macro text that name it (VLC_ADD_PLUGIN, PKG_ENABLE_MODULES_VLC,
PKG_WITH_MODULES, ...), and the innermost enclosing --enable option (AC_ARG_ENABLE / ...) above it.
"""
import re
import sys

src, mods, out = sys.argv[1:4]
lines = open(src + '/configure.ac', encoding='utf-8', errors='replace').read().splitlines()
rows = [l.rstrip('\n').split('\t') for l in open(mods, encoding='utf-8')][1:]
chosen = sorted({r[1] for r in rows if r[2] in ('extra', 'ltlib')})

macro_re = re.compile(r'(VLC_ADD_PLUGIN|PKG_ENABLE_MODULES_VLC|PKG_WITH_MODULES|VLC_ADD_LIBS|VLC_ADD_CPPFLAGS|'
                      r'EXTEND_HELP_STRING|AC_ARG_ENABLE|AC_ARG_WITH)')
enable_re = re.compile(r'AC_ARG_(ENABLE|WITH)\(\[?([\w-]+)')

with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('plugin\tlines\tenable_option\tmacro_text\n')
    for p in chosen:
        hits = []
        word = re.compile(r'(?<![\w-])%s(?![\w-])' % re.escape(p))
        for i, l in enumerate(lines):
            if word.search(l) and macro_re.search(l):
                hits.append(i)
        if not hits:  # some plugins are named only inside a list on a continuation line
            hits = [i for i, l in enumerate(lines) if word.search(l)][:3]
        opt = ''
        if hits:
            for j in range(hits[0], max(-1, hits[0] - 120), -1):
                m = enable_re.search(lines[j])
                if m:
                    opt = '--%s-%s' % ('enable' if m.group(1) == 'ENABLE' else 'with', m.group(2))
                    break
        text = ' | '.join(lines[i].strip()[:140] for i in hits[:3])
        f.write('%s\t%s\t%s\t%s\n' % (p, ','.join(str(i + 1) for i in hits[:6]), opt, text))
print(len(chosen), 'configure-chosen plugins')
