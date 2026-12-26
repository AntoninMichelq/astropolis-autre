#!/usr/bin/env node
/* Compresse les GLB des livres pour le site (meshopt). Usage : node alleger.mjs <livres (dossier du projet)/glb> <livres (site)/modeles> */
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune, resample } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';

const [de, vers] = process.argv.slice(2);
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
fs.mkdirSync(vers, { recursive: true });
for (const f of fs.readdirSync(de).filter((n) => n.endsWith('.glb'))) {
  const doc = await io.read(path.join(de, f));
  await doc.transform(prune({ keepAttributes: true }), dedup({ keepUniqueNames: true }), resample(), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 16, quantizeTexcoord: 14 }));
  await io.write(path.join(vers, f), doc);
}
