# VLC RT branding: a screenshot of x86 VLC's main window (its own window only) in a look, playing a clip.
#   python -I shot-main.py <look 0-8> <out.png> [clip] [start seconds] [extra vlc options...]
# GDI video output (wingdi): PrintWindow sees it, Direct3D it does not. VLCRT_OLD_DARKMODE=1: light frames, as on RT.
import ctypes, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import winshot

u32 = ctypes.WinDLL('user32')
look, out = sys.argv[1], sys.argv[2]
clip = sys.argv[3] if len(sys.argv) > 3 else r'F:\vlc-rt\kit\ffmpeg-pgo-kit-20261130\media\h264-high_1080p_aac_sintel.mp4'
start = sys.argv[4] if len(sys.argv) > 4 else '24'
extra = sys.argv[5:]
BIN = os.environ.get('VLCRT_SHOT_BIN', r'F:\vlc-rt\build\x86\link')
env = dict(os.environ, PWD=BIN, VLCRT_OLD_DARKMODE='1')
args = [os.path.join(BIN, 'vlc.exe'), '--ignore-config', '--no-qt-privacy-ask', '--no-media-library', '--vout=wingdi',
        '--no-video-title-show', '--no-qt-video-autoresize', '--qt-rt-look=' + look, '--start-time=' + start, '-A', 'dummy'] + extra + [clip]
p = subprocess.Popen(args, cwd=BIN, env=env)
try:
    w = winshot.wait_window(p.pid, 'VLC media player', 30)
    if not w:
        sys.exit('no VLC window')
    u32.MoveWindow(w[0], 40, 40, 1000, 640, True)
    time.sleep(float(os.environ.get('VLCRT_SHOT_WAIT', '3.0')))
    print(out, winshot.shot(w[0], out, crop_title=True))
finally:
    p.terminate()
    p.wait(10)
