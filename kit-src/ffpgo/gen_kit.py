r"""Make the test lists of the FFmpeg PGO training kit, each command checked on the build server first.

usage: python -I gen_kit.py <kit dir> <x86 ffmpeg.exe>

The kit dir holds media\ (real clips), fate\ (FFmpeg's own samples) and gets tests\*.txt, one command per line:
    <id>~<seconds>~<ffmpeg arguments>
run-pgo.cmd runs each line as: bin\kitrun.exe <seconds> bin\ffmpeg.exe -hide_banner -nostdin -y -loglevel error <args>
(<seconds> = the device time limit: 80x the server time, 120..1800 s).

Lists, in run order:
  encode      every FFmpeg encoder once (some twice: a second pixel format / 5.1), from synthetic sources
  decode      every file the encoders wrote, every real clip and every FATE sample: as it is, on one thread,
              video to BGRA (swscale), audio to 48 kHz stereo s16 (swresample), subtitles to ASS
  hw          hardware decoding (d3d11va zero-copy, d3d11va copy-back, dxva2) of the clips and some samples:
              device only (the server has no GPU), never checked here
  swscale     pixel format conversions and scalers (several outputs per run)
  swresample  sample format / rate / channel layout conversions
  filters     the libavfilter filters Kodi and TelegArm use, and many more
  remux       the clips copied into other containers (and through bitstream filters), then decoded again
Writes tests\SUMMARY.txt (counts, server seconds per list, what was dropped and why).
"""
import os
import re
import subprocess
import sys
import time

KIT, FF = os.path.abspath(sys.argv[1]), os.path.abspath(sys.argv[2])
COMMON = ['-hide_banner', '-nostdin', '-y', '-loglevel', 'error']
os.makedirs(os.path.join(KIT, 'work', 'enc'), exist_ok=True)
os.makedirs(os.path.join(KIT, 'work', 'tmp'), exist_ok=True)
os.makedirs(os.path.join(KIT, 'work', 'remux'), exist_ok=True)
os.makedirs(os.path.join(KIT, 'tests'), exist_ok=True)
dropped = []          # (list, id, reason)
lists = {}            # name -> [(id, seconds, args)]


CACHE_PATH = os.path.join(KIT, 'tests', '.gen-cache.json')
try:
    import json
    CACHE = json.load(open(CACHE_PATH, encoding='utf-8'))
except Exception:  # noqa: BLE001
    CACHE = {}


def ff(args, timeout=180):
    """run the x86 ffmpeg; results are cached (a re-run only runs new commands, unless the output is gone)"""
    key = '\x1f'.join(args)
    hit = CACHE.get(key)
    outs = [a for a in args if a.startswith('work\\')]
    if hit and (hit[0] != 0 or all(os.path.exists(os.path.join(KIT, o)) for o in outs)):
        return hit[0], hit[1], hit[2]
    t = time.time()
    try:
        p = subprocess.run([FF] + COMMON + args, cwd=KIT, capture_output=True, text=True, errors='replace',
                           timeout=timeout)
        res = (p.returncode, time.time() - t, p.stderr[-2000:])
    except subprocess.TimeoutExpired:
        res = (-999, time.time() - t, 'timeout')
    CACHE[key] = res
    if len(CACHE) % 50 == 0:
        save_cache()
    return res


def save_cache():
    import json
    with open(CACHE_PATH + '.tmp', 'w', encoding='utf-8') as f:
        json.dump(CACHE, f)
    os.replace(CACHE_PATH + '.tmp', CACHE_PATH)


def ff_out(args):
    p = subprocess.run([FF, '-hide_banner'] + args, cwd=KIT, capture_output=True, text=True, errors='replace')
    return p.stdout + p.stderr


def dev_limit(sec):
    return int(min(1800, max(120, round(sec * 80))))


SERVER_SEC = {}       # list name -> measured server seconds


def add(name, tid, sec, args):
    lists.setdefault(name, []).append((tid, dev_limit(sec), args))
    SERVER_SEC[name] = SERVER_SEC.get(name, 0.0) + sec


def check_add(name, tid, args, timeout=180):
    rc, sec, err = ff(args, timeout)
    if rc == 0:
        add(name, tid, sec, args)
        return True
    dropped.append((name, tid, (err.strip().splitlines() or ['rc %d' % rc])[-1][:160]))
    return False


# ---------------------------------------------------------------------------------------------------- encoders
def parse_list(out):
    rows = []
    started = False
    for line in out.splitlines():
        if line.strip().startswith('------'):
            started = True
            continue
        if started:
            m = re.match(r'^\s([VAS])([A-Z.]{5})\s+(\S+)\s+(.*)$', line)
            if m:
                rows.append((m.group(1), m.group(2), m.group(3), m.group(4)))
    return rows


def enc_info(name):
    out = ff_out(['-h', 'encoder=' + name])
    info = {}
    for key, pat in (('pix', r'Supported pixel formats:\s*(.*)'), ('rates', r'Supported sample rates:\s*(.*)'),
                     ('sfmt', r'Supported sample formats:\s*(.*)'), ('layouts', r'Supported channel layouts:\s*(.*)')):
        m = re.search(pat, out)
        info[key] = m.group(1).split() if m else []
    return info


