"""Read a run-bench.cmd results folder: fps per clip, build, threads and loop filter mode (the best of the tries).

usage: python -I bench_parse.py <results folder> [markdown]
fps = frames decoded / rtime (ffmpeg -benchmark's wall time). Prints, per clip, a table and the gains:
pgo vs plain, pgo vs release, skip-loop-filter nokey/all vs default (pgo build).
"""
import collections
import re
import sys

d = sys.argv[1]
md = len(sys.argv) > 2
text = open(d + '/bench.log', encoding='utf-8', errors='replace').read()
best = {}
for block in text.split('### ')[1:]:
    head, _, body = block.partition('\n')
    m = re.match(r'(.+?) build=(\S+) threads=(\S+) lf=(\S+)', head.strip())
    if not m:
        continue
    key = m.groups()
    frames = re.findall(r'frame=\s*(\d+)', body)
    rt = re.search(r'bench: utime=[\d.]+s stime=[\d.]+s rtime=([\d.]+)s', body)
    if not frames or not rt or float(rt.group(1)) <= 0:
        continue
    fps = int(frames[-1]) / float(rt.group(1))
    best[key] = max(best.get(key, 0.0), fps)
clips = list(dict.fromkeys(k[0] for k in best))
for c in clips:
    print('\n%s' % c)
    rows = [('pgo', 'auto', 'default'), ('plain', 'auto', 'default'), ('release', 'auto', 'default'),
            ('pgo', '1', 'default'), ('plain', '1', 'default'), ('release', '1', 'default'),
            ('pgo', 'auto', 'nokey'), ('pgo', 'auto', 'all'), ('plain', 'auto', 'nokey'), ('plain', 'auto', 'all')]
    if md:
        print('| build | threads | loop filter | fps |\n|---|---|---|---|')
    for b, t, lf in rows:
        v = best.get((c, b, t, lf))
        if v is not None:
            print(('| %s | %s | %s | %.1f |' if md else '  %-8s threads=%-4s lf=%-8s %7.1f fps') % (b, t, lf, v))

    def gain(a, b):
        x, y = best.get((c,) + a), best.get((c,) + b)
        return '%+.1f%%' % ((x / y - 1) * 100) if x and y else '-'
    print('  pgo vs plain: auto %s, 1 thread %s' % (gain(('pgo', 'auto', 'default'), ('plain', 'auto', 'default')),
                                                    gain(('pgo', '1', 'default'), ('plain', '1', 'default'))))
    print('  pgo vs release: auto %s, 1 thread %s' % (gain(('pgo', 'auto', 'default'), ('release', 'auto', 'default')),
                                                      gain(('pgo', '1', 'default'), ('release', '1', 'default'))))
    print('  skip loop filter (pgo, auto): nokey %s, all %s' % (gain(('pgo', 'auto', 'nokey'), ('pgo', 'auto', 'default')),
                                                               gain(('pgo', 'auto', 'all'), ('pgo', 'auto', 'default'))))
