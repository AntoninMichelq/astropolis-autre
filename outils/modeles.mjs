// Compresse les GLB des habits et les range par paquets de quelques modèles dans modeles/*.bin.
// Usage : node outils/modeles.mjs <dossier habits> [--leger <dossier de sortie>]
// --leger : version d'environ 12 % plus légère (positions sur 12 bits, ombrage sur 32 niveaux) pour
// l'inventaire claude.ai, limité à 256 Mio. La sortie par défaut, modeles/, sert au site public.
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

function arrondirCouleurs(doc, niveaux) {
  const valeur = [];
  for (const mesh of doc.getRoot().listMeshes()) for (const prim of mesh.listPrimitives()) {
    const couleurs = prim.getAttribute('COLOR_0');
    for (let i = 0; couleurs && i < couleurs.getCount(); i++) {
      couleurs.getElement(i, valeur);
      couleurs.setElement(i, valeur.map((v) => Math.round(v * (niveaux - 1)) / (niveaux - 1)));
    }
  }
}

async function compresser({ source, liste, sortie, cache, leger }) {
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
        if (leger) arrondirCouleurs(doc, 32);
        await doc.transform(dedup(), weld(), prune({ keepLeaves: true }), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: leger ? 12 : 14 }));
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
  if (workerData?.liste) await compresser(workerData);
} else if (import.meta.filename === path.resolve(process.argv[1] || '')) {
  const [, , source, option, dossier] = process.argv;
  const leger = option === '--leger';
  if (!source || (option && !(leger && dossier))) throw new Error('Usage : node outils/modeles.mjs <dossier habits> [--leger <dossier de sortie>]');
  const racine = path.join(import.meta.dirname, '..');
  const sortie = leger ? path.resolve(dossier) : path.join(racine, 'modeles');
  const cache = path.join(racine, 'node_modules', leger ? '.cache-glb-leger' : '.cache-glb');
  fs.mkdirSync(sortie, { recursive: true });
  fs.mkdirSync(cache, { recursive: true });
  const paquets = Object.entries(repartir(JSON.parse(fs.readFileSync(path.join(source, 'catalogue.json'))).modeles));
  const changes = [];
  await Promise.all(Array.from({ length: COEURS }, (_, k) => new Promise((ok, ko) => {
    const w = new Worker(import.meta.filename, { workerData: { source, sortie, cache, leger, liste: paquets.filter((_, i) => i % COEURS === k) } });
    w.on('message', (p) => changes.push(p)).on('error', ko).on('exit', (c) => (c ? ko(new Error(`arrêt ${c}`)) : ok()));
  })));
  const enTrop = fs.readdirSync(sortie).filter((f) => !paquets.some(([p]) => `${p}.bin` === f));
  console.log(`${paquets.length} paquets, ${changes.length} changés`);
  if (enTrop.length) console.log('à supprimer :', enTrop.join(' '));
}
