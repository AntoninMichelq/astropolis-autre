/* Page des intérieurs : choix d'un lieu, vue d'ensemble, visite à hauteur d'yeux. */
import { charger, commun } from './monde.js';
import { Image3D } from './image.js';
import { appuyer, automatique, cacher, doigt, lacher, montrer, porteVisee } from './invite.js';
const THREE = window.THREE, $ = (id) => document.getElementById(id);
const YEUX = 1.62, VITESSE = 2.6, sobre = matchMedia('(prefers-reduced-motion: reduce)').matches, tactile = matchMedia('(pointer: coarse)').matches;

const rendu = new THREE.WebGLRenderer({ canvas: $('scene'), antialias: false, powerPreference: 'high-performance' });
rendu.outputEncoding = THREE.LinearEncoding; // les tons se règlent dans image.js
const leger = tactile, vueFinale = new Image3D(rendu, commun, { leger });
const scene = new THREE.Scene(), cam = new THREE.PerspectiveCamera(62, 1, .05, 400);
cam.rotation.order = 'YXZ';

/* Dehors : ciel et ville en silhouettes, vus par les fenêtres. */
const ville = (() => {
  const c = document.createElement('canvas'); c.width = 2048; c.height = 512;
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.wrapS = THREE.RepeatWrapping;
  const o = new THREE.Mesh(new THREE.CylinderGeometry(90, 90, 110, 48, 1, true), new THREE.MeshBasicMaterial({ map: t, side: THREE.BackSide, depthWrite: false, color: new THREE.Color(1.7, 1.7, 1.7) }));
  o.position.y = 18; o.renderOrder = -2;
  const rue = new THREE.Mesh(new THREE.CircleGeometry(90, 48), new THREE.MeshBasicMaterial({ color: '#b9bcc6' })); rue.rotation.x = -Math.PI / 2; rue.position.y = -.24;
  const g = new THREE.Group();
  const cf = document.createElement('canvas'); cf.width = 2048; cf.height = 512; const tf = new THREE.CanvasTexture(cf); tf.encoding = THREE.sRGBEncoding;
  const face = new THREE.Mesh(new THREE.PlaneGeometry(64, 16), new THREE.MeshBasicMaterial({ map: tf, transparent: true, color: new THREE.Color(1.5, 1.5, 1.5) })); face.rotation.y = Math.PI; face.position.set(0, 7.8, 15); face.renderOrder = -1;
  const cs = document.createElement('canvas'); cs.width = 2048; cs.height = 512; const ts = new THREE.CanvasTexture(cs); ts.encoding = THREE.sRGBEncoding; ts.anisotropy = 4;
  const chaussee = new THREE.Mesh(new THREE.PlaneGeometry(64, 15), new THREE.MeshBasicMaterial({ map: ts, color: new THREE.Color(1.5, 1.5, 1.5) })); chaussee.rotation.x = -Math.PI / 2; chaussee.position.set(0, -.2, 7.7); chaussee.renderOrder = -1;
  g.add(o, rue, face, chaussee);
  /* Le trottoir d'en face : immeubles, vitrines, stores, arbres ; puis la chaussée. */
  const rueEnFace = (nuit) => {
    const x = cf.getContext('2d'); let s = 11, rang = 0; const al = () => (s = s * 16807 % 2147483647) / 2147483647, choix = (l) => l[Math.floor(al() * l.length)], B = 498; x.clearRect(0, 0, 2048, 512);
    const murs = nuit ? ['#4a4668', '#3d4468', '#554560', '#39506a'] : ['#e8d9c3', '#d98f73', '#c9d3d8', '#e9c98f', '#a9bfc4', '#d9b8a6'], stores = ['#e5533d', '#1f8a7a', '#f2b441', '#3a5fae', '#c94f7c'], vitre = nuit ? ['#ffd98a', '#ffcb75', '#39466e', '#2f3a60'] : ['#8fb4c9', '#7ea3bb', '#a8c8d6', '#6f95ae'];
    for (let a = 0; a < 2048;) {
      const w = 150 + al() * 130, h = 290 + al() * 170, y = B - h, mur = choix(murs), d = x.createLinearGradient(0, y, 0, B); d.addColorStop(0, mur); d.addColorStop(1, nuit ? '#2a2942' : '#b9a798'); x.fillStyle = d; x.fillRect(a, y, w, h);
      x.fillStyle = '#ffffff40'; x.fillRect(a - 3, y, w + 6, 7); x.fillStyle = '#00000022'; x.fillRect(a, y + 7, w, 5); x.fillRect(a + w - 5, y, 5, h);
      const n = Math.max(3, Math.round(w / 44)), p = w / n; for (let yy = y + 26; yy < B - 150; yy += 62) for (let i = 0; i < n; i++) { const X = a + i * p + p * .22, L = p * .56; x.fillStyle = '#f4efe6'; x.fillRect(X - 3, yy - 3, L + 6, 43); x.fillStyle = choix(vitre); x.fillRect(X, yy, L, 37); x.fillStyle = '#ffffff50'; x.beginPath(); x.moveTo(X, yy); x.lineTo(X + L * .6, yy); x.lineTo(X, yy + 22); x.fill(); x.fillStyle = '#f4efe6'; x.fillRect(X + L / 2 - 1, yy, 2, 37); if (al() > .6) { x.fillStyle = '#3c3f4a'; x.fillRect(X - 4, yy + 30, L + 8, 2); for (let k = -3; k < L + 4; k += 4) x.fillRect(X + k, yy + 30, 1.2, 13); x.fillStyle = '#5d9a52'; x.beginPath(); x.arc(X + L * .3, yy + 30, 6, 0, 7); x.arc(X + L * .7, yy + 31, 5, 0, 7); x.fill(); } }
      const c = stores[(rang++ * 3) % 5], v = x.createLinearGradient(0, B - 96, 0, B); v.addColorStop(0, nuit ? '#fff0c4' : '#ffe9c4'); v.addColorStop(1, nuit ? '#e9a85a' : '#8fa6ad'); x.fillStyle = '#33363f'; x.fillRect(a + 8, B - 128, w - 16, 128); x.fillStyle = v; x.fillRect(a + 14, B - 96, w * .62, 84); x.fillRect(a + 22 + w * .62, B - 96, w * .38 - 36, 92); x.fillStyle = c; x.fillRect(a + 8, B - 130, w - 16, 24); x.fillStyle = '#fffaf0'; x.fillRect(a + w * .3, B - 122, w * .4, 8);
      for (let i = 0; i < 9; i++) { x.fillStyle = choix(stores) + 'cc'; x.fillRect(a + 20 + al() * w * .5, B - 40 - al() * 14, 9, 26); }
      const m = Math.round((w - 16) / 12), l = (w - 16) / m; for (let i = 0; i < m; i++) { x.fillStyle = i % 2 ? '#fff7ea' : c; x.beginPath(); x.moveTo(a + 8 + i * l, B - 106); x.lineTo(a + 8 + (i + 1) * l, B - 106); x.lineTo(a + 8 + (i + 1) * l, B - 84); x.arc(a + 8 + (i + .5) * l, B - 84, l / 2, 0, Math.PI); x.fill(); }
      a += w;
    }
    for (let a = 60; a < 2048; a += 210 + al() * 60) { x.fillStyle = '#6a4a38'; x.fillRect(a - 4, B - 120, 8, 120); for (let k = 0; k < 46; k++) { const r = al() * 6.3, q = Math.sqrt(al()) * 48; x.fillStyle = nuit ? choix(['#23405a', '#2c4f60', '#1c3550']) : choix(['#6fae4e', '#5a9a48', '#8cc65c', '#4a8642']); x.beginPath(); x.arc(a + Math.cos(r) * q * 1.1, B - 158 + Math.sin(r) * q, 9 + al() * 9, 0, 7); x.fill(); } }
    x.fillStyle = nuit ? '#5a5878' : '#d3cdc2'; x.fillRect(0, B, 2048, 14);
    const f = document.createElement('canvas'); f.width = 1024; f.height = 256; f.getContext('2d').drawImage(cf, 0, 0, 1024, 256); x.clearRect(0, 0, 2048, 512); x.imageSmoothingQuality = 'high'; x.drawImage(f, 0, 0, 2048, 512); tf.needsUpdate = true;
    const y = cs.getContext('2d'); y.fillStyle = nuit ? '#33344e' : '#7d828c'; y.fillRect(0, 0, 2048, 512); // z croissant vers le haut de l'image
    for (let i = 0; i < 5000; i++) { y.fillStyle = al() > .5 ? '#ffffff0c' : '#0000000f'; y.fillRect(al() * 2048, al() * 512, 3 + al() * 9, 2); }
    for (const [a, b] of [[0, 70], [400, 512]]) { y.fillStyle = nuit ? '#5a5878' : '#d3cdc2'; y.fillRect(0, a, 2048, b - a); y.strokeStyle = '#00000022'; y.lineWidth = 2; for (let i = 0; i < 2048; i += 38) { y.beginPath(); y.moveTo(i, a); y.lineTo(i, b); y.stroke(); } for (let j = a; j < b; j += 38) { y.beginPath(); y.moveTo(0, j); y.lineTo(2048, j); y.stroke(); } y.fillStyle = '#efeae0'; y.fillRect(0, a ? a : b - 8, 2048, 8); }
    y.fillStyle = '#f4f1e8'; for (let i = 20; i < 2048; i += 130) if (Math.abs(i - 820) > 150) y.fillRect(i, 232, 70, 6); for (let i = 0; i < 9; i++) y.fillRect(728 + i * 22, 84, 13, 304);
    ts.needsUpdate = true;
  };
  g.peindre = (nuit) => {
    rueEnFace(nuit);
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
    rue.material.color.set(nuit ? '#23243f' : '#b9bcc6').convertSRGBToLinear(); const p = document.createElement('canvas'); p.width = 340; p.height = 85; p.getContext('2d').drawImage(c, 0, 0, 340, 85); x.imageSmoothingQuality = 'high'; x.drawImage(p, 0, 0, 340, 85, 0, 0, 2048, 512); // flou de distance
    t.needsUpdate = true;
  };
  return g;
})();
scene.add(ville);

