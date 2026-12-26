/* Monde 3D d'un intérieur : coque, meubles en instances, lumière cuite, collisions. THREE vient de lib/three.min.js. */
const THREE = window.THREE;
const lineaire = (hex) => new THREE.Color(hex).convertSRGBToLinear();
const rad = Math.PI / 180;

/* La coque porte sa lumière dans ses sommets. Les meubles la lisent dans un volume 3D à l'endroit où ils sont. */
const VS = `
attribute vec4 aspect; // lueur, brillance, zone (0 à 3), ombre
attribute vec3 teinte;
uniform vec3 zones[3];
varying vec3 vC, vN, vP; varying vec3 vA;
void main() {
  vec4 p = vec4(position, 1.); vec3 n = normal;
  #ifdef USE_INSTANCING
    p = instanceMatrix * p; n = mat3(instanceMatrix) * n;
  #endif
  p = modelMatrix * p; n = mat3(modelMatrix) * n;
  vP = p.xyz; vN = n; vA = aspect.xyw;
  int z = int(aspect.z + .5);
  vC = z == 0 ? teinte : zones[z - 1];
  gl_Position = projectionMatrix * viewMatrix * p;
}`;
const FS = `
precision highp float; precision highp sampler3D;
uniform sampler3D volume; uniform vec3 coin, taille; uniform float opacite, eclat;
varying vec3 vC, vN, vP; varying vec3 vA;
void main() {
  vec3 n = normalize(vN), v = normalize(cameraPosition - vP);
  if (!gl_FrontFacing) n = -n;
  float rasant = pow(1. - max(dot(n, v), 0.), 4.);
  #ifdef COQUE
    vec3 c = vC;
    c += rasant * vA.y * .35 * vec3(.9, .95, 1.) * dot(vC, vec3(.5));
  #else
    vec3 q = (vP + n * .22 - coin) / taille;
    vec3 l = texture(volume, vec3(q.x, 1. - q.z, q.y)).rgb; l = l * l * 1.25;
    float d = dot(n, normalize(vec3(-.45, .75, .55)));
    float forme = mix(.7, 1.1, smoothstep(-.12, .12, d) * .6 + smoothstep(.45, .62, d) * .4);
    vec3 c = vC * vA.z * l * forme;
    float h = pow(max(dot(n, normalize(v + vec3(-.3, .8, .4))), 0.), 40.);
    c += (rasant * .3 + smoothstep(.35, .6, h) * .5) * vA.y * l;
  #endif
  c = mix(c, vC * 1.25 + .12 * vA.x, vA.x);
  gl_FragColor = vec4(c * eclat, opacite);
  #include <encodings_fragment>
}`;

function matiere(uniforms, { coque = false, vitre = false } = {}) {
  return new THREE.ShaderMaterial({
    vertexShader: VS, fragmentShader: FS, defines: coque ? { COQUE: 1 } : {}, transparent: vitre, depthWrite: !vitre,
    side: coque && !vitre ? THREE.FrontSide : THREE.DoubleSide,
    uniforms: { opacite: { value: vitre ? .22 : 1 }, zones: { value: [new THREE.Color(), new THREE.Color(), new THREE.Color()] }, ...uniforms },
  });
}

