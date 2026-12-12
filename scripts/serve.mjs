#!/usr/bin/env node
/* Tiny static server for local preview: node scripts/serve.mjs [port]  (serves dist/, /admin -> admin.html) */
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const DIST = path.resolve(path.dirname(new URL(import.meta.url).pathname), '..', 'dist'), port = Number(process.argv[2] || 8080);
const types = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.webmanifest': 'application/manifest+json', '.png': 'image/png', '.txt': 'text/plain' };
http.createServer((q, r) => { let p = decodeURIComponent(new URL(q.url, 'http://x').pathname); if (p.endsWith('/')) p += 'index.html'; else if (!path.extname(p)) p += '.html';
  const f = path.join(DIST, path.normalize(p)); if (!f.startsWith(DIST) || !fs.existsSync(f)) { r.writeHead(404, { 'Content-Type': 'text/html' }); return r.end(fs.readFileSync(path.join(DIST, '404.html'))); }
  r.writeHead(200, { 'Content-Type': types[path.extname(f)] || 'application/octet-stream', 'Cache-Control': 'no-cache' }); fs.createReadStream(f).pipe(r); }).listen(port, () => console.log('http://localhost:' + port + '  (admin: /admin)'));
