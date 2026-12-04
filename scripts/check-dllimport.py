r"""vlc-rt: find dllimport mismatches between static libraries: an object that calls __imp_X while X itself is
defined in a static library of the prefix (12-02: gnutls -> bundled libtasn1, VLC's upnp module -> libupnp).
lld-link only fills __imp_X from an X that is already loaded, so such references end up undefined in libvlc.dll.

usage: python -I check-dllimport.py <arch> [<extra .lib> ...]   (prefix\<arch>-dev\lib\*.lib + the extra ones,
e.g. VLC's module archives); prints the library, the symbol, and where X is defined.
"""
import glob
import os
import subprocess
import sys

NM = r'F:\cr\rt24-cr\bin\llvm-nm.exe'
arch = sys.argv[1]
libs = sorted(glob.glob(r'F:\vlc-rt\prefix\%s-dev\lib\*.lib' % arch)) + sys.argv[2:]
defined = {}
imports = {}
for lib in libs:
    out = subprocess.run([NM, '--defined-only', lib], capture_output=True, text=True, errors='replace').stdout
    for line in out.splitlines():
        parts = line.split()
        if len(parts) >= 3 and parts[1] in 'TDBR':
            defined.setdefault(parts[2], os.path.basename(lib))
    out = subprocess.run([NM, '-u', lib], capture_output=True, text=True, errors='replace').stdout
    for line in out.splitlines():
        s = line.split()[-1] if line.split() else ''
        if s.startswith('__imp_'):
            imports.setdefault(s[6:], set()).add(os.path.basename(lib))
bad = 0
for sym in sorted(imports):
    if sym in defined:
        bad += 1
        print('%-40s imported by %s, defined in %s' % (sym, ', '.join(sorted(imports[sym])), defined[sym]))
print('%d dllimport mismatches in %d libraries' % (bad, len(libs)))
