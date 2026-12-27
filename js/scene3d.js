/* Visionneuse 3D : montre une pièce seule, portée, ou une tenue entière. THREE vient de lib/three.min.js. */
import { assembler } from './fiches.js';

const THREE = window.THREE;

const CONTOUR = new THREE.MeshBasicMaterial({ color: '#191a24', side: THREE.BackSide });
CONTOUR.toneMapped = false;
CONTOUR.onBeforeCompile = (s) => {
  s.vertexShader = s.vertexShader.replace('#include <project_vertex>',
    '#include <project_vertex>\nvec3 nC=normalize(normalMatrix*normal);mvPosition.xyz+=nC*(-mvPosition.z)*.0009;gl_Position=projectionMatrix*mvPosition;');
};
const lineaire = (hex) => new THREE.Color(hex).convertSRGBToLinear();

function degrade() {
  const t = new THREE.DataTexture(new Uint8Array([0, 0, 0, 255, 0, 0, 0, 255, 255, 255, 255, 255, 255, 255, 255, 255]), 4, 1);
  t.magFilter = t.minFilter = THREE.NearestFilter;
  t.needsUpdate = true;
  return t;
}

/** Studio clair, reflété par les matières réalistes (produits, aliments). */
function studio(rendu) {
  const s = new THREE.Scene(), boite = new THREE.BoxGeometry();
  const poser = (force, [x, y, z], [l, h, p], side = THREE.FrontSide) => {
    const m = new THREE.Mesh(boite, new THREE.MeshBasicMaterial({ color: new THREE.Color(force, force, force), side }));
    m.position.set(x, y, z); m.scale.set(l, h, p); s.add(m);
  };
  poser(0.55, [0, 0, 0], [10, 6, 10], THREE.BackSide);
  poser(6, [0, 2.9, 0], [5, 0.1, 3]);
  poser(3, [-4.9, 0.5, 1], [0.1, 3, 3]);
  poser(3, [4.9, 0.5, -1], [0.1, 3, 2]);
  const g = new THREE.PMREMGenerator(rendu), t = g.fromScene(s, 0.03).texture;
  g.dispose(); boite.dispose();
  return t;
}

/** Boîte d'un objet. Un modèle à squelette est mesuré dans sa pose, sur une partie de ses sommets. */
function boiteDe(objet, boite = new THREE.Box3()) {
  const p = new THREE.Vector3();
  let peau = false;
  objet.traverse((n) => {
    if (!n.isSkinnedMesh) return;
    peau = true;
    n.skeleton.update();
    const { position } = n.geometry.attributes, pas = Math.max(1, Math.floor(position.count / 3000));
    for (let i = 0; i < position.count; i += pas) boite.expandByPoint(n.boneTransform(i, p.fromBufferAttribute(position, i)).applyMatrix4(n.matrixWorld));
  });
  return peau ? boite : boite.expandByObject(objet);
}

/** zone_1 à zone_3 : matières que les teintes d'un coloris colorent. */
const zoneDe = (nom) => (/^zone_[123]$/.test(nom) ? nom[5] - 1 : null);