# file extension (= container / muxer) tried first for an encoder; then the generic ones
EXT = {
    'a64multi': ['a64'], 'a64multi5': ['a64'], 'roq': ['roq'], 'h261': ['h261', 'nut'], 'h263': ['h263', '3gp'],
    'h263p': ['3gp', 'nut'], 'mpeg1video': ['mpg'], 'mpeg2video': ['m2v', 'ts', 'vob'], 'mpeg4': ['mp4', 'avi'],
    'msmpeg4v2': ['avi'], 'msmpeg4': ['avi'], 'wmv1': ['wmv'], 'wmv2': ['wmv'], 'flv': ['flv'], 'flashsv': ['flv'],
    'flashsv2': ['flv'], 'rv10': ['rm'], 'rv20': ['rm'], 'svq1': ['mov'], 'prores': ['mov'], 'prores_aw': ['mov'],
    'prores_ks': ['mov'], 'qtrle': ['mov'], 'rpza': ['mov'], 'smc': ['mov'], 'dnxhd': ['mov', 'mxf'],
    'dvvideo': ['dv', 'avi'], 'mjpeg': ['avi', 'jpg'], 'ljpeg': ['avi'], 'cinepak': ['avi', 'mov'],
    'msvideo1': ['avi'], 'zmbv': ['avi'], 'zlib': ['avi'], 'huffyuv': ['avi'], 'ffvhuff': ['avi', 'mkv'],
    'utvideo': ['avi', 'mkv'], 'magicyuv': ['avi', 'mkv'], 'ffv1': ['mkv'], 'snow': ['nut', 'avi'],
    'vc2': ['vc2', 'mkv'], 'cfhd': ['mov', 'mkv'], 'dxv': ['mov'], 'speedhq': ['nut', 'mkv'], 'hap': ['mov'],
    'apng': ['apng'], 'png': ['png'], 'gif': ['gif'], 'bmp': ['bmp'], 'tiff': ['tiff'], 'targa': ['tga'],
    'sgi': ['sgi'], 'sunrast': ['sun'], 'pcx': ['pcx'], 'pam': ['pam'], 'pbm': ['pbm'], 'pgm': ['pgm'],
    'pgmyuv': ['pgmyuv'], 'ppm': ['ppm'], 'pfm': ['pfm'], 'phm': ['phm'], 'xbm': ['xbm'], 'xwd': ['xwd'],
    'xface': ['xface'], 'dpx': ['dpx'], 'exr': ['exr'], 'jpeg2000': ['j2k', 'mkv'], 'jpegls': ['jls', 'avi'],
    'qoi': ['qoi'], 'hdr': ['hdr'], 'vbn': ['vbn'], 'alias_pix': ['pix'], 'webp': ['webp'], 'mjpeg_qsv': [],
    'rawvideo': ['nut', 'avi'], 'v210': ['mov', 'avi'], 'v410': ['mov'], 'v308': ['mov'], 'v408': ['mov'],
    'r210': ['mov', 'avi'], 'r10k': ['mov', 'avi'], 'avrp': ['avi'], 'avui': ['mov'], 'ayuv': ['avi'],
    'bitpacked': ['nut', 'mov'], 'y41p': ['avi', 'mov'], 'yuv4': ['avi', 'mov'], 'wrapped_avframe': ['nut'],
    'vnull': ['nut'],
    # audio
    'aac': ['m4a', 'aac'], 'ac3': ['ac3'], 'ac3_fixed': ['ac3'], 'eac3': ['eac3'], 'mp2': ['mp2'],
    'mp2fixed': ['mp2'], 'dca': ['dts'], 'truehd': ['thd'], 'mlp': ['mlp'], 'flac': ['flac'], 'alac': ['m4a', 'caf'],
    'tta': ['tta'], 'wavpack': ['wv'], 'opus': ['opus'], 'vorbis': ['ogg'], 'wmav1': ['wma'], 'wmav2': ['wma'],
    'g722': ['g722', 'wav'], 'g723_1': ['tco'], 'adpcm_swf': ['flv'], 'adpcm_yamaha': ['mmf', 'wav'],
    'adpcm_ima_amv': ['amv'], 'adpcm_ima_apm': ['apm'], 'adpcm_ima_alp': ['tun'], 'adpcm_argo': ['argo_asf', 'cvg'],
    'adpcm_adx': ['adx'], 'adpcm_ima_ws': ['aud'], 'adpcm_ima_ssi': ['ssi', 'kvag'], 'nellymoser': ['flv'],
    'real_144': ['rm'], 'roq_dpcm': ['roq'], 'dfpwm': ['dfpwm'], 'sbc': ['sbc'], 'aptx': ['aptx'],
    'aptx_hd': ['aptxhd'], 's302m': ['ts'], 'comfortnoise': ['nut'], 'pcm_bluray': ['m2ts', 'nut'],
    'pcm_s24daud': ['302'], 'g726': ['wav', 'nut'], 'g726le': ['wav', 'nut'], 'msrle': ['avi'],
    'pcm_dvd': ['vob', 'nut'], 'pcm_s16be': ['aiff', 'au', 'caf'], 'pcm_s24be': ['aiff', 'caf'],
    'pcm_s32be': ['aiff', 'caf'], 'pcm_alaw': ['wav', 'au'], 'pcm_mulaw': ['wav', 'au'], 'anull': ['nut'],
    # subtitles
    'ass': ['ass'], 'ssa': ['ssa'], 'srt': ['srt'], 'subrip': ['srt'], 'webvtt': ['vtt'], 'mov_text': ['mp4'],
    'ttml': ['ttml'],
}
EXT_FMT = {'argo_asf': ('argo_asf', 'asf'), 'cvg': ('argo_cvg', 'cvg'), 'tun': ('alp', 'tun'), 'ssi': ('kvag', 'ssi'),
           'kvag': ('kvag', 'kvag'), 'tco': ('g723_1', 'tco'), 'aud': ('wsaud', 'aud'), 'pgmyuv': ('image2', 'pgmyuv'),
           'xface': ('image2', 'xface'), 'vbn': ('image2', 'vbn'), 'pix': ('image2', 'pix'), 'phm': ('image2', 'phm'),
           'pfm': ('image2', 'pfm'), 'hdr': ('image2', 'hdr'), 'qoi': ('image2', 'qoi'), 'dfpwm': ('dfpwm', 'dfpwm'),
           'vc2': ('vc2', 'vc2'), 'mlp': ('mlp', 'mlp'), 'thd': ('truehd', 'thd'), 'aptxhd': ('aptx_hd', 'aptxhd'),
           'h261': ('h261', 'h261'), 'h263': ('h263', 'h263'), 'm2v': ('mpeg2video', 'm2v'), '302': ('daud', '302')}
