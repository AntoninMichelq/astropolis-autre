import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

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

test('les articles tiennent sur leur tablette', () => {
  const source = fs.readFileSync(new URL('js/scene.js', D), 'utf8'), rangees = [...source.matchAll(/\[(0\.\d+), '(\w+)', (\d+), (\d)\]/g)];
  assert.equal(rangees.length, 12);
  for (const [, libre, id, n, rangs] of rangees) {
    const [l, , h] = cat.modeles.find((m) => m.id === `produit_${id}`).dimensions;
    assert.ok(l * n <= 101, `${id} : trop large`); assert.ok(h * rangs <= libre * 100, `${id} : trop haut`);
  }
});