let lieux = [], monde = null, mode = 'plan', image = 0, avant = 0, tourCharge = 0;
const vue = { angle: .5, haut: .8, zoom: 1 }, moi = { x: 0, y: 0, z: 0, yaw: 0, pitch: 0, vy: 0 };
const point = new THREE.Vector3(), touches = new Set(), manche = { x: 0, y: 0 };
const demander = () => { image ||= requestAnimationFrame(dessiner); };

function mesurer() {
  const l = innerWidth, h = innerHeight;
  rendu.setPixelRatio(Math.min(tactile ? 1.5 : 1.75, devicePixelRatio || 1)); rendu.setSize(l, h, false); const t = rendu.getDrawingBufferSize(new THREE.Vector2()); vueFinale.taille(t.x, t.y);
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
  for (const p of monde.portes) if (automatique(p) && !p.sens) { const pres = Math.hypot(p.centre.x - moi.x, p.centre.z - moi.z) < (p.ouverte ? 2.6 : 2); if (pres !== p.ouverte) monde.actionner(p); }
  if (monde.animerPortes(sobre ? 9 : dt)) actif = true;
  return actif;
}
const tirer = () => { if (monde) vueFinale.fin.uniforms.balance.value.fromArray(monde.fiche.balance || [1, 1, 1, 1]); vueFinale.rendre(scene, cam, mode === 'visite' ? monde.fiche.reflet : 0); };
/* ---- objet tenu en main */
let tenu = null;
const vise = new THREE.Vector3(), tour = new THREE.Quaternion(), angle = new THREE.Euler();
function prendre(objet) { tenu = { objet, maillage: monde.prendre(objet), t: 0, dos: false }; tenu.p0 = tenu.maillage.position.clone(); tenu.q0 = tenu.maillage.quaternion.clone(); scene.add(tenu.maillage); monde.auChangement = demander; demander(); }
function reposer() { if (!tenu) return; scene.remove(tenu.maillage); monde?.reposer(tenu.objet); tenu = null; demander(); }
/** Amène l'objet devant les yeux ; vrai tant qu'il bouge. */
function tenir(dt) {
  if (!tenu) return false;
  const { objet: o, maillage: m } = tenu, large = innerWidth >= 700, livre = o.sorte === 'livre'; tenu.t = Math.min(1, tenu.t + dt / (sobre ? .01 : .38)); tenu.a = (tenu.a ?? 0) + ((tenu.dos ? 1 : 0) - (tenu.a ?? 0)) * (sobre ? 1 : Math.min(1, dt * 9));
  const k = 1 - (1 - tenu.t) ** 3, d = Math.max(.34, o.demi.length() * 2.6); vise.set(large ? -.04 : 0, -o.demi.y + (large ? 0 : .05 + d * .14), -d).applyQuaternion(cam.quaternion).add(cam.position);
  angle.set(.06, (livre ? -Math.PI / 2 + .34 : -.3) + tenu.a * (livre ? 1.35 : Math.PI), 0, 'YXZ'); tour.setFromEuler(angle).premultiply(cam.quaternion); m.position.lerpVectors(tenu.p0, vise, k); m.quaternion.slerpQuaternions(tenu.q0, tour, k);
  return tenu.t < 1 || Math.abs((tenu.dos ? 1 : 0) - tenu.a) > .004;
}
function dessiner(t) {
  image = 0;
  if (!monde) return;
  const dt = Math.min(.05, (t - avant) / 1000 || .016); avant = t;
  const suite = mode === 'visite' && bouger(dt);
  mode === 'visite' ? placerVisite() : placerPlan();
  const bouge = tenir(dt);
  if (mode === 'visite') monde.suivre(cam.position);
  tirer();
  if (mode === 'visite') {
    const v = tenu ? null : porteVisee(monde, moi), b = tenu || v ? null : monde.viser(cam);
    if (tenu) montrer(monde, { cle: `tenu${tenu.objet.i}${tenu.dos}`, options: [{ mode: 'appui', verbe: 'Reposer', sujet: tenu.objet.nom, faire: reposer }, { mode: 'appui', verbe: tenu.objet.sorte === 'livre' ? 'Tourner' : 'Retourner', sujet: tenu.objet.detail, faire: () => { tenu.dos = !tenu.dos; } }] }, { x: innerWidth * (innerWidth < 700 ? .5 : .62), y: innerHeight * (innerWidth < 700 ? .72 : .62) }, sortir, demander), $('repere').hidden = true;
    else if (b) { point.copy(b.position).setY(b.position.y + b.demi.y).project(cam); montrer(monde, { cle: `${b.sorte}${b.i}`, options: [{ mode: 'appui', verbe: 'Prendre', sujet: b.nom, faire: () => prendre(b) }] }, { x: (point.x + 1) / 2 * innerWidth, y: (1 - point.y) / 2 * innerHeight }, sortir, demander); }
    else if (v) { point.copy(v.p.centre).project(cam); montrer(monde, v, { x: (point.x + 1) / 2 * innerWidth, y: (1 - point.y) / 2 * innerHeight }, sortir, demander); } else montrer(monde, null);
  }
  if (suite || bouge || (mode === 'visite' && touches.size)) demander(); else avant = 0;
}

