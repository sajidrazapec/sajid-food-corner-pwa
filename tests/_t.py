"""Shared helpers: serve dist/ + mock Firebase, launch browser, count failures."""
import os, subprocess, sys, time, socket
from pathlib import Path
HERE = Path(__file__).resolve().parent
DIST = os.environ.get('DIST') or str(HERE.parent / 'dist')
CHROME = os.environ.get('CHROME_PATH') or None   # CI uses playwright's chromium; locally set CHROME_PATH=/usr/bin/google-chrome
HTTP, MOCK = 'http://127.0.0.1:8123', 'http://127.0.0.1:8099'
INIT = "window.SFC_AUTH_BASE='%s';" % MOCK
_fails = 0; _procs = []

def ok(name, cond):
    global _fails
    print(('PASS ' if cond else 'FAIL ') + name)
    if not cond: _fails += 1

def _wait(port):
    for _ in range(50):
        try: socket.create_connection(('127.0.0.1', port), 0.2).close(); return
        except OSError: time.sleep(0.1)
    raise RuntimeError('server did not start on %d' % port)

def start():
    _procs.append(subprocess.Popen(['node', str(HERE / 'mock-firebase.cjs')], stdout=subprocess.DEVNULL))
    _procs.append(subprocess.Popen([sys.executable, '-m', 'http.server', '8123', '--bind', '127.0.0.1'], cwd=DIST, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL))
    _wait(8099); _wait(8123)

def stop():
    for p in _procs: p.terminate()

def launch(pw):
    return pw.chromium.launch(executable_path=CHROME, args=['--no-sandbox']) if CHROME else pw.chromium.launch(args=['--no-sandbox'])

def finish():
    import traceback
    exc = sys.exc_info()
    stop()
    if exc[0] is not None and exc[0] is not SystemExit:
        traceback.print_exception(*exc); print('\nTEST CRASHED'); sys.exit(1)
    print('\n%s' % ('ALL PASSED' if not _fails else '%d FAILED' % _fails)); sys.exit(1 if _fails else 0)
