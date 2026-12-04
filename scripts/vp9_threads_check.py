"""Compare FFmpeg's VP9 threading modes with a fixed thread count (server proxy for the 4-core tablets).

usage: python -I vp9_threads_check.py <ffmpeg.exe> <clip> [threads=4]
For thread_type frame / slice (tiles) and skip_loop_filter default / nokey: best fps of 3 runs (15 s of content),
plus framemd5 equality of slice vs frame threading (both must decode the same picture).
"""
import re
import subprocess
import sys

exe, clip = sys.argv[1:3]
threads = sys.argv[3] if len(sys.argv) > 3 else '4'


def run(tt, lf):
    best = 0.0
    for _ in range(3):
        a = [exe, '-hide_banner', '-nostdin', '-benchmark', '-threads', threads, '-thread_type', tt]
        if lf:
            a += ['-skip_loop_filter', lf]
        a += ['-stream_loop', '-1', '-t', '15', '-i', clip, '-map', '0:v:0', '-f', 'null', '-']
        p = subprocess.run(a, capture_output=True, text=True)
        fr = re.findall(r'frame=\s*(\d+)', p.stderr)
        rt = re.search(r'rtime=([\d.]+)s', p.stderr)
        if fr and rt:
            best = max(best, int(fr[-1]) / float(rt.group(1)))
    return best


def md5(tt):
    p = subprocess.run([exe, '-hide_banner', '-nostdin', '-loglevel', 'error', '-threads', threads, '-thread_type', tt,
                        '-i', clip, '-map', '0:v:0', '-frames:v', '240', '-f', 'framemd5', '-'],
                       capture_output=True, text=True)
    return [l.split(',')[-1].strip() for l in p.stdout.splitlines() if l and not l.startswith('#')]


print('slice == frame output (240 frames):', md5('slice') == md5('frame'))
base = run('frame', None)
for tt, lf in (('frame', None), ('slice', None), ('frame', 'nokey'), ('slice', 'nokey')):
    v = run(tt, lf)
    print('threads=%s thread_type=%-5s lf=%-7s %7.1f fps (%+.0f%% vs frame threading)' %
          (threads, tt, lf or 'default', v, (v / base - 1) * 100))
