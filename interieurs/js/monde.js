/* Monde 3D d'un lieu : lit le paquet .lieu (coque, meubles, lumière cuite), pose les portes et les objets à prendre, gère les collisions. THREE vient de lib/three.min.js. */
import { valeur, duree } from '../../portes/js/regles.js';
import { creerMatieres, texture, filsDe } from './matieres.js';
import { infosPortes } from './invite.js';
const THREE = window.THREE;
const lineaire = (hex) => new THREE.Color(hex).convertSRGBToLinear();
const rad = Math.PI / 180;
const lecteur = new THREE.GLTFLoader();
lecteur.setMeshoptDecoder(window.MeshoptDecoder);
const glb = (url) => new Promise((ok, ko) => lecteur.load(url, (g) => ok(g.scene), undefined, () => ko(new Error(url))));
const lire = async (url, type) => { const r = await fetch(url); if (!r.ok) throw new Error(url); return r[type](); };
async function paquet(url) {
  const r = await fetch(url); if (!r.ok) throw new Error(url);
  const b = await new Response(r.body.pipeThrough(new DecompressionStream('gzip'))).arrayBuffer(), v = new DataView(b), n = v.getUint32(4, true);
  return { tete: JSON.parse(new TextDecoder().decode(new Uint8Array(b, 8, n))), corps: b, debut: 8 + n };
}

/** Uniformes partagés par toutes les matières. */
export const commun = Object.fromEntries(Object.entries({
  tableMat: null, lumiere: null, maxi: 5, fils: null, volume: null, sens: null, coinV: new THREE.Vector3(), tailleV: new THREE.Vector3(1, 1, 1), miroir: 0, envForce: 0, reflet: 0, opaciteG: 1, ecran: new THREE.Vector2(1, 1),
  env: null, envPos: new THREE.Vector3(), bMin: new THREE.Vector3(), bMax: new THREE.Vector3(), images: null, sol: null, dos: null, couv: null, carte: null,
}).map(([k, v]) => [k, { value: v }]));
const matiere = creerMatieres(commun);
let partages = null, livres = null;
const communs = () => partages ||= filsDe('commun').then((t) => { commun.fils.value = t; }).catch((e) => { partages = null; throw e; });
const etageres = () => livres ||= Promise.all([texture('commun/livres_dos.webp'), texture('commun/livres_couv.webp'), lire('commun/livres.json', 'json')]).then(([a, b, j]) => { commun.dos.value = a; commun.couv.value = b; return j; }).catch((e) => { livres = null; throw e; });
const produits = new Map(), PRODUITS = '../produits/', ALIMENTS = 'commun/aliments/';
let rayon = null;
const fiches = () => rayon ||= lire(`${PRODUITS}catalogue.json`, 'json').then((j) => new Map(j.modeles.map((m) => [m.id, m]))).catch((e) => { rayon = null; throw e; });
/** Pièces d'un article, dans son repère : une géométrie par matière. */
async function pieces(url) {
  const s = await glb(url), L = []; s.updateMatrixWorld(true);
  s.traverse((o) => { if (o.isMesh) { const g = o.geometry.clone().applyMatrix4(o.matrixWorld); L.push({ g, verre: /verre|glacon|liquide|gelee|huile|bulle/.test(o.material.name) }); } });
  return L;
}
const garder = (cle, faire) => { if (!produits.has(cle)) { const p = faire(); p.catch(() => produits.delete(cle)); produits.set(cle, p); } return produits.get(cle); };
/** Charge les articles d'un lieu : refs = [[id du modèle, id de la variante], …]. */
async function articles(refs) {
  const mange = (id) => id.startsWith('aliment_'), [F, G] = await Promise.all([refs.some(([id]) => !mange(id)) ? fiches() : null, refs.some(([id]) => mange(id)) ? garder('aliments', () => lire(`${ALIMENTS}aliments.json`, 'json')) : null]);
  return Promise.all(refs.map(async ([id, v]) => {
    if (mange(id)) {
      const f = G[id], c = f.variantes.find((x) => x.id === v), [loin, pres, etiquette, orm] = await Promise.all([garder(`loin ${id}`, () => pieces(`${ALIMENTS}${id}_loin.glb`)), garder(`pres ${id}`, () => pieces(`${ALIMENTS}${id}.glb`)), garder(`${id} ${v}`, () => texture(`${ALIMENTS}${id}_${v}.webp`)), garder(`orm ${id}`, () => texture(`${ALIMENTS}${id}_orm.webp`, { aniso: 2 }))]);
      return { f, c, id, v, loin, pres, etiquette, orm, bosses: null, prix: c.prix ?? f.prix, net: etiquette };
    }
    const f = F.get(id), c = f.variantes.find((x) => x.id === v), T = `${PRODUITS}textures/`, relief = f.matieres.emballage.normale;
    const [loin, pres, etiquette, orm, bosses] = await Promise.all([garder(`loin ${id}`, () => pieces(`commun/articles/${id}.glb`)), garder(`pres ${id}`, () => pieces(`${PRODUITS}modeles/leger/${id}.glb`)), garder(`${id} ${v}`, () => texture(`${T}512/T_${id}_${v}_C.webp`)), garder(`orm ${id}`, () => texture(`${T}T_${id}_ORM.webp`, { aniso: 2 })), relief ? garder(`relief ${id}`, () => texture(`${T}T_${id}_N.webp`, { aniso: 2 })) : null]);
    return { f, c, id, v, loin, pres, etiquette, orm, bosses, prix: c.prix ?? f.prix };
  }));
}
const nette = (r) => r.net ? Promise.resolve(r.net) : garder(`net ${r.id} ${r.v}`, () => texture(`${PRODUITS}textures/1024/T_${r.id}_${r.v}_C.webp`));
const blanc = new THREE.Color(1, 1, 1);
const matiereArticle = (r, verre, etiquette = r.etiquette) => matiere('ARTICLE', { verre, defs: verre ? {} : { ETIQUETTE: 1, ...(r.bosses ? { RELIEF: 1 } : {}) }, propres: { bornes: { value: new THREE.Vector4(0, r.f.dimensions[2] / 100, 0, 0) }, teinteA: { value: verre ? new THREE.Vector4(0, .05, 0, .16) : new THREE.Vector4(0, .5, 0, 1) }, fond: { value: verre ? lineaire('#eef6ff') : blanc }, etiquette: { value: etiquette }, orm: { value: r.orm }, relief: { value: r.bosses } } });
const portes = new Map();
const porte = (id) => { if (!portes.has(id)) { const p = glb(`../portes/modeles/${id}.glb`); p.catch(() => portes.delete(id)); portes.set(id, p); } return portes.get(id); };

