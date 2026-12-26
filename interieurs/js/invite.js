/* Invite d'interaction : les mêmes règles et le même dessin que la page des portes. */
import { DUREE_MAINTIEN, invitePorte, genre, viser } from '../../portes/js/regles.js';
const $ = (id) => document.getElementById(id), creer = (nom, plus = {}, ...enfants) => { const e = Object.assign(document.createElement(nom), plus); e.append(...enfants); return e; };
const ICONES = {
  cadenas: '<path d="M6 11h12v9H6zM8.5 11V8a3.5 3.5 0 0 1 7 0v3"/>',
  doigt: '<path d="M9 12.5V5.6a1.6 1.6 0 0 1 3.2 0v5l4.6.9a2 2 0 0 1 1.6 2.3l-.7 3.7a3 3 0 0 1-3 2.5h-2.3a3 3 0 0 1-2.4-1.2L6 14.4a1.5 1.5 0 0 1 2.2-2z"/>',
};
const icone = (n) => `<svg viewBox="0 0 24 24">${ICONES[n]}</svg>`, anneau = '<svg class="anneau" viewBox="0 0 44 44"><circle cx="22" cy="22" r="20"/></svg>';
const PORTEE = 2.3;
export const infosPortes = new Map((await (await fetch('../portes/donnees.json')).json()).map((p) => [p.id, p]));

let options = [], signature = '', tient = null, auDoigt = matchMedia('(pointer: coarse)').matches;

/** Porte visée depuis une place et un regard : {p, distance} ou null. */
export function porteVisee(monde, moi) {
  const c = monde.portes.map((p) => {
    const dx = p.centre.x - moi.x, dz = p.centre.z - moi.z, distance = Math.hypot(dx, dz);
    let ecart = Math.atan2(-dx, -dz) - moi.yaw; ecart = Math.abs(Math.atan2(Math.sin(ecart), Math.cos(ecart)));
    return { p, distance, ecart: Math.abs(p.centre.y - moi.y - 1.15) > 1.4 ? 9 : ecart, portee: PORTEE };
  });
  return viser(c);
}
export const automatique = (p) => !p.fixe && infosPortes.has(p.porte) && genre(infosPortes.get(p.porte)) === 'automatique';

function propositions(monde, p, sortir) {
  const porte = infosPortes.get(p.porte);
  if (!porte || p.sens) return [];
  const sujet = p.nom || porte.lieu, i = invitePorte({ ...porte, lieu: sujet }, { etat: p.fixe ? 'cle' : 'ouvert', ouverte: p.ouverte });
  const o = i && i.mode !== 'auto' ? [{ ...i, faire: () => monde.actionner(p) }] : [];
  if (p.ouverte && p.y < 0) o.push({ mode: 'appui', verbe: 'Sortir', sujet: 'Quitter la visite', faire: sortir });
  return o;
}

/** Affiche l'invite. visee : résultat de porteVisee, ou {cle, options} pour un objet ; ecran : {x, y} en pixels. */
export function montrer(monde, visee, ecran, sortir, action) {
  options = visee ? visee.options || propositions(monde, visee.p, sortir) : [];
  const inv = $('invite'), s = JSON.stringify([visee && (visee.cle ?? monde.portes.indexOf(visee.p)), auDoigt, options.map((o) => [o.mode, o.verbe, o.sujet])]);
  if (s !== signature) { signature = s; lacher(); dessiner(action); }
  inv.hidden = !options.length;
  $('repere').hidden = inv.hidden;
  if (inv.hidden) return;
  const l = innerWidth, h = innerHeight, w = inv.offsetWidth, k = inv.offsetHeight;
  const x = Math.max(16, Math.min(l - 16, ecran.x)), y = Math.max(80, Math.min(h - 40, ecran.y)), bas = auDoigt ? 170 : 20;
  const px = x + 22 + w < l - 10 ? x + 22 : x - 22 - w > 10 ? x - 22 - w : Math.max(10, l - w - 10);
  $('repere').style.transform = `translate(${x.toFixed(1)}px,${y.toFixed(1)}px)`;
  inv.style.transform = `translate(${Math.round(px)}px,${Math.round(Math.max(70, Math.min(h - k - bas, y - k / 2)))}px)`;
}
export function cacher() { options = []; signature = ''; lacher(); $('invite').hidden = $('repere').hidden = true; }

function dessiner(action) {
  $('choix').replaceChildren(...options.map((o, i) => {
    const t = creer('span', { className: 'touche' }), b = creer('button', { type: 'button', className: `option ${o.mode}` }, t, creer('span', {}, creer('strong', { textContent: o.verbe }), creer('small', { textContent: o.detail || (o.mode === 'maintien' ? `${o.sujet} · maintenir` : o.sujet) })));
    t.innerHTML = o.mode === 'maintien' ? anneau + anneau : '';
    if (o.icone) t.innerHTML += icone(o.icone); else if (auDoigt) t.innerHTML += icone('doigt'); else t.append(creer('b', { textContent: 'EF'[i] }));
    b.addEventListener('pointerdown', (e) => { if (e.button === 0) appuyer(i, action); });
    b.addEventListener('click', (e) => { if (e.detail === 0) { if (o.mode === 'maintien') { o.faire(); action(); } else { appuyer(i, action); lacher(); } } }); // clavier et lecteurs d'écran
    b.addEventListener('contextmenu', (e) => e.preventDefault());
    return b;
  }));
}
export function appuyer(i, action) {
  const o = options[i], b = $('choix').children[i];
  if (!o || tient) return;
  if (o.mode === 'refus') { b.classList.remove('non'); void b.offsetWidth; b.classList.add('non'); return; }
  b.classList.add('enfonce'); tient = { b };
  if (o.mode === 'appui') { o.faire(); action(); return; }
  const debut = performance.now(), avance = (t) => {
    const part = Math.max(0, Math.min(1, (t - debut) / 1000 / DUREE_MAINTIEN)); b.style.setProperty('--part', part);
    if (part < 1) { if (tient) tient.image = requestAnimationFrame(avance); } else { lacher(); o.faire(); action(); }
  };
  tient.image = requestAnimationFrame(avance);
}
export function lacher() { if (!tient) return; cancelAnimationFrame(tient.image); tient.b.classList.remove('enfonce'); tient.b.style.removeProperty('--part'); tient = null; }
export function doigt(oui) { auDoigt = oui; }
