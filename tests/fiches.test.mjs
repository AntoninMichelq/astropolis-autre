import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import zlib from 'node:zlib';
import { fusionner, passe, compter, assembler, CATEGORIES, MODES, modeDe } from '../js/fiches.js';

const base = { id: 'haut_x', nom: 'Été', cat: 'haut', style: 'sport', corps: ['femme'], variantes: [{ id: 'noir', nom: 'Noir', couleurs: ['#000000', '#111111', '#222222'] }] };

test('une fiche modifiée se pose sur l’asset sans le changer', () => {
  const a = fusionner(base, { nom: 'Débardeur', coloris: { noir: { nom: 'Encre' }, perso_1: { ajout: true, nom: 'Rouge', couleurs: ['#ff0000', '#000000', '#000000'] } } });
  assert.equal(a.nom, 'Débardeur');
  assert.deepEqual(a.variantes.map((v) => v.nom), ['Encre', 'Rouge']);
  assert.equal(base.variantes[0].nom, 'Noir');
});

test('un coloris modifié puis disparu du catalogue ne revient pas à moitié', () => {
  assert.equal(fusionner(base, { coloris: { ancien: { nom: 'Vieux' } } }).variantes.length, 1);
});

test('recherche sans accents, statuts et assets retirés', () => {
  const a = fusionner(base);
  assert.ok(passe(a, { texte: 'ete noir' }));
  assert.ok(!passe(a, { statut: 'valide' }));
  const r = fusionner(base, { retire: true });
  assert.ok(!passe(r));
  assert.ok(passe(r, { mode: 'retires' }));
  assert.equal(compter([a, r]).a_voir, 2);
});

test('modes, catégories et lieux', () => {
  const haut = fusionner(base), lit = fusionner({ id: 'lit', nom: 'Lit', cat: 'meuble', lieux: ['chambre', 'autre_magasin'] });
  assert.ok(passe(haut, { mode: 'habits', cat: 'haut' }) && !passe(haut, { mode: 'habits', cat: 'veste' }) && !passe(haut, { mode: 'meubles' }));
  assert.ok(passe(lit, { mode: 'meubles', cat: 'autre_magasin' }) && !passe(lit, { mode: 'meubles', cat: 'salon' }) && passe(lit, { mode: 'tout' }));
  const porte = fusionner({ id: 'p', nom: 'Porte', cat: 'porte', lieux: ['hopital'] });
  assert.ok(passe(porte, { mode: 'batiments', cat: 'porte', texte: 'hopital' }) && !passe(porte, { mode: 'batiments', cat: 'batiment' }));
  const banc = fusionner({ id: 'banc', nom: 'Banc', cat: 'exterieur', lieux: ['mobilier_urbain'] });
  assert.ok(passe(banc, { mode: 'exterieur', cat: 'mobilier_urbain', texte: 'mobilier urbain' }) && !passe(banc, { mode: 'meubles' }));
  const canette = fusionner({ id: 'c', nom: 'Canette', cat: 'produit', lieux: ['boissons'] });
  assert.ok(passe(canette, { mode: 'produits', cat: 'boissons' }) && !passe(canette, { mode: 'objets' }));
  assert.ok(passe(fusionner(lit, { lieux: ['salon'] }), { cat: 'salon' }));
  assert.deepEqual(CATEGORIES.filter(([k]) => MODES.filter(([, , c]) => c.includes(k)).length !== 1), []);
  assert.equal(modeDe('inconnue'), 'fichiers');
});

test('règles d’assemblage des habits', () => {
  const haut = { id: 'h', planche: 'haut', cache: ['corps_buste'], cachePar: ['v'] };
  const veste = { id: 'v', planche: 'veste', manches: true, cache: ['corps_bras'] };
  const ceinture = { id: 'c', planche: 'accessoire', sous: 'taille' };
  const seul = assembler([haut, ceinture]);
  assert.equal(seul.cles.rentre, 1);
  assert.equal(seul.cles.sans_veste, 1);
  const deux = assembler([haut, veste, ceinture]);
  assert.deepEqual(deux.visibles.map((a) => a.id), ['v', 'c']);
  assert.ok(!deux.cache.has('corps_buste'));
  assert.deepEqual([deux.cles.sous_veste, deux.cles.sous_manches, deux.cles.sous_capuche, deux.cles.rentre_sous_veste], [1, 1, 0, 1]);
});

test('le catalogue livré est complet', () => {
  const c = JSON.parse(fs.readFileSync(new URL('../donnees/catalogue.json', import.meta.url)));
  const ici = (f) => fs.existsSync(new URL(`../${f}`, import.meta.url));
  const tables = new Map();
  const table = (p) => {
    if (!tables.has(p)) {
      const b = zlib.gunzipSync(fs.readFileSync(new URL(`../modeles/${p}.bin`, import.meta.url)));
      tables.set(p, JSON.parse(b.subarray(4, 4 + b.readUInt32LE(0))));
    }
    return tables.get(p);
  };
  assert.equal(new Set(c.assets.map((a) => a.id)).size, c.assets.length);
  for (const f of Object.keys(c.planches)) assert.ok(ici(`images/planche_${f}.webp`), f);
  for (const a of c.assets) {
    assert.ok(CATEGORIES.some(([k]) => k === a.cat), `${a.id} : catégorie ${a.cat} sans nom`);
    if (a.image) assert.ok(ici(a.image), a.image);
    if (a.cat === 'batiment') assert.ok(a.image && a.liens.length && a.lieux.length, a.id);
    if (a.marque) assert.ok(c.marques.some((m) => m.id === a.marque), `${a.id} : marque ${a.marque} inconnue`);
    if (a.modele) assert.ok(table('corps')[a.modele], a.modele);
    for (const m of a.mobiles || []) assert.ok(['rotation', 'translation'].includes(m.type) && m.axe.length === 3, `${a.id} : pièce ${m.nom}`);
    if (!a.paquet) continue;
    if (!a.planche) assert.ok(table(a.paquet)[a.id] && (a.attente || a.unreal.length) && a.lieux.length, a.id);
    else assert.equal(a.unreal.length, a.corps.length, `${a.id} : un FBX par corps`);
    if (a.planche) for (const s of a.corps) assert.ok(table(a.paquet)[`${s}_${a.id}`], `${s}_${a.id}`);
    for (const v of a.variantes) for (const t of Object.values(v.textures || {})) assert.ok(table(a.paquet)[t], t);
    assert.ok(c.planches[a.feuille] * 12 > a.variantes.at(-1).case, a.id);
    assert.ok(c.planches[a.une[0]] * 12 > a.une[1], a.id);
  }
});
