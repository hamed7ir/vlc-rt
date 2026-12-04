r"""vlc-rt: the Qt 6 flags VLC's configure and our libvlc.dll link need, taken from the Qt RT SDK's own qmake.

VLC 3.0.24's configure finds Qt 6 by running qmake on modules/gui/qt/qt6.pro (and private-gui.pro) and then GNU make
on the result to print $(DEFINES) $(INCPATH) / $(LIBS). The Qt RT spec (win32-arm-clang-rt24) writes nmake makefiles,
so this script runs the real qmake once (F:\qt-rt\sdk\<sdk>\bin\qmake.bat, read-only use of the Qt RT SDK) and writes,
under F:\vlc-rt\cross\qt\<arch>\:
  qt6.mk, private-gui.mk  GNU make files with DEFINES, INCPATH (absolute, forward slashes), LIBS (empty: the Qt link
                          list goes into our own link, libtool would put full .lib paths into the module archive)
  qt-link.rsp             the whole Qt link list for libvlc.dll: libs, static plugins, their resource objects,
                          system libs as -l<name>, clang_rt builtins (lld-link resolves it via the SDK's LIBPATH)
  qt_plugin_import.cpp    qmake's Q_IMPORT_PLUGIN file (VLC's qt.cpp imports only under QT_STATICPLUGIN)
  query.txt               qmake -query values configure asks for
usage: python -I gen_qt_flags.py <arch arm32> <sdk dir name, e.g. qt6-arm32-static>
"""
import os
import re
import shutil
import subprocess
import sys

arch, sdkname = sys.argv[1], sys.argv[2]
SDK = 'F:/qt-rt/sdk/' + sdkname
QMAKE = SDK.replace('/', '\\') + '\\bin\\qmake.bat'
VLCQT = 'F:/vlc-rt/src/vlc-3.0.24/modules/gui/qt'
OUT = 'F:/vlc-rt/cross/qt/' + arch
WORK = 'F:/vlc-rt/tmp/qtflags-' + arch
for d in (OUT, WORK):
    os.makedirs(d, exist_ok=True)
env = dict(os.environ, QTRT_LTO_CACHE='F:/vlc-rt/ltocache')


def run_qmake(pro, out):
    r = subprocess.run(['cmd', '/c', QMAKE, VLCQT + '/' + pro, '-o', out, 'CONFIG-=debug_and_release',
                        'CONFIG+=release'], cwd=WORK, env=env, capture_output=True, text=True)
    if r.returncode != 0 or not os.path.exists(os.path.join(WORK, out)):
        sys.exit('qmake %s failed:\n%s%s' % (pro, r.stdout, r.stderr))
    return open(os.path.join(WORK, out), encoding='utf-8', errors='replace').read()


def var(text, name):
    m = re.search(r'^%s\s*=\s*(.*)$' % name, text, re.M)
    return m.group(1).split() if m else []


def absinc(flags):
    res = []
    for f in flags:
        if f.startswith('-I'):
            p = f[2:]
            if not re.match(r'^[A-Za-z]:', p):
                p = os.path.normpath(os.path.join(WORK, p))
            if os.path.normcase(os.path.normpath(p)) == os.path.normcase(os.path.normpath(WORK)):
                continue                        # qmake's "-I." = its own output folder: nothing for VLC there
            f = '-I' + p.replace('\\', '/')
        res.append(f)
    return res


qt6 = run_qmake('qt6.pro', 'qmake-qt')
priv = run_qmake('private-gui.pro', 'qmake-private-gui')
for name, text in (('qt6.mk', qt6), ('private-gui.mk', priv)):
    # qt6.mk becomes VLC's QT_CFLAGS (the Qt module's CXXFLAGS): it also carries qmake's C++17 (-std:c++17 in its
    # CXXFLAGS; clang with an msvc target defaults to C++14 like MSVC, and Qt 6 stops there). not in private-gui.mk:
    # that one goes into CPPFLAGS, which moc gets too.
    std = ['-std=gnu++17'] if name == 'qt6.mk' else []
    with open(os.path.join(OUT, name), 'w', newline='\n') as f:
        f.write('# vlc-rt: from the Qt RT qmake (%s) for VLC\'s configure (scripts/gen_qt_flags.py)\n' % sdkname)
        f.write('DEFINES = %s\n' % ' '.join(std + var(text, 'DEFINES')))
        f.write('INCPATH = %s\n' % ' '.join(absinc(var(text, 'INCPATH'))))
        f.write('LIBS =\nLFLAGS =\n')
link = []
for x in var(qt6, 'LIBS'):
    if re.match(r'^[A-Za-z]:', x):
        link.append(x.replace('\\', '/'))
    elif x.lower().endswith('.lib'):
        link.append('-l' + x[:-4])
    else:
        link.append(x)
with open(os.path.join(OUT, 'qt-link.rsp'), 'w', newline='\n') as f:
    f.write('\n'.join('"%s"' % x for x in link) + '\n')
shutil.copy2(os.path.join(WORK, 'qt6_plugin_import.cpp'), os.path.join(OUT, 'qt_plugin_import.cpp'))
q = {}
for k in ('QT_VERSION', 'QT_HOST_BINS', 'QT_INSTALL_BINS', 'QT_HOST_LIBEXECS', 'QT_INSTALL_LIBEXECS'):
    r = subprocess.run(['cmd', '/c', QMAKE, '-query', k], cwd=WORK, env=env, capture_output=True, text=True)
    q[k] = r.stdout.strip()
with open(os.path.join(OUT, 'query.txt'), 'w', newline='\n') as f:
    f.write(''.join('%s=%s\n' % kv for kv in q.items()))
print('%s: %d link items, %d defines, %d include dirs (private-gui %d), qt %s' % (
    OUT, len(link), len(var(qt6, 'DEFINES')), len(var(qt6, 'INCPATH')), len(var(priv, 'INCPATH')), q['QT_VERSION']))
