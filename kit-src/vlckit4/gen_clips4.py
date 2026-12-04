r"""vlc-rt: make the kit 4 clips, one (or two) per library the 12-01 contrib build added.

usage: python -I gen_clips4.py <out dir (new)> [<theora.ogv> <speex.spx>]
sources: the PGO kit media (sintel 480p h264/aac, gymnopedie mp3, opus speech, vp9/opus mkv) and our x86 ffmpeg.exe
(dist\all-x86-plain). made here, no download: a ProTracker .mod and an SN76489 .vgm (synthesized, a few seconds
each), the .ass/.srt subtitles, a zip, an xspf playlist. theora and speex: ffmpeg has no encoder for them; pass
clips made with the x86 VLC (transcode) as the optional arguments.
each clip names the library it is for. ~20 s each.
"""
import math
import os
import shutil
import struct
import subprocess
import sys
import zipfile

out = sys.argv[1]
if os.path.exists(out):
    sys.exit('%s exists' % out)
os.makedirs(out)
FF = 'F:/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe'
MEDIA = 'F:/vlc-rt/kit/ffmpeg-pgo-kit/media'
SINTEL = MEDIA + '/h264-high_480p_aac_sintel.mp4'
MP3 = MEDIA + '/mp3_320k_gymnopedie2.mp3'


def ff(*args):
    cmd = [FF, '-hide_banner', '-loglevel', 'error', '-nostdin'] + list(args)
    r = subprocess.run(cmd)
    if r.returncode != 0:
        sys.exit('ffmpeg failed: %s' % ' '.join(cmd))


def o(name):
    return os.path.join(out, name)


def write(name, text, encoding='utf-8'):
    with open(o(name), 'w', encoding=encoding, newline='\r\n') as f:
        f.write(text)


# audio (from the mp3, 20 s at 0:20)
ff('-ss', '20', '-t', '20', '-i', MP3, '-c:a', 'vorbis', '-strict', '-2', '-q:a', '4', o('01_vorbis_libvorbis.ogg'))
ff('-ss', '20', '-t', '20', '-i', MP3, '-c:a', 'flac', o('02_flac_libflac.flac'))
shutil.copy2(MEDIA + '/opus_speech_detodos.opus', o('03_opus_libopus.opus'))
ff('-t', '15', '-i', MEDIA + '/vp9_480p60_opus_bbb.mkv', '-c', 'copy', o('04_vp9-opus_mkv-libopus.mkv'))
ff('-ss', '20', '-t', '20', '-i', MP3, '-c', 'copy', '-map_metadata', '-1',
   '-metadata', 'title=Gymnopedie No. 2 (kit 4)', '-metadata', 'artist=Erik Satie',
   '-metadata', 'album=vlc rt kit 4', '-metadata', 'date=1888', '-metadata', 'genre=Classical',
   '-id3v2_version', '3', o('05_mp3_mpg123-taglib.mp3'))
ff('-ss', '20', '-t', '20', '-i', MP3,
   '-af', 'pan=5.1|FL=FL|FR=FR|FC=0.5*FL+0.5*FR|LFE=0.2*FL+0.2*FR|BL=0.7*FL|BR=0.7*FR',
   '-ar', '48000', '-c:a', 'ac3', '-b:a', '384k', o('06_ac3-51_avcodec.ac3'))
ff('-ss', '20', '-t', '20', '-i', MP3, '-ar', '48000', '-ac', '2', '-c:a', 'dca', '-strict', '-2',
   o('07_dts_avcodec.dts'))

# video: mpeg-2 in a transport stream (dvbpsi, libmpeg2, mpg123 for the mp2 audio)
ff('-t', '20', '-i', SINTEL, '-c:v', 'mpeg2video', '-b:v', '3M', '-g', '12', '-c:a', 'mp2', '-b:a', '192k',
   '-f', 'mpegts', o('08_mpeg2-mp2_ts-dvbpsi.ts'))

