/* La rue, le mur, la porte et une pièce simple derrière. En mètres ; z > 0 côté rue. THREE vient de ../lib/three.min.js. */
import { avancer, duree, genre, valeur, viser } from './regles.js';

const THREE = window.THREE;
const OEIL = 1.62, MUR = 0.2;
const CONTOUR = new THREE.MeshBasicMaterial({ color: '#191a24', side: THREE.BackSide });
CONTOUR.onBeforeCompile = (s) => {
  s.vertexShader = s.vertexShader.replace('#include <project_vertex>',
    '#include <project_vertex>\nvec3 nC=normalize(normalMatrix*normal);mvPosition.xyz+=nC*min(-mvPosition.z,5.)*.0011;gl_Position=projectionMatrix*mvPosition;');
};
const lineaire = (hex) => new THREE.Color(hex).convertSRGBToLinear();
const degrade = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255, 255, 255, 255, 255, 255]), 4, 1);
degrade.magFilter = degrade.minFilter = THREE.NearestFilter; degrade.needsUpdate = true;
const toon = (couleur, plus = {}) => new THREE.MeshToonMaterial({ gradientMap: degrade, color: lineaire(couleur), ...plus });

export class Rue {
  /** quand : rappels { image() après chaque rendu } */
  constructor(canvas, quand) {
    this.canvas = canvas; this.quand = quand;
    const r = this.rendu = new THREE.WebGLRenderer({ canvas, antialias: true });
    r.outputEncoding = THREE.sRGBEncoding; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFShadowMap; r.setClearColor('#bcd3e6');
    this.scene = new THREE.Scene(); this.cam = new THREE.PerspectiveCamera(50, 1, 0.05, 60); this.cam.rotation.order = 'YXZ';
    const s = this.soleil = new THREE.DirectionalLight('#fff6e6', 0.66); s.position.set(3.4, 6.4, 6); s.target.position.set(0, 1, 0); s.castShadow = true;
    s.shadow.mapSize.set(2048, 2048); s.shadow.normalBias = 0.02; s.shadow.bias = -0.0006; Object.assign(s.shadow.camera, { left: -5, right: 5, top: 5, bottom: -5, near: 1, far: 18 });
    this.lampe = new THREE.PointLight('#ffd9a0', 0, 6, 1.4);
    this.scene.add(s, s.target, new THREE.HemisphereLight('#ffffff', '#c6c4d8', 0.58), this.lampe);
    this.decor = new THREE.Group(); this.place = new THREE.Group(); this.scene.add(this.decor, this.place);
    this.lecteur = new THREE.GLTFLoader(); this.lecteur.setMeshoptDecoder(window.MeshoptDecoder); this.cache = new Map();
    this.touches = new Set(); this.manche = [0, 0]; this.pos = [0, 5]; this.lacet = 0; this.tangage = 0; this.assis = null; this.objets = [];
    this.sobre = matchMedia('(prefers-reduced-motion: reduce)'); this.ouverte = false; this.anim = null; this.bas = 0; this.avant = 0;
    new ResizeObserver(() => { this.#mesurer(); this.demander(); }).observe(canvas);
    canvas.addEventListener('webglcontextrestored', () => this.demander());
  }

  #mesurer() {
    const l = this.canvas.clientWidth, h = this.canvas.clientHeight; if (!l || !h) return;
    this.rendu.setPixelRatio(Math.min(2, devicePixelRatio || 1)); this.rendu.setSize(l, h, false);
    const utile = h - this.bas, moitie = Math.tan(25 * Math.PI / 180); // au moins 50° dans la hauteur visible, et 44° en largeur
    const v = Math.max(moitie, 0.404 * utile / l) * h / utile;
    this.cam.fov = 2 * Math.atan(Math.min(v, 1.5)) * 180 / Math.PI; this.cam.aspect = l / h; this.cam.setViewOffset(l, h, 0, this.bas / 2, l, h); this.cam.updateProjectionMatrix();
  }
  /** Hauteur du bas de l'écran cachée par le panneau. */
  reserver(bas) { this.bas = bas; this.#mesurer(); }

  lire(nom) {
    if (!this.cache.has(nom)) {
      const p = this.lecteur.loadAsync(`modeles/${nom}.glb`).then((g) => this.#preparer(g.scene)); p.catch(() => this.cache.delete(nom)); this.cache.set(nom, p);
      if (this.cache.size > 24) this.cache.delete(this.cache.keys().next().value);
    }
    return this.cache.get(nom);
  }
  #preparer(objet) {
    const L = []; objet.traverse((n) => n.isMesh && L.push(n));
    for (const n of L) {
      const o = n.material, m = new THREE.MeshToonMaterial({ gradientMap: degrade, vertexColors: !!n.geometry.attributes.color, color: o.color.clone(), side: o.side });
      if (o.emissive) { m.emissive.copy(o.emissive); m.emissiveIntensity = 0.8; }
      if (o.transparent) Object.assign(m, { transparent: true, opacity: o.opacity, depthWrite: false });
      m.userData.zone = /^zone_[123]$/.test(o.name) ? o.name[5] - 1 : null; n.material = m; n.castShadow = !m.transparent; n.receiveShadow = !m.transparent;
      if (!m.transparent) n.add(new THREE.Mesh(n.geometry, CONTOUR));
    }
    return objet;
  }
  teindre(objet, couleurs) { objet.traverse((n) => { const z = n.isMesh && n.material !== CONTOUR ? n.material.userData.zone : null; if (z !== null && z !== undefined && couleurs[z]) n.material.color.copy(lineaire(couleurs[z])); }); this.demander(); }

  async poser(porte, couleurs) {
    const tour = this.tour = (this.tour || 0) + 1, objet = await this.lire(porte.id);
    if (tour !== this.tour) return false;
    this.porte = porte; this.modele = objet; this.ouverte = false; this.anim = null; this.assis = null; this.place.clear(); this.place.add(objet); this.teindre(objet, couleurs);
    this.mobiles = porte.mobiles.filter((m) => m.cles_ouvrir).map((m) => { const n = objet.getObjectByName(m.nom); n.userData.origine ||= n.position.clone(); return { ...m, noeud: n, a: new THREE.Vector3(...m.axe) }; });
    this.#bouger('cles_ouvrir', 0); this.#construire(porte); await this.#meubler(porte, tour);
    if (tour !== this.tour) return false;
    // recul suffisant pour voir la porte entière, puis on s'approche un peu
    const h = this.canvas.clientHeight, l = this.canvas.clientWidth, t = Math.tan(this.cam.fov * Math.PI / 360), tu = t * (h - this.bas) / h, haut = Math.max(porte.hauteur + 0.35 - OEIL, OEIL), d = Math.max(haut / tu, (porte.largeur / 2 + 0.3) / (t * l / h)) + 0.5;
    this.depart = Math.min(6.6, Math.max(3, d)); this.pos = [0, this.depart]; this.lacet = this.tangage = 0; this.approche = this.sobre.matches ? 0 : 1;
    this.demander(); return true;
  }

  #construire(p) {
    this.decor.traverse((n) => n.geometry?.dispose()); this.decor.clear();
    const W = p.largeur, H = p.hauteur, mh = Math.max(H + 0.75, 3.1), piece = this.piece = p.type === 'ascenseur' ? { l: 1.7, p: 1.7, h: 2.4 } : { l: Math.max(5, W + 2.4), p: 5, h: mh };
    const mettre = (g, m, x, y, z, ombre = true) => { const o = new THREE.Mesh(g, m); o.position.set(x, y, z); o.receiveShadow = true; o.castShadow = ombre; this.decor.add(o); return o; };
    const f = new THREE.Shape([[-9, 0], [-W / 2, 0], [-W / 2, H], [W / 2, H], [W / 2, 0], [9, 0], [9, mh + 1.2], [-9, mh + 1.2]].map(([x, y]) => new THREE.Vector2(x, y)));
    mettre(new THREE.ExtrudeGeometry(f, { depth: MUR, bevelEnabled: false }), toon('#d9d3c8'), 0, 0, -MUR / 2);
    for (const s of [-1, 1]) { const l = 9 - W / 2 - 0.12; mettre(new THREE.BoxGeometry(l, 0.5, 0.05), toon('#b4aea6'), s * (W / 2 + 0.12 + l / 2), 0.25, MUR / 2 + 0.025); }
    mettre(new THREE.BoxGeometry(18, 0.12, 0.09), toon('#c5beb2'), 0, mh + 0.35, MUR / 2 + 0.045);
    mettre(new THREE.PlaneGeometry(18, 3.2), toon('#b9bcc4'), 0, -0.004, MUR / 2 + 1.6, false).rotation.x = -Math.PI / 2;
    for (let i = -6; i <= 6; i++) mettre(new THREE.PlaneGeometry(0.02, 3.2), toon('#9da0aa'), i * 1.4 + 0.7, 0, MUR / 2 + 1.6, false).rotation.x = -Math.PI / 2;
    mettre(new THREE.BoxGeometry(18, 0.12, 0.2), toon('#cfd1d6'), 0, -0.065, MUR / 2 + 3.3, false); mettre(new THREE.PlaneGeometry(18, 8), toon('#5f626c'), 0, -0.12, MUR / 2 + 7.4, false).rotation.x = -Math.PI / 2;
    // la pièce : sol, murs, plafond
    const { l, p: pr, h } = piece, z0 = -MUR / 2, asc = p.type === 'ascenseur', mur = toon(asc ? '#c3a27c' : '#efe9de'), dedans = (g, m, x, y, z, rx = 0, ry = 0) => { const o = mettre(g, m, x, y, z, false); o.rotation.set(rx, ry, 0); return o; };
    dedans(new THREE.PlaneGeometry(l, pr), toon(asc ? '#4a4d57' : '#c79a6b'), 0, 0, z0 - pr / 2, -Math.PI / 2); if (!asc) for (let i = 1; i < l / 0.3; i++) dedans(new THREE.PlaneGeometry(0.012, pr), toon('#a87d52'), -l / 2 + i * 0.3, 0.002, z0 - pr / 2, -Math.PI / 2);
    dedans(new THREE.PlaneGeometry(l, h), mur, 0, h / 2, z0 - pr); dedans(new THREE.PlaneGeometry(pr, h), mur, -l / 2, h / 2, z0 - pr / 2, 0, Math.PI / 2); dedans(new THREE.PlaneGeometry(pr, h), mur, l / 2, h / 2, z0 - pr / 2, 0, -Math.PI / 2); dedans(new THREE.PlaneGeometry(l, pr), toon('#f7f4ee'), 0, h, z0 - pr / 2, Math.PI / 2);
    if (!asc) { dedans(new THREE.BoxGeometry(l, 0.12, 0.03), toon('#ffffff'), 0, 0.06, z0 - pr + 0.015); for (const s of [-1, 1]) dedans(new THREE.BoxGeometry(0.03, 0.12, pr), toon('#ffffff'), s * (l / 2 - 0.015), 0.06, z0 - pr / 2); }
  }

  /** Quelques meubles du catalogue, pour montrer la même interface sur autre chose qu'une porte. */
  async #meubler(p, tour) {
    this.objets = []; this.lampe.intensity = 0; this.allumee = false; if (p.type === 'ascenseur') return;
    const fond = -MUR / 2 - this.piece.p, X = this.piece.l / 2, biblio = /bibliotheque|librairie|universite/.test(p.id);
    const L = [['tapis', 0, fond + 2.2, 0], ['fauteuil', -1.05, fond + 1.7, 0.7], ['table', 0.35, fond + 1.75, 0], ['lampadaire', -X + 0.5, fond + 0.5, 0], ...(biblio ? [-1.63, 0, 1.63].map((x) => ['etagere', x, fond + 0.18, 0]) : [])];
    const lus = await Promise.allSettled(L.map(([n]) => this.lire(n))); if (tour !== this.tour) return;
    const pose = {}; lus.forEach((r, i) => { if (r.status !== 'fulfilled') return; const [n, x, z, a] = L[i], o = n === 'etagere' ? r.value.clone() : r.value; o.position.set(x, 0, z); o.rotation.y = a; o.traverse((q) => { q.castShadow = false; }); this.place.add(o); pose[n] = [x, z]; });
    if (pose.fauteuil) this.objets.push({ id: 'fauteuil', point: new THREE.Vector3(pose.fauteuil[0], 0.75, pose.fauteuil[1]), portee: 2.3 });
    if (pose.lampadaire) { this.objets.push({ id: 'lampe', point: new THREE.Vector3(pose.lampadaire[0], 1.35, pose.lampadaire[1]), portee: 2.3 }); this.lampe.position.set(pose.lampadaire[0] + 0.1, 1.5, pose.lampadaire[1] + 0.4); }
    if (pose.table) { const g = new THREE.Group(), y = new THREE.Box3().setFromObject(this.place.children.at(L.findIndex(([n]) => n === 'table') + 1)).max.y; for (const [m, a, b, c, h] of [['#b5443c', 0.17, 0.008, 0.24, 0.004], ['#f6f1e4', 0.16, 0.026, 0.23, 0.021], ['#b5443c', 0.17, 0.008, 0.24, 0.038]]) { const o = new THREE.Mesh(new THREE.BoxGeometry(a, b, c), toon(m)); o.position.y = h; g.add(o); } g.position.set(pose.table[0], y, pose.table[1]); g.rotation.y = 0.4; this.place.add(g); this.livre = g; this.objets.push({ id: 'livre', point: new THREE.Vector3(pose.table[0], y + 0.1, pose.table[1]), portee: 2.3 }); }
  }

