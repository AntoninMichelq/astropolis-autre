/* Rayon d'épicerie : un meuble par rayon du magasin choisi, un article par emplacement, chacun peut être pris. THREE vient de lib/three.min.js. Unité : le mètre. */
import { LARGEUR, HAUT, BAS, ETAGES, ranger } from './rangement.js';
const THREE = window.THREE;
const lecteur = new THREE.GLTFLoader(); lecteur.setMeshoptDecoder(window.MeshoptDecoder);
const images = new THREE.TextureLoader();
const PROF = 0.4, PAS = 1.06;
const alea = (g) => () => { g = (g * 16807) % 2147483647; return g / 2147483647; };

function toile(l, h, dessiner) {
  const c = Object.assign(document.createElement('canvas'), { width: l, height: h }); dessiner(c.getContext('2d'), l, h);
  const t = new THREE.CanvasTexture(c); t.encoding = THREE.sRGBEncoding; t.anisotropy = 8; return t;
}
const euros = (p) => p.toFixed(2).replace('.', ',') + ' €';

export class Rayon {
  constructor(canvas, main, { image }) {
    this.canvas = canvas; this.image = image; this.articles = []; this.x = 0; this.vx = 0; this.zoom = 1;
    const r = this.rendu = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
    r.outputEncoding = THREE.sRGBEncoding; r.shadowMap.enabled = true; r.shadowMap.type = THREE.PCFSoftShadowMap; r.shadowMap.autoUpdate = false;
    this.leger = matchMedia('(pointer: coarse)').matches; this.scene = new THREE.Scene(); this.scene.background = new THREE.Color('#232838');
    this.cam = new THREE.PerspectiveCamera(30, 1, 0.1, 30);
    this.env = this.milieu(r); this.scene.environment = this.env;
    const s = new THREE.DirectionalLight('#fff4e4', 1.05); s.position.set(-1.6, 3.4, 3.6); s.target.position.set(0, 0.8, -0.2); s.castShadow = true; s.shadow.mapSize.set(this.leger ? 2048 : 4096, this.leger ? 2048 : 4096); s.shadow.normalBias = 0.004; s.shadow.bias = -0.0004; s.shadow.radius = 3;
    Object.assign(s.shadow.camera, { left: -3.4, right: 3.4, top: 1.6, bottom: -1.6, near: 1, far: 9 }); this.scene.add(s, s.target); this.soleil = s; this.magasin = new THREE.Group(); this.scene.add(this.magasin); this.meubles = [];
    // l'article en main a sa propre vue, au-dessus du rayon assombri
    const m = this.renduMain = new THREE.WebGLRenderer({ canvas: main, antialias: true, alpha: true }); m.outputEncoding = THREE.sRGBEncoding; this.toileMain = main;
    this.scenePrise = new THREE.Scene(); this.scenePrise.environment = this.milieu(m); this.camPrise = new THREE.PerspectiveCamera(26, 1, 0.05, 10);
    const cle = new THREE.DirectionalLight('#fff6ea', .75); cle.position.set(-2, 3, 4); const contre = new THREE.DirectionalLight('#9fdcff', .8); contre.position.set(3, 1, -2); this.scenePrise.add(cle, contre);
    this.porte = new THREE.Group(); this.scenePrise.add(this.porte); this.rot = [0, 0];
    new ResizeObserver(() => { this.tailler(); }).observe(canvas); this.tailler();
  }