export async function charger(id, suivi = () => {}) {
  let n = 0; const total = 5, un = (p) => p.then((x) => { suivi(++n / total); return x; });
  const [p, carte, images] = await Promise.all([un(paquet(`lieux/${id}.lieu`)), un(texture(`lieux/${id}_lumiere.webp`, { mips: false, aniso: 1 })), un(texture(`lieux/${id}_images.webp`)), un(communs())]);
  const f = p.tete.fiche, noms = [...new Set(f.ouvertures.filter((o) => o.porte && !o.vide).map((o) => o.porte))];
  const [objets, titres, refs] = await un(Promise.all([Promise.all(noms.map(porte)), p.tete.livres ? etageres() : null, p.tete.articles ? articles(p.tete.refs) : null]));
  return new Monde(p, carte, images, new Map(noms.map((m, i) => [m, objets[i]])), titres, refs);
}

/** Livre : couverture, dos, tranche. coin suit les dimensions, dec est fixe (en mètres). */
function geometrieLivre() {
  const C = [], D = [], N = [], Z = [], I = [], E = .0028, B = .0032;
  const face = (P, n, sorte, uv = [[0, 1], [1, 1], [1, 0], [0, 0]]) => { const b = C.length / 3; P.forEach(([x, y, z, a = 0, c = 0, d = 0], i) => { C.push(x, y, z); D.push(a, c, d); N.push(...(Array.isArray(n[0]) ? n[i] : n)); Z.push(sorte, ...uv[i]); }); I.push(b, b + 1, b + 2, b, b + 2, b + 3); };
  for (const s of [1, -1]) { // plats
    const x = s, e = -s * E, o = s > 0 ? 1 : -1, q = (P) => o > 0 ? P : P.slice().reverse(), u = [[0, 1], [1, 1], [1, 0], [0, 0]], uv = o > 0 ? u : u.slice().reverse();
    face(q([[x, 0, 1, 0, 0, -.004], [x, 0, -1], [x, 1, -1], [x, 1, 1, 0, 0, -.004]]), [s, 0, 0], s > 0 ? 2 : 0, uv);
    face(q([[x, 0, -1, e], [x, 0, 1, e], [x, 1, 1, e], [x, 1, -1, e]]), [-s, 0, 0], 0, uv);
    face(q([[x, 1, 1, 0, 0, -.004], [x, 1, -1], [x, 1, -1, e], [x, 1, 1, e, 0, -.004]]), [0, 1, 0], 0, uv); face(q([[x, 0, -1], [x, 0, 1, 0, 0, -.004], [x, 0, 1, e, 0, -.004], [x, 0, -1, e]]), [0, -1, 0], 0, uv);
    face(q([[x, 0, -1], [x, 0, -1, e], [x, 1, -1, e], [x, 1, -1]]), [0, 0, -1], 0, uv);
  }
  const K = 8, arc = (i) => { const a = -1 + 2 * i / K; return [a, .0042 * (1 - a * a) - .004, a]; }; // dos arrondi
  for (let i = 0; i < K; i++) { const [a, za] = arc(i), [b, zb] = arc(i + 1), n = (q) => { const x = q * .75, l = Math.hypot(x, 1); return [x / l, 0, 1 / l]; }, ua = (a + 1) / 2, ub = (b + 1) / 2; face([[a, 0, 1, 0, 0, za], [b, 0, 1, 0, 0, zb], [b, 1, 1, 0, 0, zb], [a, 1, 1, 0, 0, za]], [n(a), n(b), n(b), n(a)], 1, [[ua, 1], [ub, 1], [ub, 0], [ua, 0]]); face([[a, 1, 1, 0, 0, za], [b, 1, 1, 0, 0, zb], [b, 1, 1, 0, 0, -.006], [a, 1, 1, 0, 0, -.006]], [0, 1, 0], 0); }
  const p = E, h = B; // pages
  face([[-1, 1, 1, p, -h, -.005], [1, 1, 1, -p, -h, -.005], [1, 1, -1, -p, -h, h], [-1, 1, -1, p, -h, h]], [0, 1, 0], 3); face([[-1, 0, -1, p, h, h], [1, 0, -1, -p, h, h], [1, 0, 1, -p, h, -.005], [-1, 0, 1, p, h, -.005]], [0, -1, 0], 3); face([[1, 0, -1, -p, h, h], [-1, 0, -1, p, h, h], [-1, 1, -1, p, -h, h], [1, 1, -1, -p, -h, h]], [0, 0, -1], 3);
  const g = new THREE.InstancedBufferGeometry(), at = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(a), k));
  at('coin', C, 3); at('dec', D, 3); at('nor', N, 3); at('zone', Z, 3); at('position', C, 3); g.setIndex(I); return g;
}

