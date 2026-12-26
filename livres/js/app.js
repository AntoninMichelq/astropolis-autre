/* Interface des livres : bibliothèque, lecture, sommaire, version texte. */
import { ECRANS, Livre3D, pagesDe } from './livre3d.js';

const $ = (id) => document.getElementById(id);
const memoire = { lire(c) { try { return localStorage.getItem(c); } catch { return null; } }, ecrire(c, v) { try { localStorage.setItem(c, v); } catch { /* navigation privée */ } } };
const ecranDe = (page) => Math.floor(page / 2);

let livres = [], livre = null, scene = null, enCours = false, attente = 0, aFermer = false;

const borner = (e) => Math.max(0, Math.min(ECRANS - 1, Number.isFinite(e) ? e : 0));
const marque = (l) => borner(parseInt(memoire.lire(`livre_${l.id}`), 10));

async function demarrer() {
  const r = await fetch('donnees.json');
  if (!r.ok) throw new Error(`donnees.json : ${r.status}`);
  livres = await r.json();
  scene = new Livre3D($('scene'), () => $(scene?.ouvert ? 'place-ouvert' : 'place-ferme').getBoundingClientRect());
  etagere();
  const [id, page] = location.hash.slice(1).split('/');
  const premier = livres.find((l) => l.id === id) || livres[0];
  await montrer(premier);
  if (page && premier.id === id) await ouvrir(borner(ecranDe(parseInt(page, 10))));
}

function etagere() {
  $('etagere').replaceChildren(...livres.map((l) => {
    const b = document.createElement('button'), s = document.createElement('span'), f = l.format;
    // La première de couverture est la partie droite de la jaquette.
    const h = Math.min(96, 74 * f.hauteur / f.largeur), w = h * f.largeur / f.hauteur, L = w * (2 * l.dimensions[0] + l.dimensions[2]) / l.dimensions[0];
    s.style.cssText = `width:${w}px;height:${h}px;background-image:url(pages/${l.id}/vignette.webp);background-size:${L}px ${h}px;background-position:100% 0`;
    b.append(s); b.title = l.titre; b.setAttribute('aria-label', l.titre); b.dataset.id = l.id;
    b.onclick = () => montrer(l);
    return b;
  }));
}

async function montrer(l) {
  if (enCours || scene.ouvert) return;
  livre = l;
  $('i-genre').textContent = l.genre; $('i-titre').textContent = l.titre; $('i-auteur').textContent = l.auteur; $('i-resume').textContent = l.resume;
  boutons();
  for (const b of $('etagere').children) { const ici = b.dataset.id === l.id; b.setAttribute('aria-current', ici); if (ici) b.scrollIntoView({ block: 'nearest', inline: 'center' }); }
  adresse();
  scene.tourne = [-0.42, 0];
  try {
    if (await scene.choisir(l)) alerte('');
    if (livre === l) { scene.ecran = marque(l); scene.precharger(); for (const p of pagesDe(scene.ecran)) scene.texture(l, p).catch(() => {}); }
  } catch (e) { console.error(e); if (livre === l) alerte('Ce livre n’a pas pu être chargé. Vérifiez la connexion, puis choisissez-le à nouveau.'); }
}

function boutons() {
  const e = marque(livre);
  $('ouvrir').textContent = e ? `Reprendre page ${pagesDe(e)[0]}` : 'Ouvrir';
  $('debut').hidden = !e;
}
function adresse() { history.replaceState(null, '', `#${livre.id}${scene.ouvert ? `/${pagesDe(scene.ecran)[0] || 1}` : ''}`); }
function alerte(t) { $('alerte').textContent = t; $('alerte').hidden = !t; }

/** Une seule action à la fois ; les demandes de page faites pendant une animation sont gardées. */
async function agir(f) {
  if (enCours) return false;
  enCours = true;
  try { await f(); } finally { enCours = false; }
  return true;
}

async function ouvrir(ecran) {
  if (!livre || scene.fiche !== livre) return;
  await agir(async () => {
    $('biblio').hidden = true; $('lecture').hidden = false;
    document.body.classList.add('lit');
    $('l-titre').textContent = livre.titre;
    document.documentElement.style.setProperty('--papier', livre.papier);
    document.documentElement.style.setProperty('--teinte', livre.accent);
    const p = scene.ouvrir(ecran);
    sommaire(); etat();
    $('suiv').focus({ preventScroll: true });
    await p;
  });
  suite();
}

