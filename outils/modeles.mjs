// Compresse les GLB des habits et les range par paquets de quelques modèles dans modeles/*.bin.
// Usage : node outils/modeles.mjs <dossier habits>
// Paquet (gzip) : longueur de la table (4 octets), table JSON { nom: [début, longueur] }, puis les GLB.
import { NodeIO } from '@gltf-transform/core';
import { KHRONOS_EXTENSIONS, EXTMeshoptCompression } from '@gltf-transform/extensions';
import { weld, prune, dedup, meshopt } from '@gltf-transform/functions';
import { MeshoptEncoder } from 'meshoptimizer';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';

const PAR_PAQUET = 6;
const COEURS = 4;

/** Répartit les modèles, catégorie par catégorie, dans l'ordre du catalogue : un ajout ne change que le dernier paquet. */
export function repartir(modeles) {
  const parCat = new Map();
  for (const m of modeles) parCat.set(m.emplacement, [...(parCat.get(m.emplacement) || []), m]);
  const paquets = { corps: { corps_femme: 'glb/corps_femme.glb', corps_homme: 'glb/corps_homme.glb' } };
  for (const [cat, liste] of parCat) {
    liste.forEach((m, i) => {
      const p = `${cat}_${String(Math.floor(i / PAR_PAQUET) + 1).padStart(3, '0')}`;
      paquets[p] ||= {};
      for (const s of m.corps) paquets[p][`${s}_${m.id}`] = m.glb[s];
    });
  }
  return paquets;
}

async function compresser(source, liste, sortie, cache) {
  await MeshoptEncoder.ready;
  const io = new NodeIO().registerExtensions([...KHRONOS_EXTENSIONS, EXTMeshoptCompression]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
  for (const [paquet, contenu] of liste) {
    const table = {}, morceaux = [];
    let debut = 0;
    for (const [nom, fichier] of Object.entries(contenu)) {
      const entree = path.join(source, fichier), garde = path.join(cache, `${nom}.glb`);
      if (!fs.existsSync(garde) || fs.statSync(garde).mtimeMs < fs.statSync(entree).mtimeMs) {
        const doc = await io.read(entree);
        doc.setLogger({ debug() {}, info() {}, warn() {}, error: console.error });
        await doc.transform(dedup(), weld(), prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: 'high' }));
        fs.writeFileSync(garde, await io.writeBinary(doc));
      }
      const glb = fs.readFileSync(garde);
      table[nom] = [debut, glb.length];
      morceaux.push(glb);
      debut += glb.length;
    }
    const entete = Buffer.from(JSON.stringify(table)), longueur = Buffer.alloc(4);
    longueur.writeUInt32LE(entete.length);
    const bin = zlib.gzipSync(Buffer.concat([longueur, entete, ...morceaux]), { level: 9 });
    const cible = path.join(sortie, `${paquet}.bin`);
    if (!fs.existsSync(cible) || !fs.readFileSync(cible).equals(bin)) { fs.writeFileSync(cible, bin); parentPort.postMessage(paquet); }
  }
}

if (!isMainThread) {
  if (workerData?.liste) await compresser(workerData.source, workerData.liste, workerData.sortie, workerData.cache);
} else if (import.meta.filename === path.resolve(process.argv[1] || '')) {
  const source = process.argv[2];
  if (!source) throw new Error('Usage : node outils/modeles.mjs <dossier habits>');
  const racine = path.join(import.meta.dirname, '..');
  const sortie = path.join(racine, 'modeles'), cache = path.join(racine, 'node_modules', '.cache-glb');
  fs.mkdirSync(sortie, { recursive: true });
  fs.mkdirSync(cache, { recursive: true });
  const paquets = Object.entries(repartir(JSON.parse(fs.readFileSync(path.join(source, 'catalogue.json'))).modeles));
  const changes = [];
  await Promise.all(Array.from({ length: COEURS }, (_, k) => new Promise((ok, ko) => {
    const w = new Worker(import.meta.filename, { workerData: { source, sortie, cache, liste: paquets.filter((_, i) => i % COEURS === k) } });
    w.on('message', (p) => changes.push(p)).on('error', ko).on('exit', (c) => (c ? ko(new Error(`arrêt ${c}`)) : ok()));
  })));
  const enTrop = fs.readdirSync(sortie).filter((f) => !paquets.some(([p]) => `${p}.bin` === f));
  console.log(`${paquets.length} paquets, ${changes.length} changés`);
  if (enTrop.length) console.log('à supprimer :', enTrop.join(' '));
}
