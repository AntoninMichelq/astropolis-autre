// Allège les GLB d'un dossier « habits » et les compresse dans modeles/*.bin (gzip).
// Usage : node outils/modeles.mjs <dossier habits> [part] [nombre de parts]
import { NodeIO } from '@gltf-transform/core';
import { KHRONOS_EXTENSIONS } from '@gltf-transform/extensions';
import { quantize, weld, prune, dedup } from '@gltf-transform/functions';
import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';

const [source, part = 0, parts = 1] = process.argv.slice(2);
if (!source) throw new Error('Usage : node outils/modeles.mjs <dossier habits> [part] [parts]');
const sortie = path.join(import.meta.dirname, '..', 'modeles');
fs.mkdirSync(sortie, { recursive: true });

// Un paquet par modèle : le GLB femme puis le GLB homme, à la suite. Chaque GLB porte sa longueur dans son en-tête.
const paquets = new Map([['corps', ['corps_femme.glb', 'corps_homme.glb']]]);
for (const sexe of ['femme', 'homme']) {
  for (const f of fs.readdirSync(path.join(source, 'glb', sexe)).filter((n) => n.endsWith('.glb'))) {
    const nom = f.slice(0, -4);
    paquets.set(nom, [...(paquets.get(nom) || []), `${sexe}/${f}`]);
  }
}

const io = new NodeIO().registerExtensions(KHRONOS_EXTENSIONS);
const silence = { debug() {}, info() {}, warn() {}, error: console.error };
const date = (f) => fs.statSync(f).mtimeMs;
for (const [nom, glbs] of [...paquets].filter((_, i) => i % parts === Number(part))) {
  const entrees = glbs.map((f) => path.join(source, 'glb', f));
  const cible = path.join(sortie, `${nom}.bin`);
  if (fs.existsSync(cible) && entrees.every((f) => date(cible) > date(f))) continue;
  const morceaux = [];
  for (const entree of entrees) {
    const doc = await io.read(entree);
    doc.setLogger(silence);
    await doc.transform(
      dedup(), weld(),
      quantize({ quantizePosition: 14, quantizeNormal: 8, quantizeColor: 8 }),
      prune({ keepLeaves: true }),
    );
    morceaux.push(await io.writeBinary(doc));
  }
  fs.writeFileSync(cible, zlib.gzipSync(Buffer.concat(morceaux), { level: 9 }));
}
