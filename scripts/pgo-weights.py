r"""vlc-rt: the weights for the one merged profile of VLC + FFmpeg + Qt (the arm32 rule of 12-03, PLAN.md 4c).

usage: python -I -B pgo-weights.py <vlc kit .profdata> <ffmpeg kits .profdata> <qt rt .profdata> [<out .profdata>]
The VLC kit ran the counting libvlc.dll, which holds VLC, FFmpeg and Qt. A function belongs to FFmpeg or Qt when
its name is in that part's own profile (FFmpeg: relative names "libavcodec/x.c;f" + its global names; Qt RT:
absolute names), the rest is VLC. The weights make
  vlc kit's FFmpeg counts x W_vlc = the FFmpeg kits' counts (functions libvlc.dll has) x 1
  Qt RT's counts (functions libvlc.dll has) x W_qt = the vlc kit's Qt counts x W_vlc
so the kit's VLC part, FFmpeg's own training and Qt's own training each weigh in, and none takes the summary over.
With <out>: runs llvm-profdata merge -weighted-input=W,file for the three and writes <out>.txt (the summary).
"""
import os
import subprocess
import sys

PROFDATA = 'F:/cr/rt24-cr/bin/llvm-profdata.exe'


def totals(path):
    """{function name: sum of its counters} from the text form of a profile"""
    txt = subprocess.run([PROFDATA, 'merge', '--text', '-o', '-', path], capture_output=True, text=True,
                         check=True).stdout
    out = {}
    # one record per blank-line separated block: name, hash, number of counters, the counters, then value
    # profile data (not counted); comment lines "# ..." and the ":ir" header dropped first
    for block in txt.split('\n\n'):
        lines = [l for l in block.splitlines() if l and not l.startswith('#') and not l.startswith(':')]
        if len(lines) < 3:
            continue
        try:
            n = int(lines[2])
        except ValueError:
            continue
        s = sum(int(v) for v in lines[3:3 + n] if v.isdigit())
        out[lines[0]] = out.get(lines[0], 0) + s
    return out


vlc_p, ff_p, qt_p = sys.argv[1:4]
out_p = sys.argv[4] if len(sys.argv) > 4 else None
vlc, ff, qt = totals(vlc_p), totals(ff_p), totals(qt_p)
ff_in_kit = sum(c for f, c in vlc.items() if f in ff)
qt_in_kit = sum(c for f, c in vlc.items() if f in qt and f not in ff)
vlc_own = sum(vlc.values()) - ff_in_kit - qt_in_kit
ff_kits = sum(c for f, c in ff.items() if f in vlc)
qt_rt = sum(c for f, c in qt.items() if f in vlc)
print('vlc kit: %d functions, total %.3g: ffmpeg %.3g, qt %.3g, vlc %.3g' % (len(vlc), sum(vlc.values()),
      ff_in_kit, qt_in_kit, vlc_own))
print('ffmpeg kits: %.3g in functions libvlc.dll has (all %.3g)' % (ff_kits, sum(ff.values())))
print('qt rt: %.3g in functions libvlc.dll has (all %.3g)' % (qt_rt, sum(qt.values())))
w_vlc = max(1, round(ff_kits / ff_in_kit)) if ff_in_kit else 1
w_qt = max(1, round(w_vlc * qt_in_kit / qt_rt)) if qt_rt else 1
tot = w_vlc * sum(vlc.values()) + ff_kits + w_qt * qt_rt
print('weights: vlc kit x%d, ffmpeg kits x1, qt rt x%d' % (w_vlc, w_qt))
print('shares after weighting: ffmpeg %.0f%%, vlc %.0f%%, qt %.0f%%' % (
    100.0 * (w_vlc * ff_in_kit + ff_kits) / tot, 100.0 * w_vlc * vlc_own / tot,
    100.0 * (w_vlc * qt_in_kit + w_qt * qt_rt) / tot))
if out_p:
    if os.path.exists(out_p):
        sys.exit('%s exists' % out_p)
    subprocess.run([PROFDATA, 'merge', '-o', out_p, '-weighted-input=%d,%s' % (w_vlc, vlc_p),
                    '-weighted-input=1,%s' % ff_p, '-weighted-input=%d,%s' % (w_qt, qt_p)], check=True)
    summ = subprocess.run([PROFDATA, 'show', out_p], capture_output=True, text=True, check=True).stdout
    with open(out_p + '.txt', 'w', encoding='utf-8', newline='\n') as fp:
        fp.write('-weighted-input %d x %s, 1 x %s, %d x %s\n\n' % (w_vlc, vlc_p, ff_p, w_qt, qt_p))
        fp.write(summ)
    print('wrote %s (%d bytes)' % (out_p, os.path.getsize(out_p)))