export class Monde {
  constructor(p, carte, images, objets, titres, refs) {
    const { tete, corps } = p; let o = p.debut;
    const prendre = (T, n) => { const a = new T(corps.slice(o, o + n * T.BYTES_PER_ELEMENT)); o += n * T.BYTES_PER_ELEMENT; return a; }, aligner = (n) => { o += (4 - n % 4) % 4; };
    this.fiche = tete.fiche; this.titres = titres; this.racine = new THREE.Group();
    const [L, P, H] = this.fiche.dimensions.map((v) => v / 100);
    this.taille = new THREE.Vector3(L, H, P); this.obstacles = []; this.plafonniers = []; this.dehors = []; this.tranche = []; this.jetables = [carte, images];
    const M = tete.matieres, tm = new Float32Array(M.length * 12); // 3 colonnes par matière
    M.forEach((m, i) => tm.set([m[0], m[1], m[2], m[3], m[4], m[5], m[6], m[7], m[8], m[9], m[10], m[11]], i * 12));
    const tableau = (a, l, h, type = THREE.UnsignedByteType) => { const t = new THREE.DataTexture(a, l, h, THREE.RGBAFormat, type); t.needsUpdate = true; this.jetables.push(t); return t; };
    this.uni = { tableMat: tableau(tm, 3, M.length, THREE.FloatType), carte, images, maxi: tete.max };

    for (const c of tete.coque) {
      const v = prendre(Float32Array, c.nv * 12), ix = prendre(Uint32Array, c.ni), g = new THREE.BufferGeometry(), b = new THREE.InterleavedBuffer(v, 12);
      [['position', 3, 0], ['nor', 3, 3], ['tex', 2, 6], ['uvl', 2, 8], ['mt', 2, 10]].forEach(([n, k, d]) => g.setAttribute(n, new THREE.InterleavedBufferAttribute(b, k, d))); g.setIndex(new THREE.BufferAttribute(ix, 1));
      const m = new THREE.Mesh(g, c.nom === 'dehors' || c.nom === 'tranche' ? matiere('CARTE', { propres: {}, defs: { SANSCARTE: 1 } }) : matiere('CARTE')); m.frustumCulled = false; this.racine.add(m);
      ({ haut: this.plafonniers, dehors: this.dehors, tranche: this.tranche })[c.nom]?.push(m);
    }
    const geos = tete.geos.map((g) => {
      const pos = prendre(Int16Array, g.nv * 4), nor = prendre(Int8Array, g.nv * 4), tex = prendre(Int16Array, g.nv * 2), ix = prendre(g.t === 4 ? Uint32Array : Uint16Array, g.ni); aligner(g.ni * g.t); return { ...g, pos, nor, tex, ix };
    });
    const T = new THREE.Matrix4(), Q = new THREE.Quaternion(), Y = new THREE.Vector3(0, 1, 0), un = new THREE.Vector3(1, 1, 1);
    geos.forEach((g, k) => {
      const I = tete.inst.filter((q) => q[0] === k), geo = new THREE.BufferGeometry();
      geo.setAttribute('pos', new THREE.BufferAttribute(g.pos, 4)); geo.setAttribute('nor', new THREE.BufferAttribute(g.nor, 4, true)); geo.setAttribute('tex', new THREE.BufferAttribute(g.tex, 2)); geo.setAttribute('base', new THREE.InstancedBufferAttribute(new Float32Array(I.map((q) => q[5])), 1)); geo.setIndex(new THREE.BufferAttribute(g.ix, 1));
      geo.addGroup(0, g.nt, 0); if (g.ni > g.nt) geo.addGroup(g.nt, g.ni - g.nt, 1);
      const pr = { echelle: { value: g.e } }, m = new THREE.InstancedMesh(geo, [matiere('MEUBLE', { propres: pr }), matiere('MEUBLE', { propres: pr, verre: true })], I.length); m.frustumCulled = false;
      I.forEach((q, i) => m.setMatrixAt(i, T.compose(new THREE.Vector3(q[1], q[2], q[3]), Q.setFromAxisAngle(Y, q[4] * rad), un)));
      this.racine.add(m); if (g.haut) this.plafonniers.push(m);
    });
    this.uni.lumiere = tableau(prendre(Uint8Array, tete.lumiere[0] * tete.lumiere[1] * 4), ...tete.lumiere);
    this.objets = [];
    for (const nom of ['livres', 'articles']) {
      const n = tete[nom], A = prendre(Float32Array, n * 8), l = prendre(Uint8Array, n * 8);
      if (nom === 'livres' && n) this.#livres(n, A, l); else if (n) this.#articles(n, A, l, refs);
    }
    const [nx, ny, nz] = tete.volume, v3 = (a) => { const t = new THREE.Data3DTexture(a, nx, ny, nz); t.format = THREE.RGBAFormat; t.type = THREE.UnsignedByteType; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; this.jetables.push(t); return t; };
    this.uni.volume = v3(prendre(Uint8Array, nx * ny * nz * 4)); this.uni.sens = v3(prendre(Uint8Array, nx * ny * nz * 4));
    this.uni.coinV = new THREE.Vector3(-L / 2, 0, -P); this.uni.tailleV = this.taille;
    this.uni.bMin = new THREE.Vector3(-L / 2, 0, -P); this.uni.bMax = new THREE.Vector3(L / 2, H, 0); this.uni.envPos = new THREE.Vector3(0, Math.min(H * .55, 2.2), -P / 2);
    for (const [x, y, z, sx, sy, h, r] of this.fiche.obstacles) this.#obstacle(x / 100, -y / 100, z / 100, sx / 200, sy / 200, h / 100, r);
    this.#rayons();
    this.#portes(objets);
    this.debutFixes = this.obstacles.length;
    for (const [x, y, z, sx, sy, h, r] of this.fiche.fixes) this.#obstacle(x / 100, -y / 100, z / 100, sx / 200, sy / 200, h / 100, r);
  }

