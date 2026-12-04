"""Read an HEVC bench results folder (kit-src/ffbench-hevc/run-bench.cmd): fps per clip, build, threads and mode,
the best of the tries, and the gains: pgo vs plain, pgo vs pgo1130, the cost of VLC's 10-bit to 8-bit step.

usage: python -I bench_parse.py <results folder>
fps = frames decoded / rtime (ffmpeg -benchmark's wall time).
"""
import re
import sys

text = open(sys.argv[1] + '/bench.log', encoding='utf-8', errors='replace').read()
best = {}
for block in text.split('### ')[1:]:
    head, _, body = block.partition('\n')
    m = re.match(r'(.+?) build=(\S+) threads=(\S+) mode=(\S+)', head.strip())
    if not m:
        continue
    frames = re.findall(r'frame=\s*(\d+)', body)
    rt = re.search(r'bench: utime=[\d.]+s stime=[\d.]+s rtime=([\d.]+)s', body)
    if not frames or not rt or float(rt.group(1)) <= 0:
        continue
    fps = int(frames[-1]) / float(rt.group(1))
    best[m.groups()] = max(best.get(m.groups(), 0.0), fps)


def gain(a, b):
    return '%+.1f%%' % ((best[a] / best[b] - 1) * 100) if a in best and b in best else '-'


for c in dict.fromkeys(k[0] for k in best):
    print('\n%s' % c)
    for th in ('auto', '1'):
        cells = ['%s %.1f' % (b, best[(c, b, th, 'decode')]) for b in ('pgo', 'pgo1130', 'plain')
                 if (c, b, th, 'decode') in best]
        print('  threads %-4s fps: %s' % (th, ', '.join(cells)))
    print('  pgo vs plain: auto %s, 1 thread %s' % (gain((c, 'pgo', 'auto', 'decode'), (c, 'plain', 'auto', 'decode')),
                                                    gain((c, 'pgo', '1', 'decode'), (c, 'plain', '1', 'decode'))))
    print('  pgo vs pgo1130: auto %s, 1 thread %s' % (
        gain((c, 'pgo', 'auto', 'decode'), (c, 'pgo1130', 'auto', 'decode')),
        gain((c, 'pgo', '1', 'decode'), (c, 'pgo1130', '1', 'decode'))))
    if (c, 'pgo', 'auto', 'to8bit') in best:
        print('  with 10-bit -> 8-bit (VLC): pgo %.1f fps (%s), plain %.1f fps (%s)' % (
            best[(c, 'pgo', 'auto', 'to8bit')], gain((c, 'pgo', 'auto', 'to8bit'), (c, 'pgo', 'auto', 'decode')),
            best.get((c, 'plain', 'auto', 'to8bit'), 0), gain((c, 'plain', 'auto', 'to8bit'), (c, 'plain', 'auto', 'decode'))))
