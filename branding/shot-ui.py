# VLC RT branding: screenshots of x86 VLC's dialogs and menus in a look (its own windows only), opened through
# UI Automation (uia.ps1).
#   python -I shot-ui.py <look 0-8> <outdir> <scene>...    scenes: prefs, menu-<Name>, effects, playlist
import ctypes, os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import winshot

u32 = ctypes.WinDLL('user32')
look, outdir, scenes = sys.argv[1], sys.argv[2], sys.argv[3:]
clip = r'F:\vlc-rt\kit\ffmpeg-pgo-kit-20261130\media\h264-high_1080p_aac_sintel.mp4'
BIN = os.environ.get('VLCRT_SHOT_BIN', r'F:\vlc-rt\build\x86\link')
env = dict(os.environ, PWD=BIN, VLCRT_OLD_DARKMODE='1')


def uia(hwnd, *a):
    r = subprocess.run(['powershell', '-NoProfile', '-ExecutionPolicy', 'Bypass', '-File', os.path.join(HERE, 'uia.ps1'),
                        str(hwnd)] + list(a), capture_output=True, text=True, timeout=60)
    if r.returncode:
        print('uia:', r.stdout, r.stderr)


def newest(pid, known):
    for w in winshot.windows(pid):
        if w[0] not in known and (w[3][2] - w[3][0]) > 50:
            return w
    return None


for scene in scenes:
    p = subprocess.Popen([os.path.join(BIN, 'vlc.exe'), '--ignore-config', '--no-qt-privacy-ask', '--no-media-library',
                          '--vout=wingdi', '--no-video-title-show', '--no-qt-video-autoresize', '--qt-rt-look=' + look, '--start-time=24', '-A', 'dummy',
                          clip], cwd=BIN, env=env)
    try:
        main = winshot.wait_window(p.pid, 'VLC media player', 30)
        u32.MoveWindow(main[0], 40, 40, 1000, 640, True)
        time.sleep(2)
        known = {w[0] for w in winshot.windows(p.pid)}
        out = os.path.join(outdir, 'ui-%s-%s.png' % (look, scene))
        if scene == 'prefs':
            uia(main[0], 'Tools', 'Preferences')
        elif scene == 'effects':
            uia(main[0], 'Tools', 'Effects and Filters')
        elif scene.startswith('menu-'):
            uia(main[0], scene[5:])
        elif scene == 'playlist':
            uia(main[0], 'View', 'Playlist')
        time.sleep(2.5)
        if scene == 'playlist':
            print(out, winshot.shot(main[0], out, crop_title=True))
        else:
            w = newest(p.pid, known)
            if not w:
                print(scene, 'no new window')
            else:
                print(out, w[1], w[2], winshot.shot(w[0], out, crop_title=not scene.startswith('menu-')))
    finally:
        p.terminate()
        p.wait(10)
