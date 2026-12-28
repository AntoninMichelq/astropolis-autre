// Compresse les GLB des habits et les range par paquets de quelques modèles dans modeles/*.bin.
// Usage : node outils/modeles.mjs <dossier du projet> [--leger <dossier de sortie>]
// Lit le catalogue.json de habits/, meubles/, exterieur/, portes/, produits/, vegetation/, animaux/ et aliments/. Les étiquettes des produits suivent leur modèle, sous le nom « modèle/image ».
// --leger : habits environ 40 % plus légers (moins de triangles, positions sur 12 bits, ombrage sur 32 niveaux) pour
// l'inventaire claude.ai, limité à 256 Mio. La sortie par défaut, modeles/, sert au site public.
// Paquet (gzip) : longueur de la table (4 octets), table JSON { nom: [début, longueur] }, puis les GLB.
import { NodeIO } from '@gltf-transform/core';
import { KHRONOS_EXTENSIONS, EXTMeshoptCompression, EXTTextureWebP } from '@gltf-transform/extensions';
import { weld, prune, dedup, dequantize, meshopt, simplify } from '@gltf-transform/functions';
import { MeshoptEncoder, MeshoptSimplifier } from 'meshoptimizer';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import { Worker, isMainThread, workerData, parentPort } from 'node:worker_threads';

const PAR_PAQUET = 6, PAR_PAQUET_OBJETS = 24, PAR_PAQUET_LOURDS = { produit: 8, aliment: 12, animal: 2, vegetation: 12 }; // mêmes valeurs que dans outils/construire.py
const SANS_3D = ['produit', 'vegetation', 'aliment', 'animal']; // absents de la version claude.ai, même liste que dans outils/leger.py
const COEURS = 4;