  #bouger(sens, t) {
    for (const m of this.mobiles) { const v = valeur(m[sens], t, m.courbe), n = m.noeud; if (m.type === 'rotation') n.quaternion.setFromAxisAngle(m.a, v * Math.PI / 180); else n.position.copy(n.userData.origine).addScaledVector(m.a, v); }
  }
  actionner() {
    if (this.anim) return; const sens = this.ouverte ? 'cles_fermer' : 'cles_ouvrir';
    if (this.ouverte && Math.abs(this.pos[1]) < 0.5) return; // jamais sur le personnage
    this.anim = { sens, t: 0, d: this.sobre.matches ? 0.001 : duree(this.porte, sens) }; if (this.ouverte) this.ouverte = false; this.demander();
  }
  allumer() { this.allumee = !this.allumee; this.lampe.intensity = this.allumee ? 0.9 : 0; this.demander(); }
  prendre() { if (this.livre) this.livre.visible = false; this.objets = this.objets.filter((o) => o.id !== 'livre'); this.demander(); }
  asseoir() {
    if (this.assis) { [this.pos, this.lacet] = [this.assis.pos, this.assis.lacet]; this.assis = null; } else { const q = this.objets.find((o) => o.id === 'fauteuil').point; this.assis = { pos: this.pos, lacet: this.lacet }; this.pos = [q.x, q.z]; this.lacet = 0.7 + Math.PI; this.tangage = 0; }
    this.demander();
  }
  tourner(dx, dy) { this.lacet += dx * 0.0042; this.tangage = Math.max(-0.7, Math.min(0.7, this.tangage + dy * 0.0036)); this.demander(); }

  /** Cible visée : porte ou objet, avec sa position à l'écran. */
  cible() {
    if (!this.porte) return null;
    const dedans = this.pos[1] < 0, p = this.porte.interagir, C = [];
    if (Math.abs(this.pos[1]) > 0.45 && !this.assis) C.push({ id: 'porte', point: new THREE.Vector3(p[0], p[1], dedans ? -Math.abs(p[2]) : p[2]), portee: dedans ? 2.6 : this.depart - 0.35 });
    if (this.assis) C.push({ id: 'fauteuil', point: null, portee: 9 }); else if (dedans) C.push(...this.objets);
    const avant = new THREE.Vector3(), v = new THREE.Vector3(); this.cam.getWorldDirection(avant);
    const D = C.map((c) => { if (!c.point) return { ...c, distance: 0, ecart: 0, x: 0.5, y: 0.6 }; v.copy(c.point).sub(this.cam.position); const distance = Math.hypot(v.x, v.z), ecart = avant.angleTo(v); v.copy(c.point).project(this.cam); return { ...c, distance, ecart, x: (v.x + 1) / 2, y: (1 - v.y) / 2, devant: v.z < 1 }; });
    const c = viser(D); if (c) return { ...c, pres: true };
    const loin = D.find((q) => q.id === 'porte' && q.devant && q.ecart < 0.7 && !dedans); return loin ? { ...loin, pres: false } : null;
  }

  demander() { if (!this.boucle) { this.avant = performance.now(); this.boucle = requestAnimationFrame((t) => this.#image(t)); } }
  #image(t) {
    const passe = Math.max(0, (t - this.avant) / 1000), dt = Math.min(0.05, passe); // un pas court pour la marche, le vrai temps pour la porte
    this.avant = t; this.boucle = 0; let encore = false;
    if (!this.porte) return;
    if (this.approche > 0) { this.approche = Math.max(0, this.approche - dt * 1.6); this.pos[1] = this.depart - 0.4 * (1 - this.approche ** 2); encore = true; } else if (this.sobre.matches && this.pos[1] === this.depart) this.pos[1] = this.depart - 0.4;
    const k = (...c) => (c.some((x) => this.touches.has(x)) ? 1 : 0), av = k('KeyW', 'ArrowUp') - k('KeyS', 'ArrowDown') - this.manche[1], co = k('KeyD') - k('KeyA') + this.manche[0], ro = k('ArrowLeft') - k('ArrowRight');
    if (ro) { this.lacet += ro * dt * 1.7; encore = true; }
    if ((av || co) && !this.assis) {
      this.approche = 0; const n = Math.max(1, Math.hypot(av, co)), v = 2.3 * dt / n, s = Math.sin(this.lacet), c = Math.cos(this.lacet);
      this.pos = avancer(this.pos, [(co * c - av * s) * v, (-av * c - co * s) * v], { passage: this.porte.passage[0] / 100, ouverte: this.ouverte, piece: this.piece }); encore = true;
    }
    if (this.anim) {
      const a = this.anim; a.t = Math.min(a.d, a.t + Math.min(0.25, passe)); this.#bouger(a.sens, this.sobre.matches ? 99 : a.t); encore = true;
      if (a.t >= a.d) { this.ouverte = a.sens === 'cles_ouvrir'; this.anim = null; }
    }
    if (genre(this.porte) === 'automatique' && !this.anim && this.auto) { const pres = Math.abs(this.pos[1]) < 2.4; if (pres !== this.ouverte) { this.actionner(); encore = true; } }
    this.cam.position.set(this.pos[0], this.assis ? 1.15 : OEIL, this.pos[1]); this.cam.rotation.set(this.tangage, this.lacet, 0); this.cam.updateMatrixWorld();
    this.rendu.render(this.scene, this.cam); this.quand.image();
    if (encore) this.demander();
  }
}
