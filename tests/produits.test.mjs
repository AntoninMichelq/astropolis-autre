import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { groupes, ranger, HAUT, BAS, EP, ETAGES, LARGEUR } from '../produits/js/rangement.js';

const D = new URL('../produits/', import.meta.url), cat = JSON.parse(fs.readFileSync(new URL('catalogue.json', D))), la = (f) => fs.existsSync(new URL(f, D));

test('chaque article a ses modèles, ses étiquettes et ses vignettes', () => {
  assert.ok(cat.modeles.length >= 12);
  for (const m of cat.modeles) {
    const id = m.id.replace('produit_', '');
    assert.ok(la(`modeles/${m.id}.glb`) && la(`modeles/leger/${m.id}.glb`) && la(`textures/T_produit_${id}_ORM.webp`), m.id);
    if (m.matieres.emballage.normale) assert.ok(la(`textures/T_produit_${id}_N.webp`), m.id);
    for (const v of m.variantes) {
      assert.ok(v.prix > 0 && la(v.vignette) && la(v.texture), `${m.id} ${v.id}`);
      for (const t of [1024, 2048]) assert.ok(la(`textures/${t}/T_produit_${id}_${v.id}_C.webp`), `${m.id} ${v.id} ${t}`);
    }
  }
});

test('chaque version de chaque article a sa place dans un magasin, sans dépasser', () => {
  const vus = new Set();
  for (const g of groupes(cat)) for (const m of ranger(g.modeles, cat.rayons)) {
    assert.ok(m.titre && m.tablettes.length <= ETAGES); let y = BAS;
    for (const t of m.tablettes) { const [l, , h] = cat.modeles.find((q) => q.id === `produit_${t.id}`).dimensions; assert.ok(l * t.n <= LARGEUR * 100 + 0.1, `${t.id} : trop large`); assert.ok(h * t.rangs <= t.libre * 100, `${t.id} : trop haut`); assert.ok(t.n >= t.v.length, t.id); for (const v of t.v) vus.add(`${t.id}/${v}`); y += t.libre + EP; }
    assert.ok(y <= HAUT + 1e-6, `${m.titre} : meuble trop haut`);
  }
  assert.equal(vus.size, cat.modeles.reduce((s, m) => s + m.variantes.length, 0));
});
