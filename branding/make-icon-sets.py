# VLC RT branding: the program icon and the file type icons in every RT colour, for VlcRT-icons.dll (a resource-only
# DLL next to vlc.exe, linked by build-icons.py). Made like Notepad++ RT's (its branding\make-icon-sets.py).
#   python -I make-icon-sets.py <vlc source tree> <out folder>
# Program icon: VLC's share\icons\vlc.ico (16, 32, 48 and 256 px) and share\icons\128x128\vlc.png. Its orange shades
# (hue 5-50, saturation 0.25 and more: the cone) take the colour's hue and their saturation times the colour's, keeping
# their lightness; the white stripes, the grey base and the highlights stay. Colour 8, VLC classic, is the original.
# File type icons (filetypes.py): drawn by fileicons.exe (GDI+, built here for this machine): a page, a band in the
# colour at its foot with the type's label (32 px and up), and the cone in the same colour above it (24 px and up).
# Resource ids: (colour + 1) * 100 + n, n = the type's number in filetypes.py, 99 = the program icon.
# Also writes <out>\vlc-rt.ico (the purple program icon: vlc.exe's own icon and Setup's) and <out>\png\ (256 px
# program icons per colour, for the poster and Setup's preview).
import colorsys, os, subprocess, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import icotool
import filetypes
from accents import ACCENTS

tree, out = sys.argv[1], sys.argv[2]
SIZES = [16, 20, 24, 32, 40, 48, 64, 128]   # file type icons (no 256: it would triple the dll, Windows scales 128)
RT = r'F:\cr\rt24-cr'
VC = r'D:\Program Files\vs22buildtools\VC\Tools\MSVC\14.44.35207'
SDK = r'D:\Windows Kits\10'
SDKV = '10.0.26100.0'


def hsl(r, g, b):
    h, l, s = colorsys.rgb_to_hls(r / 255.0, g / 255.0, b / 255.0)
    return h * 360, s, l


def rgb_of(h, s, l):
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, max(0.0, min(1.0, l)), max(0.0, min(1.0, s)))
    return int(r * 255 + 0.5), int(g * 255 + 0.5), int(b * 255 + 0.5)


def is_cone(h, s):
    return 5 <= h <= 50 and s >= 0.25


def tinter(accent):
    if accent is None:
        return lambda rgba: rgba
    ah, asat, _ = hsl((accent >> 16) & 255, (accent >> 8) & 255, accent & 255)
    memo = {}

    def tint(rgba):
        o = bytearray(rgba)
        for p in range(0, len(o), 4):
            if o[p + 3] == 0:
                continue
            key = bytes(o[p:p + 3])
            v = memo.get(key)
            if v is None:
                h, s, l = hsl(*key)
                v = bytes(rgb_of(ah, s * asat, l)) if is_cone(h, s) else key
                memo[key] = v
            o[p:p + 3] = v
        return bytes(o)
    return tint


# VLC's icon: the 32-bit image of each size, plus the 128 px png
best = {}
for im in icotool.read_ico(os.path.join(tree, 'share', 'icons', 'vlc.ico')):
    k = (im['w'], im['h'])
    if k not in best or im['bpp'] > best[k]['bpp']:
        best[k] = im
png128 = icotool._read_png(open(os.path.join(tree, 'share', 'icons', '128x128', 'vlc.png'), 'rb').read())
best[(128, 128)] = {'w': 128, 'h': 128, 'bpp': 32, 'rgba': png128['rgba'] if isinstance(png128, dict) else png128[2]}
app = sorted(best.values(), key=lambda im: im['w'])
big = app[-1]
if big['w'] != 256:
    sys.exit('vlc.ico has no 256 px image')
