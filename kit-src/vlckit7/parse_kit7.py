r"""vlc-rt: read a kit 7 results folder (run-test.cmd): checkasm, decode speed, playback drops.

usage: python -I parse_kit7.py <results-kit7 folder>
"""
import os
import re
import sys

R = sys.argv[1]


def read(name):
    p = os.path.join(R, name)
    return open(p, encoding='utf-8', errors='replace').read().replace('\r', '') if os.path.isfile(p) else ''


print('== checkasm (all functions)')
t = read('checkasm-all.txt')
for line in t.splitlines():
    if 'FAILED' in line or line.startswith('checkasm:') or 'kitrun:' in line:
        print('  ' + line)

print('\n== checkasm timings, 10-bit SAO and weighted prediction (c vs neon)')
for f in ('checkasm-bench-sao.txt', 'checkasm-bench-pel.txt'):
    for line in read(f).splitlines():
        if re.search(r'(sao_(band|edge)_\d+|_uni_w_\w+?)_10_(c|neon):', line):
            print('  ' + line.strip())
        elif 'FAILED' in line or line.startswith('checkasm:'):
            print('  ' + line.strip())

print('\n== decode speed (ffmpeg -benchmark, frames / real time)')
rows = {}
for name in sorted(os.listdir(R)):
    if not name.startswith('dec-'):
        continue
    t = read(name)
    frames = re.findall(r'frame=\s*(\d+)', t)
    bench = re.search(r'bench: utime=([\d.]+)s stime=([\d.]+)s rtime=([\d.]+)s', t)
    n = int(frames[-1]) if frames else 0
    rt = float(bench.group(3)) if bench else 0.0
    fps = n / rt if rt else 0.0
    key = name[:-4]
    print('  %-16s frames %5d  real %6.2f s  cpu %6.2f s  %6.1f fps' % (
        key, n, rt, (float(bench.group(1)) + float(bench.group(2))) if bench else 0.0, fps))
    clip, kind = key.split('-')[1], key.split('-')[2]
    rows.setdefault(clip, {}).setdefault(kind, []).append(fps)
for clip, kinds in sorted(rows.items()):
    o, n = kinds.get('old', []), kinds.get('new', [])
    if o and n:
        ao, an = sum(o) / len(o), sum(n) / len(n)
        print('  %s: old %.1f fps, new %.1f fps (%+.0f%%)' % (clip, ao, an, (an / ao - 1) * 100 if ao else 0))

print('\n== playback, 1080p (vlc log: dropped = "too late to be displayed", late = "might be displayed late")')
log = read('kit7.log')
for m in re.finditer(r'^== (play-\S+)\n(.*?)(?=^== |\Z)', log, re.M | re.S):
    k = re.search(r'kitrun: (?:exit=(-?\d+)|timeout[^\n]*?) ms=(\d+)(?: cpu=(\d+))?', m.group(2))
    t = read(m.group(1) + '.txt')
    print('  %-16s exit %s  cpu %6s ms  dropped %4d  late %4d  decoder behind %3d' % (
        m.group(1), k.group(1) if k else '?', k.group(3) if k and k.group(3) else '?',
        t.count('picture is too late to be displayed'), t.count('picture might be displayed late'),
        len(re.findall(r'More than \d+ late frames', t))))
