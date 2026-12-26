/* Page des intérieurs : choix d'un lieu, vue d'ensemble, visite à hauteur d'yeux. */
import { charger, viderCache } from './monde.js';
const THREE = window.THREE, $ = (id) => document.getElementById(id);
const YEUX = 1.62, VITESSE = 2.6, sobre = matchMedia('(prefers-reduced-motion: reduce)').matches, tactile = matchMedia('(pointer: coarse)').matches;

const rendu = new THREE.WebGLRenderer({ canvas: $('scene'), antialias: true, powerPreference: 'high-performance' });
rendu.outputEncoding = THREE.sRGBEncoding;
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .05, 400);
cam.rotation.order = 'YXZ';

/* Dehors : ciel et ville en silhouettes, vus par les fenêtres. */
const ville = (() => {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 512;
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.wrapS = THREE.RepeatWrapping;
  const o = new THREE.Mesh(new THREE.CylinderGeometry(90, 90, 110, 48, 1, true), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, depthWrite: false, toneMapped: false }));
  o.position.y = 18; o.renderOrder = -2;
  const rue = new THREE.Mesh(new THREE.CircleGeometry(90, 48), new THREE.MeshBasicMaterial({ color: '#b9bcc6' })); rue.rotation.x = -Math.PI / 2; rue.position.y = -.24;
  const g = new THREE.Group(); g.add(o, rue);
  g.peindre = (nuit) => {
    const x = c.getContext('2d'), d = x.createLinearGradient(0, 0, 0, 512); let s = 7; const al = () => (s = s * 16807 % 2147483647) / 2147483647;
    (nuit ? ['#141a3a', '#39366b', '#8a5a8c'] : ['#6fb7ee', '#a9d8f6', '#eef6f7']).forEach((k, i) => d.addColorStop([0, .5, .85][i], k)); x.fillStyle = d; x.fillRect(0, 0, 2048, 512);
    if (!nuit) for (let i = 0; i < 26; i++) { const a = al() * 2048, b = 60 + al() * 160, w = 60 + al() * 120; x.fillStyle = '#ffffffb8'; for (let k = 0; k < 5; k++) { x.beginPath(); x.ellipse(a + (k - 2) * w * .3, b - (k % 2) * w * .1, w * .28, w * .13, 0, 0, 7); x.fill(); } }
    (nuit ? ['#2c2d55', '#1f2044', '#151633'] : ['#b7cfe2', '#9bb6cf', '#7f9ab8']).forEach((k, n) => {
      for (let a = 0; a < 2048;) {
        const w = 40 + al() * 70, h = [170, 120, 74][n] + al() * 60; x.fillStyle = k; x.fillRect(a, 440 - h, w + 1, 512);
        if (al() > .6) x.fillRect(a + w * .4, 428 - h - 14, 3, 30);
        for (let i = 6; i < w - 8; i += 11) for (let j = 10; j < h - 8; j += 15) if (al() > (nuit ? .55 : .72)) { x.fillStyle = nuit ? ['#ffd98a', '#8fe3ff', '#ffb3c7'][Math.floor(al() * 3)] : '#ffffff66'; x.fillRect(a + i, 440 - h + j, 6, 8); }
        a += w + al() * 14;
      }
    });
    rue.material.color.set(nuit ? '#23243f' : '#b9bcc6'); t.needsUpdate = true;
  };
  return g;
})();
scene.add(ville);

let lieux = [], monde = null, mode = 'plan', image = 0, avant = 0, tourCharge = 0;
const vue = { angle: .5, haut: .8, zoom: 1 }, moi = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, vy: 0 };
const touches = new Set(), manche = { x: 0, y: 0 };
const demander = () => { image ||= requestAnimationFrame(dessiner); };

function mesurer() {
  const l = innerWidth, h = innerHeight;
  rendu.setPixelRatio(Math.min(tactile ? 1.75 : 2, devicePixelRatio || 1)); rendu.setSize(l, h, false);
  cam.aspect = l / h; cam.updateProjectionMatrix(); demander();
}
addEventListener('resize', mesurer);

function placerPlan() {
  const { x: L, y: H, z: P } = monde.taille, a = cam.aspect, e = vue.haut;
  cam.fov = 28;
  // place libre entre l'en-tête et la fiche du lieu
  const h = innerHeight, bas = document.querySelector('footer').offsetHeight, libre = Math.max(.3, (h - bas - 64) / h);
  const large = Math.hypot(L, P), demiH = Math.max((large * Math.sin(e) + H * Math.cos(e)) / 2 * 1.02 / libre, large / 2 / a * 1.06), d = demiH / Math.tan(cam.fov * Math.PI / 360) / vue.zoom + large * .16;
  const c = new THREE.Vector3(0, H * .3, -P / 2);
  cam.position.set(c.x + Math.sin(vue.angle) * Math.cos(e) * d, c.y + Math.sin(e) * d, c.z + Math.cos(vue.angle) * Math.cos(e) * d); cam.lookAt(c);
  cam.setViewOffset(innerWidth, innerHeight, 0, (bas - 64) / 2, innerWidth, innerHeight);
  cam.near = d / 50; cam.far = d * 6; cam.updateProjectionMatrix();
}
function placerVisite() { cam.clearViewOffset(); cam.fov = cam.aspect < 1 ? 78 : 62; cam.near = .05; cam.far = 400; cam.position.set(moi.x, moi.y + YEUX, moi.z); cam.rotation.set(moi.pitch, moi.yaw, 0); cam.updateProjectionMatrix(); }

