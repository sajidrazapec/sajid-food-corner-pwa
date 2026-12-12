#!/usr/bin/env node
/* Validates dist/ — run after build. Fails (exit 1) on any problem. */
import fs from 'node:fs';
import path from 'node:path';
import vm from 'node:vm';

const DIST = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'dist');
let bad = 0;
const ok = (n, c, extra = '') => { console.log((c ? 'PASS ' : 'FAIL ') + n + (c ? '' : ' ' + extra)); if (!c) bad++; };
const read = f => fs.readFileSync(path.join(DIST, f), 'utf8');
const scripts = html => [...html.matchAll(/<script(?![^>]*type="application\/json")[^>]*>([\s\S]*?)<\/script>/g)].map(m => m[1]);
const cfgOf = html => { const m = html.match(/<script id="cfg" type="application\/json">([\s\S]*?)<\/script>/); return m ? JSON.parse(m[1]) : null; };

const index = read('index.html'), admin = read('admin.html'), ver = JSON.parse(read('version.json'));
for (const [n, h] of [['index.html', index], ['admin.html', admin]]) {
  let syn = true, err = '';
  for (const s of scripts(h)) { try { new vm.Script(s); } catch (e) { syn = false; err = e.message; } }
  ok(n + ': JavaScript compiles', syn, err);
  let json = true; try { cfgOf(h); } catch { json = false; }
  ok(n + ': baked config is valid JSON', json);
}
// ---- customer site must not leak admin things ----
const cc = cfgOf(index) || {}, cs = cc.s || {};
ok('customer: no admin mode flag', !index.includes("window.SFC_MODE='admin'"));
ok('customer: no admin link', !/href="#admin"|href="admin\.html"|Owner login<\/a>/.test(index));
ok('customer: no PIN hash / staff / owner email / google client id in config', !('pinh' in cs) && !('staff' in cc) && !('ownerEmail' in cs) && !('gcid' in cs) && !('gOnly' in cs));
// ---- admin page ----
const ac = cfgOf(admin) || {}, as = ac.s || {};
ok('admin: admin mode flag present', admin.includes("window.SFC_MODE='admin'"));
ok('admin: noindex', /name="robots" content="noindex,nofollow"/.test(admin));
ok('admin: own manifest', admin.includes('admin.webmanifest'));
ok('admin: no PIN hashes published', !('pinh' in as) && !(ac.staff || []).some(x => 'pinh' in x));
if (ver.production) ok('admin: Google-only login enforced', as.gOnly === true && !!as.gcid && !!as.ownerEmail);
// ---- assets ----
for (const f of ['manifest.webmanifest', 'admin.webmanifest']) {
  let m = null; try { m = JSON.parse(read(f)); } catch {}
  ok(f + ' valid', !!m && !!m.name && !!m.start_url && Array.isArray(m.icons));
  if (m) for (const i of m.icons) ok(f + ' icon ' + i.src + ' exists', fs.existsSync(path.join(DIST, i.src)));
}
const sw = read('sw.js'); ok('sw.js cache version stamped', /const V='sfc-[\w]+'/.test(sw) && !sw.includes("sfc-v1'"));
const shell = (sw.match(/SHELL=\[([^\]]*)\]/) || [, ''])[1].split(',').map(x => x.trim().replace(/['"]/g, '')).filter(Boolean);
for (const f of shell) ok('sw shell file ' + f + ' exists', f === './' || fs.existsSync(path.join(DIST, f)));
for (const f of ['.nojekyll', '404.html', 'robots.txt', 'version.json']) ok(f + ' present', fs.existsSync(path.join(DIST, f)));
ok('dist size under 8 MB (fast on mobile)', (fs.statSync(path.join(DIST, 'index.html')).size + fs.statSync(path.join(DIST, 'admin.html')).size) < 8e6);
console.log(bad ? `\n${bad} check(s) failed` : '\nAll checks passed');
process.exit(bad ? 1 : 0);