  /** Branche les textures de ce lieu et photographie la pièce pour ses reflets. */
  activer(rendu, scene) {
    for (const [k, v] of Object.entries(this.uni)) commun[k].value = v;
    this.cube ||= new THREE.WebGLCubeRenderTarget(256, { type: THREE.HalfFloatType, generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter });
    const c = new THREE.CubeCamera(.05, 200, this.cube); c.position.copy(this.uni.envPos); c.updateMatrixWorld();
    commun.envForce.value = 0; commun.env.value = null; c.update(rendu, scene); commun.env.value = this.cube.texture; commun.envForce.value = 1;
  }

  #livres(n, A, l) {
    const g = geometrieLivre(), t = new Float32Array(n * 4), c = new Float32Array(n * 4), b = new Float32Array(n * 3), h = new Float32Array(n * 3), m = new THREE.InstancedMesh(g, matiere('LIVRE'), n);
    const T = new THREE.Matrix4(), e = new THREE.Euler(0, 0, 0, 'YZX'), q = new THREE.Quaternion(), un = new THREE.Vector3(1, 1, 1);
    for (let i = 0; i < n; i++) {
      const [x, y, z, rz, ry, k, sens] = A.subarray(i * 8, i * 8 + 8), f = this.titres[k], co = lineaire(f.couleur);
      t.set([f.e / 100, f.h / 100, f.p / 100, k], i * 4); c.set([co.r, co.g, co.b, f.cuir ? 1 : 0], i * 4); for (let j = 0; j < 3; j++) { b[i * 3 + j] = l[i * 8 + j] / 255; h[i * 3 + j] = l[i * 8 + 4 + j] / 255; }
      e.set(sens ? -Math.PI / 2 : 0, rz * rad, -ry * rad); const p = new THREE.Vector3(x, y, z); T.compose(p, q.setFromEuler(e), un); m.setMatrixAt(i, T);
      this.objets.push({ sorte: 'livre', i, maillage: m, matrice: T.clone(), nom: f.titre, detail: `${f.auteur}, ${f.maison}`, fiche: f, position: p, quaternion: q.clone(), demi: new THREE.Vector3(f.e / 200, f.h / 200, f.p / 200) });
    }
    [['taille', t, 4], ['teinteL', c, 4], ['bas', b, 3], ['haut', h, 3]].forEach(([k, a, s]) => g.setAttribute(k, new THREE.InstancedBufferAttribute(a, s)));
    m.frustumCulled = false; this.racine.add(m); this.maillageLivres = m;
  }

  /** Articles en rayon : modèle léger partout, remplacé par le modèle détaillé près du visiteur. */
  #articles(n, A, l, refs) {
    const e = new THREE.Euler(0, 0, 0, 'YZX'), un = new THREE.Vector3(1, 1, 1), rangs = refs.map(() => []);
    for (let k = 0; k < n; k++) {
      const [x, y, z, rz, ry, i] = A.subarray(k * 8, k * 8 + 8), r = refs[i], d = r.f.dimensions, position = new THREE.Vector3(x, y, z), quaternion = new THREE.Quaternion().setFromEuler(e.set(0, rz * rad, -ry * rad));
      const o = { sorte: 'article', i: k, ref: r, rang: rangs[i].length, nom: r.f.nomMarque ? `${r.f.nomMarque} ${r.c.nom}` : r.f.nom, detail: !r.f.nomMarque ? `${r.f.variantes.length > 1 ? `${r.c.nom}${r.prix ? ', ' : ''}` : ''}${r.prix ? `${r.prix.toFixed(2).replace('.', ',')} €` : ''}` : `${r.f.nom}${r.f.contenance ? `, ${r.f.contenance}` : ''}, ${r.prix.toFixed(2).replace('.', ',')} €`, position, quaternion, matrice: new THREE.Matrix4().compose(position, quaternion, un), demi: new THREE.Vector3(d[0] / 200, d[2] / 200, d[1] / 200), lum: Array.from(l.subarray(k * 8, k * 8 + 8), (q) => q / 255) };
      rangs[i].push(o); this.objets.push(o);
    }
    this.rangs = refs.map((r, i) => {
      const O = rangs[i], N = O.length; if (!N) return null;
      const poser = (P) => P.map(({ g, verre }) => {
        const q = new THREE.InstancedBufferGeometry(); q.index = g.index; for (const a of ['position', 'normal', 'uv']) if (g.attributes[a]) q.setAttribute(a, g.attributes[a]);
        for (const a of ['bas', 'haut']) q.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array(N * 4), 4));
        const m = new THREE.InstancedMesh(q, matiereArticle(r, verre), N); m.frustumCulled = false; if (verre) m.renderOrder = 2; this.racine.add(m); return m;
      });
      return { O, loin: poser(r.loin), pres: poser(r.pres) };
    });
    this.#ranger(() => false);
  }
  #ranger(proche) {
    for (const R of this.rangs) {
      if (!R) continue; const L = [[], []]; for (const o of R.O) if (!o.pris) L[proche(o) ? 1 : 0].push(o);
      [R.loin, R.pres].forEach((M, k) => M.forEach((m) => {
        const { bas, haut } = m.geometry.attributes; L[k].forEach((o, i) => { m.setMatrixAt(i, o.matrice); bas.array.set(o.lum.slice(0, 4), i * 4); haut.array.set(o.lum.slice(4), i * 4); });
        m.count = L[k].length; m.visible = m.count > 0; m.instanceMatrix.needsUpdate = bas.needsUpdate = haut.needsUpdate = true;
      }));
    }
  }
  /** À appeler à chaque image : change de niveau de détail quand le visiteur a bougé. */
  suivre(p, portee = 2.3) {
    if (!this.rangs || (this.vu && !this.arefaire && this.vu.distanceToSquared(p) < .12)) return;
    this.vu = p.clone(); this.arefaire = false; const d = portee * portee; this.#ranger((o) => o.position.distanceToSquared(p) < d);
  }
  #enMain(o) {
    const r = o.ref, G = new THREE.Group(), c = Math.sqrt(1 / commun.maxi.value);
    for (const { g, verre } of r.pres) {
      const q = new THREE.InstancedBufferGeometry(); q.index = g.index; for (const a of ['position', 'normal', 'uv']) if (g.attributes[a]) q.setAttribute(a, g.attributes[a]);
      for (const a of ['bas', 'haut']) q.setAttribute(a, new THREE.InstancedBufferAttribute(new Float32Array(4).fill(c), 4));
      const m = new THREE.InstancedMesh(q, matiereArticle(r, verre), 1); m.setMatrixAt(0, new THREE.Matrix4()); m.frustumCulled = false; if (verre) m.renderOrder = 6; G.add(m);
      if (!verre) nette(r).then((t) => { m.material.uniforms.etiquette.value = t; this.auChangement?.(); }).catch(() => {});
    }
    G.position.copy(o.position); G.quaternion.copy(o.quaternion); return G;
  }

  /** Rayons de soleil par les fenêtres de la façade. */
  #rayons() {
    const F = this.fiche.rayons; if (!F?.length) return;
    const P = [], A = [], I = [], d = new THREE.Vector3(.42, -.66, -.62).multiplyScalar(6.2);
    for (const f of F) for (let i = 0; i <= f.n; i++) {
      const x = (f.x - f.l / 2 + f.l * i / f.n) / 100, b = P.length / 3; for (const [y, k] of [[f.z, 0], [f.z + f.h, 0], [f.z + f.h, 1], [f.z, 1]]) { P.push(x + d.x * k, y / 100 + d.y * k, -.02 + d.z * k); A.push(k, y > f.z ? 1 : 0); } I.push(b, b + 1, b + 2, b, b + 2, b + 3);
    }
    const g = new THREE.BufferGeometry(); g.setAttribute('position', new THREE.Float32BufferAttribute(P, 3)); g.setAttribute('uv', new THREE.Float32BufferAttribute(A, 2)); g.setIndex(I);
    const m = new THREE.Mesh(g, new THREE.ShaderMaterial({ glslVersion: THREE.GLSL3, transparent: true, depthWrite: false, side: THREE.DoubleSide, blending: THREE.AdditiveBlending, uniforms: { miroir: commun.miroir }, vertexShader: 'out vec2 u; out float y; void main() { u = uv; y = position.y; gl_Position = projectionMatrix * viewMatrix * vec4(position, 1.); }', fragmentShader: 'in vec2 u; in float y; out vec4 o; uniform float miroir; void main() { if (miroir > .5 || y < 0.) discard; float a = pow(1. - u.x, 1.6) * smoothstep(0., .14, u.y) * smoothstep(1., .86, u.y) * smoothstep(0., .8, y); o = vec4(vec3(1., .82, .55) * a * .05, 1.); }' }));
    m.frustumCulled = false; m.renderOrder = 5; this.racine.add(m); this.soleil = m;
  }

  /** Objet visé au centre de l'écran, à portée de main. */
  viser(cam, portee = 1.9) {
    const o = cam.position, d = new THREE.Vector3(0, 0, -1).applyQuaternion(cam.quaternion), l = new THREE.Vector3(), e = new THREE.Vector3(), q = new THREE.Quaternion(); let mieux = null, t0 = portee;
    for (const b of this.objets) {
      if (b.pris) continue;
      l.subVectors(o, b.position); if (l.lengthSq() > (portee + .4) ** 2) continue;
      q.copy(b.quaternion).invert(); l.applyQuaternion(q); l.y -= b.demi.y; e.copy(d).applyQuaternion(q); let a = 0, z = t0;
      for (const k of ['x', 'y', 'z']) { const i = 1 / (e[k] || 1e-9), u = (-b.demi[k] - .004 - l[k]) * i, v = (b.demi[k] + .004 - l[k]) * i; a = Math.max(a, Math.min(u, v)); z = Math.min(z, Math.max(u, v)); }
      if (a < z) { t0 = a; mieux = b; }
    }
    return mieux;
  }
  /** Sort l'objet de son rayon et rend un exemplaire à tenir en main. */
  prendre(b) {
    if (b.sorte === 'article') { b.pris = this.arefaire = true; return this.#enMain(b); }
    b.pris = true; b.maillage.setMatrixAt(b.i, new THREE.Matrix4().makeScale(0, 0, 0)); b.maillage.instanceMatrix.needsUpdate = true;
    const g = new THREE.InstancedBufferGeometry(); g.index = b.maillage.geometry.index; g.groups = b.maillage.geometry.groups; g.instanceCount = 1;
    for (const [k, a] of Object.entries(b.maillage.geometry.attributes)) {
      if (!a.isInstancedBufferAttribute) { g.setAttribute(k, a); continue; }
      const s = a.itemSize, t = new Float32Array(a.array.slice(b.i * s, b.i * s + s)); if (k === 'bas' || k === 'haut') t.fill(Math.sqrt(1 / commun.maxi.value)); g.setAttribute(k, new THREE.InstancedBufferAttribute(t, s));
    }
    const m = new THREE.InstancedMesh(g, b.maillage.material, 1); m.setMatrixAt(0, new THREE.Matrix4()); m.frustumCulled = false; m.position.copy(b.position); m.quaternion.copy(b.quaternion); return m;
  }
  reposer(b) { b.pris = false; if (b.sorte === 'article') { this.arefaire = true; return; } b.maillage.setMatrixAt(b.i, b.matrice); b.maillage.instanceMatrix.needsUpdate = true; }

  /** Les portes gardent leurs battants séparés. */
  #portes(objets) {
    this.portes = [];
    for (const o of this.fiche.ouvertures) {
      const objet = objets.get(o.porte), info = infosPortes.get(o.porte);
      if (!objet || !info) continue;
      const g = new THREE.Group(), zones = (info.variantes[o.coloris || 0] || info.variantes[0]).couleurs.map(lineaire), mobiles = info.mobiles || [];
      const noeuds = mobiles.map((m) => objet.getObjectByName(m.nom)), sauf = new Set(noeuds.filter(Boolean)), plein = matiere('VOLUME'), vitre = matiere('VOLUME', { verre: true });
      const ajouter = (r, parent) => { for (const [k, m] of [['plein', plein], ['vitre', vitre]]) if (r[k]) { const x = new THREE.Mesh(r[k], m); x.frustumCulled = false; parent.add(x); } };
      g.position.set(o.x / 100, o.z / 100, -o.y / 100); g.rotation.y = o.rz * rad; ajouter(reunir(objet, zones, sauf), g);
      const pieces = [], groupes = new Map([[null, g]]);
      objet.updateWorldMatrix(true, true);
      mobiles.forEach((m, i) => {
        const nd = noeuds[i];
        if (!nd) return;
        let parent = nd.parent; while (parent && !sauf.has(parent)) parent = parent.parent;
        const h = new THREE.Group(); (parent || objet).matrixWorld.clone().invert().multiply(nd.matrixWorld).decompose(h.position, h.quaternion, h.scale);
        ajouter(reunir(objet, zones, sauf, nd), h); (groupes.get(parent || null) || g).add(h); groupes.set(nd, h);
        pieces.push({ ...m, noeud: h, position: h.position.clone(), quaternion: h.quaternion.clone(), vers: new THREE.Vector3(...m.axe) });
      });
      this.racine.add(g);
      this.portes.push({
        ...o, groupe: g, pieces, ouverte: false, sens: null, t: 0, centre: new THREE.Vector3(o.x / 100, o.z / 100 + 1.15, -o.y / 100),
        barre: { x: o.x / 100, z: -o.y / 100, bas: o.z / 100, haut: (o.z + o.h) / 100, dx: o.l / 200, dz: .1, c: Math.cos(o.rz * rad), s: Math.sin(o.rz * rad), r: o.l / 200 + .1 },
      });
    }
  }
  actionner(p) { if (p.sens) return; p.sens = p.ouverte ? 'cles_fermer' : 'cles_ouvrir'; p.t = 0; p.ouverte = !p.ouverte; }
  /** Avance les portes en mouvement ; vrai tant qu'il en reste une. */
  animerPortes(dt) {
    let reste = false;
    for (const p of this.portes) {
      if (!p.sens) continue;
      p.t += dt;
      for (const m of p.pieces) {
        if (!m[p.sens]?.length) continue;
        const v = valeur(m[p.sens], p.t, m.courbe);
        if (m.type === 'translation') m.noeud.position.copy(m.position).addScaledVector(m.vers, v);
        else m.noeud.quaternion.setFromAxisAngle(m.vers, v * rad).multiply(m.quaternion);
      }
      if (p.t >= duree({ mobiles: p.pieces }, p.sens)) p.sens = null;
      reste = true;
    }
    return reste;
  }

  #obstacle(x, z, bas, dx, dz, h, r) { this.obstacles.push({ x, z, bas, haut: bas + h, dx, dz, c: Math.cos(r * rad), s: Math.sin(r * rad), r: Math.hypot(dx, dz) }); }

  /** Vue d'ensemble : sans plafond ni lampes suspendues, avec la tranche des murs. */
  maquette(oui) { for (const o of this.plafonniers) o.visible = !oui; for (const o of this.dehors) o.visible = !oui; for (const o of this.tranche) o.visible = oui; }

  /** Déplace un visiteur de rayon r : renvoie sa nouvelle place, repoussée hors des murs et des meubles. */
  avancer(p, dx, dz, r = .24) {
    let x = p.x + dx, z = p.z + dz;
    const murs = this.obstacles.concat(this.portes.filter((q) => !q.ouverte || q.sens).map((q) => q.barre));
    for (let tour = 0; tour < 3; tour++) for (const o of murs) {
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
    for (const o of this.obstacles.slice(this.debutFixes)) {
      if (o.haut > y + .42 || o.haut <= h) continue;
      const ex = x - o.x, ez = z - o.z;
      if (Math.abs(ex * o.c - ez * o.s) <= o.dx + .02 && Math.abs(ex * o.s + ez * o.c) <= o.dz + .02) h = o.haut;
    }
    return h;
  }
  jeter() { for (const t of this.jetables) t.dispose(); this.cube?.dispose(); this.racine.traverse((o) => { if (o.isMesh) o.geometry.dispose(); }); }
}

