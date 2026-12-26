// Prépare la page interieurs/ : compresse les coques et les modèles utilisés, écrit les fiches des lieux.
// Usage : node outils/interieurs.mjs <dossier du projet>
// Lit interieurs/web/ (coques, lumière, fiches), les catalogues de meubles et leurs GLB. Ne refait que ce qui a changé.
import { NodeIO } from '@gltf-transform/core';
import { KHRONOS_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { weld, prune, dedup, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs';
import path from 'node:path';

const source = process.argv[2];
if (!source) throw new Error('Usage : node outils/interieurs.mjs <dossier du projet>');
const sortie = path.join(import.meta.dirname, '..', 'interieurs');
const lire = (f) => JSON.parse(fs.readFileSync(f));
await MeshoptEncoder.ready;
const io = new NodeIO().registerExtensions([...KHRONOS_EXTENSIONS, EXTMeshoptCompression]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });

const modeles = new Map();
for (const d of ['meubles', 'exterieur', 'interieurs', 'portes', 'livres']) {
  const f = path.join(source, d, 'catalogue.json');
  if (!fs.existsSync(f)) continue;
  const c = lire(f);
  for (const m of c.modeles || c.portes || []) modeles.set(m.id, { ...m, chemin: path.join(source, d, m.glb) });
}

async function compresser(entree, cible, bits) {
  if (fs.existsSync(cible) && fs.statSync(cible).mtimeMs >= fs.statSync(entree).mtimeMs) return 0;
  const doc = await io.read(entree);
  doc.setLogger({ debug() {}, info() {}, warn() {}, error: console.error });
  // la quantification déplace le nœud du maillage : un nœud enfant garde le pivot des pièces mobiles
  for (const n of doc.getRoot().listNodes()) if (n.getMesh()) { n.addChild(doc.createNode().setMesh(n.getMesh())); n.setMesh(null); }
  await doc.transform(dedup({ propertyTypes: ['Accessor', 'Mesh'] }), weld(), prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: bits }));
  fs.writeFileSync(cible, await io.writeBinary(doc));
  return 1;
}

for (const d of ['lieux', 'modeles']) fs.mkdirSync(path.join(sortie, d), { recursive: true });
const web = path.join(source, 'interieurs/web'), liste = [], utiles = new Set();
let faits = 0;
for (const f of fs.readdirSync(web).filter((x) => x.endsWith('.json')).sort()) {
  const p = lire(path.join(web, f)), couleurs = {};
  if (p.porte && modeles.has(p.porte)) utiles.add(p.porte);
  for (const q of p.meubles) {
    const m = modeles.get(q.m);
    if (!m) throw new Error(`${p.id} : ${q.m} absent des catalogues`);
    utiles.add(q.m);
    couleurs[`${q.m}/${q.c}`] = m.variantes.find((v) => v.id === q.c).couleurs;
  }
  const mobiles = Object.fromEntries([...new Set(p.meubles.map((q) => q.m))].map((i) => [i, modeles.get(i).mobiles]).filter(([, m]) => m?.length));
  for (const o of p.ouvertures) {
    const m = modeles.get(o.porte);
    if (!m) continue;
    utiles.add(o.porte);
    o.coloris ||= m.variantes[0].id;
    couleurs[`${o.porte}/${o.coloris}`] = (m.variantes.find((v) => v.id === o.coloris) || m.variantes[0]).couleurs;
    mobiles[o.porte] = m.mobiles;
  }
  const { lumieres, matieres, ...fiche } = p; // servent seulement à Unreal
  fs.writeFileSync(path.join(sortie, 'lieux', f), JSON.stringify({ ...fiche, couleurs, mobiles }));
  fs.copyFileSync(path.join(web, `${p.id}.lum`), path.join(sortie, 'lieux', `${p.id}.lum`));
  faits += await compresser(path.join(web, `${p.id}.glb`), path.join(sortie, 'lieux', `${p.id}.glb`), 14);
  liste.push({ id: p.id, nom: p.nom, genre: p.genre, surface: Math.round(p.dimensions[0] * p.dimensions[1] / 1e4), meubles: p.meubles.length });
}
for (const id of utiles) faits += await compresser(modeles.get(id).chemin, path.join(sortie, 'modeles', `${id}.glb`), 12);
for (const f of fs.readdirSync(path.join(sortie, 'modeles'))) if (!utiles.has(f.slice(0, -4))) fs.unlinkSync(path.join(sortie, 'modeles', f));
fs.writeFileSync(path.join(sortie, 'lieux.json'), '[\n' + liste.map((l) => JSON.stringify(l)).join(',\n') + '\n]\n');
console.log(`${liste.length} lieux, ${utiles.size} modèles, ${faits} fichiers compressés`);
