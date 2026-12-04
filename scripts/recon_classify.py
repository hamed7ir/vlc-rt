"""First-pass classification of VLC 3.0.24 plugins for ARM32 Windows desktop (RT 8.1 / Win10 15035).

usage: python -I recon_classify.py <modules.tsv> <out.tsv>
Classes:
  core      built by VLC on Windows desktop, needs no third-party library
  contrib   needs a third-party library (named)
  no-rt     Windows module that cannot work on RT (no DirectShow, no OpenGL ICD, no SAPI, x86-only hardware)
  other-os  not a Windows module (Linux/macOS/Android/OS2/X11/...)
This is the plan's estimate only; the real list comes from the build and the device test.
"""
import sys

mods, out = sys.argv[1:3]
rows = [l.rstrip('\n').split('\t') for l in open(mods, encoding='utf-8')][1:]

TRUE = {'HAVE_WIN32', 'HAVE_WIN32_DESKTOP', 'HAVE_WASAPI', '!HAVE_WINSTORE', 'ENABLE_SOUT', 'HAVE_AVCODEC',
        'HAVE_AVFORMAT', 'HAVE_AVCODEC_DXVA2', 'HAVE_AVCODEC_D3D11VA', 'HAVE_ZLIB', 'HAVE_FREETYPE', 'HAVE_DVBPSI',
        'HAVE_GCRYPT', 'HAVE_MAD', 'HAVE_SPEEXDSP', 'HAVE_ASDCP', 'ENABLE_ADDONMANAGERMODULES', 'BUILD_CHROMECAST',
        'ENABLE_QT', 'HAVE_NEON', 'HAVE_SAPI', 'HAVE_NCURSES', 'HAVE_GL', '!HAVE_OS2', '!HAVE_DARWIN',
        '!HAVE_ANDROID', '!HAVE_SYMBIAN', '!HAVE_IOS', '!HAVE_TVOS', '!HAVE_OSX', '!HAVE_EGL'}
# conditions that need a library: name -> contrib
COND_LIB = {'HAVE_FREETYPE': 'freetype2', 'HAVE_DVBPSI': 'dvbpsi', 'HAVE_GCRYPT': 'gcrypt', 'HAVE_MAD': 'mad',
            'HAVE_SPEEXDSP': 'speexdsp', 'HAVE_ASDCP': 'asdcplib', 'BUILD_CHROMECAST': 'protobuf+tls',
            'ENABLE_QT': 'qt (Qt RT sdk)', 'HAVE_ZLIB': 'zlib', 'HAVE_AVCODEC': 'ffmpeg',
            'HAVE_AVFORMAT': 'ffmpeg', 'HAVE_AVCODEC_DXVA2': 'ffmpeg', 'HAVE_AVCODEC_D3D11VA': 'ffmpeg',
            'HAVE_NCURSES': 'ncurses'}
# configure-chosen plugins (EXTRA_LTLIBRARIES / $(LTLIBx)): contrib, or a class
CHOSEN = {
    'a52': 'a52', 'aom': 'aom', 'archive': 'libarchive', 'aribcam': 'aribb25', 'aribsub': 'aribb24',
    'caca': 'caca', 'cdda': 'cddb(opt)', 'crystalhd': 'no-rt', 'dav1d': 'dav1d', 'dca': 'dca', 'dsm': 'libdsm',
    'dvdnav': 'dvdnav', 'dvdread': 'dvdread', 'faad': 'faad2', 'flac': 'flac', 'fluidsynth': 'fluidlite',
    'gme': 'gme', 'gnutls': 'gnutls', 'goom': 'goom', 'jpeg': 'jpeg', 'kate': 'kate', 'libass': 'ass',
    'libbluray': 'bluray', 'libmpeg2': 'libmpeg2', 'live555': 'live555', 'microdns': 'microdns',
    'mkv': 'matroska+ebml', 'mod': 'modplug', 'mpc': 'mpcdec', 'mpg123': 'mpg123', 'mux_ogg': 'ogg', 'ogg': 'ogg',
    'nfs': 'nfs', 'opus': 'opus', 'png': 'png', 'postproc': 'postproc', 'rist': 'librist',
    'access_output_rist': 'librist', 'samplerate': 'samplerate', 'sftp': 'ssh2', 'sid': 'sidplay2',
    'smb': 'core', 'soxr': 'soxr', 'spatialaudio': 'spatialaudio', 'speex': 'speex',
    'access_srt': 'srt', 'access_output_srt': 'srt', 'access_output_shout': 'shout',
    'stream_out_chromaprint': 'chromaprint', 'swscale': 'ffmpeg', 'taglib': 'taglib', 'theora': 'theora',
    'twolame': 'twolame', 'upnp': 'upnp', 'vnc': 'vncclient', 'vorbis': 'vorbis', 'vpx': 'vpx',
    'x264': 'x264', 'x26410b': 'x264', 'x265': 'x265', 'xml': 'libxml2', 'zvbi': 'zvbi', 'oggspots': 'ogg',
    'direct3d11': 'core', 'direct3d11_filters': 'core', 'direct3d9': 'core', 'direct3d9_filters': 'core',
    'directdraw': 'core', 'vcd': 'core', 'telx': 'core(off: zvbi)', 'wma_fixed': 'core(off)',
    'glwin32': 'no-rt', 'wgl': 'no-rt', 'projectm': 'no-rt', 'qsv': 'no-rt', 'tremor': 'core(off: vorbis)',
    'smb2': 'smb2(off)', 'sdl_image': 'SDL_image', 'bpg': 'bpg(off)', 'daala': 'daala(off)',
    'openapv': 'openapv(off)', 'shine': 'shine(off)', 'fdkaac': 'fdk-aac(off)', 'rdp': 'freerdp(off)',
    'access_realrtsp': 'core(off)',
}
OTHER_OS_WORDS = ('android', 'osx', 'macosx', 'darwin', 'ios', 'tvos', 'xcb', 'wayland', 'vdpau', 'vaapi', 'alsa',
                  'pulse', 'oss', 'jack', 'kva', 'kai', 'os2', 'linsys', 'v4l2', 'evas', 'omx', 'avahi', 'udev',
                  'mtp', 'secret', 'kwallet', 'notify', 'dbus', 'systemd', 'syslog', 'sndio', 'tizen', 'gst',
                  'cvpx', 'videotoolbox', 'audiotoolbox', 'avfoundation', 'dc1394', 'dv1394', 'opencv', 'svg',
                  'aa', 'fb', 'gles2', 'egl', 'decklink', 'lirc', 'vsxu', 'chroma_omx')
