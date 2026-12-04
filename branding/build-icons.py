# VLC RT: VlcRT-icons.dll, the program and file type icons in every RT colour (resource only, no code: one build
# serves every variant; made like Notepad++ RT's NppRT-icons.dll).
#   python -I branding\build-icons.py [--arch arm32|x86] [--out DIR]
# Makes the icons (make-icon-sets.py) into <out>\icons-gen, then links <out>\icons-<arch>\VlcRT-icons.dll.
import argparse, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
RT = r'F:\cr\rt24-cr'
RCEXE = r'D:\Windows Kits\10\bin\10.0.26100.0\x64\rc.exe'
MACHINE = {'arm32': 'ARM', 'x86': 'X86', 'x64': 'X64'}
SUBSYS = {'arm32': '6.02', 'x86': '6.01', 'x64': '6.02'}
ap = argparse.ArgumentParser()
ap.add_argument('--arch', default='arm32', choices=('arm32', 'x86', 'x64'))
ap.add_argument('--out', default=os.path.join(HERE, 'out'))
ap.add_argument('--tree', default=r'F:\vlc-rt\src\vlc-3.0.24', help='the VLC source tree')
ap.add_argument('--no-icons', action='store_true', help='link only (icons-gen made already)')
a = ap.parse_args()
gen = os.path.join(a.out, 'icons-gen')
if not a.no_icons:
    subprocess.run([sys.executable, '-I', os.path.join(HERE, 'make-icon-sets.py'), a.tree, gen], check=True)
root = os.path.join(a.out, 'icons-' + a.arch)
os.makedirs(root, exist_ok=True)
res = os.path.join(root, 'icons.res')
subprocess.run([RCEXE, '/nologo', '/fo', res, os.path.join(gen, 'icons.rc')], check=True)
dll = os.path.join(root, 'VlcRT-icons.dll')
subprocess.run([os.path.join(RT, 'bin', 'lld-link.exe'), '/nologo', '/DLL', '/NOENTRY', '/NODEFAULTLIB', '/Brepro',
                '/MACHINE:' + MACHINE[a.arch], '/SUBSYSTEM:WINDOWS,' + SUBSYS[a.arch], '/OUT:' + dll, res], check=True)
print('%s %d bytes' % (dll, os.path.getsize(dll)))
