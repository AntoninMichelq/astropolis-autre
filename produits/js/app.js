/* Page du rayon : viser un article, le prendre, le tourner, le mettre au panier. Mêmes règles d'interaction que les portes. */
import { DUREE_MAINTIEN } from '../../portes/js/regles.js';
import { Rayon } from './scene.js';
import { groupes } from './rangement.js';

const $ = (s) => document.querySelector(s), creer = (nom, plus = {}, ...enfants) => { const e = Object.assign(document.createElement(nom), plus); e.append(...enfants); return e; };
const DOIGT = '<svg viewBox="0 0 24 24"><path d="M9 12.5V5.6a1.6 1.6 0 0 1 3.2 0v5l4.6.9a2 2 0 0 1 1.6 2.3l-.7 3.7a3 3 0 0 1-3 2.5h-2.3a3 3 0 0 1-2.4-1.2L6 14.4a1.5 1.5 0 0 1 2.2-2z"/></svg>', ANNEAU = '<svg class="anneau" viewBox="0 0 44 44"><circle cx="22" cy="22" r="20"/></svg>';
const euros = (p) => p.toFixed(2).replace('.', ',') + ' €';
let au = matchMedia('(pointer: coarse)').matches, vise = null, options = [], signature = '', tient = null, panier = [];
const canvas = $('#scene'), main = $('#main'), rayon = new Rayon(canvas, main, { image: () => montrer() });
const marqueDe = (a) => a.variante.nomMarque || a.fiche.nomMarque, nomDe = (a) => `${marqueDe(a)} ${a.variante.nom}`;

// ---- ce que l'on peut faire : deux choix au plus
function propositions() {
  if (rayon.enMain) return [{ mode: 'appui', verbe: 'Mettre au panier', sujet: euros(rayon.enMain.variante.prix), faire: garder }, { mode: 'appui', verbe: 'Reposer', sujet: 'sur le rayon', faire: reposer }];
  return vise ? [{ mode: 'maintien', verbe: 'Prendre', sujet: nomDe(vise), faire: prendre }] : [];
}
function montrer() {
  options = propositions(); const l = canvas.clientWidth, h = canvas.clientHeight, inv = $('#invite'), rep = $('#repere'), p = vise && !rayon.enMain ? rayon.ecran(vise) : null;
  rep.hidden = !p; if (p) rep.style.transform = `translate(${(p.x * l).toFixed(1)}px,${(p.y * h).toFixed(1)}px)`;
  const s = JSON.stringify([au, options.map((o) => [o.mode, o.verbe, o.sujet])]); if (s !== signature) { signature = s; relacher(); dessiner(); }
  inv.hidden = !options.length; if (inv.hidden) return;
  const w = inv.offsetWidth, k = inv.offsetHeight; let x, y;
  if (!p) { x = l > 760 ? l - w - Math.max(24, l * 0.06) : (l - w) / 2; y = l > 760 ? (h - k) / 2 : h - k - 24; }
  else { const X = p.x * l, Y = p.y * h; x = X + 22 + w < l - 10 ? X + 22 : X - 22 - w > 10 ? X - 22 - w : Math.max(10, Math.min(l - w - 10, X - w / 2)); y = Math.max(64, Math.min(h - k - 12, x > X || x + w < X ? Y - k / 2 : Y + 20)); }
  inv.style.transform = `translate(${Math.round(x)}px,${Math.round(y)}px)`;
}
function dessiner() {
  $('#choix').replaceChildren(...options.map((o, i) => {
    const t = creer('span', { className: 'touche' }), b = creer('button', { type: 'button', className: `option ${o.mode}` }, t, creer('span', {}, creer('strong', { textContent: o.verbe }), creer('small', { textContent: o.mode === 'maintien' ? `${o.sujet} · maintenir` : o.sujet })));
    t.innerHTML = o.mode === 'maintien' ? ANNEAU + ANNEAU : ''; if (au) t.innerHTML += DOIGT; else t.append(creer('b', { textContent: 'EF'[i] }));
    b.addEventListener('pointerdown', (e) => { if (e.button === 0) appuyer(i); }); b.addEventListener('click', (e) => { if (e.detail === 0) o.faire(); }); b.addEventListener('contextmenu', (e) => e.preventDefault()); return b;
  }));
}
function appuyer(i) {
  const o = options[i], b = $('#choix').children[i]; if (!o || tient) return; $('#aide').classList.add('vu'); b.classList.add('enfonce');
  if (o.mode === 'appui') { tient = { b }; o.faire(); return; }
  const debut = performance.now(), avance = (t) => { const part = Math.max(0, Math.min(1, (t - debut) / 1000 / DUREE_MAINTIEN)); b.style.setProperty('--part', part); if (part < 1) { if (tient) tient.image = requestAnimationFrame(avance); } else { relacher(); o.faire(); } };
  tient = { b, image: requestAnimationFrame(avance) };
}
function relacher() { if (!tient) return; cancelAnimationFrame(tient.image); tient.b.classList.remove('enfonce'); tient.b.style.removeProperty('--part'); tient = null; }

