"""vlc-rt: export the static C runtime from one DLL (libvlc.dll), so plugin DLLs built later share it.

Lists what ucrtbase.dll + vcruntime140.dll export (from the import libs ucrt.lib + vcruntime.lib), keeps the names the
static libs (libucrt.lib + libvcruntime.lib + libcmt.lib) define, and writes:
  <out>.def      EXPORTS for the host DLL (LIBRARY <dll>), DATA where the import lib has no code thunk
  <out>-missing.txt  DLL exports the static libs don't have (a plugin that uses one fails to link: safe)
the host link must name libucrt.lib and libvcruntime.lib itself, before the default libs: otherwise lld resolves an
export before the UCRT is loaded and picks a C++ alias from libcmt.lib's almap objects (_wopen -> ?_wopen@@...).

usage: python -I gen_crt_def.py <arch x86|arm32> <dll name> <out prefix>
"""
import os
import subprocess
import sys

arch, dll, out = sys.argv[1], sys.argv[2], sys.argv[3]
NM = 'F:/cr/rt24-cr/bin/llvm-nm.exe'
M = 'F:/vlc-rt/tc/msvc/lib/' + ('x86' if arch == 'x86' else 'arm')
S = 'F:/vlc-rt/tc/winsdk/Lib/10.0.19041.0/ucrt/' + ('x86' if arch == 'x86' else 'arm')


def nm(path, *flags):
    r = subprocess.run([NM, *flags, path], capture_output=True, text=True)
    for line in r.stdout.splitlines():
        parts = line.split()
        if len(parts) >= 2 and len(parts[-2]) == 1:
            yield parts[-2], parts[-1]


def imports(lib):
    imp, thunk = set(), set()
    for t, name in nm(lib):
        if t == 'U':                  # a static member's reference (vcruntime.lib uses __imp__terminate), not an export
            continue
        if name.startswith('__imp_'):
            imp.add(name[6:])
        elif t == 'T':
            thunk.add(name)
    return {n: (n in thunk) for n in imp}


def defined(lib):
    return {name for t, name in nm(lib, '--defined-only', '-g') if t not in 'Uw'}


def undecorate(name):
    if arch != 'x86' or name.startswith('?'):
        return name
    if '@' in name:               # stdcall _name@N / fastcall @name@N: lld takes these decorated, as they are
        return name
    return name[1:] if name.startswith('_') else name


dllexp = {}
for lib in (S + '/ucrt.lib', M + '/vcruntime.lib'):
    dllexp.update(imports(lib))
static = defined(S + '/libucrt.lib') | defined(M + '/libvcruntime.lib') | defined(M + '/libcmt.lib')

keep = sorted(n for n in dllexp if n in static)
missing = sorted(n for n in dllexp if n not in static)
with open(out + '.def', 'w', newline='\n') as f:
    f.write('LIBRARY %s\nEXPORTS\n' % dll)
    for n in keep:
        f.write('    %s%s\n' % (undecorate(n), '' if dllexp[n] else ' DATA'))
with open(out + '-missing.txt', 'w', newline='\n') as f:
    f.write('\n'.join(missing) + '\n')
print('%s: %d DLL exports, %d in the static libs (%d data), %d missing -> %s.def'
      % (arch, len(dllexp), len(keep), sum(1 for n in keep if not dllexp[n]), len(missing), out))
