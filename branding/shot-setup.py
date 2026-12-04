# VLC RT branding: a screenshot of Setup's own window (the wizard, before installing anything), then closes it.
#   python -I shot-setup.py <VLC-RT-Setup-*.exe> <out.png>
import os, subprocess, sys, time

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import winshot

exe, out = sys.argv[1], sys.argv[2]
p = subprocess.Popen([exe])
try:
    w = winshot.wait_window(p.pid, 'Setup', 60)
    if not w:
        sys.exit('no Setup window')
    time.sleep(1.5)
    print(out, w[1], winshot.shot(w[0], out, crop_title=False))
finally:
    p.terminate()   # only the Setup this script started; it installed nothing
    p.wait(10)
