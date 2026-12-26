import test from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import { avancer, duree, invitePorte, valeur, viser } from '../portes/js/regles.js';

const portes = JSON.parse(fs.readFileSync(new URL('../portes/donnees.json', import.meta.url)));
const lire = (id) => portes.find((p) => p.id === `porte_${id}`);

test('l’invite suit l’état de la porte', () => {
  const b = lire('bibliotheque');
  assert.equal(invitePorte(b).verbe, 'Ouvrir');
  assert.equal(invitePorte(b, { ouverte: true }).verbe, 'Fermer');
  assert.equal(invitePorte(b, { etat: 'cle' }).mode, 'refus');
  assert.equal(invitePorte(b, { ouverte: true, etat: 'cle' }).mode, 'appui'); // une porte ouverte se referme toujours
  assert.equal(invitePorte(b, { enCours: true }), null);
  assert.equal(invitePorte(lire('coffre_fort')).mode, 'maintien');
  assert.equal(invitePorte(lire('supermarche')).mode, 'auto');
  assert.equal(invitePorte(lire('garage')).verbe, 'Lever');
  assert.equal(invitePorte(lire('ascenseur')).verbe, 'Appeler');
});

test('chaque porte a ses fichiers, s’ouvre puis revient fermée', () => {
  assert.equal(portes.length, 56);
  for (const p of portes) {
    for (const f of [`modeles/${p.id}.glb`, `vignettes/${p.id}.webp`]) assert.ok(fs.existsSync(new URL(`../portes/${f}`, import.meta.url)), f);
    assert.ok(p.mobiles.length && p.variantes.length >= 2 && p.passage[0] >= 60, p.id);
    for (const m of p.mobiles) {
      assert.equal(valeur(m.cles_ouvrir, 0, m.courbe), 0, p.id);
      assert.equal(valeur(m.cles_fermer, duree(p, 'cles_fermer'), m.courbe), 0, p.id);
      assert.equal(valeur(m.cles_ouvrir, 99, m.courbe), valeur(m.cles_fermer, 0, m.courbe), `${p.id} ${m.nom}`);
    }
  }
});

test('le mur arrête, la porte ouverte laisse passer', () => {
  const marche = (x, ouverte, sens = -1) => { let q = [x, -3 * sens]; for (let i = 0; i < 200; i++) q = avancer(q, [0, 0.04 * sens], { passage: 1, ouverte, piece: { l: 5, p: 5 } }); return q[1]; };
  assert.ok(marche(0, false) > 0.3);
  assert.ok(marche(0, true) < -4);
  assert.ok(marche(1.5, true) > 0.3);
  assert.ok(marche(0, false, 1) < -0.3);
  assert.ok(marche(0, true, 1) > 4);
});

test('on vise l’objet à portée le plus centré', () => {
  const a = { id: 'a', distance: 1, ecart: 0.5, portee: 2 }, b = { id: 'b', distance: 1.5, ecart: 0.1, portee: 2 }, c = { id: 'c', distance: 3, ecart: 0, portee: 2 };
  assert.equal(viser([a, b, c]).id, 'b');
  assert.equal(viser([c]), null);
});
