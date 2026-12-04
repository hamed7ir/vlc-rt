"""Read a run-threads.cmd results folder: fps per clip for thread type frame/slice x loop filter default/nokey.

usage: python -I threads_parse.py <results folder>
fps = frames / rtime of the fastest of the tries.
"""
import re
import sys

text = open(sys.argv[1] + '/threads.log', encoding='utf-8', errors='replace').read()
best = {}
for block in text.split('### ')[1:]:
    head, _, body = block.partition('\n')
    m = re.match(r'(.+?) build=\S+ threads=\S+ tt=(\S+) lf=(\S+)', head.strip())
    fr = re.findall(r'frame=\s*(\d+)', body)
    rt = re.search(r'rtime=([\d.]+)s', body)
    if m and fr and rt and float(rt.group(1)) > 0:
        k = m.groups()
        best[k] = max(best.get(k, 0.0), int(fr[-1]) / float(rt.group(1)))
for c in dict.fromkeys(k[0] for k in best):
    base = best.get((c, 'frame', 'default'))
    print(c)
    for tt in ('frame', 'slice'):
        for lf in ('default', 'nokey'):
            v = best.get((c, tt, lf))
            if v:
                print('  %-5s lf=%-7s %7.1f fps  %s' % (tt, lf, v, '(%+.0f%%)' % ((v / base - 1) * 100) if base else ''))
