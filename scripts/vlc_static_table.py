"""vlc-rt: make VLC's static module table for the one-dll build (PLAN.md 2a/2d).

With --disable-shared every module is a libtool archive modules/.libs/lib<name>_plugin.a whose objects were built
with -DMODULE_NAME=<name>, so it defines vlc_entry__<name>. The core walks vlc_static_modules[] (src/modules/bank.c,
module_InitStaticModules). This script finds the entry symbols in the built archives, keeps the wanted ones, and
writes:
  <out>/static-modules.c   declarations + vlc_static_modules[] (NULL-terminated)
  <out>/modules.rsp        the archives to link, one per line (lld-link response file syntax)
  <out>/modules.tsv        name <tab> archive <tab> status (linked | not wanted | not built | no-rt)
  <out>/libs.rsp           -L/-l flags from the linked modules' .la dependency_libs (+ libvlccore, libvlc, compat)

usage: python -I vlc_static_table.py <arch x86|arm32> <vlc build dir> <out dir> [wanted list [exclude list]]
wanted list: a file with one module name per line, or the official list recon/official-plugins.tsv (2nd column);
without it every built module goes in. exclude list (recon/no-rt-plugins.txt): name <tab> reason, kept out.
"""
import os
import re
import subprocess
import sys

arch, build, out = sys.argv[1], sys.argv[2], sys.argv[3]
wanted_file = sys.argv[4] if len(sys.argv) > 4 else None
exclude_file = sys.argv[5] if len(sys.argv) > 5 else None
NM = 'F:/cr/rt24-cr/bin/llvm-nm.exe'
prefix = '_' if arch == 'x86' else ''          # x86 cdecl decoration

libs = os.path.join(build, 'modules', '.libs')
found = {}                                     # name -> archive path
entry = {}                                     # name -> its vlc_entry__ suffix
for f in sorted(os.listdir(libs)):
    # libtool names them <name>_plugin.lib with our compiler (it drops the "lib" of lib<name>_plugin.la), mingw's
    # lib<name>_plugin.a. so only .a loses a "lib": the libass and libbluray modules are liblibass_plugin.la ->
    # libass_plugin.lib (12-01: they were taken for "ass"/"bluray", not in the official list, left out)
    m = re.match(r'^(.+)_plugin\.lib$', f) or re.match(r'^(?:lib)?(.+)_plugin\.a$', f)
    if not m:
        continue
    name, path = m.group(1), os.path.join(libs, f).replace('\\', '/')
    r = subprocess.run([NM, '--defined-only', '-g', path], capture_output=True, text=True)
    syms = {line.split()[-1] for line in r.stdout.splitlines() if len(line.split()) >= 2}
    # MODULE_NAME comes from the object file name (modules/common.am), so a one-file module gets its source's name:
    # concat_plugin.lib (access/concat.c) defines vlc_entry__concat. take whatever entry the archive has.
    ents = sorted(s[len(prefix) + len('vlc_entry__'):] for s in syms if s.startswith(prefix + 'vlc_entry__'))
    if len(ents) == 1:
        found[name] = path
        entry[name] = ents[0]
    else:
        print('warning: %s has %d vlc_entry__ symbols %s' % (f, len(ents), ents))

# same-named sources collide (demux/asf.c and mux/asf.c both give vlc_entry__asf, plus vlc_entry_copyright__asf and
# vlc_entry_license__asf). official vlc never sees it: one dll per plugin. keep the archive named like the entry (or the
# first), rename the others' symbols to vlc_entry*__<entry>__<archive> in a copy under <out>/renamed.
OBJCOPY = 'F:/cr/rt24-cr/bin/llvm-objcopy.exe'
AR = 'F:/cr/rt24-cr/bin/llvm-ar.exe'
CLANG = 'F:/cr/rt24-cr/bin/clang.exe'