# a size the encoder needs, tried first
ENC_SIZE = {'xface': '48x48', 'a64multi': '320x200', 'a64multi5': '320x200', 'vbn': '256x256', 'roq': '256x256',
            'dvvideo': '720x576', 'avui': '720x576', 'h261': '352x288', 'h263': '352x288'}
IMAGE_EXT = {'png', 'bmp', 'tiff', 'tga', 'sgi', 'sun', 'pcx', 'pam', 'pbm', 'pgm', 'pgmyuv', 'ppm', 'pfm', 'phm',
             'xbm', 'xwd', 'xface', 'dpx', 'exr', 'j2k', 'jls', 'qoi', 'hdr', 'vbn', 'pix', 'webp', 'jpg'}
SIZES = ['352x288', '320x240', '176x144', '128x96', '256x256', '720x576', '720x480', '1280x720', '1920x1080',
         '320x200', '48x48', '640x480', '1440x1080', '960x720', '704x576']
PIX_PREF = ['yuv420p', 'yuvj420p', 'nv12', 'yuv422p', 'yuvj422p', 'yuv444p', 'rgb24', 'bgr24', 'bgra', 'rgba',
            'gray', 'yuv422p10le', 'pal8', 'monow', 'monob']
SKIP_ENC = {'dvbsub', 'dvdsub', 'xsub', 'text', 'wrapped_avframe', 'vnull', 'anull'}


def out_args(ext, path_noext):
    if ext in EXT_FMT:
        fmt, e = EXT_FMT[ext]
        one = ['-frames:v', '1', '-update', '1'] if fmt == 'image2' else []
        return one + ['-f', fmt, path_noext + '.' + e], path_noext + '.' + e
    if ext in IMAGE_EXT:
        return ['-frames:v', '1', '-update', '1', path_noext + '.' + ext], path_noext + '.' + ext
    return [path_noext + '.' + ext], path_noext + '.' + ext