# ass subtitles in matroska (libebml/libmatroska, libass with fontconfig, freetype)
ASS = r"""[Script Info]
ScriptType: v4.00+
PlayResX: 854
PlayResY: 480
WrapStyle: 0

[V4+ Styles]
Format: Name, Fontname, Fontsize, PrimaryColour, SecondaryColour, OutlineColour, BackColour, Bold, Italic, Underline, StrikeOut, ScaleX, ScaleY, Spacing, Angle, BorderStyle, Outline, Shadow, Alignment, MarginL, MarginR, MarginV, Encoding
Style: Default,Arial,30,&H00FFFFFF,&H000000FF,&H00000000,&H80000000,0,0,0,0,100,100,0,0,1,2,1,2,20,20,24,1
Style: Sign,Georgia,26,&H0000FFFF,&H000000FF,&H00400000,&H80000000,1,0,0,0,100,100,0,0,1,2,0,8,20,20,20,1

[Events]
Format: Layer, Start, End, Style, Name, MarginL, MarginR, MarginV, Effect, Text
Dialogue: 0,0:00:00.50,0:00:04.00,Default,,0,0,0,,vlc rt kit 4: ass subtitles (libass)
Dialogue: 0,0:00:01.00,0:00:06.00,Sign,,0,0,0,,{\fad(300,300)}a sign at the top, yellow, fading
Dialogue: 0,0:00:04.50,0:00:09.00,Default,,0,0,0,,{\k40}ka{\k40}ra{\k40}o{\k40}ke {\k60}words
Dialogue: 0,0:00:06.50,0:00:11.00,Default,,0,0,0,,{\pos(427,240)\frz12\c&H0080FF&}turned and placed in the middle
Dialogue: 0,0:00:09.50,0:00:14.00,Default,,0,0,0,,Arabic: مرحبا بالعالم  Hebrew: שלום עולם
Dialogue: 0,0:00:14.50,0:00:19.00,Default,,0,0,0,,Chinese: 你好，世界  Japanese: こんにちは
"""
write('09_ass.ass', ASS)
ff('-t', '20', '-i', SINTEL, '-i', o('09_ass.ass'), '-map', '0', '-map', '1', '-c', 'copy',
   '-disposition:s:0', 'default', o('09_h264-ass_mkv-libass.mkv'))
os.remove(o('09_ass.ass'))

# external srt next to an mp4 (subsdec, freetype, fribidi, harfbuzz), utf-8
ff('-t', '20', '-i', SINTEL, '-c', 'copy', o('10_h264-srt_freetype-fribidi-harfbuzz.mp4'))
SRT = """1
00:00:00,500 --> 00:00:04,000
vlc rt kit 4: an srt file next to the mp4

2
00:00:04,500 --> 00:00:08,500
<i>italic</i>, <b>bold</b>, accents: Ça marche, àéîõü ß

3
00:00:09,000 --> 00:00:13,500
right to left: مرحبا بالعالم / שלום עולם

4
00:00:14,000 --> 00:00:19,000
{\\an8}top line, and: 你好，世界 こんにちは
"""
write('10_h264-srt_freetype-fribidi-harfbuzz.srt', SRT)

# images (png, jpeg); the png has a windows-1252 srt (iconv)
ff('-ss', '30', '-i', SINTEL, '-frames:v', '1', o('11_image-cp1252srt_png-iconv.png'))
ff('-ss', '40', '-i', SINTEL, '-frames:v', '1', '-q:v', '3', o('12_image_jpeg.jpg'))
write('11_image-cp1252srt_png-iconv.srt', """1
00:00:00,500 --> 00:00:09,000
windows-1252 subtitle: Café, naïve, Señor, Øre, «guillemets»
""", encoding='cp1252')

# zip (libarchive): a 10 s mp3 inside, stored
inner = o('inner.mp3')
ff('-ss', '60', '-t', '10', '-i', MP3, '-c', 'copy', inner)
with zipfile.ZipFile(o('13_zip_libarchive.zip'), 'w', zipfile.ZIP_STORED) as z:
    z.write(inner, 'inner-gymnopedie.mp3')