  /** Lumière d'ambiance : un magasin clair, avec des néons au plafond et une vitrine. */
  milieu(rendu) {
    const s = new THREE.Scene(), g = new THREE.BoxGeometry(1, 1, 1), boite = (x, y, z, l, h, p, c, k) => { const m = new THREE.Mesh(g, new THREE.MeshBasicMaterial({ color: new THREE.Color(c).convertSRGBToLinear().multiplyScalar(k), side: THREE.DoubleSide })); m.position.set(x, y, z); m.scale.set(l, h, p); s.add(m); };
    boite(0, 0, 0, 12, 7, 12, '#c4ccda', 0.62); boite(0, -3.4, 0, 12, 0.1, 12, '#8f98ab', 0.5);
    for (const x of [-3, 0, 3]) boite(x, 3.3, 1, 0.7, 0.1, 8, '#ffffff', 9);
    boite(-5.8, 0.5, 2, 0.1, 4, 4, '#dff1ff', 3.2); boite(5.8, 0.2, 1, 0.1, 3, 1.4, '#ffdfc0', 2.4); boite(0, 1, 5.9, 3, 1.6, 0.1, '#ffffff', 1.6);
    const p = new THREE.PMREMGenerator(rendu), t = p.fromScene(s, 0.02).texture; p.dispose(); return t;
  }

  /** Vide le magasin précédent, puis charge et range celui-ci. */
  async charger(cat, groupe, suivi) {
    const tour = this.tour = (this.tour || 0) + 1; this.vider(); this.cat = cat; this.meubles = ranger(groupe.modeles, cat.rayons); const ids = [...new Set(this.meubles.flatMap((m) => m.tablettes.map((t) => t.id)))]; let n = 0; const total = ids.length;
    const tex = (url, srgb) => new Promise((ok, ko) => images.load(url, (t) => { t.flipY = false; t.anisotropy = 8; if (srgb) t.encoding = THREE.sRGBEncoding; ok(t); }, undefined, () => ko(new Error(url)))); this.tex = tex;
    const modeles = this.modeles = new Map(); this.x = 0; this.zoom = 1; this.decor(); this.x = -99; this.cadrer(); this.demander();
    await Promise.all(ids.map(async (id) => {
      const fiche = cat.modeles.find((q) => q.id === `produit_${id}`), charge = async (dossier) => { const g = await new Promise((ok, ko) => lecteur.load(`modeles/${dossier}${fiche.id}.glb`, (q) => ok(q.scene), undefined, () => ko(new Error(fiche.id)))), l = []; g.updateWorldMatrix(true, true); g.traverse((o) => { if (o.isMesh) { const q = o.geometry.clone(); q.applyMatrix4(o.matrixWorld); l.push([o.material.name.startsWith('verre'), q]); } }); return l; };
      const [parts, fins] = await Promise.all([charge('leger/'), charge('')]); // léger en rayon, complet en main
      const [orm, nor, ...C] = await Promise.all([tex(`textures/T_produit_${id}_ORM.webp`), fiche.matieres.emballage.normale ? tex(`textures/T_produit_${id}_N.webp`) : null, ...fiche.variantes.map((v) => tex(`textures/512/T_produit_${id}_${v.id}_C.webp`, true))]);
      modeles.set(id, { id, fiche, parts, fins, orm, nor, C, grandes: [] }); if (tour === this.tour) suivi(++n / total);
    }));
    if (tour !== this.tour) return false; // un autre magasin a été choisi entre-temps
    this.remplir(); this.rendu.shadowMap.needsUpdate = true; this.demander(); return true;
  }
  vider() {
    this.articles = []; this.enMain = null; this.porte.clear();
    this.magasin.traverse((o) => { if (!o.isMesh) return; for (const m of [o.material].flat()) { m.map?.dispose(); m.dispose(); } o.geometry.dispose(); }); this.magasin.clear();
    for (const m of this.modeles?.values() || []) for (const t of [m.orm, m.nor, ...m.C, ...m.grandes]) t?.dispose();
  }

