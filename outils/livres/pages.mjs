#!/usr/bin/env node
/* Dessine les pages, les jaquettes et les gardes avec Chromium, et écrit les textes pour l'interface.
   Usage : node pages.mjs <dossier de sortie> <node_modules des polices> [identifiants…]
   S'arrête si un texte déborde de sa page. */
import { createRequire } from 'node:module';
import fs from 'node:fs';
import path from 'node:path';
import { fileURLToPath, pathToFileURL } from 'node:url';
import { dessin } from './dessins.mjs';
import { STYLES, garde } from './styles.mjs';

const ICI = path.dirname(fileURLToPath(import.meta.url));
const { chromium } = createRequire('/')('playwright');
const [sortie, modules, ...choix] = process.argv.slice(2);
const FORMATS = JSON.parse(fs.readFileSync(path.join(ICI, 'formats.json')));
export const LIVRES = (await Promise.all(['a', 'b', 'c'].map((f) => import(`./contenu/${f}.mjs`)))).flatMap((m) => m.default);
/* Mêmes valeurs que RELIURES dans geometrie.py : carton, débord. */
const RELIURES = { relie: [.26, .32], toile: [.24, .28], cuir: [.16, .16], broche: [.05, 0], magazine: [.025, 0] };

const POLICES = [['barlow', 'Barlow', [400, 500, 600, 700]], ['barlow-semi-condensed', 'Barlow Semi Condensed', [600, 700]], ['literata', 'Literata', [400, 700]],
  ['bricolage-grotesque', 'Bricolage Grotesque', [400, 600, 800]], ['fraunces', 'Fraunces', [400, 700]], ['caveat', 'Caveat', [400, 700]], ['ibm-plex-mono', 'IBM Plex Mono', [400, 600, 700]],
  ['ibm-plex-sans', 'IBM Plex Sans', [400, 600]], ['unbounded', 'Unbounded', [600, 800]], ['cormorant-garamond', 'Cormorant Garamond', [500, 600, 700]], ['eb-garamond', 'EB Garamond', [400, 500, 600]], ['libre-caslon-text', 'Libre Caslon Text', [400, 700]]];
const ITALIQUES = [['eb-garamond', 'EB Garamond', 400], ['cormorant-garamond', 'Cormorant Garamond', 600], ['barlow', 'Barlow', 400]];
const police = (d, n, g, s = 'normal') => ['latin', 'latin-ext'].map((x) => `@font-face{font-family:"${n}";font-weight:${g};font-style:${s};src:url("${pathToFileURL(path.resolve(modules, '@fontsource', d, 'files', `${d}-${x}-${g}-${s}.woff2`))}");${x === 'latin-ext' ? 'unicode-range:U+0100-024F,U+1E00-1EFF' : ''}}`).join('');
const FACES = POLICES.flatMap(([d, n, G]) => G.map((g) => police(d, n, g))).join('') + ITALIQUES.map(([d, n, g]) => police(d, n, g, 'italic')).join('');