os.remove(inner)

# xspf playlist (libxml2 through vlc's xml module): two of the clips above, relative paths
write('14_playlist_libxml2.xspf', """<?xml version="1.0" encoding="UTF-8"?>
<playlist xmlns="http://xspf.org/ns/0/" version="1">
  <title>vlc rt kit 4 playlist</title>
  <trackList>
    <track><location>03_opus_libopus.opus</location><title>opus</title></track>
    <track><location>13_zip_libarchive.zip</location><title>zip</title></track>
  </trackList>
</playlist>
""")


# ProTracker module (libmodplug): one looped sine sample, a melody and a bass line, 2 x 64 rows (~15 s)
def make_mod(path):
    cyc = 32
    smp = bytes((int(round(100 * math.sin(2 * math.pi * i / cyc))) & 0xFF) for i in range(cyc))
    hdr = b'vlc rt kit 4'.ljust(20, b'\0')
    s1 = b'sine'.ljust(22, b'\0') + struct.pack('>HBBHH', cyc // 2, 0, 64, 0, cyc // 2)
    hdr += s1 + (b'\0' * 22 + struct.pack('>HBBHH', 0, 0, 0, 0, 1)) * 30
    hdr += bytes([2, 127]) + bytes([0, 1] + [0] * 126) + b'M.K.'
    melody = [428, 381, 339, 320, 285, 254, 226, 214, 226, 254, 285, 320, 339, 381, 428, 0]
    bass = [856, 0, 640, 0, 570, 0, 640, 0]

    def cell(period, sample):
        if not period:
            return b'\0\0\0\0'
        return bytes([(sample & 0xF0) | (period >> 8), period & 0xFF, (sample & 0x0F) << 4, 0])

    pats = b''
    for p in range(2):
        for row in range(64):
            m = melody[(row // 4) % 16] if row % 4 == 0 else 0
            b = bass[(row // 8) % 8] if row % 8 == 0 else 0
            pats += cell(m, 1) + cell(b, 1) + cell(0, 0) + cell(0, 0)
    with open(path, 'wb') as f:
        f.write(hdr + pats + smp)


make_mod(o('15_tracker_libmodplug.mod'))


# VGM for the SN76489 chip (game-music-emu): a scale on tone channel 0, ~8 s
def make_vgm(path):
    clock = 3579545
    data = b''
    total = 0
    notes = [262, 294, 330, 349, 392, 440, 494, 523, 494, 440, 392, 349, 330, 294, 262, 196]
    for i, hz in enumerate(notes):
        n = int(round(clock / (32.0 * hz)))
        data += bytes([0x50, 0x80 | (n & 0x0F), 0x50, (n >> 4) & 0x3F, 0x50, 0x90 | 2])
        wait = 22050
        data += bytes([0x61]) + struct.pack('<H', wait)
        total += wait
    data += bytes([0x50, 0x9F, 0x66])
    hdr = bytearray(0x40)
    hdr[0:4] = b'Vgm '
    struct.pack_into('<I', hdr, 0x04, 0x40 + len(data) - 4)
    struct.pack_into('<I', hdr, 0x08, 0x150)
    struct.pack_into('<I', hdr, 0x0C, clock)
    struct.pack_into('<I', hdr, 0x18, total)
    struct.pack_into('<I', hdr, 0x24, 60)
    struct.pack_into('<HB', hdr, 0x28, 0x0009, 16)
    struct.pack_into('<I', hdr, 0x34, 0x40 - 0x34)
    with open(path, 'wb') as f:
        f.write(bytes(hdr) + data)


make_vgm(o('16_chip-vgm_gme.vgm'))

if len(sys.argv) > 3:
    shutil.copy2(sys.argv[2], o('17_theora-vorbis_libtheora.ogv'))
    shutil.copy2(sys.argv[3], o('18_speex_libspeex.spx'))

n = sorted(os.listdir(out))
print('%d files in %s: %s' % (len(n), out, ', '.join(n)))