def video_enc(name, info, flags):
    pix = [p for p in PIX_PREF if p in info['pix']] or info['pix'][:1]
    # avi last: it takes codecs it has no tag for, and the file then decodes as rawvideo (or not at all)
    exts = EXT.get(name, []) + ['nut', 'mkv', 'mov', 'avi']
    exts = list(dict.fromkeys(e for e in exts))
    sizes = list(dict.fromkeys(([ENC_SIZE[name]] if name in ENC_SIZE else []) + SIZES))
    variants = [pix[0] if pix else None]
    # a second pixel format of another family (10-bit, RGB, 4:4:4) runs other code in the encoder
    alt = [p for p in info['pix'] if p != variants[0] and re.search(r'(10|12|16)(le|be)$|^gbr|^rgb48|444|^p01', p)]
    if alt:
        variants.append(alt[0])
    produced = []
    for vi, pf in enumerate(variants):
        tid = 'enc-%s%s' % (name, '' if vi == 0 else '-' + pf)
        ok = False
        tries = 0
        for size in sizes:
            for ext in exts:
                if tries > 45:
                    break
                tries += 1
                frames = '1' if ext in IMAGE_EXT else '25'
                src = 'testsrc2=s=%s:r=25:d=1' % size
                if ext in IMAGE_EXT:
                    src = 'testsrc2=s=%s:r=25:d=0.2' % ('640x480' if size == '352x288' else size)
                extra = []
                if name == 'roq':
                    extra = ['-r', '30']
                if name == 'dnxhd' and size not in ('1920x1080', '1280x720'):
                    extra = ['-profile:v', 'dnxhr_sq']
                if name == 'dnxhd' and size in ('1920x1080', '1280x720'):
                    extra = ['-b:v', '90M' if size == '1280x720' else '120M']
                oa, path = out_args(ext, 'work\\enc\\' + tid[4:])
                # synthetic sources go through -filter_complex: "-f lavfi" lives in libavdevice, which is off
                args = ['-filter_complex', src + '[v]', '-map', '[v]'] + (['-pix_fmt', pf] if pf else []) + \
                       ['-c:v', name, '-strict', 'experimental'] + extra + \
                       (['-frames:v', frames] if ext not in IMAGE_EXT else []) + oa
                rc, sec, err = ff(args, 120)
                if rc == 0 and os.path.exists(os.path.join(KIT, path)) and os.path.getsize(os.path.join(KIT, path)):
                    # slow encoders: fewer frames, so a Tegra 3 doesn't spend minutes on one
                    if sec > 2.0 and ext not in IMAGE_EXT:
                        args = [a if a != '25' else '8' for a in args]
                        rc2, sec2, _ = ff(args, 120)
                        if rc2 == 0:
                            sec = sec2
                    add('encode', tid, sec, args)
                    produced.append(path)
                    ok = True
                    break
            if ok or tries > 45:
                break
        if not ok:
            dropped.append(('encode', tid, 'no working size/container (last: %s)' % err.strip().splitlines()[-1][:120]
                            if err.strip() else 'no working size/container'))
    return produced


def audio_enc(name, info):
    rates = info['rates']
    rate_try = [r for r in ('48000', '44100', '32000', '22050', '16000', '11025', '8000', '24000', '96000')
                if not rates or r in rates] or rates[:1]
    lays = info['layouts']
    lay_try = [l for l in ('stereo', 'mono', '5.1', '5.1(side)') if not lays or l in lays] or lays[:1]
    exts = EXT.get(name, []) + ['nut', 'mkv', 'wav', 'mov', 'caf', 'au']
    exts = list(dict.fromkeys(exts))
    # first variant: stereo, else mono (encoders that don't list layouts may still be mono-only, e.g. g726)
    first = ['5.1'] if name == 'pcm_s24daud' else ([lay_try[0]] if lays else ['stereo', 'mono'])
    variants = [first]
    if any(l in ('5.1', '5.1(side)') for l in lay_try[1:]) or (not lays and name in (
            'flac', 'alac', 'wavpack', 'tta', 'ac3', 'eac3', 'aac', 'dca', 'truehd', 'mlp', 'opus', 'vorbis')):
        variants.append(['5.1(side)' if '5.1(side)' in lays else '5.1'])
    produced = []
    # every rate with the first two containers, then the other containers at the common rates
    combos = [(r, e) for r in rate_try for e in exts[:2]]
    combos += [(r, e) for r in [x for x in ('8000', '16000', '22050', '44100', '48000', '96000') if x in rate_try]
               for e in exts[2:7]]
    for vi, lays_v in enumerate(variants):
        tid = 'enc-%s%s' % (name, '' if vi == 0 else '-51')
        ok = False
        err = ''
        for lay in lays_v:
            for rate, ext in combos:
                src = 'sine=frequency=440:sample_rate=%s:duration=3' % rate
                if lay not in ('mono',):
                    src = "aevalsrc='sin(440*2*PI*t)|sin(554*2*PI*t)|sin(660*2*PI*t)|sin(880*2*PI*t)|" \
                          "0.5*sin(110*2*PI*t)|sin(330*2*PI*t)':s=%s:d=3" % rate
                oa, path = out_args(ext, 'work\\enc\\' + tid[4:])
                extra = []
                if name == 'g723_1':
                    extra = ['-b:a', '6300']
                args = ['-filter_complex', src + ',aformat=channel_layouts=%s[a]' % lay, '-map', '[a]',
                        '-c:a', name, '-strict', 'experimental', '-ar', rate] + extra + oa
                rc, sec, err = ff(args, 120)
                if rc == 0 and os.path.exists(os.path.join(KIT, path)) and os.path.getsize(os.path.join(KIT, path)):
                    add('encode', tid, sec, args)
                    produced.append(path)
                    ok = True
                    break
            if ok:
                break
        if not ok:
            dropped.append(('encode', tid, (err.strip().splitlines() or ['?'])[-1][:120]))
    return produced


def sub_enc(name):
    produced = []
    for ext in EXT.get(name, ['srt']):
        oa, path = out_args(ext, 'work\\enc\\sub-' + name)
        args = ['-i', 'media\\subs.srt', '-c:s', name] + oa
        rc, sec, err = ff(args, 60)
        if rc == 0:
            add('encode', 'enc-sub-' + name, sec, args)
            produced.append(path)
            break
        dropped.append(('encode', 'enc-sub-' + name, (err.strip().splitlines() or ['?'])[-1][:120]))
    return produced