/* ---- modes */
function changer(m) {
  if (m !== 'visite') reposer();
  mode = m; document.body.dataset.mode = m;
  monde?.maquette(m === 'plan'); ville.visible = m === 'visite'; touches.clear(); cacher(); manche.x = manche.y = 0;
  scene.background = m === 'plan' ? new THREE.Color(getComputedStyle(document.body).getPropertyValue('--table-plein').trim() || '#e3e6ec').convertSRGBToLinear() : null;
  $('manche').hidden = !(m === 'visite' && tactile); $('visiter').hidden = m === 'visite'; $('sortir').hidden = m !== 'visite'; $('etagere').hidden = $('infos').hidden = m === 'visite'; $('aide').hidden = m !== 'visite';
  if (m === 'visite') { $('aide').textContent = tactile ? 'Glisse le rond pour marcher, le reste de l’écran pour regarder.' : 'Z Q S D ou flèches pour marcher, glisser pour regarder, Maj pour aller vite, E pour agir.'; $('sortir').focus({ preventScroll: true }); }
  demander();
}
function sortir() { changer('plan'); $('visiter').focus({ preventScroll: true }); }
function entrer() {
  const o = monde.fiche.ouvertures.find((q) => q.y < 0 && !q.fixe), [x, y, , cx, cy] = monde.fiche.vues[0];
  // sans porte d'entrée (rame de métro), la visite part du premier point de vue
  Object.assign(moi, o ? { x: o.x / 100, z: -.9, yaw: 0 } : { x: x / 100, z: -y / 100, yaw: Math.atan2(x - cx, cy - y) }, { y: 0, but: 0, pitch: -.04 });
  const q = monde.avancer(moi, 0, 0); moi.x = q.x; moi.z = q.z; changer('visite');
}