/** Réunit les maillages d'un objet : une géométrie opaque, une vitrée. garder(nom de matière) filtre. */
function reunir(objet, garder = () => true, sauf = null, repere = null) {
  objet.updateWorldMatrix(true, true);
  const tas = { plein: [], vitre: [] };
  const inverse = repere ? repere.matrixWorld.clone().invert() : new THREE.Matrix4();
  (function visite(n) {
    if (sauf?.has(n) && n !== repere) return;
    if (n.isMesh && garder(n.material.name)) (n.material.transparent ? tas.vitre : tas.plein).push(n);
    n.children.forEach(visite);
  })(repere || objet);
  const faire = (liste) => {
    if (!liste.length) return null;
    let ns = 0, ni = 0;
    for (const m of liste) { ns += m.geometry.attributes.position.count; ni += m.geometry.index.count; }
    const P = new Float32Array(ns * 3), N = new Float32Array(ns * 3), C = new Float32Array(ns * 3), A = new Float32Array(ns * 4), I = new Uint32Array(ni);
    let s = 0, i = 0;
    const p = new THREE.Vector3(), nm = new THREE.Matrix3(), mat = new THREE.Matrix4();
    for (const m of liste) {
      const g = m.geometry, { position, normal, color } = g.attributes, q = m.material, c = q.color;
      mat.multiplyMatrices(inverse, m.matrixWorld); nm.getNormalMatrix(mat);
      const zone = /^zone_[123]$/.test(q.name) ? +q.name[5] : 0, lueur = q.emissive && q.emissive.r + q.emissive.g + q.emissive.b > 0 ? 1 : 0;
      const brille = Math.max(0, 1 - (q.roughness ?? .6) * 1.6) + (q.metalness || 0) * .5;
      for (let k = 0; k < position.count; k++, s++) {
        p.fromBufferAttribute(position, k).applyMatrix4(mat).toArray(P, s * 3);
        p.fromBufferAttribute(normal, k).applyMatrix3(nm).normalize().toArray(N, s * 3);
        const o = color ? [color.getX(k), color.getY(k), color.getZ(k)] : [1, 1, 1];
        A.set([lueur, brille, zone, o[0]], s * 4);
        C.set([c.r, c.g, c.b], s * 3);
        if (this_coque) C.set(lueur ? [c.r, c.g, c.b] : [c.r * o[0] * 1.25, c.g * o[1] * 1.25, c.b * o[2] * 1.25], s * 3);
      }
      const base = s - position.count, idx = g.index;
      for (let k = 0; k < idx.count; k++) I[i++] = idx.getX(k) + base;
    }
    const g = new THREE.BufferGeometry();
    g.setAttribute('position', new THREE.BufferAttribute(P, 3)); g.setAttribute('normal', new THREE.BufferAttribute(N, 3));
    g.setAttribute('teinte', new THREE.BufferAttribute(C, 3)); g.setAttribute('aspect', new THREE.BufferAttribute(A, 4)); g.setIndex(new THREE.BufferAttribute(I, 1));
    return g;
  };
  return { plein: faire(tas.plein), vitre: faire(tas.vitre) };
}
let this_coque = false;
function reunirCoque(o, garder) { this_coque = true; try { return reunir(o, garder); } finally { this_coque = false; } }

const lecteur = new THREE.GLTFLoader();
lecteur.setMeshoptDecoder(window.MeshoptDecoder);
const glb = (url) => new Promise((ok, ko) => lecteur.load(url, (g) => ok(g.scene), undefined, () => ko(new Error(url))));
const octets = async (url, type) => { const r = await fetch(url); if (!r.ok) throw new Error(url); return r[type](); };

/** Géométries d'un modèle, gardées d'un lieu à l'autre. */
const cache = new Map();
function modele(id) {
  if (!cache.has(id)) {
    const p = glb(`modeles/${id}.glb`);
    p.catch(() => cache.delete(id));
    cache.set(id, p);
  }
  return cache.get(id);
}

export async function charger(id, suivi = () => {}) {
  const fiche = await octets(`lieux/${id}.json`, 'json');
  const noms = [...new Set([...fiche.meubles.map((q) => q.m), ...fiche.ouvertures.filter((o) => o.coloris).map((o) => o.porte)])];
  let n = 0;
  const total = noms.length + 2, un = (p) => p.then((x) => { suivi(++n / total); return x; });
  const [coque, lum, ...objets] = await Promise.all([un(glb(`lieux/${id}.glb`)), un(octets(`lieux/${id}.lum`, 'arrayBuffer')), ...noms.map((m) => un(modele(m)))]);
  return new Monde(fiche, coque, lum, new Map(noms.map((m, i) => [m, objets[i]])));
}

export class Monde {
  constructor(fiche, coque, lum, objets) {
    this.fiche = fiche;
    this.racine = new THREE.Group();
    const [L, P, H] = fiche.dimensions.map((v) => v / 100);
    this.taille = new THREE.Vector3(L, H, P);
    const [nx, ny, nz] = fiche.volume;
    // racine carrée : garde de la finesse dans l'ombre, sur 8 bits
    const brut = new Uint8Array(lum), v = new Uint8Array(brut.length);
    for (let i = 0; i < v.length; i++) v[i] = i % 4 === 3 ? 255 : Math.round(Math.sqrt(brut[i] / 255) * 255);
    const t = new THREE.Data3DTexture(v, nx, ny, nz);
    t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.unpackAlignment = 1; t.needsUpdate = true;
    this.volume = t;
    this.commun = { volume: { value: t }, coin: { value: new THREE.Vector3(-L / 2, 0, -P) }, taille: { value: this.taille }, eclat: { value: 1 } };
    this.obstacles = [];
    this.plafonniers = []; this.mobiles = [];
    this.#coque(coque);
    this.#meubles(objets);
    this.#portes(objets);
    for (const [x, y, z, sx, sy, h, r] of fiche.fixes) this.#obstacle(x / 100, -y / 100, z / 100, sx / 200, sy / 200, h / 100, r);
  }

