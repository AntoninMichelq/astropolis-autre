// Photographie les lieux dans Chromium. Usage : node outils/photos_interieurs.mjs <dossier de sortie> [motif] [--vignettes]
// Vignettes 296 x 192 dans interieurs/images avec --vignettes, sinon la vue d'ensemble et chaque point de vue en JPEG.
import { createRequire } from 'node:module';
import http from 'node:http';
import fs from 'node:fs';
import path from 'node:path';
const { chromium } = createRequire(import.meta.url)('playwright');
const racine = path.join(import.meta.dirname, '..'), [, , sortie, motif = '.', option] = process.argv;
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const serveur = http.createServer((q, r) => { const f = path.join(racine, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f.endsWith('/') ? `${f}index.html` : f, (e, d) => { r.writeHead(e ? 404 : 200, { 'content-type': TYPES[path.extname(f)] || (f.endsWith('/') ? 'text/html' : 'application/octet-stream') }); r.end(d); }); }).listen(0);
const port = serveur.address().port, nav = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader'] });
const vignettes = option === '--vignettes', page = await nav.newPage({ viewport: vignettes ? { width: 592, height: 384 } : { width: 1200, height: 750 } });
page.on('console', (m) => { if (['error', 'warning'].includes(m.type()) && !/webp|GPU stall/.test(m.text() + m.location().url)) console.log('console :', m.text()); }); page.on('pageerror', (e) => console.log('erreur :', e.message));
fs.mkdirSync(sortie, { recursive: true });
await page.addInitScript(() => { const g = HTMLCanvasElement.prototype.getContext; HTMLCanvasElement.prototype.getContext = function (t, o) { return g.call(this, t, { ...o, preserveDrawingBuffer: true }); }; });
const lieux = JSON.parse(fs.readFileSync(path.join(racine, 'interieurs/lieux.json'))).filter((l) => new RegExp(motif).test(l.id));
await page.goto(`http://localhost:${port}/interieurs/#${lieux[0].id}`);
for (const l of lieux) {
  if (l !== lieux[0]) await page.evaluate((id) => { window.photo.ouvrir(id); }, l.id);
  await page.waitForFunction((id) => window.photo?.pret() && window.photo.monde().fiche.id === id, l.id, { timeout: 60000 });
  const vues = await page.evaluate(() => window.photo.monde().fiche.vues);
  const prendre = async (nom, v) => {
    const d = await page.evaluate(([v, t]) => { v ? window.photo.poser(...v) : (window.photo.changer('plan'), window.photo.rendre()); return document.getElementById('scene').toDataURL(t, .86); }, [v, vignettes ? 'image/webp' : 'image/jpeg']);
    fs.writeFileSync(path.join(sortie, nom), Buffer.from(d.split(',')[1], 'base64'));
  };
  if (vignettes) await prendre(`${l.id}.webp`, vues[0]);
  else { if (option !== '--vues') await prendre(`${l.id}_plan.jpg`); for (const [i, v] of vues.entries()) await prendre(`${l.id}_${i}.jpg`, v); }
}
await nav.close(); serveur.close();