async function ouvrir(id, direct) {
  const l = lieux.find((x) => x.id === id) || lieux[0], tour = ++tourCharge;
  for (const b of $('etagere').children) b.setAttribute('aria-current', b.dataset.id === l.id);
  $('etagere').querySelector('[aria-current=true]')?.scrollIntoView({ block: 'nearest', inline: 'center', behavior: sobre || !monde ? 'auto' : 'smooth' });
  $('nom').textContent = l.nom; $('detail').textContent = `${l.genre}, ${l.surface} m², ${l.livres ? `${l.livres.toLocaleString("fr")} livres à prendre en main` : l.articles ? `${l.articles.toLocaleString("fr")} articles à prendre en main` : `${l.meubles} meubles et objets`}`;
  $('attente').hidden = false; $('visiter').disabled = true; $('alerte').hidden = true;
  try {
    const m = await charger(l.id, (k) => { if (tour === tourCharge) $('barre').style.transform = `scaleX(${k})`; });
    if (tour !== tourCharge) return;
    reposer(); if (monde) { scene.remove(monde.racine); monde.jeter(); }
    monde = m; scene.add(m.racine); ville.peindre(m.fiche.ambiance === 'nuit'); ville.visible = true; m.maquette(false); scene.background = null; m.activer(rendu, scene);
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
  const i = { KeyE: 0, KeyF: 1 }[e.code]; if (i !== undefined && !e.repeat && !e.ctrlKey && !e.metaKey) { doigt(false); appuyer(i, demander); return; }
  const k = CLES[e.code]; if (k && !e.ctrlKey && !e.metaKey) { touches.add(k); e.preventDefault(); demander(); }
});
addEventListener('keyup', (e) => { if (e.code === 'KeyE' || e.code === 'KeyF') lacher(); const k = CLES[e.code]; if (k) touches.delete(k); });
addEventListener('blur', () => { touches.clear(); lacher(); });
for (const n of ['pointerup', 'pointercancel']) addEventListener(n, lacher);
addEventListener('pointerdown', (e) => { doigt(e.pointerType === 'touch'); }, true);
{
  const m = $('manche'), b = m.firstElementChild, maj = (e) => { const r = m.getBoundingClientRect(), R = r.width / 2; let x = (e.clientX - r.left - R) / R, y = (e.clientY - r.top - R) / R; const n = Math.hypot(x, y); if (n > 1) { x /= n; y /= n; } manche.x = x; manche.y = -y; b.style.transform = `translate(${x * 34}px, ${y * 34}px)`; demander(); };
  m.addEventListener('pointerdown', (e) => { m.setPointerCapture(e.pointerId); maj(e); }); m.addEventListener('pointermove', (e) => { if (m.hasPointerCapture(e.pointerId)) maj(e); });
  for (const n of ['pointerup', 'pointercancel']) m.addEventListener(n, () => { manche.x = manche.y = 0; b.style.transform = ''; });
}
$('visiter').onclick = entrer; $('sortir').onclick = sortir;
$('genre').onchange = remplir;