  #ajouter(g, m, parent = this.racine) { if (!g) return null; const o = new THREE.Mesh(g, m); parent.add(o); return o; }

  #coque(coque) {
    const dehors = (n) => n === 'mur_ext' || n === 'mur_coupe' || n.endsWith('@haut'), opaque = matiere(this.commun, { coque: true }), vitre = matiere(this.commun, { coque: true, vitre: true });
    const a = reunirCoque(coque, (n) => !dehors(n)), b = reunirCoque(coque, (n) => n === 'mur_ext'), c = reunirCoque(coque, (n) => n === 'mur_coupe');
    this.#ajouter(a.plein, opaque); this.#ajouter(a.vitre, vitre);
    const h = reunirCoque(coque, (n) => n.endsWith('@haut'));
    for (const s of ['plein', 'vitre']) { const o = this.#ajouter(h[s], s === 'plein' ? opaque : vitre); if (o) this.plafonniers.push(o); }
    this.dehors = this.#ajouter(b.plein, opaque); this.tranche = this.#ajouter(c.plein, opaque);
  }

  #meubles(objets) {
    const groupes = new Map();
    for (const q of this.fiche.meubles) { const k = `${q.m}/${q.c}`; groupes.set(k, [...(groupes.get(k) || []), q]); }
    const M = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), un = new THREE.Vector3(1, 1, 1);
    for (const [k, liste] of groupes) {
      const id = liste[0].m, objet = objets.get(id), geo = objet.userData.reuni ||= reunir(objet), zones = { value: this.fiche.couleurs[k].map(lineaire) };
      const boite = objet.userData.boite ||= new THREE.Box3().setFromBufferAttribute((geo.plein || geo.vitre).attributes.position);
      for (const sorte of ['plein', 'vitre']) {
        if (!geo[sorte]) continue;
        const o = new THREE.InstancedMesh(geo[sorte], matiere({ ...this.commun, zones }, { vitre: sorte === 'vitre' }), liste.length);
        o.frustumCulled = false;
        liste.forEach((q, i) => o.setMatrixAt(i, M.compose(new THREE.Vector3(q.p[0] / 100, q.p[2] / 100, -q.p[1] / 100), Q.setFromAxisAngle(Y, q.r * rad), un)));
        this.racine.add(o);
        if (/_(suspension|plafonnier|ventilateur_plafond)|camera_dome|detecteur/.test(id)) this.plafonniers.push(o);
      }
      const c = boite.getCenter(new THREE.Vector3()), s = boite.getSize(new THREE.Vector3());
      for (const q of liste) {
        const co = Math.cos(q.r * rad), si = Math.sin(q.r * rad);
        this.#obstacle(q.p[0] / 100 + c.x * co + c.z * si, -q.p[1] / 100 - c.x * si + c.z * co, q.p[2] / 100 + boite.min.y, s.x / 2, s.z / 2, s.y, q.r);
      }
    }
  }

  /** Les portes gardent leurs battants séparés. */
  #portes(objets) {
    this.portes = [];
    for (const o of this.fiche.ouvertures) {
      const objet = objets.get(o.porte);
      if (!objet || !o.coloris) continue;
      const g = new THREE.Group(), mobiles = this.fiche.mobiles[o.porte] || [], zones = { value: this.fiche.couleurs[`${o.porte}/${o.coloris}`].map(lineaire) };
      const noeuds = mobiles.map((m) => objet.getObjectByName(m.nom)), sauf = new Set(noeuds.filter(Boolean)), mat = matiere({ ...this.commun, zones }), vit = matiere({ ...this.commun, zones }, { vitre: true });
      g.position.set(o.x / 100, o.z / 100, -o.y / 100); g.rotation.y = o.rz * rad;
      const corps = reunir(objet, undefined, sauf);
      this.#ajouter(corps.plein, mat, g); this.#ajouter(corps.vitre, vit, g);
      const pieces = [], groupes = new Map([[null, g]]);
      objet.updateWorldMatrix(true, true);
      mobiles.forEach((m, i) => {
        const nd = noeuds[i];
        if (!nd) return;
        let parent = nd.parent; while (parent && !sauf.has(parent)) parent = parent.parent;
        const h = new THREE.Group(), base = (parent || objet).matrixWorld.clone().invert().multiply(nd.matrixWorld);
        base.decompose(h.position, h.quaternion, h.scale);
        const r = reunir(objet, undefined, sauf, nd);
        this.#ajouter(r.plein, mat, h); this.#ajouter(r.vitre, vit, h);
        (groupes.get(parent || null) || g).add(h); groupes.set(nd, h);
        pieces.push({ ...m, noeud: h, position: h.position.clone(), quaternion: h.quaternion.clone(), vers: new THREE.Vector3(...m.axe) });
      });
      this.racine.add(g);
      this.portes.push({ ...o, groupe: g, pieces, ouverte: 0, but: 0, centre: new THREE.Vector3(o.x / 100, 1.1, -o.y / 100) });
    }
  }
  poserPorte(p) {
    for (const m of p.pieces) {
      if (m.ouvrir === false) continue;
      const but = (Math.abs(m.min || 0) > Math.abs(m.max || 0) ? m.min : m.max || 0) * p.ouverte;
      if (m.type === 'translation') m.noeud.position.copy(m.position).addScaledVector(m.vers, but);
      else m.noeud.quaternion.setFromAxisAngle(m.vers, but * rad).multiply(m.quaternion);
    }
  }

  #obstacle(x, z, bas, dx, dz, h, r) { this.obstacles.push({ x, z, bas, haut: bas + h, dx, dz, c: Math.cos(r * rad), s: Math.sin(r * rad), r: Math.hypot(dx, dz) }); }

  /** Vue d'ensemble : sans plafond ni lampes suspendues, avec la tranche des murs. */
  maquette(oui) { for (const o of this.plafonniers) o.visible = !oui; if (this.dehors) this.dehors.visible = !oui; if (this.tranche) this.tranche.visible = oui; }

  /** Déplace un visiteur de rayon r : renvoie sa nouvelle place, repoussée hors des murs et des meubles. */
  avancer(p, dx, dz, r = .24) {
    let x = p.x + dx, z = p.z + dz;
    for (let tour = 0; tour < 3; tour++) for (const o of this.obstacles) {
      if (o.haut < p.y + .36 || o.bas > p.y + 1.7) continue;
      const ex = x - o.x, ez = z - o.z;
      if (ex * ex + ez * ez > (o.r + r) ** 2) continue;
      const u = ex * o.c - ez * o.s, v = ex * o.s + ez * o.c; // repère de la boîte
      const cu = Math.max(-o.dx, Math.min(o.dx, u)), cv = Math.max(-o.dz, Math.min(o.dz, v));
      let du = u - cu, dv = v - cv; const d = Math.hypot(du, dv);
      if (d >= r) continue;
      if (d > 1e-5) { du *= (r - d) / d; dv *= (r - d) / d; }
      else if (o.dx - Math.abs(u) < o.dz - Math.abs(v)) { du = Math.sign(u || 1) * (o.dx - Math.abs(u) + r); dv = 0; } else { dv = Math.sign(v || 1) * (o.dz - Math.abs(v) + r); du = 0; }
      x += du * o.c + dv * o.s; z += -du * o.s + dv * o.c;
    }
    const L = this.taille.x / 2 - r, P = this.taille.z - r;
    x = Math.max(-L, Math.min(L, x)); z = Math.max(-P, Math.min(-r, z));
    return { x, z, y: this.sol(x, z, p.y) };
  }
  /** Hauteur du sol sous un point, marches comprises. */
  sol(x, z, y) {
    let h = 0;
    for (const o of this.obstacles.slice(-this.fiche.fixes.length)) {
      if (o.haut > y + .42 || o.haut <= h) continue;
      const ex = x - o.x, ez = z - o.z;
      if (Math.abs(ex * o.c - ez * o.s) <= o.dx + .02 && Math.abs(ex * o.s + ez * o.c) <= o.dz + .02) h = o.haut;
    }
    return h;
  }
  jeter() { this.volume.dispose(); const vus = new Set([...cache.values()]); this.racine.traverse((o) => { if (o.isMesh) { o.material.dispose(); if (!o.isInstancedMesh) o.geometry.dispose(); } }); return vus.size; }
}
export function viderCache(garder) { for (const id of cache.keys()) if (!garder.has(id) && cache.size > 90) { cache.get(id).then((o) => { const g = o.userData.reuni; g?.plein?.dispose(); g?.vitre?.dispose(); }); cache.delete(id); } }