export class Scene3D {
  constructor(canvas) {
    this.canvas = canvas;
    this.rendu = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true, powerPreference: 'low-power' });
    this.rendu.setClearColor(0, 0);
    this.rendu.outputEncoding = THREE.sRGBEncoding;
    this.rendu.toneMapping = THREE.ACESFilmicToneMapping; // seulement pour les matières réalistes, les autres ont toneMapped à false
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(20, 1, 0.05, 40);
    this.monde = new THREE.Group();
    this.jour = new THREE.DirectionalLight('#fff8ee', 0.62);
    this.scene.add(this.monde, new THREE.AmbientLight('#cfd2f2', 0.56), this.jour, this.jour.target);
    this.degrade = degrade();
    this.cache = new Map();
    this.paquets = new Map();
    this.adresses = new Map(); // modèle vers paquet
    this.lecteur = new THREE.GLTFLoader();
    this.lecteur.setMeshoptDecoder(window.MeshoptDecoder);
    this.tour = 0;
    this.depart = [-0.35, 0.05];
    [this.angle, this.hauteur] = this.depart; this.zoom = 1;
    this.centre = new THREE.Vector3(0, 0.9, 0); this.taille = new THREE.Vector3(0.6, 1.8, 0.4);
    this.#gestes();
    new ResizeObserver(() => this.#mesurer()).observe(canvas.parentElement);
  }

  /** pieces : [{modele, couleurs, textures, asset}] ; textures : { matière: nom d'une image du même paquet } ; seul : cache le corps et cadre la pièce ; objet : meuble ou bâtiment, le corps se tient à côté.
      Renvoie le nombre d'échecs, ou null si dépassé. */
  async montrer({ sexe, pieces, seul = false, objet: aCote = false, garderVue = false }) {
    const tour = ++this.tour;
    const noms = [...(seul ? [] : [`corps_${sexe}`]), ...pieces.map((p) => p.modele)];
    for (const p of pieces) this.adresses.set(p.modele, p.asset.paquet);
    const images = Promise.allSettled(pieces.map((p) => this.#images(p.modele, p.textures)));
    const lus = await Promise.allSettled(noms.map((n, i) => this.#lire(n, pieces[i - noms.length + pieces.length]?.asset)));
    const etiquettes = await images;
    if (tour !== this.tour) return null;
    this.monde.clear();
    const debut = noms.length - pieces.length;
    const chargees = pieces.filter((_, i) => lus[debut + i].status === 'fulfilled').map((p) => p.asset);
    const { visibles, cles, cache } = assembler(chargees);
    lus.forEach((r, i) => {
      if (r.status !== 'fulfilled') return;
      const objet = r.value;
      objet.userData.nom = noms[i];
      objet.position.set(0, 0, 0);
      this.monde.add(objet);
      const piece = pieces[i - debut];
      objet.visible = !piece || visibles.includes(piece.asset);
      if (piece) this.#teindre(objet, piece.couleurs, cles);
      if (piece?.asset.reel) this.#habiller(objet, etiquettes[i - debut].value);
      else objet.traverse((n) => { if (/^(tete|corps_)/.test(n.name)) n.visible = !cache.has(n.name); });
    });
    if (aCote) this.#mettreACote(seul ? null : this.monde.children[0], chargees);
    this.depart = aCote ? [-0.6, 0.3] : [-0.35, 0.05];
    this.#cadrer();
    if (!garderVue) { [this.angle, this.hauteur] = this.depart; this.zoom = 1; }
    this.#menage();
    this.demander();
    return [...lus, ...etiquettes].filter((r) => r.status !== 'fulfilled').length;
  }

  /** Ouvre ou ferme les pièces mobiles de l'objet affiché. mobiles : [{nom, type, axe, min, max, libre, ouvrir}] ; libre tourne sans fin, ouvrir: false reste en place. */
  animer(modele, mobiles, ouvert, direct = false) {
    const objet = this.monde.children.find((x) => x.userData.nom === modele);
    cancelAnimationFrame(this.mouvement);
    if (!objet) return;
    const pieces = mobiles.map((m) => ({ ...m, noeud: objet.getObjectByName(m.nom), vers: new THREE.Vector3(...m.axe) })).filter((m) => m.noeud && m.ouvrir !== false);
    const sobre = matchMedia('(prefers-reduced-motion: reduce)').matches;
    for (const { noeud: n } of pieces) n.userData.repos ||= { position: n.position.clone(), quaternion: n.quaternion.clone() };
    const de = objet.userData.ouverture || 0, a = ouvert ? 1 : 0, debut = performance.now();
    const poser = (part, tours = 0) => {
      for (const m of pieces) {
        const { position, quaternion } = m.noeud.userData.repos;
        const but = m.libre ? tours : (Math.abs(m.min || 0) > Math.abs(m.max || 0) ? m.min : m.max || 0) * part;
        if (m.type === 'translation') m.noeud.position.copy(position).addScaledVector(m.vers, but);
        else m.noeud.quaternion.setFromAxisAngle(m.vers, but * Math.PI / 180).multiply(quaternion);
      }
    };
    // Le cadrage suit : une porte ouverte prend plus de place.
    const avant = [this.centre, this.taille];
    poser(a); this.#cadrer();
    const apres = [this.centre, this.taille];
    const image = (t) => {
      if (!this.monde.children.includes(objet)) return;
      const k = sobre || direct ? 1 : Math.min(1, Math.max(0, t - debut) / 700), doux = k * k * (3 - 2 * k);
      objet.userData.ouverture = de + (a - de) * doux;
      poser(objet.userData.ouverture, ouvert && !sobre ? (t - debut) * 0.12 : 0);
      [this.centre, this.taille] = avant.map((v, i) => v.clone().lerp(apres[i], doux));
      this.demander();
      if (k < 1 || ouvert && !sobre && pieces.some((m) => m.libre)) this.mouvement = requestAnimationFrame(image);
    };
    image(debut);
  }

  /** Change les couleurs sans recharger. */
  recolorer(modele, couleurs) {
    const o = this.monde.children.find((x) => x.userData.nom === modele);
    if (o) { this.#teindre(o, couleurs); this.demander(); }
  }

  /** Vignette carrée d'une pièce seule, fond transparent. */
  photo(modele, cote = 160) {
    const objet = this.monde.children.find((x) => x.userData.nom === modele);
    if (!objet) return null;
    const vue = [this.angle, this.hauteur, this.zoom, this.centre, this.taille];
    const visibles = this.monde.children.map((o) => [o, o.visible]);
    for (const o of this.monde.children) o.visible = o === objet;
    [this.angle, this.hauteur] = this.depart; this.zoom = 1;
    this.#cadrer();
    this.rendu.setPixelRatio(1);
    this.rendu.setSize(cote * 2, cote * 2, false);
    this.#placer(1);
    this.rendu.render(this.scene, this.cam);
    const c = document.createElement('canvas');
    c.width = c.height = cote;
    c.getContext('2d').drawImage(this.canvas, 0, 0, cote, cote);
    for (const [o, v] of visibles) o.visible = v;
    [this.angle, this.hauteur, this.zoom, this.centre, this.taille] = vue;
    this.#mesurer();
    return c.toDataURL('image/webp', 0.8);
  }

  tourner(a) { this.angle += a; this.demander(); }
  demander() { this.image ||= requestAnimationFrame(() => this.#dessiner()); }

  /** Paquet : longueur de la table sur 4 octets, table { nom: [début, longueur] }, puis les GLB. Voir outils/modeles.mjs. */
  async #octets(nom) {
    const id = this.adresses.get(nom) || 'corps';
    if (!this.paquets.has(id)) {
      const p = fetch(`modeles/${id}.bin`).then((r) => {
        if (!r.ok) throw new Error(`${id} : ${r.status}`);
        return new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer();
      });
      p.catch(() => this.paquets.delete(id));
      this.paquets.set(id, p);
      if (this.paquets.size > 8) this.paquets.delete(this.paquets.keys().next().value);
    }
    const tout = await this.paquets.get(id);
    const n = new DataView(tout).getUint32(0, true);
    const place = JSON.parse(new TextDecoder().decode(new Uint8Array(tout, 4, n)))[nom];
    if (!place) throw new Error(`${nom} absent de ${id}`);
    return tout.slice(4 + n + place[0], 4 + n + place[0] + place[1]);
  }

  /** Images d'une version, par matière ; deux matières peuvent partager la même. */
  async #images(modele, textures = {}) {
    const lues = new Map();
    return Object.fromEntries(await Promise.all(Object.entries(textures).map(async ([matiere, nom]) => {
      if (!lues.has(nom)) lues.set(nom, this.#etiquette(modele, nom));
      return [matiere, await lues.get(nom)];
    })));
  }

  /** Image rangée dans le paquet du modèle, sous le nom « modèle/image ». */
  async #etiquette(modele, nom) {
    this.adresses.set(nom, this.adresses.get(modele));
    const image = await createImageBitmap(new Blob([await this.#octets(nom)], { type: 'image/webp' }));
    const t = new THREE.CanvasTexture(image);
    t.flipY = false; t.encoding = THREE.sRGBEncoding; t.anisotropy = 4;
    t.wrapS = t.wrapT = THREE.RepeatWrapping;
    return t;
  }

  /** Pose les images d'une version ; sans image, une matière reprend celle du modèle. */
  #habiller(objet, images = {}) {
    objet.traverse((n) => {
      if (!n.isMesh) return;
      const m = n.material, map = images[m.name] || m.userData.origine;
      if (m.map === map) return;
      if (m.map !== m.userData.origine) m.map?.dispose();
      m.map = map;
      m.needsUpdate = true;
    });
  }

  /** Joue une animation du modèle affiché, en fondu depuis la précédente. */
  jouer(modele, nom) {
    const objet = this.monde.children.find((x) => x.userData.nom === modele);
    cancelAnimationFrame(this.mouvement);
    const clip = objet && THREE.AnimationClip.findByName(objet.userData.clips || [], nom);
    if (!clip) return;
    const { mixer } = objet.userData, avant = objet.userData.action, action = mixer.clipAction(clip);
    if (avant !== action) {
      action.reset().play();
      action.crossFadeFrom(avant, 0.25);
      objet.userData.action = action;
    }
    if (matchMedia('(prefers-reduced-motion: reduce)').matches) { if (avant !== action) avant.stop(); mixer.update(0); this.demander(); return; }
    let t0 = performance.now();
    const image = (t) => {
      if (!this.monde.children.includes(objet) || !this.canvas.offsetParent) return;
      mixer.update(Math.min(0.1, Math.max(0, t - t0) / 1000)); t0 = t;
      this.#dessiner();
      this.mouvement = requestAnimationFrame(image);
    };
    this.mouvement = requestAnimationFrame(image);
  }

  #lire(nom, asset) {
    let p = this.cache.get(nom);
    if (p) { this.cache.delete(nom); this.cache.set(nom, p); return p; }
    p = this.#octets(nom)
      .then((b) => new Promise((ok, ko) => this.lecteur.parse(b, '', ok, ko)))
      .then((g) => (asset?.reel ? this.#soigner(g, asset.animations?.[0]) : this.#preparer(g.scene)));
    p.catch(() => this.cache.delete(nom));
    this.cache.set(nom, p);
    return p;
  }

  /** Modèle réaliste : il garde ses matières et ses textures, sans contour, avec un studio qui se reflète dessus. */
  #soigner({ scene: objet, animations }, depart) {
    objet.userData.clips = animations;
    const clip = THREE.AnimationClip.findByName(animations, depart);
    if (clip) { // la pose du squelette, ailes ouvertes par exemple, ne doit servir ni à montrer ni à mesurer
      const mixer = objet.userData.mixer = new THREE.AnimationMixer(objet);
      objet.userData.action = mixer.clipAction(clip).play();
      mixer.update(0);
    }
    this.studio ||= studio(this.rendu);
    objet.traverse((n) => {
      if (!n.isMesh) return;
      const m = n.material;
      n.frustumCulled = false;
      m.envMap = this.studio; m.envMapIntensity = 0.55;
      if (m.transparent) m.depthWrite = false;
      if (m.map) m.map.anisotropy = 4;
      m.userData.origine = m.map; m.userData.zone = zoneDe(m.name);
    });
    return objet;
  }

  #preparer(objet) {
    const maillages = [];
    objet.traverse((n) => { if (n.isMesh) maillages.push(n); });
    for (const n of maillages) {
      const nom = n.material.name;
      n.frustumCulled = false;
      const m = new THREE.MeshToonMaterial({ gradientMap: this.degrade, vertexColors: !!n.geometry.attributes.color, side: n.material.side, color: n.material.color.clone(), toneMapped: false });
      if (n.material.emissive) { m.emissive.copy(n.material.emissive); m.emissiveIntensity = n.material.emissiveIntensity; }
      if (n.material.transparent) { m.transparent = true; m.opacity = n.material.opacity; m.depthWrite = false; }
      m.userData.zone = nom === 'doublure' ? nom : zoneDe(nom);
      n.material = m;
      if (nom === 'encre' || m.transparent) continue;
      const c = new THREE.Mesh(n.geometry, CONTOUR);
      c.frustumCulled = false;
      c.morphTargetInfluences = n.morphTargetInfluences;
      c.morphTargetDictionary = n.morphTargetDictionary;
      n.add(c);
    }
    return objet;
  }

  #teindre(objet, couleurs, cles) {
    objet.traverse((n) => {
      if (!n.isMesh || n.material === CONTOUR) return;
      if (cles && n.morphTargetDictionary) {
        for (const [k, i] of Object.entries(n.morphTargetDictionary)) n.morphTargetInfluences[i] = cles[k] || 0;
      }
      const z = n.material.userData.zone;
      if (z === 'doublure') n.material.color.copy(lineaire(couleurs[0]).multiplyScalar(0.62));
      else if (z !== null && couleurs[z]) n.material.color.copy(lineaire(couleurs[z]));
    });
  }

  /** Place un personnage à gauche de l'objet pour donner l'échelle, l'objet étant à sa hauteur de pose. */
  #mettreACote(corps, assets) {
    const objet = this.monde.children.at(-1);
    if (!corps || !assets.length || objet === corps) return;
    this.monde.updateMatrixWorld(true);
    const boite = boiteDe(objet), haut = boite.max.y - boite.min.y;
    objet.position.y = { plafond: Math.max(0, 2.5 - haut) - boite.min.y, mur: Math.max(0, 1.5 - haut / 2) - boite.min.y, table: 0.75, tablette: 1.1 }[assets[0].pose] || 0;
    corps.position.x = boite.min.x - 0.5;
  }

  #cadrer() {
    const boite = new THREE.Box3();
    this.monde.updateMatrixWorld(true);
    for (const o of this.monde.children) if (o.visible) boiteDe(o, boite);
    if (boite.isEmpty()) return;
    this.centre = boite.getCenter(new THREE.Vector3());
    this.taille = boite.getSize(new THREE.Vector3());
  }

  #menage() {
    const utiles = new Set(this.monde.children.map((o) => o.userData.nom));
    for (const [nom, p] of this.cache) {
      if (this.cache.size <= 24) break;
      if (utiles.has(nom)) continue;
      this.cache.delete(nom);
      p.then((o) => o.traverse((n) => { if (n.isMesh && n.material !== CONTOUR) { n.geometry.dispose(); for (const c of ['map', 'normalMap', 'roughnessMap', 'metalnessMap', 'aoMap']) n.material[c]?.dispose(); n.material.dispose(); } }), () => {});
    }
  }

  #mesurer() {
    const { clientWidth: l, clientHeight: h } = this.canvas.parentElement;
    if (!l || !h) return;
    this.rendu.setPixelRatio(Math.min(2, devicePixelRatio || 1));
    this.rendu.setSize(l, h, false);
    this.largeur = l;
    this.aspect = l / h;
    this.#dessiner();
  }

  #placer(aspect) {
    const { x, y, z } = this.taille;
    const large = Math.hypot(x, z);
    const h = Math.max(y, large / aspect) * 1.14 / this.zoom;
    const d = h / 2 / Math.tan(this.cam.fov * Math.PI / 360) + large / 2;
    const a = this.angle, e = this.hauteur, c = this.centre;
    this.cam.aspect = aspect;
    this.cam.near = d / 100; this.cam.far = d * 10; // d'une tasse à un immeuble
    this.cam.position.set(c.x + Math.sin(a) * Math.cos(e) * d, c.y + Math.sin(e) * d, c.z + Math.cos(a) * Math.cos(e) * d);
    this.cam.lookAt(c);
    this.cam.updateProjectionMatrix();
    this.jour.position.set(c.x + Math.sin(a - 0.55) * 3, c.y + 2.6, c.z + Math.cos(a - 0.55) * 3);
    this.jour.target.position.copy(c);
  }

  #dessiner() {
    cancelAnimationFrame(this.image);
    this.image = 0;
    if (!this.aspect) return;
    this.#placer(this.aspect);
    this.rendu.render(this.scene, this.cam);
  }

  /* Un doigt tourne, deux doigts ou la molette zooment, les flèches tournent. */
  #gestes() {
    const c = this.canvas, doigts = new Map();
    let ecart = 0;
    const borner = (z) => Math.max(0.7, Math.min(5, z));
    const fin = (e) => { doigts.delete(e.pointerId); ecart = 0; };
    c.addEventListener('pointerdown', (e) => { doigts.set(e.pointerId, [e.clientX, e.clientY]); try { c.setPointerCapture(e.pointerId); } catch { /* pointeur déjà levé */ } });
    c.addEventListener('pointermove', (e) => {
      const p = doigts.get(e.pointerId);
      if (!p) return;
      const dx = e.clientX - p[0], dy = e.clientY - p[1];
      doigts.set(e.pointerId, [e.clientX, e.clientY]);
      if (doigts.size === 2) {
        const [a, b] = [...doigts.values()], l = Math.hypot(a[0] - b[0], a[1] - b[1]);
        if (ecart) this.zoom = borner(this.zoom * l / ecart);
        ecart = l;
      } else {
        this.angle -= dx / Math.min(this.largeur, 520) * 4;
        this.hauteur = Math.max(-0.5, Math.min(1.2, this.hauteur + dy * 0.004));
      }
      this.demander();
    });
    c.addEventListener('pointerup', fin);
    c.addEventListener('pointercancel', fin);
    c.addEventListener('wheel', (e) => { e.preventDefault(); this.zoom = borner(this.zoom * Math.exp(-e.deltaY * 0.0012)); this.demander(); }, { passive: false });
    c.addEventListener('keydown', (e) => {
      const a = { ArrowLeft: 0.25, ArrowRight: -0.25 }[e.key];
      if (a) { this.tourner(a); e.preventDefault(); e.stopPropagation(); }
    });
  }
}