// ---- actions
function ouvrirMain(oui) { for (const s of ['#fond', '#main', '#article']) $(s).hidden = !oui; $('#panier').hidden = $('#magasins').hidden = oui; if (oui) fermerListe(); }
function prendre() {
  const a = vise; if (!a) return; vise = null; rayon.prendre(a); ouvrirMain(true); $('#marque').textContent = marqueDe(a); $('#titre').textContent = a.variante.nom; $('#details').textContent = `${a.fiche.nom}, ${a.fiche.contenance}. Glissez pour le tourner.`;
}
function reposer() { const a = rayon.enMain; if (!a) return; rayon.lacher(); rayon.montrer(a, true); ouvrirMain(false); vise = a; }
function garder() { const a = rayon.enMain; if (!a) return; rayon.lacher(); panier.push(a); ouvrirMain(false); compter(); const p = $('#panier'); p.classList.remove('recu'); void p.offsetWidth; p.classList.add('recu'); }
function compter() { $('#compte').textContent = panier.length; $('#total').textContent = euros(panier.reduce((s, a) => s + a.variante.prix, 0)); lister(); }
function lister() {
  $('#courses').replaceChildren(...(panier.length ? panier.map((a, i) => creer('div', {}, creer('img', { src: `vignettes/${a.fiche.id}_${a.variante.id}.webp`, alt: '' }), creer('span', {}, nomDe(a), creer('small', { textContent: euros(a.variante.prix) })), creer('button', { type: 'button', textContent: 'Reposer', onclick: () => { panier.splice(i, 1); rayon.montrer(rayon.articles.find((b) => b.cle === a.cle) || a, true); compter(); } }))) : [creer('p', { textContent: 'Votre panier est vide. Prenez un article dans le rayon.' })]));
}
function fermerListe() { $('#courses').hidden = true; $('#panier').setAttribute('aria-expanded', false); }
$('#panier').addEventListener('click', () => { const o = $('#courses').hidden; $('#courses').hidden = !o; $('#panier').setAttribute('aria-expanded', o); });

