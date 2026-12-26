/* Logique des fiches, sans interface : le catalogue plus les modifications enregistrées. */
export const STATUTS = [
  ['a_voir', 'À voir'],
  ['valide', 'Validé'],
  ['refaire', 'À refaire'],
  ['jeu', 'Dans le jeu'],
];

export const CATEGORIES = [
  ['haut', 'Hauts'], ['veste', 'Vestes'], ['bas', 'Bas'], ['chaussures', 'Chaussures'],
  ['tete', 'Tête'], ['accessoire', 'Accessoires'], ['personnage', 'Personnages'],
  ['texture', 'Textures'], ['reference', 'Références'], ['outil', 'Fichiers et outils'],
  ['decor', 'Décors'], ['vehicule', 'Véhicules'], ['objet', 'Objets'], ['son', 'Sons'], ['autre', 'Autres'],
];

export const STYLES = [
  ['', 'Aucun'], ['techwear', 'Techwear'], ['streetwear', 'Streetwear'], ['chic', 'City chic'], ['sport', 'Sport'],
];

const SOUS = { visage: 'Visage', sac: 'Sac', cou: 'Cou', mains: 'Mains', taille: 'Taille', jambes: 'Jambes', pieds: 'Pieds' };

/** Nom lisible d'une clé, même inconnue : le catalogue peut recevoir de nouvelles catégories. */
export function libelle(liste, cle) {
  const trouve = liste.find(([k]) => k === cle);
  if (trouve) return trouve[1];
  return cle ? cle[0].toUpperCase() + cle.slice(1).replace(/_/g, ' ') : '';
}

export const emplacement = (a) => a.sous || a.planche;
export const nomEmplacement = (e) => SOUS[e] || libelle(CATEGORIES, e);

/** Pose une fiche modifiée par-dessus l'asset d'origine. */
export function fusionner(base, fiche = {}) {
  const a = { statut: 'a_voir', notes: '', tags: [], corps: [], style: '', fichiers: [], ...base };
  for (const champ of ['nom', 'cat', 'style', 'statut', 'notes', 'tags', 'corps', 'favori', 'retire', 'image', 'fichiers']) {
    if (fiche[champ] !== undefined) a[champ] = fiche[champ];
  }
  if (base.note && fiche.notes === undefined) a.notes = base.note;
  if (base.variantes) {
    const modifs = fiche.coloris || {};
    const connus = new Set(base.variantes.map((v) => v.id));
    a.variantes = base.variantes.map((v) => ({ ...v, ...modifs[v.id] }));
    for (const [id, v] of Object.entries(modifs)) {
      if (!connus.has(id) && v.ajout) a.variantes.push({ ...v, id });
    }
  }
  a.modifie = Object.keys(fiche).some((k) => k !== 'maj');
  return a;
}

const plat = (t) => String(t).normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();

/** Vrai si l'asset passe tous les filtres. `cat` : clé, 'tout', 'favoris' ou 'retires'. */
export function passe(a, { cat = 'tout', texte = '', statut = '', style = '', corps = '', famille = '' } = {}) {
  if (cat === 'retires') { if (!a.retire) return false; } else if (a.retire) return false;
  if (cat === 'favoris' && !a.favori) return false;
  if (!['tout', 'favoris', 'retires'].includes(cat) && a.cat !== cat) return false;
  if (statut && a.statut !== statut) return false;
  if (style && a.style !== style) return false;
  if (famille && a.famille !== famille) return false;
  if (corps && !a.corps.includes(corps)) return false;
  if (!texte.trim()) return true;
  const foin = plat([a.nom, a.id, libelle(CATEGORIES, a.cat), libelle(STYLES, a.style), a.famille || '', a.notes, ...a.tags,
    ...(a.variantes || []).filter((v) => !v.masque).map((v) => v.nom)].join(' '));
  return plat(texte).split(/\s+/).filter(Boolean).every((mot) => foin.includes(mot));
}

export function compter(assets) {
  const n = Object.fromEntries(STATUTS.map(([k]) => [k, 0]));
  for (const a of assets) n[a.statut] = (n[a.statut] || 0) + 1;
  return n;
}

/** Règles d'assemblage de habits/catalogue.json : pièces à afficher, clés de forme, parties du corps à cacher. */
export function assembler(portees) {
  const ids = new Set(portees.map((a) => a.id));
  const visibles = portees.filter((a) => !(a.cachePar || []).some((id) => ids.has(id)));
  const un = (f) => visibles.some(f);
  const veste = un((a) => a.planche === 'veste');
  const taille = un((a) => a.sous === 'taille');
  const cles = {
    sous_veste: veste,
    sans_veste: !veste && !un((a) => a.epais),
    sous_capuche: un((a) => a.planche === 'veste' && a.capuche),
    sous_manches: un((a) => a.planche === 'veste' && a.manches),
    taille_large: un((a) => a.planche === 'bas' && a.tailleLarge),
    rentre: taille && !veste,
    rentre_sous_veste: taille && veste,
    dans_chaussures: un((a) => a.planche === 'chaussures'),
    sous_pantalon: un((a) => a.planche === 'bas' && a.couvre),
  };
  for (const k of Object.keys(cles)) cles[k] = Number(cles[k]);
  return { visibles, cles, cache: new Set(visibles.flatMap((a) => a.cache || [])) };
}

export const estCouleur = (c) => /^#[0-9a-f]{6}$/i.test(c);
