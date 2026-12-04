"""Check and time the VP9 skip_loop_filter patch on the server (x86 build).

usage: python -I vp9_skiplf_check.py <patched ffmpeg.exe> <unpatched ffmpeg.exe> <vp9 clip>
1. default decoding: framemd5 of the first 120 frames, patched == unpatched (nothing changes unless asked)
2. skip_loop_filter all: output differs (the filter really is skipped)
3. time (utime from -benchmark, best of 3, one thread and default threads) for none / nonref / nonkey / all
"""
import re
import subprocess
import sys

new, old, clip = sys.argv[1:4]


def md5(exe, extra):
    p = subprocess.run([exe, '-hide_banner', '-nostdin', '-loglevel', 'error'] + extra +
                       ['-i', clip, '-map', '0:v:0', '-frames:v', '120', '-f', 'framemd5', '-'],
                       capture_output=True, text=True)
    return [l.split(',')[-1].strip() for l in p.stdout.splitlines() if l and not l.startswith('#')]


def bench(exe, extra, threads):
    best = None
    for _ in range(3):
        p = subprocess.run([exe, '-hide_banner', '-nostdin', '-benchmark', '-threads', threads] + extra +
                           ['-stream_loop', '-1', '-t', '30', '-i', clip, '-map', '0:v:0', '-f', 'null', '-'],
                           capture_output=True, text=True)
        m = re.search(r'bench: utime=([\d.]+)s.*?rtime=([\d.]+)s', p.stderr)
        if m:
            v = (float(m.group(1)), float(m.group(2)))
            best = v if best is None or v[1] < best[1] else best
    return best


a, b = md5(new, []), md5(old, [])
print('default: %d frames, patched == unpatched: %s' % (len(a), a == b and len(a) > 0))
c = md5(new, ['-skip_loop_filter', 'all'])
print('skip_loop_filter all: %d of %d frames differ from default' % (sum(x != y for x, y in zip(a, c)), len(c)))
for threads in ('1', '0'):
    base = None
    for mode in ('none', 'nonref', 'nonkey', 'all'):
        extra = [] if mode == 'none' else ['-skip_loop_filter', mode]
        r = bench(new, extra, threads)
        if r is None:
            print('  %s threads=%s: no bench line' % (mode, threads))
            continue
        base = base or r[1]
        print('  threads=%-4s %-7s rtime %6.2f s  utime %6.2f s  (%+.0f%% speed)' %
              ('auto' if threads == '0' else threads, mode, r[1], r[0], (base / r[1] - 1) * 100))
