r"""Check run-pgo.cmd's command-line handling with hand-made test lists (x86 binaries, on the server).

usage: python -I selftest_cmd.py <empty test folder>
Lines carry the characters the real lists contain: | ' ; ( ) [ ] \, and quoted arguments with spaces.
Every line must end "ok" (or, for the deliberately broken ones, "failed").
"""
import os
import shutil
import subprocess
import sys

T = sys.argv[1]
if os.path.exists(T) and os.listdir(T):
    sys.exit(T + ' is not empty')
for d in ('bin', 'tests', 'extra', 'media'):
    os.makedirs(os.path.join(T, d), exist_ok=True)
shutil.copy2('F:/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe', os.path.join(T, 'bin'))
shutil.copy2('F:/vlc-rt/kit-src/kitrun/x86/kitrun.exe', os.path.join(T, 'bin'))
shutil.copy2('F:/vlc-rt/kit/ffmpeg-pgo-kit/media/opus_speech_detodos.opus', os.path.join(T, 'extra'))
src = open('F:/vlc-rt/kit-src/ffpgo/run-pgo.cmd', encoding='utf-8').read().replace('\r\n', '\n')
open(os.path.join(T, 'run-pgo.cmd'), 'w', encoding='utf-8', newline='\r\n').write(src)
A6 = "aevalsrc='sin(440*2*PI*t)|sin(554*2*PI*t)|sin(660*2*PI*t)|sin(880*2*PI*t)|0.5*sin(110*2*PI*t)|sin(330*2*PI*t)':s=48000"
L = {
    'encode': [
        r"enc-pipe~120~-filter_complex " + A6 + r":d=1,aformat=channel_layouts=stereo[a] -map [a] -c:a pcm_s16le work\enc\t1.wav",
        r"enc-paren~120~-filter_complex " + A6 + r":d=1,aformat=channel_layouts=5.1(side)[a] -map [a] -c:a flac -ar 44100 work\enc\t2.flac",
        r'enc-space~120~-filter_complex "testsrc2=s=320x240:r=25:d=1,drawbox=10:10:100:100:color=red@0.5[v]" -map [v] -pix_fmt yuv420p -c:v mpeg4 work\enc\t3.avi',
    ],
    'decode': [
        r'dec-t1~120~-i work\enc\t1.wav -f null -',
        r'dec-t3~120~-t 20 -i work\enc\t3.avi -map 0:v:0 -pix_fmt bgra -f null -',
        r'dec-missing~120~-i work\enc\nothere.mkv -f null -',
    ],
    'hw': [r'hw-x~120~-hwaccel d3d11va -hwaccel_output_format d3d11 -i work\enc\t3.avi -map 0:v:0 -f null -'],
    'swscale': [r"sws-x~120~-filter_complex testsrc2=s=640x360:r=25:d=1,format=nv12,split=2[s0][s1];[s0]format=bgra[o0];[s1]format=yuv420p10le[o1] -map [o0] -f null - -map [o1] -f null -"],
    'swresample': [r'swr-x~120~-filter_complex sine=frequency=1000:sample_rate=44100:duration=2,aresample=48000:resampler=swr:dither_method=triangular,aformat=sample_fmts=s16[o] -map [o] -f null -'],
    'filters': [
        r'vf-sel~120~-filter_complex testsrc2=s=640x360:r=25:d=2,select=gt(scene\,0.1)[o] -map [o] -f null -',
        r'vf-geq~120~-filter_complex testsrc2=s=320x240:r=25:d=1,geq=lum=p(X\,Y)[o] -map [o] -f null -',
        r'vf-conv~120~-filter_complex "testsrc2=s=320x240:r=25:d=1,convolution=0 -1 0 -1 5 -1 0 -1 0:0 -1 0 -1 5 -1 0 -1 0:0 -1 0 -1 5 -1 0 -1 0:0 -1 0 -1 5 -1 0 -1 0[o]" -map [o] -f null -',
        r"af-pan~120~-filter_complex " + A6 + r":d=1,pan=stereo|c0=c0+c2|c1=c1+c3[o] -map [o] -f null -",
        r"af-delay~120~-filter_complex " + A6 + r":d=1,adelay=100|200[o] -map [o] -f null -",
    ],
    'remux': [r'remux-x~120~-i work\enc\t3.avi -c copy work\remux\t3.mkv', r'remuxdec-x~120~-i work\remux\t3.mkv -f null -'],
}
for k, rows in L.items():
    with open(os.path.join(T, 'tests', k + '.txt'), 'w', encoding='utf-8', newline='\r\n') as f:
        f.write('# %s: self test (no tilde on this line)\n' % k)
        f.write('\n'.join(rows) + '\n')
p = subprocess.run(['cmd', '/c', os.path.join(T, 'run-pgo.cmd')], cwd=T, stdin=subprocess.DEVNULL,
                   capture_output=True, text=True, errors='replace')
res = os.path.join(T, 'results')
ok = open(os.path.join(res, 'ok.txt'), encoding='utf-8').read().split('\n')
bad = open(os.path.join(res, 'failed.txt'), encoding='utf-8').read().split('\n')
want_fail = {'dec-missing', 'hw-x'}
allok = True
for k, rows in L.items():
    for r in rows:
        tid = r.split('~', 1)[0]
        got = 'ok' if tid in ok else ('failed' if any(b.endswith(' ' + tid) for b in bad) else 'MISSING')
        expect = 'failed' if tid in want_fail else 'ok'
        flag = '' if got == expect else '   <-- UNEXPECTED'
        allok &= not flag
        print('%-12s %s%s' % (tid, got, flag))
print('extra lines ok:', sum(1 for x in ok if x.startswith('extra')))
print('ALL AS EXPECTED' if allok else 'SOMETHING IS WRONG (see %s\\log.txt)' % res)
