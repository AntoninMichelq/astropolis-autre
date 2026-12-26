/* Page de démonstration : choix de la porte, invite d'interaction, commandes au clavier, à la souris et au doigt. */
import { DUREE_MAINTIEN, ETATS, invitePorte } from './regles.js';
import { Rue } from './scene.js';

const $ = (s) => document.querySelector(s), creer = (nom, plus = {}, ...enfants) => { const e = Object.assign(document.createElement(nom), plus); e.append(...enfants); return e; };
const ICONES = {
  cadenas: '<path d="M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3"/>', horloge: '<circle cx="12" cy="12" r="8.5"/><path d="M12 7v5l3.5 2"/>',
  doigt: '<path d="M9 12.5V5.6a1.6 1.6 0 0 1 3.2 0v5l4.6.9a2 2 0 0 1 1.6 2.3l-.7 3.7a3 3 0 0 1-3 2.5h-2.3a3 3 0 0 1-2.4-1.2L6 14.4a1.5 1.5 0 0 1 2.2-2z"/>',
};
const icone = (n) => `<svg viewBox="0 0 24 24">${ICONES[n]}</svg>`, tactile = matchMedia('(pointer: coarse)');
let etat = 'ouvert', porte, portes = [], cible = null, options = [], signature = '', tient = null, au = tactile.matches;

const canvas = $('#scene'), rue = new Rue(canvas, { image: () => montrer() });

// ---- ce que chaque objet propose
function propositions(c) {
  if (!c?.pres) return [];
  if (c.id === 'porte') {
    const i = invitePorte(porte, { etat, ouverte: rue.ouverte, enCours: !!rue.anim });
    return !i || i.mode === 'auto' ? [] : [{ ...i, faire: () => rue.actionner() }];
  }
  if (c.id === 'fauteuil') return [{ mode: 'appui', verbe: rue.assis ? 'Se lever' : 'S’asseoir', sujet: 'Fauteuil', faire: () => rue.asseoir() }];
  if (c.id === 'lampe') return [{ mode: 'appui', verbe: rue.allumee ? 'Éteindre' : 'Allumer', sujet: 'Lampadaire', faire: () => rue.allumer() }];
  return [{ mode: 'appui', verbe: 'Lire', sujet: 'Guide des toits', faire: () => { location.href = '../livres/'; } }, { mode: 'maintien', verbe: 'Prendre', sujet: 'Guide des toits', faire: () => rue.prendre() }];
}

function montrer() {
  cible = rue.cible(); options = propositions(cible);
  const l = canvas.clientWidth, h = canvas.clientHeight, rep = $('#repere'), inv = $('#invite');
  rep.hidden = !cible || !cible.point || (cible.pres && !options.length);
  if (cible) rep.style.transform = `translate(${(cible.x * l).toFixed(1)}px,${(cible.y * h).toFixed(1)}px)`;
  const s = JSON.stringify([cible?.id, au, options.map((o) => [o.mode, o.verbe, o.sujet, o.detail])]);
  if (s !== signature) { signature = s; lacher(); dessiner(); }
  inv.hidden = !options.length; if (inv.hidden) return;
  const w = inv.offsetWidth, k = inv.offsetHeight, libre = h - rue.bas, x = cible.x * l, y = cible.y * h; // à droite du repère, sinon à gauche, toujours dans l'écran
  const px = !cible.point ? x - w / 2 : x + 22 + w < l - 10 ? x + 22 : x - 22 - w > 10 ? x - 22 - w : Math.max(10, l - w - 10), py = Math.max(64, Math.min(libre - k - 10, cible.point && (px > x || px + w < x) ? y - k / 2 : y + 18));
  inv.style.transform = `translate(${Math.round(px)}px,${Math.round(py)}px)`;
}

function dessiner() {
  $('#choix').replaceChildren(...options.map((o, i) => {
    const t = creer('span', { className: 'touche' }), b = creer('button', { type: 'button', className: `option ${o.mode}` }, t, creer('span', {}, creer('strong', { textContent: o.verbe }), creer('small', { textContent: o.detail || (o.mode === 'maintien' ? `${o.sujet} · maintenir` : o.sujet) })));
    t.innerHTML = o.mode === 'maintien' ? '<svg class="anneau" viewBox="0 0 44 44"><circle cx="22" cy="22" r="20"/></svg><svg class="anneau" viewBox="0 0 44 44"><circle cx="22" cy="22" r="20"/></svg>' : '';
    if (o.icone) t.innerHTML += icone(o.icone); else if (au) t.innerHTML += icone('doigt'); else t.append(creer('b', { textContent: 'EF'[i] }));
    b.addEventListener('pointerdown', (e) => { if (e.button === 0) appuyer(i, e.pointerId); });
    b.addEventListener('click', (e) => { if (e.detail === 0) { if (o.mode === 'maintien') o.faire(); else { appuyer(i); lacher(); } } }); // clavier et lecteurs d'écran
    b.addEventListener('contextmenu', (e) => e.preventDefault());
    return b;
  }));
}

function appuyer(i) {
  const o = options[i], b = $('#choix').children[i]; if (!o || tient) return; aider();
  if (o.mode === 'refus') { b.classList.remove('non'); void b.offsetWidth; b.classList.add('non'); return; }
  b.classList.add('enfonce');
  if (o.mode === 'appui') { tient = { b }; o.faire(); return; }
  const debut = performance.now(), avance = (t) => {
    const part = Math.max(0, Math.min(1, (t - debut) / 1000 / DUREE_MAINTIEN)); b.style.setProperty('--part', part);
    if (part < 1) { if (tient) tient.image = requestAnimationFrame(avance); } else { lacher(); o.faire(); }
  };
  tient = { b, image: requestAnimationFrame(avance) };
}
function lacher() { if (!tient) return; cancelAnimationFrame(tient.image); tient.b.classList.remove('enfonce'); tient.b.style.removeProperty('--part'); tient = null; }