  matiere(m, v, { rayon = true, carte = m.C[v] } = {}) {
    const q = new THREE.MeshStandardMaterial({ map: carte, roughnessMap: m.orm, metalnessMap: m.orm, roughness: 1, metalness: 1, envMapIntensity: 0.62 });
    if (m.nor) { q.normalMap = m.nor; q.normalScale.set(1, 1); }
    if (rayon) this.ombrer(q); return q;
  }
  verre(rayon, m) { const g = m.fiche.matieres.verre || {}, q = new THREE.MeshStandardMaterial({ color: g.teinte || '#eef6ff', roughness: g.rugosite ?? 0.05, metalness: 0, transparent: true, opacity: g.opacite ?? 0.22, depthWrite: false, envMapIntensity: 1.5 }); if (rayon) this.ombrer(q); return q; }
  /** Pénombre au fond et sous chaque tablette, lueur des réglettes à l'avant. */
  ombrer(q) {
    const N = this.meubles.length;
    q.onBeforeCompile = (s) => {
      s.uniforms.etages = { value: this.etages }; // y du dessus de tablette et hauteur libre, par meuble (x) et par étage
      s.vertexShader = s.vertexShader.replace('#include <common>', '#include <common>\nvarying vec3 vMonde;').replace('#include <project_vertex>', '#include <project_vertex>\nvec4 mo = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nmo = instanceMatrix * mo;\n#endif\nvMonde = (modelMatrix * mo).xyz;');
      s.fragmentShader = s.fragmentShader.replace('#include <common>', `#include <common>\nvarying vec3 vMonde; uniform vec2 etages[${N * ETAGES}];`).replace('#include <output_fragment>', `
        int mi = int(clamp(floor((vMonde.x + ${(PAS * N / 2).toFixed(3)}) / ${PAS.toFixed(3)}), 0., ${N - 1}.)); float haut = 1.;
        for (int e = 0; e < ${ETAGES}; e++) { vec2 t = etages[mi * ${ETAGES} + e]; if (vMonde.y > t.x - .004 && vMonde.y < t.x + t.y) haut = clamp((vMonde.y - t.x) / t.y, 0., 1.); }
        float prof = smoothstep(-.36, .0, vMonde.z);
        outgoingLight *= mix(.34, 1., prof) * mix(1., .74, smoothstep(.55, 1., haut) * (1. - prof * .6)) * mix(.8, 1., smoothstep(0., .12, haut));
        outgoingLight += diffuseColor.rgb * smoothstep(-.12, .0, vMonde.z) * smoothstep(.3, 1., haut) * .3;
        #include <output_fragment>`);
    };
    q.customProgramCacheKey = () => 'rayon' + N;
  }

