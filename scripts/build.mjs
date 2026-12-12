#!/usr/bin/env node
/* Build: src/ + config/restaurant.json  ->  dist/  (customer site + separate admin page)
   Zero dependencies. Usage: node scripts/build.mjs   (env: ALLOW_PIN_ADMIN=1, BUILD_VERSION=abc123) */
import fs from 'node:fs';
import path from 'node:path';
import { execSync } from 'node:child_process';

const ROOT = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..');
const SRC = path.join(ROOT, 'src'), DIST = path.join(ROOT, 'dist'), CONF = path.join(ROOT, 'config');
const esc = s => String(s).replace(/&/g, '&amp;').replace(/</g, '&lt;').replace(/>/g, '&gt;').replace(/"/g, '&quot;');
const fail = m => { console.error('BUILD ERROR: ' + m); process.exit(1); };
const read = f => fs.readFileSync(f, 'utf8');

let version = process.env.BUILD_VERSION || process.env.GITHUB_SHA || '';
if (!version) { try { version = execSync('git rev-parse HEAD', { cwd: ROOT, stdio: ['ignore', 'pipe', 'ignore'] }).toString(); } catch { version = String(Date.now()); } }
version = version.trim().slice(0, 8).replace(/[^\w]/g, '') || 'dev';

// ---- config (optional) ----
const cfgFile = path.join(CONF, 'restaurant.json');
let cfg = null;
if (fs.existsSync(cfgFile)) {
  try { cfg = JSON.parse(read(cfgFile)); } catch (e) { fail('config/restaurant.json is not valid JSON: ' + e.message); }
  if (!cfg.s || !Array.isArray(cfg.menu)) fail('config/restaurant.json must contain "s" (settings) and "menu" (list). Export it from Admin -> Apps & Links -> Config for GitHub.');
  cfg.ver = cfg.ver || Date.now();
}
const production = !!cfg;
if (production && process.env.ALLOW_PIN_ADMIN !== '1') {
  const miss = ['gcid', 'ownerEmail', 'dbUrl', 'apiKey'].filter(k => !cfg.s[k]);
  if (miss.length) fail('Production admin needs Google sign-in. Missing in config: ' + miss.join(', ') + '. Set them in Admin -> Team (Google sign-in) and Cloud, then export the config again. (Set ALLOW_PIN_ADMIN=1 to bypass for a demo.)');
}

// ---- helpers ----
const CFG_RE = /(<script id="cfg" type="application\/json">)[\s\S]*?(<\/script>)/;
const bake = (html, c) => html.replace(CFG_RE, (_, a, b) => a + JSON.stringify(c).replace(/</g, '\\u003c') + b);
const clone = o => JSON.parse(JSON.stringify(o));

let index = read(path.join(SRC, 'index.html'));
if (!CFG_RE.test(index)) fail('src/index.html lost its <script id="cfg"> block');

// customer config: never contains admin secrets
let custCfg = null, admCfg = null;
if (cfg) {
  custCfg = clone(cfg);
  for (const k of ['pinh', 'ownerEmail', 'gcid', 'gOnly', 'idleMin']) delete custCfg.s[k];
  delete custCfg.staff;
  admCfg = clone(cfg);
  delete admCfg.s.pinh;                                   // never publish PIN hashes
  admCfg.staff = (admCfg.staff || []).map(({ pinh, ...r }) => r);
  if (process.env.ALLOW_PIN_ADMIN !== '1') admCfg.s.gOnly = true;   // production admin = Google only
}
const S = cfg ? cfg.s : { name: 'Sajid Food Corner', tag: '', sub: '', color: '#f97316' };

let customer = custCfg ? bake(index, custCfg) : index;
if (cfg) {
  customer = customer
    .replace(/<title>[^<]*<\/title>/, () => `<title>${esc(S.name + ' — Order Online')}</title>`)
    .replace(/<meta name="description" content="[^"]*">/, () => `<meta name="description" content="${esc(((S.name || '') + ' — ' + (S.tag || '') + '. ' + (S.sub || '')).slice(0, 300))}">`)
    .replace(/(<meta name="theme-color" content=")[^"]*(">)/, (_, a, b) => a + esc(S.color || '#f97316') + b);
}

// admin page generated from the same source
let admin = admCfg ? bake(index, admCfg) : index;
admin = admin
  .replace('rel="manifest" href="manifest.webmanifest"', 'rel="manifest" href="admin.webmanifest"')
  .replace(/(<meta name="theme-color" content=")[^"]*(">)/, '$1#171717$2')
  .replace('<meta charset="utf-8">', '<meta charset="utf-8"><meta name="robots" content="noindex,nofollow">')
  .replace('<script id="cfg"', `<script>window.SFC_MODE='admin'</script><script id="cfg"`)
  .replace(/<title>[^<]*<\/title>/, () => `<title>${esc((S.name || 'Restaurant') + ' — Owner Admin')}</title>`);
if (!admin.includes("window.SFC_MODE='admin'")) fail('could not inject admin mode');

// manifests
const man = JSON.parse(read(path.join(SRC, 'manifest.webmanifest')));
const aman = JSON.parse(read(path.join(SRC, 'admin.webmanifest')));
if (cfg) {
  man.name = S.name; man.short_name = String(S.name).slice(0, 12); man.theme_color = S.color || man.theme_color;
  man.description = String((S.tag || S.sub || man.description)).slice(0, 120);
  aman.name = S.name + ' — Admin'; aman.short_name = 'Admin';
}

// ---- write dist ----
fs.rmSync(DIST, { recursive: true, force: true });
fs.mkdirSync(path.join(DIST, 'icons'), { recursive: true });
fs.writeFileSync(path.join(DIST, 'index.html'), customer);
fs.writeFileSync(path.join(DIST, 'admin.html'), admin);
fs.writeFileSync(path.join(DIST, 'manifest.webmanifest'), JSON.stringify(man));
fs.writeFileSync(path.join(DIST, 'admin.webmanifest'), JSON.stringify(aman));
fs.writeFileSync(path.join(DIST, 'sw.js'), read(path.join(SRC, 'sw.js')).replace(/const V='sfc-[^']*'/, `const V='sfc-${version}'`));
for (const f of fs.readdirSync(path.join(SRC, 'icons'))) fs.copyFileSync(path.join(SRC, 'icons', f), path.join(DIST, 'icons', f));
fs.writeFileSync(path.join(DIST, '.nojekyll'), '');
fs.writeFileSync(path.join(DIST, 'robots.txt'), 'User-agent: *\nDisallow: /admin\nDisallow: /admin.html\n');
fs.writeFileSync(path.join(DIST, '404.html'), `<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Page not found</title></head><body style="font-family:system-ui;text-align:center;padding:48px 16px"><h1>Page not found</h1><p><a href="./">Back to the menu</a></p></body></html>`);
fs.writeFileSync(path.join(DIST, 'version.json'), JSON.stringify({ version, built: new Date().toISOString(), production }));
if (fs.existsSync(path.join(ROOT, 'CNAME'))) fs.copyFileSync(path.join(ROOT, 'CNAME'), path.join(DIST, 'CNAME'));
const al = path.join(CONF, 'assetlinks.json');
if (fs.existsSync(al)) { fs.mkdirSync(path.join(DIST, '.well-known'), { recursive: true }); fs.copyFileSync(al, path.join(DIST, '.well-known', 'assetlinks.json')); }
console.log(`Built dist/ (version ${version}, ${production ? 'PRODUCTION config' : 'demo defaults'}) — ${fs.readdirSync(DIST).length} entries`);