NO_RT = {'dshow': 'no DirectShow on RT (no quartz.dll)', 'bda': 'no DirectShow on RT',
         'sapi': 'no SAPI on RT (no sapi.dll)', 'glwin32': 'no OpenGL on RT (no opengl32.dll)',
         'wgl': 'no OpenGL on RT', 'crystalhd': 'Broadcom PCIe decoder (x86 PCs)',
         'qsv': 'Intel Quick Sync (x86)', 'projectm': 'needs OpenGL', 'gl': 'needs OpenGL',
         'glspectrum': 'needs OpenGL', 'glconv_vaapi_drm': 'Linux', 'amf_frc': 'AMD AMF (x86 GPUs)',
         'amf_vqenhancer': 'AMD AMF (x86 GPUs)', 'glinterop_dxva2': 'needs OpenGL',
         'dtv': 'BDA = DirectShow, not on RT'}
FIX = {'mmal_codec': ('other-os', 'Raspberry Pi'), 'mmal_deinterlace': ('other-os', 'Raspberry Pi'),
       'mmal_vout': ('other-os', 'Raspberry Pi'), 'omxil': ('other-os', 'OpenMAX IL'),
       'omxil_vout': ('other-os', 'OpenMAX IL'), 'audiotoolboxmidi': ('other-os', 'macOS'),
       'x262': ('contrib', 'x262(off)'), 'svgdec': ('other-os', 'librsvg'),
       'access_realrtsp': ('core', 'off in 3.0.24'), 'tremor': ('contrib', 'tremor(off: vorbis)'),
       'wma_fixed': ('core', 'off by default')}

res = {}
for mk, plugin, how, cond, nsrc, deps in rows:
    cs = [c for c in cond.split('&') if c != '-']
    if how in ('extra', 'ltlib'):
        v = CHOSEN.get(plugin)
        if v is None:
            if any(w == plugin or plugin.startswith(w + '_') or plugin.endswith('_' + w) for w in OTHER_OS_WORDS):
                v = 'other-os'
            else:
                v = 'core'
        cls = 'contrib' if v not in ('core', 'no-rt', 'other-os') and not v.startswith('core') else v
        if v.startswith('core'):
            cls = 'core'
        note = v
    else:
        if all((c in TRUE) for c in cs):
            libs = [COND_LIB[c] for c in cs if c in COND_LIB]
            cls, note = ('contrib', '+'.join(dict.fromkeys(libs))) if libs else ('core', '')
        else:
            cls, note = 'other-os', ' & '.join(c for c in cs if c not in TRUE)
    if plugin in NO_RT:
        cls, note = 'no-rt', NO_RT[plugin]
    if plugin in FIX:
        cls, note = FIX[plugin]
    # keep the "best" class if a plugin appears several times (e.g. built on win32 in one block)
    rank = {'core': 0, 'contrib': 1, 'no-rt': 2, 'other-os': 3}
    old = res.get(plugin)
    if old is None or rank[cls] < rank[old[0]]:
        res[plugin] = (cls, note, mk, cond)

with open(out, 'w', encoding='utf-8', newline='\n') as f:
    f.write('plugin\tclass\tneeds\tmakefile\tconditions\n')
    for p in sorted(res):
        cls, note, mk, cond = res[p]
        f.write('%s\t%s\t%s\t%s\t%s\n' % (p, cls, note, mk, cond))
from collections import Counter
print(Counter(v[0] for v in res.values()))