/** Réunit les maillages d'une porte : opaque et vitré. */
function reunir(objet, zones, sauf, repere = null) {
  objet.updateWorldMatrix(true, true);
  const tas = { plein: [], vitre: [] }, inverse = repere ? repere.matrixWorld.clone().invert() : new THREE.Matrix4();
  (function visite(n) { if (sauf.has(n) && n !== repere) return; if (n.isMesh) (n.material.transparent ? tas.vitre : tas.plein).push(n); n.children.forEach(visite); })(repere || objet);
  const faire = (liste) => {
    if (!liste.length) return null;
    const P = [], N = [], C = [], A = [], I = [], p = new THREE.Vector3(), nm = new THREE.Matrix3(), mat = new THREE.Matrix4();
    for (const m of liste) {
      const { position, normal } = m.geometry.attributes, q = m.material, z = /^zone_([123])$/.exec(q.name), c = z ? zones[z[1] - 1] : q.color, base = P.length / 3, ix = m.geometry.index;
      const bois = z ? c.r > c.g * 1.25 && c.g > c.b * 1.15 && c.r < .7 : /bois/.test(q.name), metal = !z && q.metalness > .5, fil = bois ? 1 : metal ? 3 : 15, verre = q.transparent;
      mat.multiplyMatrices(inverse, m.matrixWorld); nm.getNormalMatrix(mat);
      for (let k = 0; k < position.count; k++) { p.fromBufferAttribute(position, k).applyMatrix4(mat); P.push(p.x, p.y, p.z); p.fromBufferAttribute(normal, k).applyMatrix3(nm).normalize(); N.push(p.x, p.y, p.z); C.push(c.r, c.g, c.b); A.push(q.emissive && q.emissive.r + q.emissive.g + q.emissive.b > 0 ? 1.6 : 0, verre ? .04 : bois ? .42 : q.roughness ?? .5, metal ? 1 : 0, fil); }
      for (let k = 0; k < ix.count; k++) I.push(ix.getX(k) + base);
    }
    const g = new THREE.BufferGeometry(), at = (n, a, k) => g.setAttribute(n, new THREE.BufferAttribute(new Float32Array(a), k));
    at('position', P, 3); at('nor', N, 3); at('teinte', C, 3); at('aspect', A, 4); g.setIndex(I); return g;
  };
  return { plein: faire(tas.plein), vitre: faire(tas.vitre) };
}
