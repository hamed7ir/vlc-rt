r"""Run an assembled kit's run-pgo.cmd on the build server (x86 dry run) and report.

usage: python -I run_dry.py <assembled x86 kit folder>
Runs cmd /c <kit>\run-pgo.cmd with stdin closed (its final "pause" returns at once), then prints the console tail,
ok/failed counts and log_times.py's report.
"""
import os
import subprocess
import sys
import time

kit = os.path.abspath(sys.argv[1])
t = time.time()
p = subprocess.run(['cmd', '/c', os.path.join(kit, 'run-pgo.cmd')], cwd=kit, stdin=subprocess.DEVNULL,
                   capture_output=True, text=True, errors='replace')
print('\n'.join(p.stdout.strip().splitlines()[-8:]))
print('cmd exit %d after %.1f min' % (p.returncode, (time.time() - t) / 60))
res = os.path.join(kit, 'results')
for f in ('ok.txt', 'failed.txt'):
    n = sum(1 for l in open(os.path.join(res, f), encoding='utf-8', errors='replace') if l.strip())
    print('%s: %d lines' % (f, n))
subprocess.run([sys.executable, '-I', os.path.join(os.path.dirname(os.path.abspath(__file__)), 'log_times.py'), res])
