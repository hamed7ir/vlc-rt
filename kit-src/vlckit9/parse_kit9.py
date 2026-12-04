r"""vlc-rt: read a kit 9 / 9b results folder (run-test.cmd): the final PGO + ThinLTO build against kit 8.

usage: python -I parse_kit9.py <results-kit9 or results-kit9b folder> (9b adds the mp3 encoding check)
playback: vlc's cpu time over the same stretch of the clip (kitrun cpu=), late pictures from vlc's log;
start-up: wall time of open + 2 s of the mp3 + close; decode: ffmpeg -benchmark frames per second.
"""
import os
import re
import sys

R = sys.argv[1]


def read(name):
    p = os.path.join(R, name)
    return open(p, encoding='utf-8', errors='replace').read().replace('\r', '') if os.path.isfile(p) else ''


log = read('kit9.log')
runs = {}
for m in re.finditer(r'^== (\S+)\n(.*?)(?=^== |^end |\Z)', log, re.M | re.S):
    k = re.search(r'kitrun: (?:exit=(-?\d+)|(timeout)[^\n]*?) ms=(\d+)(?: cpu=(\d+))?', m.group(2))
    runs[m.group(1)] = (k.group(2) or k.group(1), int(k.group(3)), int(k.group(4) or 0)) if k else ('?', 0, 0)


def pct(o, n):
    return (n / o - 1) * 100 if o else 0.0


def avg(v):
    return sum(v) / len(v) if v else 0.0


print('== playback (lower cpu = better; dropped = "too late to be displayed", late = "might be displayed late")')
tests = []
for name in runs:
    if name.startswith('play-'):
        t = name[5:].rsplit('-', 2)[0]
        if t not in tests:
            tests.append(t)
for t in tests:
    cpu = {'old': [], 'new': []}
    for name, (ex, ms, c) in runs.items():
        if not name.startswith('play-%s-' % t):
            continue
        side = name.rsplit('-', 2)[1]
        txt = read(name + '.txt')
        dropped = txt.count('picture is too late to be displayed')
        late = txt.count('picture might be displayed late')
        print('  %-24s exit %-4s wall %6d ms  cpu %6d ms  dropped %4d  late %4d' % (name, ex, ms, c, dropped, late))
        cpu[side].append(c)
    o, n = avg(cpu['old']), avg(cpu['new'])
    print('  -> %s: cpu old %.0f ms, new %.0f ms (%+.1f%%)' % (t, o, n, pct(o, n)))

print('\n== mp3 encoding (15 s of the mp3 -> 128 kb/s mp3; kit 8 has no mp3 encoder, the new build has lame)')
for name, (ex, ms, c) in runs.items():
    if not name.startswith('enc-'):
        continue
    out = os.path.join(R, name + '.mp3')
    size = os.path.getsize(out) if os.path.isfile(out) else -1
    txt = read(name + '.txt')
    noenc = 'cannot find audio encoder' in txt
    head = open(out, 'rb').read(4) if size > 0 else b''
    mp3 = size > 0 and (head[:3] == b'ID3' or (len(head) > 1 and head[0] == 0xFF and (head[1] & 0xE0) == 0xE0))
    print('  %-14s exit %-4s wall %6d ms  cpu %6d ms  output %8d bytes  %s' % (
        name, ex, ms, c, size, 'mp3 frames' if mp3 else ('no encoder (as expected for kit 8)' if noenc
                                                          else 'NO MP3 OUTPUT')))
    # 15 s at 128 kb/s is about 240 KB

print('\n== start-up (wall time of open + 2 s of the mp3 + close; lower = better)')
for t in ('dummy', 'qt'):
    w = {'old': [], 'new': []}
    c = {'old': [], 'new': []}
    for name, (ex, ms, cp) in runs.items():
        if name.startswith('start-%s-' % t):
            side = name.split('-')[2]
            w[side].append(ms)
            c[side].append(cp)
            if ex != '0':
                print('  %s exit %s' % (name, ex))
    print('  %-6s wall old %s new %s -> %.0f / %.0f ms (%+.1f%%); cpu %.0f / %.0f ms (%+.1f%%)' % (
        t, w['old'], w['new'], avg(w['old']), avg(w['new']), pct(avg(w['old']), avg(w['new'])),
        avg(c['old']), avg(c['new']), pct(avg(c['old']), avg(c['new']))))

print('\n== decode speed (ffmpeg -benchmark, frames / real time; higher = better)')
fps = {}
for name in sorted(os.listdir(R)):
    if not name.startswith('dec-') or not name.endswith('.txt'):
        continue
    t = read(name)
    frames = re.findall(r'frame=\s*(\d+)', t)
    bench = re.search(r'bench: utime=([\d.]+)s stime=([\d.]+)s rtime=([\d.]+)s', t)
    n = int(frames[-1]) if frames else 0
    rt = float(bench.group(3)) if bench else 0.0
    f = n / rt if rt else 0.0
    key = name[4:-4]
    test, side = key.rsplit('-', 2)[0], key.rsplit('-', 2)[1]
    print('  %-22s frames %5d  real %6.2f s  %6.1f fps' % (key, n, rt, f))
    fps.setdefault(test, {}).setdefault(side, []).append(f)
for test, s in fps.items():
    o, n = avg(s.get('old', [])), avg(s.get('new', []))
    print('  -> %s: old %.1f fps, new %.1f fps (%+.1f%%)' % (test, o, n, pct(o, n)))