  decor() {
    const s = this.magasin, N = this.meubles.length, large = N * PAS + 9, boite = (l, h, p, x, y, z, mat, ombre = true) => { const m = new THREE.Mesh(new THREE.BoxGeometry(l, h, p), mat); m.position.set(x, y, z); m.castShadow = m.receiveShadow = ombre; s.add(m); return m; };
    const M = (c, r = 0.5, m = 0) => new THREE.MeshStandardMaterial({ color: new THREE.Color(c), roughness: r, metalness: m, envMapIntensity: 0.5 });
    this.etages = Array.from({ length: N * ETAGES }, () => new THREE.Vector2()); this.places = [];
    // sol et mur
    const sol = toile(1024, 1024, (c) => { for (let i = 0; i < 4; i++) for (let j = 0; j < 4; j++) { const v = (i + j) % 2 ? 226 : 214; c.fillStyle = `rgb(${v},${v + 3},${v + 9})`; c.fillRect(i * 256, j * 256, 256, 256); c.strokeStyle = '#a7aebd'; c.lineWidth = 3; c.strokeRect(i * 256, j * 256, 256, 256); } for (let k = 0; k < 5000; k++) { c.fillStyle = `rgba(90,100,125,${Math.random() * 0.16})`; c.fillRect(Math.random() * 1024, Math.random() * 1024, 2, 2); } });
    sol.wrapS = sol.wrapT = THREE.RepeatWrapping; sol.repeat.set(large / 1.6, 2.5); const ps = new THREE.Mesh(new THREE.PlaneGeometry(large, 4), new THREE.MeshStandardMaterial({ map: sol, color: '#98a1b6', roughness: 0.28, envMapIntensity: 0.6 })); ps.rotation.x = -Math.PI / 2; ps.position.z = 1.4; ps.receiveShadow = true; s.add(ps);
    const mur = toile(1024, 512, (c, l, h) => { c.fillStyle = '#2b3350'; c.fillRect(0, 0, l, h); c.save(); c.translate(l * 0.5, 0); c.transform(1, 0, -0.45, 1, 0, 0); for (const [x, w, k] of [[-560, 190, '#343e62'], [-300, 60, '#ffc629'], [-220, 24, '#ffc629'], [120, 260, '#343e62'], [520, 46, '#1fb6d6'], [590, 18, '#1fb6d6']]) { c.fillStyle = k; c.fillRect(x, 0, w, h); } c.restore(); c.fillStyle = '#ffffff14'; for (let i = 0; i < 90; i++) for (let j = 0; j < 22; j++) { const r = (1 - j / 22) * 5; c.beginPath(); c.arc(i * 12 + (j % 2) * 6, j * 10, r, 0, 7); c.fill(); } });
    mur.wrapS = THREE.RepeatWrapping; mur.repeat.set(large / 9, 1);
    const pm = new THREE.Mesh(new THREE.PlaneGeometry(large, 3.4), new THREE.MeshStandardMaterial({ map: mur, roughness: 0.8, envMapIntensity: 0.4 })); pm.position.set(0, 1.6, -0.55); pm.receiveShadow = true; s.add(pm);
    const blanc = M('#eef0f4', 0.42), gris = M('#3a4052', 0.45, 0.2), lueur = new THREE.MeshBasicMaterial({ color: '#fffaf0' }), froide = new THREE.MeshBasicMaterial({ color: '#dff6ff' });
    this.meubles.forEach((m, k) => {
      const cx = (k - (N - 1) / 2) * PAS, acc = M(m.fond, 0.4), haut = HAUT, cote = (m.froid ? gris : blanc).clone(); this.ombrer(cote);
      const fond = new THREE.Mesh(new THREE.PlaneGeometry(LARGEUR, haut), new THREE.MeshStandardMaterial({ color: m.froid ? '#c9e6f0' : '#cfd4df', roughness: 0.6 })); fond.position.set(cx, haut / 2, -PROF - 0.015); this.ombrer(fond.material); fond.receiveShadow = true; s.add(fond);
      for (const c of [-1, 1]) boite(0.03, haut + 0.02, PROF + 0.06, cx + c * (LARGEUR / 2 + 0.014), haut / 2, -PROF / 2, cote);
      boite(LARGEUR + 0.056, BAS - 0.03, PROF, cx, (BAS - 0.03) / 2, -PROF / 2 - 0.02, gris);
      let y = BAS; m.tablettes.forEach(({ libre, id, n, rangs, v: choix }, e) => {
        this.etages[k * ETAGES + e].set(y, libre); const t = boite(LARGEUR, 0.03, PROF + 0.02, cx, y - 0.015, -PROF / 2, blanc.clone()); t.material.color.set(m.froid ? '#f4f8fb' : '#f3f1ec'); this.ombrer(t.material);
        const fiche = this.cat.modeles.find((q) => q.id === `produit_${id}`), V = choix.map((i) => fiche.variantes[i]), nv = V.length, par = Math.floor(n / nv), reste = n % nv, groupes = V.map((v, i) => [v, par + (i < reste ? 1 : 0)]);
        // rail de prix
        const rail = toile(2048, 88, (c, L, H) => { c.fillStyle = m.fond; c.fillRect(0, 0, L, H); c.fillStyle = 'rgba(0,0,0,.18)'; c.fillRect(0, H - 7, L, 7); let a = 0; for (const [v, f] of groupes) { const w = f / n * L, x = a + w / 2 - 165; a += w; c.fillStyle = '#fff'; c.beginPath(); c.roundRect ? c.roundRect(x, 7, 330, 70, 7) : c.rect(x, 7, 330, 70); c.fill(); c.fillStyle = '#ff3b6b'; c.fillRect(x, 7, 9, 70); c.fillStyle = '#15171f'; c.textBaseline = 'middle'; c.font = '700 50px "Barlow Semi Condensed"'; const p = euros(v.prix); c.fillText(p, x + 330 - 14 - c.measureText(p).width, 44); c.font = '700 29px "Barlow Semi Condensed"'; c.fillText(v.nomMarque || fiche.nomMarque, x + 20, 27, 165); c.fillStyle = '#4b5060'; c.font = '600 27px "Barlow Semi Condensed"'; c.fillText(v.nom, x + 20, 57, 165); } });
        const r = new THREE.Mesh(new THREE.BoxGeometry(LARGEUR, 0.043, 0.008), [M(m.fond), M(m.fond), M(m.fond), M(m.fond), new THREE.MeshStandardMaterial({ map: rail, roughness: 0.4, envMapIntensity: 0.6 }), M(m.fond)]); r.position.set(cx, y - 0.0205, 0.014); r.rotation.x = -0.12; s.add(r);
        const plafond = y + libre; boite(LARGEUR - 0.04, 0.007, 0.012, cx, plafond - 0.005, -0.012, m.froid ? froide : lueur, false);
        const [L, P, H] = fiche.dimensions.map((d) => d / 100); let i = 0; const d = alea(k * 97 + e * 13 + 5), pas = LARGEUR / n;
        for (const [v, f] of groupes) for (let q = 0; q < f; q++, i++) for (let z = 0, Z = Math.min(this.leger || N > 5 ? 2 : 3, Math.max(1, Math.floor((PROF - 0.01) / (P + 0.008)))); z < Z; z++) for (let h = 0; h < rangs; h++) this.places.push({ id, k, v: fiche.variantes.indexOf(v), x: cx - LARGEUR / 2 + pas * (i + 0.5) + (d() - 0.5) * Math.min(0.005, Math.max(0, pas - L)), y: y + h * H * 0.985, z: -0.018 - P / 2 - z * (P + 0.008) - d() * 0.005, r: (d() - 0.5) * (L > 0.12 || P / L < 0.5 ? 0.06 : 0.24), rang: z, dim: [L, P, H] });
        y = plafond + 0.03;
      });
      boite(LARGEUR + 0.056, 0.03, PROF + 0.06, cx, y - 0.015, -PROF / 2, m.froid ? gris : blanc);
      const en = toile(1024, 210, (c, L, H) => { c.fillStyle = m.fond; c.fillRect(0, 0, L, H); c.save(); c.transform(1, 0, -0.45, 1, 0, 0); c.fillStyle = 'rgba(0,0,0,.14)'; c.fillRect(L * 0.72, 0, 90, H); c.fillRect(L * 0.72 + 120, 0, 34, H); c.fillRect(L * 0.72 + 180, 0, 400, H); c.restore(); c.fillStyle = m.encre; c.textBaseline = 'alphabetic'; const t = m.titre.toUpperCase(); let q = 150; do c.font = `700 ${q -= 4}px "Barlow Semi Condensed"`; while (c.measureText(t).width > L - 90); c.fillText(t, 44, H / 2 + q * 0.36); });
      const b = new THREE.Mesh(new THREE.BoxGeometry(LARGEUR + 0.056, 0.215, 0.03), [acc, acc, acc, acc, new THREE.MeshStandardMaterial({ map: en, roughness: 0.4, envMapIntensity: 0.5 }), acc]); b.position.set(cx, y + 0.1, -0.03); b.castShadow = true; s.add(b);
    });
  }