function remplir() {
  const g = $('genre').value;
  $('etagere').replaceChildren(...lieux.filter((l) => !g || l.genre === g).map((l) => {
    const b = document.createElement('button'), i = new Image(), s = document.createElement('span');
    b.dataset.id = l.id; i.src = `images/${l.id}.webp`; i.alt = ''; i.loading = 'lazy'; i.width = 148; i.height = 96; s.textContent = l.nom; b.append(i, s); b.onclick = () => ouvrir(l.id); b.setAttribute('aria-current', monde?.fiche.id === l.id); return b;
  }));
}
/* Prise de vue pour les vignettes et les contrôles : voir outils/photos_interieurs.mjs. */
window.photo = { prendre(i) { prendre(monde.objets[i]); tenu.t = 1; tenir(0); tirer(); }, reposer, pret: () => !!monde && $('attente').hidden, poser(x, y, z, cx, cy, cz) { changer('visite'); cancelAnimationFrame(image); image = 0; cam.clearViewOffset(); cam.fov = 66; cam.near = .05; cam.far = 400; cam.position.set(x / 100, z / 100, -y / 100); cam.lookAt(cx / 100, cz / 100, -cy / 100); cam.updateProjectionMatrix(); monde.suivre(cam.position); tirer(); }, monde: () => monde, moi, vue, ouvrir, changer, rendre() { placerPlan(); tirer(); } };

lieux = await (await fetch('lieux.json')).json();
const genres = [...new Set(lieux.map((l) => l.genre))];
$('genre').append(...genres.map((g) => new Option(g, g))); $('genre').hidden = genres.length < 2; $('compte').textContent = `${lieux.length} lieux`;
remplir(); mesurer(); ouvrir(location.hash.slice(1));
