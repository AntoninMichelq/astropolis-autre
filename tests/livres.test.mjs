import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';

const D = new URL('../livres/', import.meta.url);
const livres = JSON.parse(fs.readFileSync(new URL('donnees.json', D)));
const CLIPS = ['Ouvrir', 'Lecture', 'PageSuivante', 'PagePrecedente', 'Fermer'].flatMap((c) => [`${c}_Debut`, `${c}_Fin`]).sort();

function glb(id) {
  const b = fs.readFileSync(new URL(`modeles/livre_${id}.glb`, D));
  return JSON.parse(b.subarray(20, 20 + b.readUInt32LE(12)));
}

test('chaque livre a ses 12 pages, sa garde et sa vignette', () => {
  assert.equal(new Set(livres.map((l) => l.id)).size, 12);
  for (const l of livres) {
    assert.equal(l.pages.length, 12, l.id);
    for (const n of ['garde', 'vignette', ...l.pages.map((_, i) => `p${String(i + 1).padStart(2, '0')}`)]) assert.ok(fs.statSync(new URL(`pages/${l.id}/${n}.webp`, D)).size > 200, `${l.id}/${n}`);
  }
});

test('chaque modèle a ses 10 animations, ses matières et son squelette', () => {
  for (const { id, format } of livres) {
    const j = glb(id);
    assert.deepEqual(j.animations.map((a) => a.name).sort(), CLIPS, id);
    const m = ['couverture', 'feuille_recto', 'feuille_verso', 'garde', 'page_droite', 'page_gauche', 'tranche', ...(format.signet ? ['signet'] : [])].sort();
    assert.deepEqual(j.materials.map((x) => x.name).sort(), m, id);
    assert.equal(j.skins[0].joints.length, 36, id);
  }
});

test('les textes : apostrophes françaises, balises fermées, chapitres sur de vraies pages', () => {
  for (const l of livres) {
    for (const c of l.chapitres) assert.ok(c.page >= 2 && c.page <= 12 && l.pages[c.page - 1].includes('<h2'), `${l.id} ${c.titre}`);
    for (const p of l.pages) {
      assert.ok(!/<ill |undefined|NaN/.test(p), l.id);
      assert.ok(!p.replace(/<[^>]+>/g, '').includes("'"), l.id);
      for (const b of ['p', 'h2', 'ul', 'ol', 'li', 'b', 'i', 'table', 'svg', 'div']) assert.equal(p.split(new RegExp(`<${b}[ >]`)).length, p.split(`</${b}>`).length, `${l.id} <${b}>`);
    }
  }
});
