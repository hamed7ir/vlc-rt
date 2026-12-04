# VLC RT: the file type icons of VlcRT-icons.dll and the media types they stand for (VLC's own lists:
# include/vlc_interface.h EXTENSIONS_VIDEO_CSV, EXTENSIONS_AUDIO_CSV, EXTENSIONS_PLAYLIST; mp2 and ogg are in both
# lists, they count as audio; rar, zip, conf and bin are left out, they are not media).
# make-icon-sets.py draws one icon per entry; the installer points each "Open with" type (VLCRT.<ext>) at its icon.
# Resource id of icon n in colour c: (c + 1) * 100 + n (99 = the program icon). Keep the numbers: Setup and VLC RT find
# icons by them, and the registry of installed copies holds them.
APP = 99

TYPES = [
    # video
    (1, 'MP4', 'mp4 m4v mp4v mpeg4', 'video'),
    (2, 'MKV', 'mkv', 'video'),
    (3, 'AVI', 'avi divx', 'video'),
    (4, 'MOV', 'mov', 'video'),
    (5, 'WMV', 'wmv wm asf', 'video'),
    (6, 'WEBM', 'webm', 'video'),
    (7, 'FLV', 'flv f4v', 'video'),
    (8, 'MPG', 'mpg mpeg mpe mpeg1 mpeg2 m1v m2v mp2v mpv2 ps', 'video'),
    (9, 'TS', 'ts m2t m2ts mts tts tod', 'video'),
    (10, 'VOB', 'vob vro evo', 'video'),
    (11, '3GP', '3gp 3g2 3gp2 3gpp', 'video'),
    (12, 'OGV', 'ogv ogm ogx', 'video'),
    (13, 'RM', 'rm rmvb', 'video'),
    (14, 'DV', 'dv', 'video'),
    (15, 'ISO', 'iso', 'video'),
    (16, 'MXF', 'mxf mxg', 'video'),
    (17, 'VIDEO', 'amv bik crf dav drc dvr-ms gvi gxf mtv nsv nuv rec rpl thp txd wtv xesc', 'video'),
    # audio
    (21, 'MP3', 'mp3 mpga mpa mp1 mp2', 'audio'),
    (22, 'FLAC', 'flac', 'audio'),
    (23, 'OGG', 'ogg oga', 'audio'),
    (24, 'OPUS', 'opus', 'audio'),
    (25, 'WAV', 'wav w64', 'audio'),
    (26, 'WMA', 'wma', 'audio'),
    (27, 'AAC', 'aac adt adts', 'audio'),
    (28, 'M4A', 'm4a m4b m4p', 'audio'),
    (29, 'AC3', 'ac3 a52', 'audio'),
    (30, 'DTS', 'dts', 'audio'),
    (31, 'APE', 'ape', 'audio'),
    (32, 'MKA', 'mka', 'audio'),
    (33, 'MID', 'mid rmi kar', 'audio'),
    (34, 'MOD', 'mod it s3m xm 669 mus', 'audio'),
    (35, 'AIFF', 'aif aifc aiff', 'audio'),
    (36, 'AMR', 'amr awb 3ga', 'audio'),
    (37, 'AUDIO', 'amb aob au caf mlp m5p mpc oma qcp ra sid spx tak thd tta voc vqf wv xa', 'audio'),
    # playlists
    (41, 'M3U', 'm3u m3u8', 'playlist'),
    (42, 'PLS', 'pls', 'playlist'),
    (43, 'XSPF', 'xspf', 'playlist'),
    (44, 'LIST', 'asx b4s cue ifo ram sdp vlc wax wvx', 'playlist'),
]


def extensions():
    """every extension -> (type number, kind)"""
    out = {}
    for n, _, exts, kind in TYPES:
        for e in exts.split():
            if e in out:
                raise SystemExit('filetypes.py: .%s twice' % e)
            out[e] = (n, kind)
    return out


if __name__ == '__main__':
    # check against VLC's own lists
    import re, sys
    h = open(sys.argv[1] if len(sys.argv) > 1 else 'F:/vlc-rt/src/vlc-3.0.24/include/vlc_interface.h', encoding='utf-8').read()
    vlc = set()
    for name in ('EXTENSIONS_AUDIO_CSV', 'EXTENSIONS_VIDEO_CSV'):
        m = re.search(r'#define %s((?:[^\n]*\\\n)*[^\n]*)' % name, h)
        vlc |= set(re.findall(r'"([a-z0-9-]+)"', m.group(1)))
    m = re.search(r'#define EXTENSIONS_PLAYLIST "([^"]*)"', h)
    vlc |= {x[2:] for x in m.group(1).split(';')}
    m = re.search(r'#define EXTENSIONS_AUDIO((?:[^\n]*\\\n)*[^\n]*)', h)
    vlc |= set(re.findall(r'\*\.([a-z0-9-]+)', m.group(1)))
    ours = set(extensions())
    print('VLC lists not covered:', sorted(vlc - ours - {'rar', 'zip', 'conf', 'bin'}))
    print('ours not in VLC lists:', sorted(ours - vlc))
    print('%d types, %d extensions' % (len(TYPES), len(ours)))