  remplir() {
    const O = new THREE.Object3D(), tas = new Map();
    for (const p of this.places) { const k = `${p.k}/${p.id}/${p.v}`; (tas.get(k) || tas.set(k, []).get(k)).push(p); }
    for (const L of tas.values()) {
      const m = this.modeles.get(L[0].id), v = L[0].v, meshes = m.parts.map(([verre, g]) => { const q = new THREE.InstancedMesh(g, verre ? this.verre(true, m) : this.matiere(m, v), L.length); q.castShadow = !verre; q.receiveShadow = true; q.frustumCulled = false; q.userData.k = L[0].k; this.magasin.add(q); return q; });
      L.forEach((p, i) => {
        O.position.set(p.x, p.y, p.z); O.rotation.set(0, p.r, 0); O.scale.setScalar(1); O.updateMatrix(); const [a, b, h] = p.dim;
        for (const q of meshes) q.setMatrixAt(i, O.matrix);
        this.articles.push({ ...p, i, meshes, matrice: O.matrix.clone(), modele: m, fiche: m.fiche, variante: m.fiche.variantes[v], pris: false, boite: new THREE.Box3(new THREE.Vector3(p.x - a / 2, p.y, p.z - b / 2), new THREE.Vector3(p.x + a / 2, p.y + h, p.z + b / 2)) });
      });
    }
  }
  montrer(a, oui) { a.pris = !oui; if (!this.articles.includes(a)) return; // article d'un autre magasin
    const nul = new THREE.Matrix4().makeScale(0, 0, 0); for (const q of a.meshes) { q.setMatrixAt(a.i, oui ? a.matrice : nul); q.instanceMatrix.needsUpdate = true; } this.rendu.shadowMap.needsUpdate = true; this.demander(); }

