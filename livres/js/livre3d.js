/* Le livre en 3D : chargement, animations mélangées selon l'avancement, cadrage. THREE vient de ../lib/three.min.js.
   Un livre a 12 pages, donc 7 écrans : [garde, 1], [2, 3] … [12, garde]. */
const THREE = window.THREE;

export const ECRANS = 7;
export const pagesDe = (ecran) => [ecran * 2, ecran === ECRANS - 1 ? 0 : ecran * 2 + 1]; // 0 = garde
const lisse = (k) => k * k * (3 - 2 * k);
const RUBAN = 1.9; // ce qui dépasse sous le livre
const DUREE_RAPIDE = 0.55;

export class Livre3D {
  /** place : renvoie le rectangle de l'écran où montrer le livre. */
  constructor(canvas, place) {
    this.canvas = canvas; this.place = place;
    const r = this.rendu = new THREE.WebGLRenderer({ canvas, alpha: true, antialias: true });
    r.outputEncoding = THREE.sRGBEncoding;
    r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap;
    this.scene = new THREE.Scene();
    this.cam = new THREE.PerspectiveCamera(20, 1, 5, 600);
    this.table = new THREE.Mesh(new THREE.PlaneGeometry(400, 400), new THREE.ShadowMaterial({ opacity: 0.26 }));
    this.table.rotation.x = -Math.PI / 2; this.table.receiveShadow = true;
    const l = this.lampe = new THREE.DirectionalLight('#fff8ee', 0.56);
    l.position.set(-26, 60, -22); l.castShadow = true;
    l.shadow.mapSize.set(2048, 2048); l.shadow.radius = 5; l.shadow.normalBias = 0.06; l.shadow.bias = -0.0004;
    Object.assign(l.shadow.camera, { left: -48, right: 48, top: 40, bottom: -40, near: 10, far: 140 });
    this.monde = new THREE.Group();
    this.scene.add(new THREE.HemisphereLight('#ffffff', '#c9cbd6', 0.51), l, this.table, this.monde);
    this.lecteur = new THREE.GLTFLoader(); this.lecteur.setMeshoptDecoder(window.MeshoptDecoder);
    this.images = new THREE.TextureLoader();
    this.modeles = new Map(); this.textures = new Map();
    this.sobre = matchMedia('(prefers-reduced-motion: reduce)');
    this.ouvert = false; this.ecran = 0; this.anim = null; this.tourne = [-0.42, 0]; this.cote = 1; this.repos = 0;
    this.vue = null; this.but = null;
    new ResizeObserver(() => { this.dimensionner(); this.demander(); }).observe(canvas);
    canvas.addEventListener('webglcontextrestored', () => this.demander());
    this.dimensionner();
  }

  dimensionner() {
    this.rendu.setPixelRatio(Math.min(2, devicePixelRatio || 1));
    this.rendu.setSize(this.canvas.clientWidth, this.canvas.clientHeight, false);
  }

  /** Montre un livre fermé. Renvoie faux si un autre a été demandé entre-temps. */
  async choisir(fiche) {
    const tour = this.tour = (this.tour || 0) + 1;
    const m = await this.#lire(fiche);
    if (tour !== this.tour) return false;
    this.monde.clear(); this.monde.add(m.objet);
    this.m = m; this.fiche = fiche; this.ouvert = false; this.ecran = 0; this.anim = null; this.fini?.(); this.fini = null;
    this.#poser([['Ouvrir', 0, 1]], 0);
    this.demander();
    return true;
  }