# ---------------------------------------------------------------------------------------------------- streams
def streams(path):
    out = ff_out(['-i', path])
    v = len(re.findall(r'Stream #\d+:\d+.*?: Video:', out))
    a = len(re.findall(r'Stream #\d+:\d+.*?: Audio:', out))
    s = len(re.findall(r'Stream #\d+:\d+.*?: Subtitle:', out))
    codec = re.findall(r'Stream #\d+:\d+.*?: Video: (\w+)', out)
    return v, a, s, (codec[0] if codec else '')


def decode_tests(files, real=(), onethread=()):
    for path in files:
        v, a, s, vcodec = streams(path)
        base = re.sub(r'[^A-Za-z0-9._-]', '_', path.replace('\\', '/').split('/', 1)[-1])
        # real clips loop for 30 s of content (10 s on one thread, 15 s to BGRA); everything else stops at 20 s
        def dur(sec):
            return ['-stream_loop', '-1', '-t', str(sec)] if path in real else ['-t', '20']
        if v or a:
            check_add('decode', 'dec-' + base, dur(30) + ['-i', path, '-f', 'null', '-'])
        if v and path in onethread:
            check_add('decode', 'dec1t-' + base, ['-threads', '1'] + dur(10) + ['-i', path, '-f', 'null', '-'])
        if v:
            check_add('decode', 'decbgra-' + base, dur(15) + ['-i', path, '-map', '0:v:0', '-pix_fmt', 'bgra',
                                                               '-f', 'null', '-'])
        if vcodec in ('h264', 'hevc'):
            # Kodi RT skips the loop filter on these tablets (smooth 10-bit HEVC): that decoder path counts too
            check_add('decode', 'decnolf-' + base, ['-skip_loop_filter', 'all'] + dur(15) +
                      ['-i', path, '-map', '0:v:0', '-f', 'null', '-'])
        if a:
            check_add('decode', 'decs16-' + base, dur(30) + ['-i', path, '-map', '0:a:0', '-af',
                      'aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo', '-f', 'null', '-'])
        if s:
            # text subtitles: decoded and written as ASS; bitmap ones (PGS, DVB, VobSub) can't become text, so they
            # are decoded by drawing them over the video (or over a plain picture)
            if not check_add('decode', 'decsub-' + base, ['-i', path, '-map', '0:s:0', '-c:s', 'ass',
                                                         'work\\tmp\\sub.ass']):
                bg = '[0:v:0]' if v else 'color=s=1280x720:r=25:d=20[bg];[bg]'
                check_add('decode', 'decsubov-' + base, ['-t', '20', '-i', path, '-filter_complex',
                                                         bg + '[0:s:0]overlay[o]', '-map', '[o]', '-f', 'null', '-'])
        if not (v or a or s):
            dropped.append(('decode', base, 'ffmpeg sees no stream'))