function bouger(dt) {
  let ax = manche.x, az = manche.y;
  if (touches.has('gauche')) ax -= 1; if (touches.has('droite')) ax += 1; if (touches.has('avant')) az += 1; if (touches.has('arriere')) az -= 1;
  const n = Math.hypot(ax, az); let actif = false;
  if (n > .05) {
    const v = VITESSE * (touches.has('vite') ? 1.8 : 1) * Math.min(1, n) * dt / n, s = Math.sin(moi.yaw), c = Math.cos(moi.yaw);
    const q = monde.avancer(moi, (ax * c - az * s) * v, (-ax * s - az * c) * v); moi.x = q.x; moi.z = q.z; moi.but = q.y; actif = true;
  }
  const d = (moi.but ?? 0) - moi.y; if (Math.abs(d) > .002) { moi.y += d * Math.min(1, dt * 14); actif = true; } else moi.y = moi.but ?? 0;
  for (const p of monde.portes) if (p.ouverte !== p.but) { const e = p.but - p.ouverte; p.ouverte = Math.abs(e) < .004 || sobre ? p.but : p.ouverte + Math.sign(e) * Math.min(Math.abs(e), dt * 1.5 * (.25 + Math.min(1, Math.abs(e) * 2))); monde.poserPorte(p); actif = true; }
  return actif;
}
function dessiner(t) {
  image = 0;
  if (!monde) return;
  const dt = Math.min(.05, (t - avant) / 1000 || .016); avant = t;
  const suite = mode === 'visite' && bouger(dt);
  mode === 'visite' ? placerVisite() : placerPlan();
  rendu.render(scene, cam);
  if (suite || (mode === 'visite' && touches.size)) demander(); else avant = 0;
}

/* ---- modes */
function changer(m) {
  mode = m; document.body.dataset.mode = m;
  monde?.maquette(m === 'plan'); ville.visible = m === 'visite'; touches.clear(); manche.x = manche.y = 0;
  scene.background = m === 'plan' ? new THREE.Color(getComputedStyle(document.body).getPropertyValue('--table-plein').trim() || '#e3e6ec') : null;
  $('manche').hidden = !(m === 'visite' && tactile); $('visiter').hidden = m === 'visite'; $('sortir').hidden = m !== 'visite'; $('etagere').hidden = $('infos').hidden = m === 'visite'; $('aide').hidden = m !== 'visite';
  if (m === 'visite') { $('aide').textContent = tactile ? 'Glisse le rond pour marcher, le reste de l’écran pour regarder.' : 'Z Q S D ou flèches pour marcher, glisser pour regarder, Maj pour aller vite.'; $('sortir').focus({ preventScroll: true }); }
  demander();
}
function entrer() {
  const o = monde.fiche.ouvertures.find((q) => q.y < 0) || { x: 0 };
  Object.assign(moi, { x: o.x / 100, z: -.9, y: 0, but: 0, yaw: 0, pitch: -.04 });
  const q = monde.avancer(moi, 0, 0); moi.x = q.x; moi.z = q.z; changer('visite');
}

async function ouvrir(id, direct) {
  const l = lieux.find((x) => x.id === id) || lieux[0], tour = ++tourCharge;
  for (const b of $('etagere').children) b.setAttribute('aria-current', b.dataset.id === l.id);
  $('etagere').querySelector('[aria-current=true]')?.scrollIntoView({ block: 'nearest', inline: 'center', behavior: sobre || !monde ? 'auto' : 'smooth' });
  $('nom').textContent = l.nom; $('detail').textContent = `${l.genre}, ${l.surface} m², ${l.meubles} meubles et objets`;
  $('attente').hidden = false; $('visiter').disabled = true; $('alerte').hidden = true;
  try {
    const m = await charger(l.id, (k) => { if (tour === tourCharge) $('barre').style.transform = `scaleX(${k})`; });
    if (tour !== tourCharge) return;
    if (monde) { scene.remove(monde.racine); monde.jeter(); }
    monde = m; scene.add(m.racine); ville.peindre(m.fiche.ambiance === 'nuit'); viderCache(new Set(m.fiche.meubles.map((q) => q.m)));
    vue.angle = .5; vue.haut = .8; vue.zoom = 1; history.replaceState(null, '', `#${l.id}`); document.title = `${l.nom} · Intérieurs d’Astropolis`;
    $('visiter').disabled = false; direct ? entrer() : changer('plan');
  } catch (e) {
    if (tour === tourCharge) { $('alerte').textContent = `${l.nom} ne s’est pas chargé. Vérifie la connexion, puis choisis le lieu à nouveau.`; $('alerte').hidden = false; }
    console.error(e);
  } finally { if (tour === tourCharge) $('attente').hidden = true; }
}

