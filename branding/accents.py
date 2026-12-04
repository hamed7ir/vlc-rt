# VLC RT branding: the RT colours, the same as 7-Zip RT and Notepad++ RT (Kodi RT purple first), and the dark palette
# each one makes (7-Zip RT's lightness/saturation steps; Kodi RT's hand-picked purple palette kept as it is). The
# numbers are the RT colour indexes: 0-7 these, 8 = VLC classic (VLC's own look and the orange cone).
# Taken from Notepad++ RT's branding\make-themes.py (ACCENTS, palette()), so all RT apps share one table.
import colorsys

ACCENTS = [('Purple', 'Purple (Kodi RT)', 0xa24bff), ('Blue', 'Blue', 0x3d8bff), ('Teal', 'Teal', 0x22c7b8),
           ('Green', 'Green', 0x3ccf6e), ('Orange', 'Orange', 0xff8a2b), ('Red', 'Red', 0xff4d5e),
           ('Pink', 'Pink', 0xff5fb7), ('Gray', 'Gray', 0x9aa0a6)]
CLASSIC = 8


def hsl(h, s, l):
    s = min(max(s, 0), 1)
    l = min(max(l, 0), 1)
    r, g, b = colorsys.hls_to_rgb((h % 360) / 360.0, l, s)
    return (int(r * 255 + .5) << 16) | (int(g * 255 + .5) << 8) | int(b * 255 + .5)


def to_hsl(c):
    r, g, b = ((c >> 16) & 255) / 255.0, ((c >> 8) & 255) / 255.0, (c & 255) / 255.0
    h, l, s = colorsys.rgb_to_hls(r, g, b)
    return h * 360, s, l


def palette(accent):
    h, s, l = to_hsl(accent)
    k = s
    p = {
        'window': hsl(h, .645 * k, .122), 'list': hsl(h, .722 * k, .071), 'control': hsl(h, .649 * k, .190),
        'header': hsl(h, .778 * k, .141), 'border': hsl(h, .755 * k, .304), 'text': hsl(h, .667 * k, .941),
        'texthead': hsl(h, 1.0 * k, .906), 'textdim': hsl(h, .237 * k, .578),
        'accent': hsl(h, s, min(max(l, .50), .75)), 'select': hsl(h, .487 * k, .443),
        'selectdim': hsl(h, .478 * k, .263), 'buttonoff': hsl(h, .600 * k, .157),
    }
    if accent == 0xa24bff:   # Kodi RT's hand-picked purple palette (7-Zip RT and Notepad++ RT keep it as it is)
        p.update(window=0x1a0b33, list=0x12051f, control=0x2a1150, header=0x1d0840, border=0x4a1388, text=0xeee6fa,
                 texthead=0xe3cfff, textdim=0x8f7aad, accent=0xa24bff, select=0x6b3aa8, selectdim=0x3d2363,
                 buttonoff=0x221040)
    # VLC RT: the toolbar glyphs (VLC draws them #747474 for a light window): light, a little under the text
    p['glyph'] = hsl(h, .45 * k, .84) if accent != 0xa24bff else 0xd9ccf2
    return p