// ---- commandes
addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return; const i = { KeyE: 0, KeyF: 1 }[e.code];
  if (i !== undefined && !e.repeat) { au = false; appuyer(i); return; }
  if (e.code === 'Escape') { if (rayon.enMain) reposer(); else fermerListe(); return; }
  const d = { ArrowLeft: [-1, 0], ArrowRight: [1, 0], ArrowUp: [0, 1], ArrowDown: [0, -1] }[e.code]; if (!d || !rayon.modeles) return; e.preventDefault(); au = false;
  if (rayon.enMain) { rayon.tourner(d[0] * 30, -d[1] * 30); return; }
  const v = vise ? rayon.voisin(vise, ...d) : rayon.sous(0.5, 0.5) || rayon.articles[0]; if (v) { vise = v; rayon.suivre(v); }
});
addEventListener('keyup', (e) => { if (e.code === 'KeyE' || e.code === 'KeyF') relacher(); });
addEventListener('blur', relacher); for (const n of ['pointerup', 'pointercancel']) addEventListener(n, relacher);
addEventListener('pointerdown', (e) => { const t = e.pointerType === 'touch'; if (t !== au) { au = t; rayon.demander(); } }, true);
const place = (e) => [e.clientX / canvas.clientWidth, e.clientY / canvas.clientHeight]; let doigt = null, fixe = false;
canvas.addEventListener('pointerdown', (e) => {
  if (doigt || !rayon.articles.length) return; canvas.setPointerCapture(e.pointerId); fermerListe(); doigt = { id: e.pointerId, x: e.clientX, y: e.clientY, d: 0 };
  const a = rayon.sous(...place(e)), meme = a && a === vise; vise = a; fixe = !!a; montrer(); if (a && (e.pointerType !== 'touch' || meme)) appuyer(0); // maintenir sur l'article marche aussi
});
canvas.addEventListener('pointermove', (e) => {
  if (doigt?.id === e.pointerId) { const dx = e.clientX - doigt.x; doigt.d += Math.abs(dx); if (doigt.d > 8) { relacher(); if (rayon.xmax) rayon.glisser(dx); } doigt.x = e.clientX; return; }
  if (e.pointerType === 'touch' || !rayon.articles.length) return; const a = rayon.sous(...place(e)); if (fixe && vise && a !== vise) { const p = rayon.ecran(vise); if (Math.hypot(p.x * canvas.clientWidth - e.clientX, p.y * canvas.clientHeight - e.clientY) < 130) return; } fixe = false; canvas.style.cursor = a ? 'pointer' : ''; if (a !== vise) { vise = a; rayon.demander(); }
});
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, (e) => { if (doigt?.id === e.pointerId) doigt = null; });
canvas.addEventListener('wheel', (e) => { e.preventDefault(); if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) rayon.glisser(-e.deltaX); else rayon.zoomer(e.deltaY < 0 ? 1.08 : 1 / 1.08); }, { passive: false });
let tour = null;
main.addEventListener('pointerdown', (e) => { tour = [e.clientX, e.clientY]; main.setPointerCapture(e.pointerId); });
main.addEventListener('pointermove', (e) => { if (!tour) return; rayon.tourner(e.clientX - tour[0], e.clientY - tour[1]); tour = [e.clientX, e.clientY]; });
for (const n of ['pointerup', 'pointercancel']) main.addEventListener(n, () => { tour = null; });

// ---- départ
$('#aide').textContent = au ? 'Touchez un article, puis maintenez pour le prendre' : 'Visez un article, maintenez le clic ou E pour le prendre'; compter();
window.rayon = rayon; let cat = null, liste = [];
async function entrer(id) {
  const g = liste.find((q) => q.id === id) || liste[0]; if (rayon.enMain) reposer(); vise = null; fermerListe(); montrer();
  for (const b of $('#magasins').children) { const o = b.dataset.id === g.id; b.setAttribute('aria-current', o); if (o) b.scrollIntoView({ block: 'nearest', inline: 'center' }); }
  document.title = `${g.titre} · Magasins d’Astropolis`; $('#message').textContent = 'Chargement…';
  try {
    if (!await rayon.charger(cat, g, (p) => { $('#message').textContent = `Chargement… ${Math.round(p * 100)} %`; })) return;
    rayon.articles.forEach((a, i) => { a.cle = `${g.id}/${i}`; }); for (const p of panier) { const a = rayon.articles.find((b) => b.cle === p.cle); if (a) rayon.montrer(a, false); } $('#message').textContent = '';
  } catch (e) { console.error(e); $('#message').textContent = 'Le magasin n’a pas pu être chargé. Rechargez la page.'; }
}
addEventListener('hashchange', () => entrer(location.hash.slice(1)));
try {
  [cat] = await Promise.all([fetch('catalogue.json').then((r) => r.json()), ...['700 50px "Barlow Semi Condensed"', '600 21px Barlow', '500 20px Barlow'].map((f) => document.fonts.load(f))]); liste = groupes(cat);
  $('#magasins').replaceChildren(...liste.map((g) => { const a = creer('a', { href: '#' + g.id, textContent: g.titre }); a.dataset.id = g.id; return a; }));
  await entrer(location.hash.slice(1)); setTimeout(() => $('#aide').classList.add('vu'), 9000);
} catch (e) { console.error(e); $('#message').textContent = 'Le catalogue n’a pas pu être chargé. Rechargez la page.'; }
