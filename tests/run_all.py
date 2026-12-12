#!/usr/bin/env python3
"""Runs every tests/test_*.py against dist/. Needs: node, python3, `pip install playwright` + `playwright install chromium`."""
import subprocess, sys, glob, os
here = os.path.dirname(os.path.abspath(__file__)); bad = []
for f in sorted(glob.glob(os.path.join(here, 'test_*.py'))):
    print('\n=== ' + os.path.basename(f)); r = subprocess.run([sys.executable, f])
    if r.returncode: bad.append(os.path.basename(f))
print('\nFAILED: ' + ', '.join(bad) if bad else '\nALL TEST FILES PASSED'); sys.exit(1 if bad else 0)