W, px = 256, big['rgba']
# VLC classic's band: the average orange of the cone
cone = [tuple(px[i:i + 3]) for i in range(0, len(px), 4) if px[i + 3] > 200 and is_cone(*hsl(*px[i:i + 3])[:2])]
CLASSIC = tuple(sum(c[j] for c in cone) // max(1, len(cone)) for j in range(3))
CLASSIC = (CLASSIC[0] << 16) | (CLASSIC[1] << 8) | CLASSIC[2]
COLOURS = [(n, a, a) for n, _, a in ACCENTS] + [('Classic', None, CLASSIC)]   # name, tint (None: as it is), band

# the badge for the file icons: the 256 px cone cropped to its pixels
ys = [i // 4 // W for i in range(0, len(px), 4) if px[i + 3] > 8]
xs = [i // 4 % W for i in range(0, len(px), 4) if px[i + 3] > 8]
x0, x1, y0, y1 = min(xs), max(xs) + 1, min(ys), max(ys) + 1
badge = b''.join(px[(y * W + x0) * 4:(y * W + x1) * 4] for y in range(y0, y1))
bw, bh = x1 - x0, y1 - y0

os.makedirs(out, exist_ok=True)
for d in ('badges', 'raw', 'png'):
    os.makedirs(os.path.join(out, d), exist_ok=True)

tool = os.path.join(out, 'fileicons.exe')
cpp = os.path.join(HERE, 'fileicons.cpp')
if not os.path.exists(tool) or os.path.getmtime(tool) < os.path.getmtime(cpp):
    obj = os.path.join(out, 'fileicons.obj')
    subprocess.run([os.path.join(RT, 'bin', 'clang-cl.exe'), '--target=x86_64-pc-windows-msvc', '-vctoolsdir', VC,
                    '-winsdkdir', SDK, '-winsdkversion', SDKV, '/nologo', '/MT', '/O2', '/EHsc', '/std:c++17', '/utf-8',
                    '-W3', '-Wno-deprecated-declarations', '-DUNICODE', '-D_UNICODE', '/c', cpp, '/Fo' + obj], check=True)
    lib = [os.path.join(VC, 'lib', 'x64'), os.path.join(SDK, 'Lib', SDKV, 'ucrt', 'x64'),
           os.path.join(SDK, 'Lib', SDKV, 'um', 'x64')]
    subprocess.run([os.path.join(RT, 'bin', 'lld-link.exe'), '/nologo', '/MACHINE:X64', '/SUBSYSTEM:CONSOLE',
                    '/OUT:' + tool] + ['/LIBPATH:' + x for x in lib] + [obj, 'gdiplus.lib', 'kernel32.lib', 'user32.lib'],
                   check=True)

jobs, packs = [], []
for c, (name, accent, band) in enumerate(COLOURS):
    tint = tinter(accent)
    bp = os.path.join(out, 'badges', '%d.png' % c)
    icotool.write_png(bp, bw, bh, tint(badge))
    icotool.write_png(os.path.join(out, 'png', 'cone-%d-%s.png' % (c, name.lower())), W, W, tint(px))
    for n, label, _, _ in filetypes.TYPES:
        raws = []
        for s in SIZES:
            r = os.path.join(out, 'raw', '%d-%d-%d.raw' % (c, n, s))
            jobs.append('\t'.join((r, str(s), label or '-', '%06x' % band, bp)))
            raws.append((s, r))
        packs.append((c, n, raws))
jf = os.path.join(out, 'jobs.txt')
with open(jf, 'w', encoding='utf-8') as f:
    f.write('\n'.join(jobs) + '\n')
subprocess.run([tool, jf], check=True)

lines = ['// VlcRT-icons.dll: VLC RT\'s program and file type icons in every RT colour (made by',
         '// branding/make-icon-sets.py). id = (colour + 1) * 100 + n: n = a type of filetypes.py, 99 = the',
         '// program icon. Colours: ' + ', '.join('%d %s' % (c, n) for c, (n, _, _) in enumerate(COLOURS)),
         '1 VERSIONINFO', 'FILEVERSION 3,0,24,0', 'PRODUCTVERSION 3,0,24,0', 'FILEFLAGSMASK 0x3f', 'FILEOS 0x40004',
         'FILETYPE 2', 'BEGIN', '  BLOCK "StringFileInfo"', '  BEGIN', '    BLOCK "040904B0"', '    BEGIN',
         '      VALUE "FileDescription", "VLC media player RT icons"', '      VALUE "FileVersion", "3.0.24"',
         '      VALUE "InternalName", "VlcRT-icons"', '      VALUE "OriginalFilename", "VlcRT-icons.dll"',
         '      VALUE "ProductName", "VLC media player RT"', '      VALUE "ProductVersion", "3.0.24"',
         '      VALUE "LegalCopyright", "GPL-2.0-or-later; the VLC icon is by VideoLAN"', '    END', '  END',
         '  BLOCK "VarFileInfo"', '  BEGIN', '    VALUE "Translation", 0x409, 1200', '  END', 'END', '']
for c, (name, accent, band) in enumerate(COLOURS):
    folder = os.path.join(out, '%d-%s' % (c, name.lower()))
    os.makedirs(folder, exist_ok=True)
    tint = tinter(accent)
    p = os.path.join(folder, 'vlc.ico')
    icotool.write_ico(p, [(im['w'], im['h'], tint(im['rgba'])) for im in app], png_min=128)
    lines.append('%d ICON "%s"' % ((c + 1) * 100 + filetypes.APP, p.replace('\\', '/')))
for c, n, raws in packs:
    folder = os.path.join(out, '%d-%s' % (c, COLOURS[c][0].lower()))
    imgs = [(s, s, open(r, 'rb').read()) for s, r in raws]
    p = os.path.join(folder, 'type%d.ico' % n)
    icotool.write_ico(p, imgs, png_min=20)
    lines.append('%d ICON "%s"' % ((c + 1) * 100 + n, p.replace('\\', '/')))
purple = open(os.path.join(out, '0-%s' % COLOURS[0][0].lower(), 'vlc.ico'), 'rb').read()
open(os.path.join(out, 'vlc-rt.ico'), 'wb').write(purple)
with open(os.path.join(out, 'icons.rc'), 'w', encoding='utf-8', newline='\r\n') as f:
    f.write('\n'.join(lines) + '\n')
total = sum(os.path.getsize(os.path.join(dp, fn)) for dp, _, fns in os.walk(out) for fn in fns if fn.endswith('.ico'))
print('%d colours, %d file icons each (+ the program icon), classic band #%06x, %.1f MB of icons -> %s' % (
    len(COLOURS), len(filetypes.TYPES), CLASSIC, total / 1e6, os.path.join(out, 'icons.rc')))