  async #lire(fiche) {
    if (this.modeles.has(fiche.id)) return this.modeles.get(fiche.id);
    const g = await this.lecteur.loadAsync(`modeles/livre_${fiche.id}.glb`);
    const objet = g.scene, mat = {};
    objet.scale.setScalar(100); // le GLB est en mètres, la scène en centimètres
    objet.traverse((n) => {
      if (!n.isMesh) return;
      const nom = n.material.name, page = /^(page|feuille)_/.test(nom), map = n.material.map;
      if (map) { map.anisotropy = 8; if (nom !== 'couverture') map.wrapS = map.wrapT = THREE.RepeatWrapping; }
      n.material = mat[nom] = new THREE.MeshLambertMaterial({ map: map || null, color: map ? '#ffffff' : n.material.color });
      n.material.name = nom;
      if (page) n.material.color.set(fiche.papier).convertSRGBToLinear();
      n.frustumCulled = false; n.castShadow = nom !== 'feuille_verso'; n.receiveShadow = true;
    });
    const mixeur = new THREE.AnimationMixer(objet), actions = {};
    for (const c of g.animations) { const a = actions[c.name] = mixeur.clipAction(c); a.setLoop(THREE.LoopOnce); a.clampWhenFinished = true; a.setEffectiveWeight(0); a.play(); }
    const f = fiche.format, m = { objet, mat, mixeur, actions, dos: fiche.dimensions[2], plat: fiche.dimensions[0], haut: fiche.dimensions[1] - (f.signet ? RUBAN : 0), ruban: f.signet ? RUBAN : 0, page: f.largeur };
    this.modeles.set(fiche.id, m);
    return m;
  }

  /** Mélange des clips : [[nom sans suffixe, avancement 0 à 1, poids]], part : 0 au premier écran, 1 au dernier. */
  #poser(clips, part) {
    const { actions, mixeur } = this.m;
    for (const a of Object.values(actions)) a.setEffectiveWeight(0);
    for (const [nom, k, poids] of clips) for (const [bout, p] of [['Debut', 1 - part], ['Fin', part]]) {
      const a = actions[`${nom}_${bout}`];
      a.paused = false; a.enabled = true;
      a.time = k * a.getClip().duration;
      a.setEffectiveWeight(p * poids);
    }
    mixeur.update(0);
  }

  // --- pages
  texture(fiche, page) {
    const cle = `${fiche.id}/${page ? `p${String(page).padStart(2, '0')}` : 'garde'}`;
    let p = this.textures.get(cle);
    if (p) { this.textures.delete(cle); this.textures.set(cle, p); return p; }
    p = this.images.loadAsync(`pages/${cle}.webp`).then((t) => { t.flipY = false; t.encoding = THREE.sRGBEncoding; t.anisotropy = Math.min(8, this.rendu.capabilities.getMaxAnisotropy()); this.rendu.initTexture(t); return t; });
    p.catch(() => this.textures.delete(cle));
    this.textures.set(cle, p);
    if (this.textures.size > 26) { const [vieux, q] = this.textures.entries().next().value; this.textures.delete(vieux); q.then((t) => { if (!Object.values(this.m?.mat || {}).some((x) => x.map === t)) t.dispose(); }, () => {}); }
    return p;
  }

  async #peindre(poses) {
    const { mat } = this.m, fiche = this.fiche;
    const lues = await Promise.allSettled(Object.values(poses).map((p) => this.texture(fiche, p)));
    if (this.fiche !== fiche) return false;
    Object.keys(poses).forEach((nom, i) => {
      const t = lues[i].status === 'fulfilled' ? lues[i].value : null, x = mat[nom];
      if (!!x.map !== !!t) x.needsUpdate = true;
      x.map = t;
      if (t) x.color.set('#ffffff'); else x.color.set(fiche.papier).convertSRGBToLinear();
    });
    return lues.every((l) => l.status === 'fulfilled');
  }

  #auRepos() { const [g, d] = pagesDe(this.ecran); return this.#peindre({ page_gauche: g, page_droite: d, feuille_recto: d, feuille_verso: g }); }
  precharger() { for (const e of [this.ecran + 1, this.ecran - 1]) if (e >= 0 && e < ECRANS) for (const p of pagesDe(e)) this.texture(this.fiche, p).catch(() => {}); }

  /** Lance un clip et attend sa fin. */
  #jouer(nom, de, a, duree) {
    return new Promise((ok) => { this.anim = { nom, de, a, duree: this.sobre.matches ? 0.001 : duree, t: 0 }; this.fini = ok; this.demander(); });
  }

  async ouvrir(ecran = 0) {
    if (this.ouvert || this.anim) return;
    this.ecran = ecran; this.ouvert = true; this.cote = 1; this.repos = 0;
    const part = ecran / (ECRANS - 1), complet = this.#auRepos();
    await Promise.race([complet, new Promise((r) => setTimeout(r, 1500))]); // connexion lente : on ouvre quand même
    await this.#jouer('Ouvrir', part, part, 1.4);
    this.precharger();
  }

  async fermer() {
    if (!this.ouvert || this.anim) return;
    this.ouvert = false;
    const part = this.ecran / (ECRANS - 1);
    await this.#jouer('Fermer', part, part, 1.2);
  }

  async aller(ecran, vite = false) {
    if (!this.ouvert || this.anim || ecran === this.ecran || ecran < 0 || ecran >= ECRANS) return;
    const avant = this.ecran, suivant = ecran > avant, [g0, d0] = pagesDe(avant), [g1, d1] = pagesDe(ecran);
    this.anim = { attente: true };
    await Promise.race([Promise.allSettled([g1, d1].map((p) => this.texture(this.fiche, p))), new Promise((r) => setTimeout(r, 2500))]);
    const pret = suivant ? { page_gauche: g0, feuille_recto: d0, feuille_verso: g1, page_droite: d1 } : { page_gauche: g1, feuille_recto: d1, feuille_verso: g0, page_droite: d0 };
    await Promise.race([this.#peindre(pret), new Promise((r) => setTimeout(r, 300))]);
    this.ecran = ecran; this.repos = 0;
    await this.#jouer(suivant ? 'PageSuivante' : 'PagePrecedente', avant / (ECRANS - 1), ecran / (ECRANS - 1), vite ? DUREE_RAPIDE : 0.9);
    this.precharger();
  }

  // --- image par image
  demander() { this.image ||= requestAnimationFrame((t) => this.#image(t)); }

  #image(t) {
    this.image = 0;
    const dt = Math.min(0.05, (t - (this.avant || t)) / 1000 || 0.016);
    this.avant = t;
    this.avancer(dt);
    if (this.anim && !this.anim.attente || this.bouge || this.ouvert && !this.sobre.matches && this.repos < 24 && !document.hidden) this.demander();
    else this.avant = 0;
  }

  /** Avance de dt secondes et dessine. Appelable à la main dans les tests. */
  avancer(dt) {
    if (!this.m) return;
    const a = this.anim;
    if (a && !a.attente) {
      a.t += dt;
      const k = Math.min(1, a.t / a.duree);
      this.#poser([[a.nom, k, 1]], a.de + (a.a - a.de) * lisse(k));
      if (k === 1) {
        if (this.ouvert) this.#ranger();
        this.anim = null; this.repos = 0;
        if (this.ouvert) this.#poser([['Lecture', 0, 1]], this.ecran / (ECRANS - 1));
        const f = this.fini; this.fini = null; f?.();
      }
    } else if (!a && this.ouvert) {
      this.repos += dt;
      this.#poser([['Lecture', this.sobre.matches ? 0 : this.repos / 4 % 1, 1]], this.ecran / (ECRANS - 1));
    }
    this.#cadrer(dt);
    this.rendu.render(this.scene, this.cam);
  }

  /** Fin d'une page tournée : la feuille mobile revient à droite. Les images échangées sont déjà chargées, donc aucun saut visible. */
  #ranger() {
    const { mat } = this.m, prendre = (de, vers) => { mat[vers].map = mat[de].map; mat[vers].color.copy(mat[de].color); mat[vers].needsUpdate = true; };
    if (this.anim.nom === 'PageSuivante') { prendre('feuille_verso', 'page_gauche'); prendre('page_droite', 'feuille_recto'); }
    if (this.anim.nom === 'PagePrecedente') { prendre('feuille_recto', 'page_droite'); prendre('page_gauche', 'feuille_verso'); }
    this.#auRepos(); // reprend aussi les images qui avaient échoué
  }

  /** Une page à la fois sur un écran étroit. */
  get seule() { const p = this.place(); return this.m ? p.width / p.height < this.m.page * 1.45 / this.m.haut : false; }

  viser() {
    const m = this.m, p = this.place(), f = this.canvas.getBoundingClientRect();
    const c = { x: p.left - f.left, y: p.top - f.top, l: Math.max(40, p.width), h: Math.max(40, p.height) };
    if (!this.ouvert) {
      const [az, el] = this.tourne;
      return { ...c, cx: m.plat / 2, cy: m.dos / 2, w: m.plat * 1.32, H: m.haut * 1.2 + m.ruban * 1.6, az, el: Math.min(1.5, Math.max(0.25, 0.98 + el)), cz: m.ruban * 0.6 };
    }
    if (this.seule) return { ...c, cx: -m.dos / 2 + this.cote * m.page / 2, cy: 0, w: m.page * 1.09, H: m.haut * 1.03, az: 0, el: 1.42, cz: 0 };
    return { ...c, cx: -m.dos / 2, cy: 0, w: (m.plat * 2 + m.dos) * 1.03, H: m.haut * 1.05 + m.ruban, az: 0, el: 1.34, cz: m.ruban / 2 };
  }

  #cadrer(dt) {
    const b = this.viser();
    if (!this.vue || this.sobre.matches) this.vue = { ...b };
    const v = this.vue, k = 1 - Math.exp(-dt * 5.5);
    let reste = 0;
    for (const q of Object.keys(b)) { const e = b[q] - v[q]; reste = Math.max(reste, Math.abs(e) / (Math.abs(b[q]) + 1)); v[q] += e * k; }
    this.bouge = reste > 0.0006;
    if (!this.bouge) Object.assign(v, b);
    const t = Math.tan(this.cam.fov * Math.PI / 360), d = Math.max(v.H / 2 / t, v.w / 2 / t / (v.l / v.h)) + this.m.dos;
    this.cam.position.set(v.cx + d * Math.sin(v.az) * Math.cos(v.el), v.cy + d * Math.sin(v.el), v.cz + d * Math.cos(v.az) * Math.cos(v.el));
    this.cam.lookAt(v.cx, v.cy, v.cz);
    this.cam.aspect = v.l / v.h;
    this.cam.near = d * 0.3; this.cam.far = d * 3 + 60;
    this.cam.setViewOffset(v.l, v.h, -v.x, -v.y, this.canvas.clientWidth, this.canvas.clientHeight);
  }

  /** Vrai si le point de l'écran touche le livre ; donne aussi le côté. */
  toucher(x, y) {
    if (!this.m) return null;
    const f = this.canvas.getBoundingClientRect(), r = new THREE.Raycaster();
    this.cam.updateMatrixWorld();
    r.setFromCamera(new THREE.Vector2((x - f.left) / f.width * 2 - 1, 1 - (y - f.top) / f.height * 2), this.cam);
    const p = r.ray.intersectPlane(new THREE.Plane(new THREE.Vector3(0, 1, 0), -this.m.dos / 2), new THREE.Vector3());
    if (!p || Math.abs(p.z) > this.m.haut / 2 + 1) return null;
    if (!this.ouvert) return p.x > -1 && p.x < this.m.plat + 1 ? 'livre' : null;
    const u = p.x + this.m.dos / 2;
    return Math.abs(u) > this.m.plat + this.m.dos ? null : u < 0 ? 'gauche' : 'droite';
  }
}
