# VLC RT: writes modules\gui\qt\util\vlcrt_tones.h, the RT colour palettes for VLC's Qt interface (the same table
# as 7-Zip RT and Notepad++ RT: branding\accents.py).
#   python -I branding\make-tones.py <vlc source tree>
import os, sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from accents import ACCENTS, palette

tree = sys.argv[1]
KEYS = ['accent', 'window', 'list', 'control', 'header', 'border', 'text', 'texthead', 'textdim', 'select',
        'selectdim', 'buttonoff', 'glyph']
out = ['/* vlcrt_tones.h - made by vlc-rt branding/make-tones.py (do not edit by hand)',
       ' * VLC RT: the RT colour palettes (7-Zip RT / Notepad++ RT / Kodi RT), 0xRRGGBB. Index = the RT colour',
       ' * (qt-rt-look 0..7); 8 = VLC classic (VLC\'s own look, no palette here). */',
       '#ifndef VLCRT_TONES_H', '#define VLCRT_TONES_H', '',
       'struct VlcRtTone', '{', '    const char *name;',
       '    unsigned %s;' % ', '.join(KEYS), '};', '',
       'enum { VLCRT_TONES = %d, VLCRT_CLASSIC = %d };' % (len(ACCENTS), len(ACCENTS)), '',
       'static const struct VlcRtTone vlcrt_tones[VLCRT_TONES] = {']
for name, label, acc in ACCENTS:
    p = palette(acc)
    out.append('    { "%s", %s },' % (label, ', '.join('0x%06x' % p[k] for k in KEYS)))
out += ['};', '', '#endif', '']
dst = os.path.join(tree, 'modules', 'gui', 'qt', 'util', 'vlcrt_tones.h')
open(dst, 'w', encoding='utf-8', newline='\n').write('\n'.join(out))
print('wrote', dst)
for name, label, acc in ACCENTS:
    p = palette(acc)
    print('%-7s accent %06x window %06x text %06x glyph %06x' % (name, p['accent'], p['window'], p['text'], p['glyph']))