async function fermer() {
  if (!scene.ouvert) return;
  if (enCours) { aFermer = true; return; } // demandé pendant une animation : fait dès qu'elle finit
  aFermer = false;
  montrerTexte(false); montrerListe(false); attente = 0;
  await agir(async () => {
    const p = scene.fermer();
    $('lecture').hidden = true; $('biblio').hidden = false;
    document.body.classList.remove('lit');
    boutons(); adresse();
    $('ouvrir').focus({ preventScroll: true });
    await p;
  });
}

/** Avance ou recule d'un écran, ou d'une seule page sur un écran étroit. */
async function tourner(sens) {
  if (!scene.ouvert) return;
  if (enCours) { attente = Math.max(-3, Math.min(3, attente + sens)); return; }
  if (scene.seule && $('feuille').hidden) {
    if (sens > 0 && scene.cote < 0 && pagesDe(scene.ecran)[1]) { scene.cote = 1; etat(); scene.demander(); return; }
    if (sens < 0 && scene.cote > 0 && pagesDe(scene.ecran)[0]) { scene.cote = -1; etat(); scene.demander(); return; }
  }
  await aller(scene.ecran + sens);
}

async function aller(ecran) {
  if (ecran < 0 || ecran >= ECRANS) return;
  if (ecran === scene.ecran) return;
  const vite = attente !== 0;
  await agir(async () => {
    const avance = ecran > scene.ecran;
    scene.cote = avance ? (pagesDe(ecran)[0] ? -1 : 1) : (pagesDe(ecran)[1] ? 1 : -1);
    const p = scene.aller(ecran, vite);
    etat(ecran);
    await p;
  });
  etat();
  suite();
}

function suite() {
  if (aFermer && !enCours) { fermer(); return; }
  if (!attente || enCours) return;
  const s = Math.sign(attente);
  attente -= s;
  tourner(s);
}

function etat(ecran = scene.ecran) {
  const [g, d] = pagesDe(ecran), seule = scene.seule && $('feuille').hidden;
  const page = seule ? (scene.cote < 0 ? g || d : d || g) : 0;
  const chapitre = livre.chapitres.filter((c) => c.page <= (page || d || g)).at(-1);
  $('ou').textContent = `${page || !g || !d ? `Page ${page || g || d}` : `Pages ${g} et ${d}`} sur 12${chapitre ? `, ${chapitre.titre}` : ''}`;
  $('curseur').value = ecran; $('curseur').setAttribute('aria-valuetext', $('ou').textContent);
  $('prec').disabled = ecran === 0 && !(seule && scene.cote > 0 && g);
  $('suiv').disabled = ecran === ECRANS - 1 && !(seule && scene.cote < 0 && d);
  for (const b of $('liste').children) b.setAttribute('aria-current', !!chapitre && +b.dataset.page === chapitre.page);
  memoire.ecrire(`livre_${livre.id}`, ecran === ECRANS - 1 ? 0 : ecran); // un livre fini se rouvre au début
  if (scene.ouvert) adresse();
  if (!$('feuille').hidden) ecrire(g, d);
}

function sommaire() {
  $('liste').replaceChildren(...[{ page: 1, titre: 'Page de titre' }, ...livre.chapitres].map((c) => {
    const b = document.createElement('button'), n = document.createElement('span');
    b.append(c.titre, n); n.textContent = c.page; b.dataset.page = c.page;
    b.onclick = () => { montrerListe(false); attente = 0; if (enCours) return; const e = ecranDe(c.page), cote = c.page % 2 ? 1 : -1; if (e === scene.ecran) { scene.cote = cote; etat(); scene.demander(); } else { aller(e).then(() => { scene.cote = cote; etat(); scene.demander(); }); scene.cote = cote; } };
    return b;
  }));
}
function montrerListe(oui) { $('liste').hidden = !oui; $('sommaire').setAttribute('aria-expanded', oui); if (oui) ($('liste').querySelector('[aria-current=true]') || $('liste').firstChild).focus(); }

function montrerTexte(oui) {
  $('feuille').hidden = !oui; $('texte').setAttribute('aria-pressed', oui);
  if (oui) $('feuille').focus({ preventScroll: true });
  if (scene.ouvert) etat();
}
function ecrire(g, d) {
  const cle = `${livre.id}/${g}`;
  if ($('lu').dataset.cle === cle) return;
  $('lu').dataset.cle = cle;
  $('lu').innerHTML = [g, d].filter(Boolean).map((n) => `<section><p class="num">Page ${n}</p>${livre.pages[n - 1] || `<img src="pages/${livre.id}/p${String(n).padStart(2, '0')}.webp" alt="Illustration en pleine page">`}</section>`).join('');
  $('feuille').scrollTop = 0;
}
let gros = Number(memoire.lire('livres_taille')) || 1;
function grossir(d) { gros = Math.max(0.8, Math.min(1.8, gros + d)); document.documentElement.style.setProperty('--gros', gros); memoire.ecrire('livres_taille', gros); }