  /** Article sous un point de l'écran (0 à 1). */
  sous(x, y) { const r = new THREE.Raycaster(); r.setFromCamera({ x: x * 2 - 1, y: 1 - y * 2 }, this.cam); let bon = null, d = 1e9; const p = new THREE.Vector3(); for (const a of this.articles) if (!a.pris && r.ray.intersectBox(a.boite, p)) { const q = p.distanceTo(r.ray.origin); if (q < d) { d = q; bon = a; } } return bon; }
  ecran(a) { const [, , h] = a.dim, p = new THREE.Vector3(a.x, a.y + h * 0.55, a.boite.max.z).project(this.cam); return { x: p.x / 2 + 0.5, y: 0.5 - p.y / 2 }; }
  /** Voisin de devant dans une direction, pour le clavier. */
  voisin(a, dx, dy) { let bon = null, s = 1e9; for (const b of this.articles) { if (b === a || b.pris || this.articles.some((c) => !c.pris && c.rang < b.rang && c.id === b.id && Math.abs(c.x - b.x) < 0.03 && Math.abs(c.y - b.y) < 0.03)) continue; const X = b.x - a.x, Y = b.y - a.y, av = X * dx + Y * dy, cote = Math.abs(X * dy) + Math.abs(Y * dx); if (av < 0.02) continue; const k = av + cote * 3; if (k < s) { s = k; bon = b; } } return bon; }

  // ---- article en main
  async prendre(a) {
    this.montrer(a, false); this.enMain = a; const m = a.modele, g = new THREE.Group(), [, , h] = a.dim;
    const mat = this.matiere(m, a.v, { rayon: false, carte: m.grandes[a.v] || m.C[a.v] }); mat.envMapIntensity = 0.68;
    for (const [verre, geo] of m.fins) { const q = new THREE.Mesh(geo, verre ? this.verre(false, m) : mat); q.position.y = -h / 2; q.renderOrder = verre ? 1 : 0; g.add(q); }
    this.porte.clear(); this.porte.add(g); this.rot = [-0.35, 0.1]; this.depuis = performance.now(); this.elan = 0.0; this.demander();
    if (!m.grandes[a.v]) { const t = await this.tex(`textures/2048/T_produit_${a.id}_${a.variante.id}_C.webp`, true).catch(() => null); if (t) { m.grandes[a.v] = t; if (this.enMain === a) { mat.map = t; this.demander(); } } }
  }
  lacher() { this.enMain = null; this.porte.clear(); this.demander(); }
  tourner(dx, dy) { this.rot[0] += dx * 0.009; this.rot[1] = Math.max(-1.2, Math.min(1.2, this.rot[1] + dy * 0.007)); this.demander(); }