/** Apostrophes et espaces insécables, hors des balises. */
const typo = (html) => html.split(/(<[^>]+>)/).map((m) => m.startsWith('<') ? m : m.replace(/'/g, '’').replace(/ ([:;!?»])/g, '\u00a0$1').replace(/« /g, '«\u00a0').replace(/(\d) (h|min|m|cm|cl|g|kg|km\/h|%|dB)(?![\p{L}])/gu, '$1\u00a0$2').replace(/ h (\d)/g, ' h\u00a0$1').replace(/\u00a0h (\d)/g, '\u00a0h\u00a0$1')).join('');
const attributs = (s) => Object.fromEntries([...s.matchAll(/(\w+)="([^"]*)"/g)].map((m) => [m[1], m[2]]));

const css = (s, taille = s.taille) => `${FACES}
*{box-sizing:border-box;margin:0;padding:0}html,body{background:#fff}
.page{position:relative;overflow:hidden;background:${s.papier};color:${s.encre};font:${taille}px/1.46 "${s.corps}";font-weight:${s.corps === 'Cormorant Garamond' ? 500 : 400}}
.page>svg{position:absolute;inset:0;width:100%;height:100%}
.corps{position:absolute;inset:${Math.round(s.l * .1)}px ${Math.round(s.l * .105)}px ${Math.round(s.l * .125)}px;display:flex;flex-direction:column;gap:.72em}
.folio{position:absolute;bottom:${Math.round(s.l * .05)}px;font-size:.82em;opacity:.7}.droite .folio{right:${Math.round(s.l * .105)}px}.gauche .folio{left:${Math.round(s.l * .105)}px}
h2{font:700 1.62em/1.12 "${s.titres}";color:${s.accent};margin-bottom:.1em;letter-spacing:${s.titres === 'Unbounded' ? '-.03em' : 0}}p+h2,ul+h2,ol+h2{margin-top:.35em}
ul,ol{padding-left:1.35em;display:grid;gap:.34em}li::marker{color:${s.accent};font-weight:700}ul{list-style:disc}
b{font-weight:${s.corps === 'IBM Plex Sans' || s.corps === 'EB Garamond' || s.corps === 'Bricolage Grotesque' ? 600 : 700}}
.info{color:${s.accent};font-size:.9em}.chapo{font-size:1.22em;line-height:1.32;font-weight:600}
.fin,.centre{text-align:center;font-style:italic}.fin{margin-top:.6em}.signature{text-align:right;font-weight:700}.grand{font-size:1.4em;font-weight:700}
.vers{font-size:1.16em;line-height:1.55}.suite{margin-top:1.4em!important}
.lettrine::first-letter{float:left;font:700 3.5em/.8 "${s.titres}";color:${s.accent};padding:.06em .09em 0 0}
.colophon{margin:auto;text-align:center;display:grid;gap:.8em;max-width:78%;opacity:.85}
.alerte{background:${s.accent};color:#fff;padding:.7em .9em;border-radius:6px;font-weight:600}
table{border-collapse:collapse;width:100%}td{border-bottom:1px solid ${s.encre}44;padding:.46em .5em .46em 0;vertical-align:top}td:first-child{font-weight:600}
.carnet td{border:1px solid ${s.encre}66;height:2.5em;padding-left:.5em}.carnet td:nth-child(2){width:56%}
.voyant i{display:inline-block;width:.9em;height:.9em;border-radius:50%;margin-right:.6em;vertical-align:-.08em}
.col{display:grid;gap:.72em}.legende i{display:inline-block;width:.85em;height:.85em;border-radius:50%;margin-right:.6em;background:${s.encre};vertical-align:-.05em}.legende .v{background:#fff;box-shadow:0 0 0 .2em ${s.encre}}
.corps svg{display:block;width:100%;flex:none}.serre{gap:.1em}
.lignes{flex:1;background:repeating-linear-gradient(transparent 0 32px,${s.encre}55 32px 33.5px)}
.regle{background-image:repeating-linear-gradient(transparent 0 ${(taille * 1.3).toFixed(2)}px,#8fa3c455 ${(taille * 1.3).toFixed(2)}px ${(taille * 1.3 + 1).toFixed(2)}px)}.regle .corps{line-height:1.22;gap:.6em}
.titre{position:absolute;inset:16% 12% 11%;display:flex;flex-direction:column;align-items:center;text-align:center}
.titre h1{font:700 ${s.l * (s.titres === 'Unbounded' ? .13 : s.titres === 'Caveat' ? .15 : .098)}px/1.1 "${s.titres}";color:${s.encre}}.titre hr{width:3.2em;height:4px;border:0;background:${s.accent};margin:1.3em 0}.titre p{font-size:1.15em}.titre small{margin-top:auto;font-size:.92em;opacity:.75}`;

function monter(livre) {
  const s = STYLES[livre.id], f = FORMATS[livre.id], h = Math.round(s.l * f.hauteur / f.largeur), couleurs = { encre: s.encre, accent: s.accent };
  const illustrer = (html, large) => html.replace(/<ill ([^>]*)\/>/g, (_, a) => { const o = attributs(a); return dessin(o.nom, o, large ? s.l : 0, large ? h : 0, couleurs); });
  const pages = [`<div class="titre"><h1>${typo(livre.titre)}</h1><hr><p>${typo(livre.auteur)}</p><small>${typo(livre.genre)}</small></div>`, ...livre.pages.map(typo)];
  const html = pages.map((p, i) => {
    const pleine = /^<ill [^>]*\/>$/.test(p), cote = i % 2 ? 'gauche' : 'droite';
    if (i === 0) return `<div class="page ${cote}" style="width:${s.l}px;height:${h}px">${p}</div>`;
    return `<div class="page ${cote}${s.regle && !pleine ? ' regle' : ''}" style="width:${s.l}px;height:${h}px">${pleine ? illustrer(p, true) : `<div class="corps">${illustrer(p, false)}</div><span class="folio">${i + 1}</span>`}</div>`;
  });
  const textes = pages.map((p) => /^<ill [^>]*\/>$/.test(p) ? '' : illustrer(p, true)); // vide : page entièrement illustrée
  return { s, f, h, html, textes, chapitres: pages.flatMap((p, i) => [...p.matchAll(/<h2(?: class="suite")?>(.*?)<\/h2>/g)].slice(0, 1).map((m) => ({ page: i + 1, titre: m[1].replace(/<[^>]+>/g, '') }))) };
}

/** Jaquette à plat : quatrième, dos, première. Un centimètre vaut k pixels. */
function jaquette(livre, s, f) {
  const [carton, debord] = RELIURES[f.reliure], k = s.l / f.largeur, dos = (f.epaisseur + 2 * carton) * k, plat = (carton + .03 + f.largeur + debord) * k, h = Math.round((f.hauteur + 2 * debord) * k), L = Math.round(2 * plat + dos);
  const tissu = s.toile ? `<filter id="t"><feTurbulence type="fractalNoise" baseFrequency=".9 .5" numOctaves="2" seed="4"/><feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  .9 0 0 0 -.38"/></filter><rect width="${L}" height="${h}" filter="url(#t)" opacity=".35"/>` : '';
  const police_ = s.titres, corpsDos = Math.min(dos * .56, 34), nom = livre.court;
  const mince = dos < 14 ? '' : `<g transform="translate(${plat + dos / 2} ${h / 2}) rotate(-90)"><text x="0" y="${corpsDos * .34}" text-anchor="middle" font-family="${police_}" font-weight="700" font-size="${corpsDos}" fill="${s.dos}">${typo(nom)}</text></g>`;
  return { L, h, html: `<div class="jaquette" style="position:relative;width:${L}px;height:${h}px;overflow:hidden;background:${s.fond}">
    <svg style="position:absolute;left:${plat + dos}px;top:0" width="${plat}" height="${h}" viewBox="0 0 ${plat} ${h}">${s.face(plat, h)}</svg>
    <svg style="position:absolute;inset:0" width="${L}" height="${h}">${mince}${tissu}</svg>
    <div style="position:absolute;left:${plat * .13}px;width:${plat * .72}px;top:${h * .16}px;color:${s.dos};font:${s.corps === 'Caveat' ? 30 : 23}px/1.42 '${s.corps}'"><p>${typo(livre.resume)}</p></div>
    <p style="position:absolute;left:${plat * .13}px;bottom:${h * .08}px;color:${s.dos};font:600 19px '${s.corps}'">${typo(livre.genre)}</p></div>` };
}

const navigateur = await chromium.launch();
const donnees = [], debords = [];
const liste = LIVRES.filter((l) => !choix.length || choix.includes(l.id));
await Promise.all([0, 1, 2].map(async (part) => {
  const onglet = await navigateur.newPage({ deviceScaleFactor: 2.25 });
  for (const livre of liste.filter((_, i) => i % 3 === part)) {
    const dossier = path.join(sortie, livre.id), m = monter(livre), j = jaquette(livre, m.s, m.f);
    fs.mkdirSync(dossier, { recursive: true });
    const temp = path.join(sortie, `${livre.id}.html`);
    const ecrire = (taille) => fs.writeFileSync(temp, `<!DOCTYPE html><meta charset="utf-8"><style>${css(m.s, taille)}</style>${m.html.join('')}${j.html}<div class="garde" style="width:228px;height:228px">${garde(m.s)}</div>`);
    // Le plus gros caractère qui tient dans toutes les pages du livre, pour rester lisible à l'écran.
    let trop = [];
    for (let k = 1.36; k >= 1; k -= .04) {
      ecrire((m.s.taille * k).toFixed(2));
      await onglet.goto(pathToFileURL(path.resolve(temp)).href);
      await onglet.evaluate(() => document.fonts.ready);
      trop = await onglet.$$eval('.page', (P) => P.map((p, i) => { const c = p.querySelector('.corps, .titre'); return c ? [i + 1, Math.round(Math.max(...[...c.children].map((e) => e.getBoundingClientRect().bottom)) - c.getBoundingClientRect().bottom), c.scrollWidth - c.clientWidth] : [i + 1, 0, 0]; }).filter(([, y, x]) => y > 1 || x > 1));
      if (!trop.length) break;
    }
    trop.forEach(([p, y, x]) => debords.push(`${livre.id} page ${p} : ${y} px en bas, ${x} px à droite`));
    const pages = await onglet.$$('.page');
    for (let i = 0; i < pages.length; i++) await pages[i].screenshot({ path: path.join(dossier, `p${String(i + 1).padStart(2, '0')}.png`) });
    await (await onglet.$('.jaquette')).screenshot({ path: path.join(dossier, 'jaquette.png') });
    await onglet.$eval('.garde', (g) => { document.body.replaceChildren(g); g.style.cssText += ';position:absolute;left:0;top:0'; }); // sur des pixels entiers, sinon le motif montre ses raccords
    await (await onglet.$('.garde')).screenshot({ path: path.join(dossier, 'garde.png') });
    const { id, titre, court, auteur, genre, resume } = livre;
    donnees.push({ id, titre: typo(titre), court: typo(court), auteur, genre: typo(genre), resume: typo(resume), format: m.f, papier: m.s.papier, accent: m.s.accent, fond: m.s.fond, polices: [m.s.titres, m.s.corps], pages: m.textes, chapitres: m.chapitres });
  }
}));
await navigateur.close();
donnees.sort((a, b) => LIVRES.findIndex((l) => l.id === a.id) - LIVRES.findIndex((l) => l.id === b.id));
if (!choix.length) fs.writeFileSync(path.join(sortie, 'livres.json'), JSON.stringify(donnees));
if (debords.length) { console.error(`Texte qui déborde :\n${debords.join('\n')}`); process.exitCode = 1; } else console.log(`${donnees.length} livres, aucun texte ne déborde.`);