# ---------------------------------------------------------------------------------------------------- main
def main():
    t0 = time.time()
    open(os.path.join(KIT, 'media', 'subs.srt'), 'w', encoding='utf-8', newline='\r\n').write(
        '1\n00:00:00,500 --> 00:00:02,000\nvlc rt pgo kit\n\n2\n00:00:02,500 --> 00:00:04,000\n'
        '<i>second line</i> with <b>tags</b>\n\n3\n00:00:04,500 --> 00:00:06,000\nthird {\\an8}top line\n')
    encs = parse_list(ff_out(['-encoders']))
    produced = []
    for kind, flags, name, desc in encs:
        if name in SKIP_ENC or 'hwaccel' in desc.lower():
            continue
        info = enc_info(name)
        if kind == 'V':
            produced += video_enc(name, info, flags)
        elif kind == 'A':
            produced += audio_enc(name, info)
        else:
            produced += sub_enc(name)
    print('encoders: %d tests, %d dropped' % (len(lists.get('encode', [])), len(dropped)), flush=True)

    media = sorted('media\\' + f for f in os.listdir(os.path.join(KIT, 'media'))
                   if not f.lower().endswith(('.txt', '.srt')))
    fate = []
    for root, _, fs in os.walk(os.path.join(KIT, 'fate')):
        for f in sorted(fs):
            if f in ('MANIFEST.tsv', 'README.txt'):
                continue
            fate.append(os.path.relpath(os.path.join(root, f), KIT))
    decode_tests(sorted(set(produced)) + media + fate, real=set(media), onethread=set(produced) | set(media))
    save_cache()
    print('decode: %d tests' % len(lists.get('decode', [])), flush=True)

    # hardware decoding: never checked here (no GPU on the server)
    hwsrc = [m for m in media if re.search(r'h264|sintel|bbb', m)]
    hwsrc += [f for f in fate if re.search(r'(hevc-conformance\\(WPP_A|PICS_A|RAP_A|DBLK_A|WPP_A_ericsson_MAIN10))|'
                                           r'(h264-conformance\\(CA|CV|FRext\\HPCV))|(vc1\\)|(mpeg2\\)|'
                                           r'(vp9-test-vectors\\vp90-2-0[0-3])|(av1-test-vectors\\av1-1-b8-0[01])', f)][:24]
    for path in hwsrc:
        base = re.sub(r'[^A-Za-z0-9._-]', '_', path.split('\\', 1)[-1])
        add('hw', 'hwd3d11-' + base, 3.0, ['-hwaccel', 'd3d11va', '-hwaccel_output_format', 'd3d11', '-i', path,
                                           '-map', '0:v:0', '-f', 'null', '-'])
        add('hw', 'hwd3d11copy-' + base, 3.0, ['-hwaccel', 'd3d11va', '-i', path, '-map', '0:v:0', '-f', 'null', '-'])
        add('hw', 'hwdxva2-' + base, 3.0, ['-hwaccel', 'dxva2', '-hwaccel_output_format', 'dxva2_vld', '-i', path,
                                           '-map', '0:v:0', '-f', 'null', '-'])

    # swscale: one run per source format, many conversions (split) in it
    srcfmts = ['yuv420p', 'yuvj420p', 'nv12', 'nv21', 'yuv422p', 'yuv444p', 'yuv440p', 'yuv411p', 'yuv410p',
               'yuv420p10le', 'yuv422p10le', 'yuv444p10le', 'yuv420p12le', 'p010le', 'yuyv422', 'uyvy422', 'rgb24',
               'bgr24', 'rgba', 'bgra', 'argb', 'abgr', 'rgb565le', 'rgb555le', 'gray', 'gray16le', 'gbrp', 'gbrp10le',
               'rgb48le', 'yuva420p', 'pal8', 'monow', 'ya8', 'xyz12le']
    dstfmts = ['bgra', 'rgba', 'rgb24', 'yuv420p', 'nv12', 'yuv422p', 'yuyv422', 'rgb565le', 'gray', 'yuv444p',
               'p010le', 'yuv420p10le']
    VSRC = 'testsrc2=s=640x360:r=25:d=1'
    for sf in srcfmts:
        outs, graph = [], ['%s,format=%s,split=%d' % (VSRC, sf, len(dstfmts)) + ''.join('[s%d]' % i for i in range(len(dstfmts)))]
        for i, df in enumerate(dstfmts):
            graph.append('[s%d]format=%s[o%d]' % (i, df, i))
            outs += ['-map', '[o%d]' % i, '-f', 'null', '-']
        check_add('swscale', 'sws-%s' % sf, ['-filter_complex', ';'.join(graph)] + outs)
    for flags in ('bicubic', 'fast_bilinear', 'bilinear', 'neighbor', 'area', 'lanczos', 'spline', 'gauss',
                  'sinc', 'bicublin', 'experimental'):
        for sf in ('yuv420p', 'nv12', 'yuv420p10le', 'bgra', 'yuv422p'):
            graph = ['%s,format=%s,split=4[a][b][c][d]' % (VSRC, sf),
                     '[a]scale=1280:720:flags=%s,format=bgra[o0]' % flags,
                     '[b]scale=320:180:flags=%s,format=yuv420p[o1]' % flags,
                     '[c]scale=1920:1080:flags=%s+accurate_rnd+full_chroma_int,format=rgb24[o2]' % flags,
                     '[d]scale=854:480:flags=%s,format=nv12[o3]' % flags]
            outs = sum((['-map', '[o%d]' % i, '-f', 'null', '-'] for i in range(4)), [])
            check_add('swscale', 'sws-scale-%s-%s' % (flags, sf), ['-filter_complex', ';'.join(graph)] + outs)

    # swresample
    ASRC6 = "aevalsrc='sin(440*2*PI*t)|sin(554*2*PI*t)|sin(660*2*PI*t)|sin(880*2*PI*t)|0.5*sin(110*2*PI*t)|" \
            "sin(330*2*PI*t)':s=48000"
    for sfmt in ('u8', 's16', 's32', 'flt', 'dbl', 's16p', 's32p', 'fltp', 'dblp', 's64'):
        graph = ["%s:d=5,aformat=sample_fmts=%s,asplit=8[a0][a1][a2][a3][a4][a5][a6][a7]" % (ASRC6, sfmt)]
        targets = [('8000', 'mono', 's16'), ('22050', 'stereo', 'flt'), ('44100', 'stereo', 's16'),
                   ('48000', '5.1', 'fltp'), ('96000', 'stereo', 's32'), ('11025', 'mono', 'u8'),
                   ('32000', '7.1', 's16p'), ('48000', 'quad', 'dbl')]
        outs = []
        for i, (r, l, f) in enumerate(targets):
            graph.append('[a%d]aresample=%s,aformat=sample_fmts=%s:channel_layouts=%s[o%d]' % (i, r, f, l, i))
            outs += ['-map', '[o%d]' % i, '-f', 'null', '-']
        check_add('swresample', 'swr-%s' % sfmt, ['-filter_complex', ';'.join(graph)] + outs)
    for opt in ('resampler=swr:filter_size=32', 'resampler=swr:filter_size=16:phase_shift=8:linear_interp=1',
                'resampler=swr:dither_method=triangular', 'resampler=swr:dither_method=shibata',
                'resampler=swr:filter_type=kaiser:kaiser_beta=12', 'async=1000', 'resampler=swr:exact_rational=1',
                'resampler=swr:cutoff=0.9'):
        check_add('swresample', 'swr-opt-%s' % re.sub(r'[^a-z0-9]+', '_', opt),
                  ['-filter_complex', 'sine=frequency=1000:sample_rate=44100:duration=8,aresample=48000:%s,'
                   'aformat=sample_fmts=s16[o]' % opt, '-map', '[o]', '-f', 'null', '-'])

    # filters (libavfilter): Kodi's deinterlacers / postproc / audio chain first, then a broad set
    vf = ['yadif', 'yadif=1', 'yadif=mode=send_field:parity=tff', 'bwdif', 'bwdif=1', 'w3fdif', 'kerndeint', 'estdif',
          'pp=default', 'pp=hb/vb/dr/al', 'pp=de', 'pp=fa', 'pp=ac', 'pp=lb', 'pp=li', 'pp=ci', 'pp=md', 'pp=fd',
          'pp=tn', 'pp=h1/v1', 'spp', 'uspp', 'pp7', 'fspp',
          'scale=1280:720', 'crop=320:240', 'pad=800:480:80:60', 'transpose=1', 'hflip', 'vflip', 'rotate=0.3',
          'unsharp', 'boxblur=2:1', 'gblur=sigma=2', 'hqdn3d', 'atadenoise', 'removegrain=1', 'deband', 'eq=1.2:0.1',
          'curves=preset=vintage', 'colorbalance=rs=0.3', 'hue=h=40', 'lutyuv=y=negval', 'negate', 'drawbox=10:10:100:100',
          'drawgrid=width=40:height=40', 'fps=15', 'setpts=0.5*PTS', 'fade=in:0:10', 'edgedetect', 'signalstats',
          'idet', 'cropdetect', 'fieldorder=bff', 'telecine', 'detelecine', 'pullup', 'field=0', 'tinterlace=4',
          'interlace', 'deshake', 'vibrance', 'colorchannelmixer=.3:.4:.3', 'colorspace=all=bt709', 'histogram',
          'waveform', 'vectorscope', 'tblend=all_mode=average', 'framestep=2', 'select=gt(scene\\,0.1)', 'thumbnail=10',
          'tile=2x2', 'zoompan=z=1.2:d=1', 'lenscorrection=k1=0.1', 'chromashift=1:1', 'sobel', 'convolution=0 -1 0 -1 5 -1 0 -1 0:0 -1 0 -1 5 -1 0 -1 0:0 -1 0 -1 5 -1 0 -1 0:0 -1 0 -1 5 -1 0 -1 0',
          'nlmeans=s=2:p=3:r=7', 'bm3d=sigma=3', 'owdenoise', 'vaguedenoiser', 'fftfilt=dc_Y=0:weight_Y=1+squish(1-(Y+X)/100)',
          'dctdnoiz', 'mestimate', 'minterpolate=fps=50:mi_mode=blend', 'scdet', 'blackdetect', 'freezedetect',
          'shuffleplanes=0:2:1', 'swapuv', 'il', 'noise=alls=20', 'geq=lum=p(X\\,Y)', 'lut3d', 'haldclut', 'xbr=2', 'hqx=2']
    # the slow denoisers (seconds per run even on the server, minutes on a Tegra) get a small, short input
    heavy = ('owdenoise', 'nlmeans', 'bm3d', 'dctdnoiz', 'minterpolate', 'vaguedenoiser', 'mestimate')
    for i, f in enumerate(vf):
        src = 'testsrc2=s=320x180:r=25:d=0.4' if f.startswith(heavy) else 'testsrc2=s=640x360:r=25:d=2'
        check_add('filters', 'vf-%02d-%s' % (i, re.sub(r'[^a-z0-9]+', '_', f)[:30]),
                  ['-filter_complex', '%s,%s[o]' % (src, f), '-map', '[o]', '-f', 'null', '-'])
    af = ['atempo=1.25', 'atempo=0.8', 'aresample=48000,aformat=sample_fmts=s16:channel_layouts=stereo,atempo=1.25',
          'volume=0.5', 'volume=replaygain=track', 'pan=stereo|c0=c0+c2|c1=c1+c3', 'loudnorm', 'dynaudnorm',
          'acompressor', 'alimiter', 'agate', 'equalizer=f=1000:t=q:w=1:g=5', 'highpass=f=200', 'lowpass=f=3000',
          'bandpass=f=1000', 'bass=g=5', 'treble=g=5', 'aecho=0.8:0.9:40:0.3', 'chorus=0.5:0.9:50:0.4:0.25:2',
          'flanger', 'aphaser', 'adelay=100|200', 'afade=t=in:d=1', 'silenceremove=1:0:-50dB', 'asetrate=44100',
          'extrastereo', 'stereotools', 'surround', 'earwax', 'crystalizer', 'firequalizer', 'afftfilt',
          'afftdn', 'anlmdn', 'compand', 'speechnorm', 'virtualbass', 'asubboost', 'channelmap=1|0',
          'aformat=channel_layouts=mono', 'superequalizer', 'afir=dry=10:wet=10', 'haas', 'sofalizer', 'headphone',
          'arnndn', 'rubberband', 'ebur128', 'astats', 'aspectralstats', 'silencedetect', 'volumedetect',
          'replaygain', 'showwaves', 'showspectrum']
    for i, f in enumerate(af):
        check_add('filters', 'af-%02d-%s' % (i, re.sub(r'[^a-z0-9]+', '_', f)[:30]),
                  ['-filter_complex', '%s:d=4,%s[o]' % (ASRC6, f), '-map', '[o]', '-f', 'null', '-'])

    # remux: the real clips into other containers (+ bitstream filters), then decoded from there
    for m in media:
        v, a, s, vcodec = streams(m)
        b = os.path.splitext(os.path.basename(m))[0]
        conts = ['mp4', 'mkv', 'mov', 'ts', 'flv', 'avi', 'nut', 'mxf', 'm2ts', 'ismv', '3gp', 'webm', 'ogg', 'mpg', 'asf']
        for c in conts:
            out = 'work\\remux\\%s.%s' % (b, c)
            if check_add('remux', 'remux-%s-%s' % (b, c), ['-i', m, '-c', 'copy', '-t', '15', out]):
                check_add('remux', 'remuxdec-%s-%s' % (b, c), ['-i', out, '-f', 'null', '-'])
        bsfs = []
        if vcodec == 'h264':
            bsfs = [('h264raw', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'h264_mp4toannexb', '-f', 'h264'], 'h264'),
                    ('h264meta', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'h264_metadata=aud=insert', '-f', 'h264'], 'h264'),
                    ('h264trace', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'trace_headers', '-t', '2', '-f', 'null'], None),
                    ('h264units', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'filter_units=remove_types=6', '-f', 'h264'], 'h264'),
                    ('extradata', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'extract_extradata', '-f', 'null'], None)]
        if vcodec == 'vp9':
            bsfs = [('vp9split', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'vp9_superframe_split,vp9_superframe',
                                  '-f', 'ivf'], 'ivf'),
                    ('vp9trace', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'trace_headers', '-t', '2', '-f', 'null'], None),
                    ('vp9meta', ['-map', '0:v:0', '-c', 'copy', '-bsf:v', 'vp9_metadata', '-f', 'ivf'], 'ivf')]
        if a and re.search(r'aac|sintel|bbb', m):
            bsfs.append(('adts', ['-map', '0:a:0', '-c', 'copy', '-f', 'adts'], 'aac'))
        for tag, args, ext in bsfs:
            out = 'work\\remux\\%s-%s.%s' % (b, tag, ext) if ext else '-'
            if check_add('remux', 'bsf-%s-%s' % (b, tag), ['-i', m, '-t', '15'] + args + [out]) and ext:
                check_add('remux', 'bsfdec-%s-%s' % (b, tag), ['-i', out, '-f', 'null', '-'])
    for f in [x for x in fate if re.search(r'hevc-conformance\\(WPP_A_ericsson_MAIN_2|WPP_A_ericsson_MAIN10_2|PICS_A_HUAWEI)|'
                                          r'av1-test-vectors\\av1-1-b8-01|mpeg2\\|vc1\\SA', x)][:10]:
        base = re.sub(r'[^A-Za-z0-9._-]', '_', f.split('\\', 1)[-1])
        check_add('remux', 'trace-' + base, ['-i', f, '-map', '0:v:0', '-c', 'copy', '-bsf:v', 'trace_headers',
                                             '-f', 'null', '-'])

    save_cache()
    # write
    order = ['encode', 'decode', 'hw', 'swscale', 'swresample', 'filters', 'remux']
    summ = ['FFmpeg PGO kit test lists, made %s by gen_kit.py with %s' % (time.strftime('%Y-%m-%d %H:%M'), FF), '']
    tot = 0.0
    for name in order:
        rows = lists.get(name, [])
        with open(os.path.join(KIT, 'tests', name + '.txt'), 'w', encoding='utf-8', newline='\r\n') as f:
            # (no tilde in this line: run-pgo.cmd counts the lines with one)
            f.write('# %s: %d commands. id, device time limit (s), ffmpeg arguments, split by tildes\n'
                    % (name, len(rows)))
            for tid, lim, args in rows:
                f.write('%s~%d~%s\n' % (tid, lim, subprocess.list2cmdline(args)))
        sec = SERVER_SEC.get(name, 0.0)
        tot += sec
        summ.append('%-11s %5d commands, %6.0f s on the server' % (name, len(rows), sec))
    summ += ['', 'total %.0f s on the server (x86, cached results count with their first time); a tablet takes'
             ' maybe 20-60x that, plus ~1 s per command to start the counting ffmpeg and save its counts' % tot, '',
             'dropped (failed on the server, so not in the lists):']
    summ += ['  %s %s: %s' % d for d in dropped]
    open(os.path.join(KIT, 'tests', 'SUMMARY.txt'), 'w', encoding='utf-8', newline='\r\n').write('\n'.join(summ) + '\n')
    print('\n'.join(summ[:12]))
    print('generator took %.0f s' % (time.time() - t0))


main()