  // ---- cadrage
  tailler() {
    const l = this.canvas.clientWidth, h = this.canvas.clientHeight, d = Math.min(devicePixelRatio || 1, this.leger ? 2 : 1.75); if (!l || !h) return;
    for (const [r, c] of [[this.rendu, this.cam], [this.renduMain, this.camPrise]]) { r.setPixelRatio(d); r.setSize(l, h, false); c.aspect = l / h; c.updateProjectionMatrix(); } this.cadrer(); this.demander();
  }
  cadrer() {
    const H = this.cam.aspect > 1.25 ? 1.96 : 1.72, N = this.meubles.length || 3, total = PAS * N + 0.1, vus = PAS * Math.min(3, N) + 0.1, a = this.cam.aspect, t = Math.tan(this.cam.fov * Math.PI / 360), dh = H / 2 / t, dl = vus / 2 / t / a, d1 = 1.16 / 2 / t / a; this.dist = (a > 1.25 ? Math.max(dh, dl) : Math.max(dh, d1)) / this.zoom;
    const vue = this.dist * t * a; this.xmax = Math.max(0, total / 2 - vue); if (this.xmax < 0.02) this.xmax = 0; this.x = Math.max(-this.xmax, Math.min(this.xmax, this.x)); this.demiVue = vue;
    if (Math.abs(this.soleil.target.position.x - this.x) > 0.7 || this.vueN !== N) { this.vueN = N; this.soleil.target.position.x = this.x; this.soleil.position.x = this.x - 1.6; this.rendu.shadowMap.needsUpdate = true; }
  }
  glisser(dx) { this.x -= dx / this.canvas.clientWidth * this.demiVue * 2; this.cadrer(); this.demander(); }
  suivre(a) { const m = this.demiVue * 0.75; if (a.x > this.x + m) this.x = a.x - m; if (a.x < this.x - m) this.x = a.x + m; this.cadrer(); this.demander(); }
  zoomer(k) { this.zoom = Math.max(1, Math.min(2.6, this.zoom * k)); this.cadrer(); this.demander(); }

  demander() { if (!this.attente) this.attente = requestAnimationFrame((t) => { this.attente = 0; this.dessiner(t); }); }
  dessiner(t) {
    if (this.fige) return;
    for (const o of this.magasin.children) if (o.isInstancedMesh) o.visible = Math.abs((o.userData.k - (this.meubles.length - 1) / 2) * PAS - this.x) < this.demiVue + PAS * 1.6;
    this.cam.position.set(this.x, 0.98 + (this.vy || 0), this.dist); this.cam.lookAt(this.x, this.cam.aspect > 1.25 ? 0.93 : 0.83, 0); this.cam.updateMatrixWorld(); this.rendu.render(this.scene, this.cam);
    if (this.enMain) {
      const [l, p, h] = this.enMain.dim, u = Math.min(1, (t - this.depuis) / 420), e = 1 - (1 - u) ** 3, f = Math.tan(this.camPrise.fov * Math.PI / 360), etroit = this.camPrise.aspect < 1, g = Math.max(h, Math.hypot(l, p) / Math.min(1, this.camPrise.aspect * (etroit ? 1.15 : 0.6))) * (etroit ? 1.2 : 0.86); this.camPrise.position.set(0, 0, g / f / 1.15); this.camPrise.lookAt(0, 0, 0);
      this.porte.rotation.set(this.rot[1], this.rot[0] + (1 - e) * -1.6, 0, 'XYZ'); this.porte.position.set(0, (1 - e) * -h * 0.6 + (etroit ? 0 : h * 0.05), 0); this.porte.scale.setScalar(0.7 + 0.3 * e); this.renduMain.render(this.scenePrise, this.camPrise); if (u < 1) this.demander();
    }
    this.image();
  }
}