/* ---- gestes */
const doigts = new Map(); let ecart = 0;
const toile = $('scene');
toile.addEventListener('pointerdown', (e) => { doigts.set(e.pointerId, [e.clientX, e.clientY]); try { toile.setPointerCapture(e.pointerId); } catch { /* pointeur déjà levé */ } });
toile.addEventListener('pointermove', (e) => {
  const p = doigts.get(e.pointerId); if (!p) return;
  const dx = e.clientX - p[0], dy = e.clientY - p[1]; doigts.set(e.pointerId, [e.clientX, e.clientY]);
  if (mode === 'visite') { const k = tactile ? .0052 : .0036; moi.yaw += dx * k; moi.pitch = Math.max(-1.3, Math.min(1.3, moi.pitch + dy * k)); }
  else if (doigts.size === 2) { const [a, b] = [...doigts.values()], l = Math.hypot(a[0] - b[0], a[1] - b[1]); if (ecart) vue.zoom = Math.max(.7, Math.min(6, vue.zoom * l / ecart)); ecart = l; }
  else { vue.angle -= dx * .006; vue.haut = Math.max(.25, Math.min(1.5, vue.haut + dy * .005)); }
  demander();
});
for (const n of ['pointerup', 'pointercancel']) toile.addEventListener(n, (e) => { doigts.delete(e.pointerId); ecart = 0; });
toile.addEventListener('wheel', (e) => { e.preventDefault(); if (mode === 'plan') { vue.zoom = Math.max(.7, Math.min(6, vue.zoom * Math.exp(-e.deltaY * .0012))); demander(); } }, { passive: false });
const CLES = { KeyW: 'avant', ArrowUp: 'avant', KeyS: 'arriere', ArrowDown: 'arriere', KeyA: 'gauche', ArrowLeft: 'gauche', KeyD: 'droite', ArrowRight: 'droite', ShiftLeft: 'vite', ShiftRight: 'vite' };
addEventListener('keydown', (e) => {
  if (mode !== 'visite') return;
  if (e.key === 'Escape') { changer('plan'); $('visiter').focus({ preventScroll: true }); return; }
  const k = CLES[e.code]; if (k && !e.ctrlKey && !e.metaKey) { touches.add(k); e.preventDefault(); demander(); }
});
addEventListener('keyup', (e) => { const k = CLES[e.code]; if (k) touches.delete(k); });
addEventListener('blur', () => touches.clear());
{
  const m = $('manche'), b = m.firstElementChild, maj = (e) => { const r = m.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } manche.x = x; manche.y = -y; b.style.transform = `translate(${x * 34}px, ${y * 34}px)`; demander(); };
  m.addEventListener('pointerdown', (e) => { m.setPointerCapture(e.pointerId); maj(e); }); m.addEventListener('pointermove', (e) => { if (m.hasPointerCapture(e.pointerId)) maj(e); });
  for (const n of ['pointerup', 'pointercancel']) m.addEventListener(n, () => { manche.x = manche.y = 0; b.style.transform = ''; });
}
$('visiter').onclick = entrer; $('sortir').onclick = () => { changer('plan'); $('visiter').focus({ preventScroll: true }); };
$('genre').onchange = remplir;

function remplir() {
  const g = $('genre').value;
  $('etagere').replaceChildren(...lieux.filter((l) => !g || l.genre === g).map((l) => {
    const b = document.createElement('button'), i = new Image(), s = document.createElement('span');
    b.dataset.id = l.id; i.src = `images/${l.id}.webp`; i.alt = ''; i.loading = 'lazy'; i.width = 148; i.height = 96; s.textContent = l.nom; b.append(i, s); b.onclick = () => ouvrir(l.id); b.setAttribute('aria-current', monde?.fiche.id === l.id); return b;
  }));
}
/* Prise de vue pour les vignettes et les contrôles : voir outils/photos_interieurs.mjs. */
window.photo = { pret: () => !!monde && $('attente').hidden, poser(x, y, z, cx, cy, cz) { changer('visite'); cancelAnimationFrame(image); image = 0; cam.clearViewOffset(); cam.fov = 66; cam.near = .05; cam.far = 400; cam.position.set(x / 100, z / 100, -y / 100); cam.lookAt(cx / 100, cz / 100, -cy / 100); cam.updateProjectionMatrix(); rendu.render(scene, cam); }, monde: () => monde, moi, vue, ouvrir, changer, rendre() { placerPlan(); rendu.render(scene, cam); } };

lieux = await (await fetch('lieux.json')).json();
const genres = [...new Set(lieux.map((l) => l.genre))];
$('genre').append(...genres.map((g) => new Option(g, g))); $('genre').hidden = genres.length < 2; $('compte').textContent = `${lieux.length} lieux`;
remplir(); mesurer(); ouvrir(location.hash.slice(1));