/** Répartit les modèles, catégorie par catégorie, dans l'ordre du catalogue : un ajout ne change que le dernier paquet. */
export function repartir(modeles, objets = []) {
  const parCat = new Map();
  const ranger = (cat, glb) => parCat.set(cat, [...(parCat.get(cat) || []), glb]);
  for (const m of modeles) ranger(m.emplacement, Object.fromEntries(m.corps.map((s) => [`${s}_${m.id}`, `habits/${m.glb[s]}`])));
  for (const m of objets) ranger(m.type, {
    [m.id]: [`${m.dossier}/${m.glb}`, m.variantes?.some((v) => v.texture) && m.matiere_variante],
    ...Object.fromEntries((m.variantes || []).flatMap((v) => Object.values(v.textures_web || { x: v.texture })).filter(Boolean)
      .map((f) => [`${m.id}/${path.parse(f).name}`, `${m.dossier}/${f}`])),
  });
  const paquets = { corps: { corps_femme: 'habits/glb/corps_femme.glb', corps_homme: 'habits/glb/corps_homme.glb' } };
  for (const [cat, liste] of parCat) {
    const taille = PAR_PAQUET_LOURDS[cat] || (objets.some((m) => m.type === cat) ? PAR_PAQUET_OBJETS : PAR_PAQUET);
    liste.forEach((glb, i) => Object.assign(paquets[`${cat}_${String(Math.floor(i / taille) + 1).padStart(3, '0')}`] ||= {}, glb));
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

/** La quantification déplace le nœud qui porte le maillage : on met celui-ci dans un enfant pour garder le pivot des pièces mobiles. */
function garderPivots(doc) {
  for (const n of doc.getRoot().listNodes()) if (n.getMesh()) { n.addChild(doc.createNode().setMesh(n.getMesh())); n.setMesh(null); }
}

/** L'image de l'étiquette vient de la version choisie : celle du modèle ferait double emploi. */
function sansEtiquette(doc, matiere) {
  for (const m of doc.getRoot().listMaterials()) if (m.getName() === matiere) m.setBaseColorTexture(null);
}

/** Un GLB livré déjà compressé passe tel quel : le refaire abîmerait ses normales. */
function dejaCompresse(fichier) {
  const f = fs.openSync(fichier), tete = Buffer.alloc(20);
  fs.readSync(f, tete, 0, 20, 0);
  const json = Buffer.alloc(tete.readUInt32LE(12));
  fs.readSync(f, json, 0, json.length, 20);
  fs.closeSync(f);
  return json.includes('EXT_meshopt_compression');
}

async function compresser({ source, liste, sortie, cache, leger: version }) {
  await Promise.all([MeshoptEncoder.ready, MeshoptSimplifier.ready]);
  const io = new NodeIO().registerExtensions([...KHRONOS_EXTENSIONS, EXTMeshoptCompression, EXTTextureWebP]).registerDependencies({ 'meshopt.encoder': MeshoptEncoder });
  for (const [paquet, contenu] of liste) {
    const table = {}, morceaux = [];
    let debut = 0;
    for (const [nom, valeur] of Object.entries(contenu)) {
      const [fichier, etiquette] = [valeur].flat(); // etiquette : matière dont l'image change avec la version
      if (fichier.endsWith('.webp') || dejaCompresse(path.join(source, fichier))) {
        const brut = fs.readFileSync(path.join(source, fichier));
        table[nom] = [debut, brut.length];
        morceaux.push(brut);
        debut += brut.length;
        continue;
      }
      const leger = version && fichier.startsWith('habits/'); // les meubles sont déjà légers
      const entree = path.join(source, fichier), garde = path.join(cache, `${nom}.glb`);
      if (!fs.existsSync(garde) || fs.statSync(garde).mtimeMs < fs.statSync(entree).mtimeMs) {
        const doc = await io.read(entree);
        doc.setLogger({ debug() {}, info() {}, warn() {}, error: console.error });
        if (leger) arrondirCouleurs(doc, 32);
        if (etiquette) sansEtiquette(doc, etiquette);
        if (!fichier.startsWith('habits/')) garderPivots(doc);
        const quantifie = doc.getRoot().listExtensionsUsed().some((e) => e.extensionName === 'KHR_mesh_quantization');
        await doc.transform(...(quantifie ? [dequantize()] : []), dedup({ propertyTypes: ['Accessor', 'Mesh', 'Texture'] }), weld(), prune({ keepLeaves: true, keepAttributes: !!etiquette }),
          ...(leger ? [simplify({ simplifier: MeshoptSimplifier, ratio: 0.5, error: 0.0008, lockBorder: true })] : []), meshopt({ encoder: MeshoptEncoder, level: 'high', quantizePosition: leger ? 12 : 14 }));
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
  if (!source || (option && !(leger && dossier))) throw new Error('Usage : node outils/modeles.mjs <dossier du projet> [--leger <dossier de sortie>]');
  const racine = path.join(import.meta.dirname, '..');
  const sortie = leger ? path.resolve(dossier) : path.join(racine, 'modeles');
  const cache = path.join(racine, 'node_modules', leger ? '.cache-glb-leger' : '.cache-glb');
  fs.mkdirSync(sortie, { recursive: true });
  fs.mkdirSync(cache, { recursive: true });
  const lire = (d) => { const f = path.join(source, d, 'catalogue.json'); return fs.existsSync(f) ? JSON.parse(fs.readFileSync(f)).modeles : []; };
  const paquets = Object.entries(repartir(lire('habits'), ['meubles', 'exterieur', 'portes', 'produits', 'vegetation', 'animaux', 'aliments'].flatMap((dossier) => lire(dossier).map((m) => ({ ...m, dossier }))))).filter(([nom]) => !leger || !SANS_3D.includes(nom.replace(/_\d+$/, '')));
  const changes = [];
  await Promise.all(Array.from({ length: COEURS }, (_, k) => new Promise((ok, ko) => {
    const w = new Worker(import.meta.filename, { workerData: { source, sortie, cache, leger, liste: paquets.filter((_, i) => i % COEURS === k) } });
    w.on('message', (p) => changes.push(p)).on('error', ko).on('exit', (c) => (c ? ko(new Error(`arrêt ${c}`)) : ok()));
  })));
  const enTrop = fs.readdirSync(sortie).filter((f) => !paquets.some(([p]) => `${p}.bin` === f));
  console.log(`${paquets.length} paquets, ${changes.length} changés`);
  if (enTrop.length) console.log('à supprimer :', enTrop.join(' '));
}
