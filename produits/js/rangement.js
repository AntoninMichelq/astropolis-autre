/* Remplit les meubles d'un magasin : un rayon par meuble, les grands articles en bas. Sans affichage. Unité : le mètre. */
export const LARGEUR = 1, HAUT = 1.36, BAS = 0.14, EP = 0.03, ETAGES = 6;
/** Magasins regroupés dans la page : [adresse, titre, magasins du catalogue] */
const GROUPES = [['alimentation', 'Alimentation'], ['boulangerie', 'Boulangerie'], ['boucherie', 'Boucherie et poissonnerie', ['boucherie', 'poissonnerie']], ['hygiene', 'Entretien et hygiène'], ['pharmacie', 'Pharmacie'], ['coiffeur', 'Coiffeur'], ['beaute', 'Beauté'], ['electronique', 'Électronique'], ['jeux_video', 'Jeux vidéo'], ['bricolage', 'Bricolage'], ['garage', 'Garage'], ['animalerie', 'Animalerie'], ['fleuriste', 'Fleuriste'], ['jouets', 'Jouets'], ['disquaire', 'Disquaire'], ['papeterie', 'Papeterie'], ['mode', 'Mode', ['chaussures', 'vetements', 'bijouterie', 'opticien']], ['bar', 'Bar et cave'], ['emporter', 'À emporter']];
const FROIDS = new Set(['boissons', 'frais', 'cremerie', 'surgeles', 'eaux', 'boucherie', 'poissonnerie', 'bieres']);
const EMPILES = new Set(['pot_ramen', 'conserve', 'boite_sardines', 'camembert_boite', 'pot_houmous', 'pot_glace', 'plaquette_beurre', 'boite_oeufs', 'cire_coiffante', 'patee_chat']);
const TEINTES = [['#1fb6d6', '#ffffff'], ['#ffc629', '#23262f'], ['#ff3b6b', '#ffffff'], ['#6c4bd8', '#ffffff'], ['#12a873', '#ffffff'], ['#ff7a2e', '#23262f']];

export const groupes = (cat) => GROUPES.map(([id, titre, dans = [id]]) => ({ id, titre, modeles: cat.modeles.filter((m) => dans.includes(m.magasin)) })).filter((g) => g.modeles.length);

/** Rangées d'un modèle : assez de place pour une étiquette de prix par version. */
function rangees(m) {
  const [l, , h] = m.dimensions.map((d) => d / 100), n = Math.max(1, Math.min(14, Math.floor((LARGEUR - 0.02) / (l + 0.008)))), id = m.id.replace('produit_', ''), par = Math.min(6, n), R = [], rangs = EMPILES.has(id) ? Math.max(1, Math.min(3, Math.floor(0.24 / h))) : 1, V = m.variantes.map((_, i) => i), k = Math.ceil(V.length / par);
  for (let i = 0; i < k; i++) R.push({ id, v: V.slice(Math.floor(i * V.length / k), Math.floor((i + 1) * V.length / k)), n, rangs, libre: h * rangs + 0.045 });
  return R;
}
export function ranger(modeles, rayons) {
  const M = [], ordre = [...new Set(modeles.map((m) => m.lieux[0]))], place = HAUT - BAS;
  const files = ordre.map((r) => [[r], modeles.filter((m) => m.lieux[0] === r).flatMap(rangees)]), haut = (F) => F.reduce((y, t) => y + t.libre + EP, 0);
  for (let i = 0; i < files.length - 1;) { // deux petits rayons partagent un meuble
    const [a, b] = [files[i], files[i + 1]]; if (a[0].length < 2 && haut(a[1]) < place * 0.6 && haut(a[1]) + haut(b[1]) <= place * 1.02 && FROIDS.has(a[0][0]) === FROIDS.has(b[0][0])) files.splice(i, 2, [[...a[0], ...b[0]], [...a[1], ...b[1]]]); else i++;
  }
  for (const [noms, rangs] of files) {
    const file = rangs.sort((a, b) => b.libre - a.libre), tous = [...file], r = noms[0];
    while (file.length) {
      const T = []; let y = 0; const poser = (t) => { T.push({ ...t }); y += t.libre + EP; }, tient = (t) => T.length < ETAGES && y + t.libre + EP <= place + 1e-6;
      for (let i = 0; i < file.length;) if (tient(file[i])) poser(file.splice(i, 1)[0]); else i++;
      if (!T.length) throw new Error(`${file[0].id} : trop haut pour un meuble`);
      for (let t; y < place - 0.12 && (t = tous.filter((q) => tient(q) && T.filter((o) => o.id === q.id).length < 2).sort((a, b) => T.filter((q) => q.id === a.id).length - T.filter((q) => q.id === b.id).length || b.libre - a.libre)[0]);) poser(t); // les articles reviennent pour finir le meuble
      T.sort((a, b) => b.libre - a.libre); const plus = (place - y) / T.length; for (const t of T) t.libre += plus;
      const [fond, encre] = TEINTES[M.length % TEINTES.length]; M.push({ titre: noms.map((n) => rayons[n]).join(' · '), fond, encre, froid: FROIDS.has(r), tablettes: T });
    }
  }
  return M;
}
