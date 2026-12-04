r"""vlc-rt: make the kit 5 clips (the rest of the official libraries). Small: kit 4's clips stay on his tablet.

usage: python -I -B gen_clips5.py <out dir (new)>
sources: the PGO kit media (sintel 480p h264/aac, gymnopedie mp3, vp9/opus mkv), kit 4's 5.1 ac3 clip, our x86
ffmpeg.exe (dist\all-x86-plain). the run script adds what needs no file: encoders (x264, x265: transcodes of 01),
chromaprint (a stream output on 04), https (gnutls, a public sample), the network discovery in the interface.
"""
import os
import shutil
import subprocess
import sys

out = sys.argv[1]
if os.path.exists(out):
    sys.exit('%s exists' % out)
os.makedirs(out)
FF = 'F:/vlc-rt/ffmpeg-rt/dist/all-x86-plain/bin/ffmpeg.exe'
MEDIA = 'F:/vlc-rt/kit/ffmpeg-pgo-kit/media'


def ff(*args):
    cmd = [FF, '-hide_banner', '-loglevel', 'error', '-nostdin'] + list(args)
    if subprocess.run(cmd).returncode != 0:
        sys.exit('ffmpeg failed: %s' % ' '.join(cmd))


def o(name):
    return os.path.join(out, name)


# AAC: avcodec on arm (vlc builds faad only for x86: "FAAD is a lot slower than lavc on ARM"); the x86 test
# build plays it through faad too
ff('-t', '15', '-i', MEDIA + '/h264-high_480p_aac_sintel.mp4', '-c', 'copy', o('01_h264-aac_mp4.mp4'))
# VP9 through libvpx (the run script forces --codec=vpx: avcodec would win otherwise)
ff('-t', '10', '-i', MEDIA + '/vp9_480p60_opus_bbb.mkv', '-c', 'copy', o('02_vp9-opus_mkv-vpx.mkv'))
# 5.1 for the binaural renderer (spatialaudio + the hrtfs file), run with --spatialaudio-headphones
shutil.copy2('F:/vlc-rt/kit/clips4/06_ac3-51_avcodec.ac3', o('03_ac3-51_spatialaudio-headphones.ac3'))
# audio for the chromaprint stream output
ff('-ss', '20', '-t', '15', '-i', MEDIA + '/mp3_320k_gymnopedie2.mp3', '-c', 'copy', o('04_mp3_chromaprint.mp3'))

n = sorted(os.listdir(out))
print('%d files in %s: %s' % (len(n), out, ', '.join(n)))