// --- commandes
$('ouvrir').onclick = () => ouvrir(marque(livre));
$('debut').onclick = () => ouvrir(0);
$('fermer').onclick = fermer;
$('prec').onclick = () => tourner(-1);
$('suiv').onclick = () => tourner(1);
$('sommaire').onclick = () => montrerListe($('liste').hidden);
$('texte').onclick = () => { montrerListe(false); montrerTexte($('feuille').hidden); };
$('moins').onclick = () => grossir(-0.1);
$('plus').onclick = () => grossir(0.1);
$('curseur').onchange = (e) => { attente = 0; if (enCours) { e.target.value = scene.ecran; return; } aller(Number(e.target.value)); };
grossir(0);

addEventListener('keydown', (e) => {
  if (!scene || e.ctrlKey || e.metaKey || e.altKey) return;
  if (e.key === 'Escape' && scene.ouvert) { e.preventDefault(); if (!$('liste').hidden) { montrerListe(false); $('sommaire').focus(); } else fermer(); return; }
  if (e.target === $('curseur')) return;
  const sens = { ArrowRight: 1, PageDown: 1, ArrowLeft: -1, PageUp: -1 }[e.key];
  if (!sens) return;
  e.preventDefault();
  if (scene.ouvert) tourner(sens);
  else if (!enCours) { const l = livres[(livres.indexOf(livre) + sens + livres.length) % livres.length]; montrer(l); }
});

/* Livre fermé : glisser le fait tourner, toucher l'ouvre. Livre ouvert : glisser ou toucher une page la tourne. */
let geste = null;
$('scene').addEventListener('pointerdown', (e) => {
  if (!scene?.m || !e.isPrimary) return;
  if (!$('liste').hidden) { montrerListe(false); return; }
  geste = { x: e.clientX, y: e.clientY, px: e.clientX, py: e.clientY, loin: false };
  $('scene').setPointerCapture(e.pointerId);
});
$('scene').addEventListener('pointermove', (e) => {
  if (!e.isPrimary) return;
  if (!geste) { if (e.pointerType === 'mouse' && scene?.m) $('scene').style.cursor = scene.toucher(e.clientX, e.clientY) ? 'pointer' : scene.ouvert ? '' : 'grab'; return; }
  if (Math.hypot(e.clientX - geste.x, e.clientY - geste.y) > 10) geste.loin = true;
  if (!scene.ouvert && geste.loin) {
    scene.tourne[0] -= (e.clientX - geste.px) * 0.008;
    scene.tourne[1] = Math.max(-0.75, Math.min(0.5, scene.tourne[1] + (e.clientY - geste.py) * 0.005));
    scene.demander();
  }
  geste.px = e.clientX; geste.py = e.clientY;
});
$('scene').addEventListener('pointerup', (e) => {
  if (!geste || !e.isPrimary) return;
  const g = geste, dx = e.clientX - g.x;
  geste = null;
  if (scene.ouvert) {
    if (g.loin) { if (Math.abs(dx) > 40 && Math.abs(dx) > Math.abs(e.clientY - g.y)) tourner(dx < 0 ? 1 : -1); return; }
    if (scene.seule) { const f = $('scene').clientWidth; tourner(e.clientX < f / 3 ? -1 : 1); return; }
    const c = scene.toucher(e.clientX, e.clientY);
    if (c) tourner(c === 'droite' ? 1 : -1);
  } else if (!g.loin && scene.toucher(e.clientX, e.clientY)) ouvrir(marque(livre));
});
$('scene').addEventListener('pointercancel', () => { geste = null; });
addEventListener('resize', () => { if (scene?.ouvert) etat(); });

const pret = demarrer();
pret.catch((e) => { console.error(e); alerte(window.THREE ? 'La bibliothèque n’a pas pu s’ouvrir. Rechargez la page.' : 'La 3D n’est pas disponible sur ce navigateur.'); });
/* Pour les tests. */
window.livresTest = { pret, get scene() { return scene; }, get enCours() { return enCours; } };
