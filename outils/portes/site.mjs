#!/usr/bin/env node
/* Prépare portes/ (modèles compressés, vignettes, donnees.json).
   Usage : node outils/portes/site.mjs <portes (dossier du projet)> <meubles (dossier du projet)> */
import fs from 'node:fs';
import path from 'node:path';
import { NodeIO } from '@gltf-transform/core';
import { ALL_EXTENSIONS } from '@gltf-transform/extensions';
import { dedup, meshopt, prune } from '@gltf-transform/functions';
import { MeshoptDecoder, MeshoptEncoder } from 'meshoptimizer';

const [de, meubles] = process.argv.slice(2), site = path.join(import.meta.dirname, '../../portes');
const MEUBLES = { tapis: 'meuble_tapis_rect_bordure', fauteuil: 'meuble_chaise_coussin_bras', table: 'meuble_table_basse_ronde', lampadaire: 'meuble_lampadaire_tambour_trepied', etagere: 'meuble_bibliotheque_large' };
const ORDRE = ['bibliotheque', 'laverie', 'supermarche', 'immeuble_moderne', 'coffre_fort', 'ramen', 'garage', 'ascenseur_hotel']; // un exemple de chaque sorte d'abord
await Promise.all([MeshoptDecoder.ready, MeshoptEncoder.ready]);
const io = new NodeIO().registerExtensions(ALL_EXTENSIONS).registerDependencies({ 'meshopt.decoder': MeshoptDecoder, 'meshopt.encoder': MeshoptEncoder });
for (const d of ['modeles', 'vignettes']) { fs.rmSync(path.join(site, d), { recursive: true, force: true }); fs.mkdirSync(path.join(site, d), { recursive: true }); }

async function alleger(entree, nom) {
  const doc = await io.read(entree);
  for (const n of doc.getRoot().listNodes()) { // la compression déplace le nœud du maillage : on le sépare du pivot
    const m = n.getMesh();
    if (m) { n.setMesh(null); n.addChild(doc.createNode(`${n.getName()}_maille`).setMesh(m)); }
  }
  await doc.transform(prune({ keepAttributes: true, keepLeaves: true }), dedup({ keepUniqueNames: true }), meshopt({ encoder: MeshoptEncoder, level: 'medium', quantizePosition: 14 }));
  await io.write(path.join(site, 'modeles', `${nom}.glb`), doc);
}

const { modeles } = JSON.parse(fs.readFileSync(path.join(de, 'catalogue.json'), 'utf8'));
const rang = (m) => { const i = ORDRE.indexOf(m.id.slice(6)); return i < 0 ? 99 : i; };
const lieu = (nom) => { const n = nom.replace(/^(Rideau métallique|Porte) (de la |du |des |de |d['’])?/, ''); return n[0].toUpperCase() + n.slice(1); };
modeles.sort((a, b) => rang(a) - rang(b));
for (const m of modeles) { await alleger(path.join(de, m.glb), m.id); fs.copyFileSync(path.join(de, m.variantes[0].vignette), path.join(site, 'vignettes', `${m.id}.webp`)); }
for (const [nom, id] of Object.entries(MEUBLES)) await alleger(path.join(meubles, 'glb', `${id}.glb`), nom);
fs.writeFileSync(path.join(site, 'donnees.json'), JSON.stringify(modeles.map((m) => ({
  id: m.id, nom: m.nom, lieu: lieu(m.nom), type: m.ouverture.type, sens: m.ouverture.sens, largeur: m.ouverture.largeur / 100, hauteur: m.ouverture.hauteur / 100, passage: m.ouverture.passage,
  volant: m.mobiles.some((q) => q.nom.startsWith('volant')), interagir: m.points.find((p) => p.nom === 'interagir_1').position,
  mobiles: m.mobiles.filter((q) => q.cles_ouvrir).map(({ nom, type, axe, cles_ouvrir, cles_fermer, courbe }) => ({ nom, type, axe, cles_ouvrir, cles_fermer, courbe })),
  variantes: m.variantes.map(({ nom, couleurs }) => ({ nom, couleurs })),
}))));
console.log(modeles.length, 'portes');
