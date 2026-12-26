/* Règles des interactions, sans affichage : les mêmes sont à refaire dans Unreal (voir portes/LISEZMOI.md du projet). */

export const ETATS = [['ouvert', 'Libre'], ['cle', 'Fermée à clé'], ['horaires', 'Hors horaires']];
export const DUREE_MAINTIEN = 0.9;

const VERBES = {
  battante: ['Ouvrir', 'Fermer'], glisse: ['Ouvrir', 'Fermer'], automatique: ['Ouvrir', 'Fermer'],
  ascenseur: ['Appeler', 'Fermer'], rideau: ['Lever', 'Baisser'],
};

export const genre = (porte) => VERBES[porte.type] ? porte.type : porte.sens === 'glisse' ? 'glisse' : 'battante';

/** Ce que l'interface affiche devant une porte. mode : appui, maintien, refus ou auto (rien à faire). null : rien à montrer. */
export function invitePorte(porte, { etat = 'ouvert', ouverte = false, enCours = false } = {}) {
  if (enCours) return null;
  const g = genre(porte), [ouvrir, fermer] = VERBES[g], sujet = porte.lieu;
  if (ouverte) return g === 'automatique' || g === 'ascenseur' ? null : { mode: 'appui', verbe: fermer, sujet };
  if (etat === 'cle') return { mode: 'refus', verbe: 'Fermée à clé', sujet, detail: 'Il vous faut une clé', icone: 'cadenas' };
  if (etat === 'horaires') return { mode: 'refus', verbe: 'Fermé', sujet, detail: 'Ouvre à 9 h', icone: 'horloge' };
  if (g === 'automatique') return { mode: 'auto', verbe: 'Porte automatique', sujet };
  return { mode: porte.volant ? 'maintien' : 'appui', verbe: ouvrir, sujet };
}

/** Valeur d'une partie mobile à l'instant t (secondes), d'après ses images clés. */
export function valeur(cles, t, courbe) {
  if (t <= cles[0][0]) return cles[0][1];
  for (let i = 1; i < cles.length; i++) {
    const [a, x] = cles[i - 1], [b, y] = cles[i];
    if (t <= b) { const u = (t - a) / (b - a); return x + (y - x) * (courbe === 'douce' ? u * u * (3 - 2 * u) : u); }
  }
  return cles.at(-1)[1];
}

export const duree = (porte, sens) => Math.max(...porte.mobiles.map((m) => m[sens]?.at(-1)[0] || 0));

/** Déplacement au sol : on glisse le long des murs, on ne passe la porte que si elle est ouverte. En mètres, z > 0 côté rue. */
export function avancer([x, z], [dx, dz], { passage, ouverte, piece, rue = 7 }) {
  const R = 0.28, MUR = 0.1 + R, libre = Math.max(0.05, passage / 2 - R);
  let nx = x + dx, nz = z + dz;
  const dansMur = (q) => Math.abs(q) < MUR;
  if (dansMur(z)) { nx = Math.max(-libre, Math.min(libre, nx)); if (!ouverte) nz = z >= 0 ? Math.max(z, nz) : Math.min(z, nz); }
  else if (dansMur(nz) || Math.sign(nz) !== Math.sign(z)) {
    if (!ouverte || Math.abs(nx) > libre) nz = Math.sign(z) * MUR;
  }
  if (nz > MUR) nx = Math.max(-5, Math.min(5, nx));
  if (nz < -MUR) nx = Math.max(-piece.l / 2 + R, Math.min(piece.l / 2 - R, nx));
  return [nx, Math.max(-0.1 - piece.p + R, Math.min(rue, nz))];
}

/** Choisit l'objet visé : à portée, devant soi, le plus proche du centre du regard. cibles : [{distance, ecart, portee}] */
export function viser(cibles) {
  return cibles.filter((c) => c.distance <= c.portee && c.ecart < 0.62).sort((a, b) => (a.ecart + a.distance * 0.12) - (b.ecart + b.distance * 0.12))[0] || null;
}