def native_archive(src, dst):
    """llvm-objcopy can't rename symbols in bitcode (the PGO + ThinLTO build, 12-03): compile the archive's
    bitcode members to native objects (clang -x ir, the target's cfg; the profile is already in the IR as branch
    weights and entry counts), keep any native member as it is, write the archive dst. those modules then miss
    only the cross-module ThinLTO step."""
    tmp = dst + '.d'
    os.makedirs(tmp, exist_ok=True)
    members = subprocess.run([AR, 't', src], capture_output=True, text=True, check=True).stdout.split()
    if len(set(members)) != len(members):
        sys.exit('%s has members with the same name: extract them one by one' % src)
    subprocess.run([AR, 'x', '--output', tmp, src], check=True)
    objs = []
    for m in members:
        p = os.path.join(tmp, m).replace('\\', '/')
        with open(p, 'rb') as fp:
            bitcode = fp.read(4) == b'BC\xc0\xde'
        if bitcode:
            q = p + '.native.o'
            subprocess.run([CLANG, '--config=F:/vlc-rt/cross/%s-clang.cfg' % arch, '-c', '-x', 'ir', '-O3',
                            '-mllvm', '-pgso=false', '-Wno-backend-plugin', p, '-o', q], check=True)
            p = q
        objs.append(p)
    if os.path.exists(dst):
        os.replace(dst, dst + '.old')            # a rerun: llvm-ar would add to the old archive
    subprocess.run([AR, 'rcs', dst, *objs], check=True)


def is_bitcode_archive(path):
    # any member: a module archive starts with its native module.rc.o (windres), the code comes after it
    for m in subprocess.run([AR, 't', path], capture_output=True, text=True).stdout.split():
        if subprocess.run([AR, 'p', path, m], capture_output=True).stdout[:4] == b'BC\xc0\xde':
            return True
    return False


by_entry = {}
for n in sorted(found):
    by_entry.setdefault(entry[n], []).append(n)
renamed = []
for e, ns in sorted(by_entry.items()):
    if len(ns) < 2:
        continue
    keep = e if e in ns else ns[0]
    for n in ns:
        if n == keep:
            continue
        r = subprocess.run([NM, '--defined-only', '-g', found[n]], capture_output=True, text=True)
        syms = {line.split()[-1] for line in r.stdout.splitlines() if len(line.split()) >= 2}
        args = []
        for kind in ('', '_copyright', '_license'):
            old = '%svlc_entry%s__%s' % (prefix, kind, e)
            if old in syms:
                args += ['--redefine-sym', '%s=%s__%s' % (old, old, n)]
        os.makedirs(os.path.join(out, 'renamed'), exist_ok=True)
        dst = os.path.join(out, 'renamed', os.path.basename(found[n])).replace('\\', '/')
        src = found[n]
        if is_bitcode_archive(src):
            src = dst[:-4] + '.native.lib'
            native_archive(found[n], src)
        subprocess.run([OBJCOPY, *args, src, dst], check=True)
        found[n], entry[n] = dst, '%s__%s' % (e, n)
        renamed.append(n)
if renamed:
    print('renamed entry symbols (same-named sources): ' + ' '.join(renamed))

wanted = None
if wanted_file:
    wanted = []
    for line in open(wanted_file, encoding='utf-8'):
        cols = line.rstrip('\n').split('\t')
        n = cols[1] if len(cols) > 1 else cols[0]
        if n and not n.startswith('#'):
            wanted.append(n)

excluded = set()
if exclude_file:
    for line in open(exclude_file, encoding='utf-8'):
        n = line.split('\t')[0].strip()
        if n and not n.startswith('#'):
            excluded.add(n)

names = sorted(found) if wanted is None else [n for n in sorted(set(wanted)) if n in found]
names = [n for n in names if n not in excluded]
os.makedirs(out, exist_ok=True)
with open(os.path.join(out, 'static-modules.c'), 'w', newline='\n') as f:
    f.write('/* generated by vlc-rt scripts/vlc_static_table.py: the modules linked into libvlc.dll */\n')
    f.write('#include <stddef.h>\n')
    f.write('typedef int (*vlc_set_cb)(void *, void *, int, ...);\n')
    f.write('typedef int (*vlc_plugin_cb)(vlc_set_cb, void *);\n')
    for n in names:
        f.write('int __cdecl vlc_entry__%s(vlc_set_cb, void *);   /* %s */\n' % (entry[n], n))
    f.write('vlc_plugin_cb vlc_static_modules[] = {\n')
    for n in names:
        f.write('    vlc_entry__%s,\n' % entry[n])
    f.write('    NULL\n};\n')