// ---- commandes
const MARCHE = new Set(['KeyW', 'KeyA', 'KeyS', 'KeyD', 'ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight']);
const aider = () => $('#aide').classList.add('vu');
const libre = (e) => !e.ctrlKey && !e.metaKey && !e.altKey && (e.target === document.body || e.target === canvas);
addEventListener('keydown', (e) => {
  if (e.ctrlKey || e.metaKey || e.altKey) return;
  if (MARCHE.has(e.code) && (libre(e) || e.code.startsWith('Key'))) { e.preventDefault(); if (au) { au = false; } rue.touches.add(e.code); rue.demander(); }
  const i = { KeyE: 0, KeyF: 1 }[e.code]; if (i !== undefined && !e.repeat) { au = false; appuyer(i); }
});
addEventListener('keyup', (e) => { rue.touches.delete(e.code); if (e.code === 'KeyE' || e.code === 'KeyF') lacher(); });
addEventListener('blur', () => { rue.touches.clear(); rue.manche = [0, 0]; lacher(); });
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, () => lacher());
addEventListener('pointerdown', (e) => { const t = e.pointerType === 'touch'; if (t !== au) { au = t; rue.demander(); } }, true);
let doigt = null;
canvas.addEventListener('pointerdown', (e) => { if (doigt) return; doigt = { id: e.pointerId, x: e.clientX, y: e.clientY }; canvas.setPointerCapture(e.pointerId); });
canvas.addEventListener('pointermove', (e) => { if (doigt?.id !== e.pointerId) return; rue.tourner(e.clientX - doigt.x, e.clientY - doigt.y); doigt.x = e.clientX; doigt.y = e.clientY; });
for (const n of ['pointerup', 'pointercancel']) canvas.addEventListener(n, (e) => { if (doigt?.id === e.pointerId) doigt = null; });
const manche = $('#manche'), bouton = manche.firstElementChild; let prise = null;
const pousser = (e) => { const r = manche.getBoundingClientRect(); let x = (e.clientX - r.left) / r.width * 2 - 1, y = (e.clientY - r.top) / r.height * 2 - 1; const n = Math.max(1, Math.hypot(x, y)); x /= n; y /= n; rue.manche = [x, y]; bouton.style.translate = `${x * 30}px ${y * 30}px`; rue.demander(); };
manche.addEventListener('pointerdown', (e) => { prise = e.pointerId; manche.setPointerCapture(e.pointerId); pousser(e); aider(); });
manche.addEventListener('pointermove', (e) => { if (prise === e.pointerId) pousser(e); });
for (const n of ['pointerup', 'pointercancel']) manche.addEventListener(n, (e) => { if (prise !== e.pointerId) return; prise = null; rue.manche = [0, 0]; bouton.style.translate = ''; });

// ---- page
function reglerAuto() { rue.auto = etat === 'ouvert'; rue.demander(); }
$('#etats').append(...ETATS.map(([k, n]) => { const i = creer('input', { type: 'radio', name: 'etat', value: k, checked: k === etat }); i.addEventListener('change', () => { etat = k; if (rue.ouverte && k !== 'ouvert') rue.actionner(); reglerAuto(); }); return creer('label', {}, i, n); }));

function teinter(v) { rue.teindre(rue.modele, v.couleurs); for (const b of $('#coloris').children) b.setAttribute('aria-pressed', b.title === v.nom); }
async function choisir(p) {
  porte = p; const attente = setTimeout(() => { $('#message').textContent = 'Chargement…'; }, 250);
  for (const b of $('#liste').children) { const ici = b.dataset.id === p.id; b.setAttribute('aria-current', ici); if (ici) { const L = $('#liste'); L.scrollLeft = b.offsetLeft - L.clientWidth / 2 + b.offsetWidth / 2; } }
  $('#nom').textContent = p.nom; $('#coloris').replaceChildren(...p.variantes.map((v, i) => { const b = creer('button', { type: 'button', title: v.nom, ariaLabel: v.nom, onclick: () => teinter(v) }, creer('i')); b.firstChild.style.cssText = `--a:${v.couleurs[0]};--b:${v.couleurs[1]}`; b.setAttribute('aria-pressed', i === 0); return b; }));
  history.replaceState(null, '', `#${p.id.slice(6)}`);
  try { if (await rue.poser(p, p.variantes[0].couleurs)) { $('#message').textContent = ''; reglerAuto(); } } catch (e) { console.error(e); if (porte === p) $('#message').textContent = 'Cette porte n’a pas pu être chargée. Réessayez.'; } finally { clearTimeout(attente); }
}
new ResizeObserver(() => { const h = $('#panneau').offsetHeight; document.documentElement.style.setProperty('--panneau', `${h}px`); rue.reserver(h); rue.demander(); }).observe($('#panneau'));
$('#aide').textContent = tactile.matches ? 'Glissez pour regarder, avancez avec le rond' : 'Avancer : flèches ou ZQSD. Regarder : glisser. Agir : E';
setTimeout(aider, 9000);
portes = await (await fetch('donnees.json')).json();
$('#liste').append(...portes.map((p) => { const b = creer('button', { type: 'button', onclick: () => { choisir(p); canvas.focus({ preventScroll: true }); } }, creer('img', { src: `vignettes/${p.id}.webp`, alt: '', loading: 'lazy', width: 68, height: 68 }), creer('span', { textContent: p.lieu })); b.dataset.id = p.id; return b; }));
choisir(portes.find((p) => p.id === `porte_${location.hash.slice(1)}`) || portes[0]);
