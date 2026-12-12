"""Builds a PRODUCTION dist (config with Google client + owner email) and checks the public admin page has no PIN login."""
import os, sys, subprocess, shutil, json, tempfile
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import _t
from pathlib import Path
root = Path(__file__).resolve().parent.parent
tmp = Path(tempfile.mkdtemp())
shutil.copytree(root / 'src', tmp / 'src'); shutil.copytree(root / 'scripts', tmp / 'scripts'); (tmp / 'config').mkdir(); shutil.copy(root / 'package.json', tmp)
shutil.copy(root / 'config' / 'restaurant.example.json', tmp / 'config' / 'restaurant.json')
subprocess.run(['node', 'scripts/build.mjs'], cwd=tmp, check=True, stdout=subprocess.DEVNULL)
_t.DIST = str(tmp / 'dist')
from _t import *
from playwright.sync_api import sync_playwright
start()
try:
  with sync_playwright() as p:
    b = launch(p); pg = b.new_context().new_page()
    pg.goto(HTTP + '/admin.html'); pg.wait_for_selector('.panel')
    ok('production admin: Google sign-in only (no PIN box)', pg.locator('#pin').count() == 0 and pg.locator('#gbtn').count() == 1)
    ok('production admin: PIN login refused', pg.evaluate("(()=>{adminLogin();return isAdm()})()") is False)
    html = open(tmp / 'dist' / 'admin.html', encoding='utf-8').read()
    ok('production admin file has no PIN hash', '"pinh"' not in html)
    pg.goto(HTTP + '/index.html'); pg.wait_for_selector('.hero')
    ok('production customer site: brand from config', 'Your Restaurant Name' in pg.title())
    b.close()
finally: finish()