with open(os.path.join(out, 'modules.rsp'), 'w', newline='\n') as f:
    for n in names:
        f.write('"%s"\n' % found[n])


def msys2win(p):
    return re.sub(r'^/([a-zA-Z])/', lambda d: d.group(1).upper() + ':/', p)


def la_deps(la, seen=None):
    """dependency_libs of a libtool .la: -L/-l flags and other .la files (as their archive)."""
    seen = set() if seen is None else seen
    t = open(la, encoding='utf-8').read()
    m = re.search(r"^dependency_libs='(.*)'$", t, re.M)
    res = []
    for tok in (m.group(1).split() if m else []):
        if tok.endswith('.la'):
            # vlc's own (libvlccore, libcompat, convenience libraries) are linked explicitly or are inside the
            # module archives. a contrib's .la (libtool writes /f/.../prefix/<arch>-dev/lib/libcaca.la when it
            # found one, instead of -lcaca; 12-01 caca, iconv) = its archive + its own dependencies
            p = msys2win(tok)
            if '/vlc-rt/prefix/' not in p.replace('\\', '/') or p in seen or not os.path.exists(p):
                continue
            seen.add(p)
            lt = open(p, encoding='utf-8').read()
            ol = re.search(r"^old_library='(.*)'$", lt, re.M)
            if ol and ol.group(1):
                res.append(os.path.join(os.path.dirname(p), ol.group(1)).replace('\\', '/'))
            res.extend(la_deps(p, seen))
            continue
        # mingw's stack-protector + C++ libs (libmodplug.pc says -lc++: vlc's clang path assumes libc++): clang /GS and
        # MSVC's STL (#pragma lib) need none of them
        if tok in ('-lssp', '-lstdc++', '-lc++'):
            continue
        if tok.startswith('-L='):               # libtool's sysroot form (-L=<dir>), no sysroot here
            tok = '-L' + tok[3:]
        if tok.startswith('-L/'):               # MSYS path -> F:/...
            tok = '-L' + re.sub(r'^/([a-zA-Z])/', lambda d: d.group(1).upper() + ':/', tok[2:])
        res.append(tok)
    return res


deps = []
las = [os.path.join(build, 'modules', '%s_plugin.la' % n) for n in names]
las = [p if os.path.exists(p) else os.path.join(build, 'modules', 'lib%s_plugin.la' % n) for p, n in zip(las, names)]
las += [os.path.join(build, 'src', 'libvlccore.la'), os.path.join(build, 'lib', 'libvlc.la'),
        os.path.join(build, 'compat', 'libcompat.la')]
for la in las:
    for tok in la_deps(la):
        if tok not in deps:
            deps.append(tok)
ldirs = [t for t in deps if t.startswith('-L')]
lflags = [t for t in deps if not t.startswith('-L')]
with open(os.path.join(out, 'libs.rsp'), 'w', newline='\n') as f:
    for t in ldirs + lflags:
        f.write('"%s"\n' % t)
rows = []
for n in sorted(set(found) | set(wanted or [])):
    if n in names:
        rows.append((n, found[n], 'linked'))
    elif n in excluded:
        rows.append((n, found.get(n, '-'), 'no-rt'))
    elif n in found:
        rows.append((n, found[n], 'not wanted'))
    else:
        rows.append((n, '-', 'not built'))
with open(os.path.join(out, 'modules.tsv'), 'w', newline='\n') as f:
    for r in rows:
        f.write('\t'.join(r) + '\n')
print('%d module archives built, %d linked, %d wanted but not built -> %s'
      % (len(found), len(names), sum(1 for r in rows if r[2] == 'not built'), out))
