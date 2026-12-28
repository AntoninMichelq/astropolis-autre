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
  ['meuble', 'Meubles'], ['batiment', 'Bâtiments'], ['porte', 'Portes'], ['exterieur', 'Extérieur'], ['decor', 'Décors'], ['produit', 'Produits'], ['aliment', 'Aliments'], ['animal', 'Animaux'], ['vegetation', 'Végétation'], ['objet', 'Objets'], ['vehicule', 'Véhicules'],
  ['marque', 'Marques'], ['texture', 'Textures'], ['son', 'Sons'], ['reference', 'Références'], ['outil', 'Fichiers et outils'], ['autre', 'Autres'],
];

/** Modes de l'inventaire : clé, nom, catégories contenues. Une catégorie inconnue tombe dans le dernier. */
export const MODES = [
  ['habits', 'Habits', ['haut', 'veste', 'bas', 'chaussures', 'tete', 'accessoire']],
  ['meubles', 'Meubles', ['meuble']], ['batiments', 'Bâtiments', ['batiment', 'porte']],
  ['exterieur', 'Extérieur', ['exterieur']],
  ['produits', 'Produits', ['produit']], ['aliments', 'Aliments', ['aliment']], ['animaux', 'Animaux', ['animal']],
  ['vegetation', 'Végétation', ['vegetation']],
  ['personnages', 'Personnages', ['personnage']], ['decors', 'Décors', ['decor']], ['objets', 'Objets', ['objet']],
  ['vehicules', 'Véhicules', ['vehicule']], ['marques', 'Marques', ['marque']],
  ['textures', 'Textures', ['texture']], ['sons', 'Sons', ['son']],
  ['fichiers', 'Fichiers', ['reference', 'outil', 'autre']],
];
export const modeDe = (cat) => (MODES.find(([, , cats]) => cats.includes(cat)) || MODES.at(-1))[0];
const GLOBAUX = ['tout', 'favoris', 'retires'];

/** Lieux des meubles : un même asset peut aller dans plusieurs. */
export const LIEUX = [
  ['salon', 'Salon'], ['cuisine', 'Cuisine'], ['salle_a_manger', 'Salle à manger'], ['chambre', 'Chambre'],
  ['salle_de_bain', 'Salle de bain'], ['bureau', 'Bureau'], ['entree', 'Entrée'], ['buanderie', 'Buanderie'],
  ['parties_communes', 'Parties communes'], ['exterieur', 'Extérieur'],
  ['supermarche', 'Supermarché'], ['vetements', 'Magasin de vêtements'], ['restaurant', 'Restaurant'], ['cafe', 'Café'],
  ['boulangerie', 'Boulangerie'], ['pharmacie', 'Pharmacie'], ['coiffeur', 'Coiffeur'], ['librairie', 'Librairie'],
  ['electronique', 'Électronique'], ['autre_magasin', 'Autre magasin'],
];
/** Lieux en plus pour les bâtiments et leurs portes. */
const LIEUX_BATIMENTS = [
  ['banque', 'Banque'], ['bibliotheque', 'Bibliothèque'], ['boite_de_nuit', 'Boîte de nuit'], ['cinema', 'Cinéma'],
  ['commissariat', 'Commissariat'], ['ecole', 'École'], ['entrepot', 'Entrepôt'], ['epicerie', 'Épicerie'], ['fleuriste', 'Fleuriste'],
  ['garage', 'Garage'], ['gare', 'Gare'], ['hopital', 'Hôpital'], ['hotel', 'Hôtel'], ['jeux_video', 'Jeux vidéo'],
  ['laboratoire', 'Laboratoire'], ['laverie', 'Laverie'], ['mairie', 'Mairie'], ['metro', 'Métro'], ['musee', 'Musée'], ['poste', 'Poste'],
  ['ramen', 'Ramen'], ['salle_concert', 'Salle de concert'], ['salle_sport', 'Salle de sport'], ['studio', 'Studio'], ['tatouage', 'Tatouage'],
  ['theatre', 'Théâtre'], ['tribunal', 'Tribunal'], ['universite', 'Université'], ['usine', 'Usine'], ['veterinaire', 'Vétérinaire'],
  ['agence', 'Agence'], ['amphitheatre', 'Amphithéâtre'], ['animalerie', 'Animalerie'], ['appartement', 'Appartement'], ['arcade', 'Salle d’arcade'],
  ['atelier_artiste', 'Atelier d’artiste'], ['atelier_couture', 'Atelier de couture'], ['bar', 'Bar'], ['barbier', 'Barbier'], ['bijouterie', 'Bijouterie'],
  ['bloc', 'Bloc opératoire'], ['boucherie', 'Boucherie'], ['bowling', 'Bowling'], ['bricolage', 'Bricolage'], ['bureau_direction', 'Bureau de direction'],
  ['caserne', 'Caserne'], ['casino', 'Casino'], ['cave', 'Cave'], ['centre_commercial', 'Centre commercial'], ['chambre_gamer', 'Chambre de gamer'],
  ['chambre_hopital', 'Chambre d’hôpital'], ['chambre_hotel', 'Chambre d’hôtel'], ['chapelle', 'Chapelle'], ['chaussures', 'Magasin de chaussures'],
  ['classe', 'Salle de classe'], ['cuisine_pro', 'Cuisine professionnelle'], ['cybercafe', 'Cybercafé'], ['dentiste', 'Dentiste'], ['disquaire', 'Disquaire'],
  ['dojo', 'Dojo'], ['fast_food', 'Fast-food'], ['galerie', 'Galerie'], ['hall_hotel', 'Hall d’hôtel'], ['hall_immeuble', 'Hall d’immeuble'], ['jouets', 'Jouets'],
  ['karaoke', 'Karaoké'], ['local_technique', 'Local technique'], ['loft', 'Loft'], ['maison_japonaise', 'Maison japonaise'], ['observatoire', 'Observatoire'],
  ['onglerie', 'Onglerie'], ['open_space', 'Open space'], ['opticien', 'Opticien'], ['palier', 'Palier'], ['parking', 'Parking'], ['penthouse', 'Penthouse'],
  ['piscine', 'Piscine'], ['pizzeria', 'Pizzeria'], ['poissonnerie', 'Poissonnerie'], ['pressing', 'Pressing'], ['rame_metro', 'Rame de métro'],
  ['salle_reunion', 'Salle de réunion'], ['salle_serveurs', 'Salle des serveurs'], ['salon_the', 'Salon de thé'], ['spa', 'Spa'], ['station_metro', 'Station de métro'],
  ['studio_musique', 'Studio de musique'], ['studio_tv', 'Studio télé'], ['sushi', 'Sushi'],
];
export const FAMILLES_EXTERIEUR = [
  ['mobilier_urbain', 'Mobilier urbain'], ['signalisation', 'Signalisation'], ['eclairage', 'Éclairage'], ['barrieres', 'Barrières'],
  ['voirie', 'Voirie'], ['transports', 'Transports'], ['jeux', 'Jeux'], ['sport', 'Sport'], ['vegetation', 'Végétation'],
  ['commerce_rue', 'Commerce de rue'], ['proprete', 'Propreté'], ['chantier', 'Chantier'], ['reseaux', 'Réseaux'],
];
/** Magasins où se vendent les produits, dans l'ordre de produits/catalogue.json. */
export const MAGASINS = [
  ['alimentation', 'Alimentation'], ['boulangerie', 'Boulangerie'], ['boucherie', 'Boucherie'], ['poissonnerie', 'Poissonnerie'],
  ['hygiene', 'Entretien et hygiène'], ['pharmacie', 'Pharmacie'], ['electronique', 'Électronique'], ['jeux_video', 'Jeux vidéo'],
  ['coiffeur', 'Coiffeur'], ['beaute', 'Beauté et parfums'], ['bricolage', 'Bricolage'], ['garage', 'Garage'], ['animalerie', 'Animalerie'],
  ['fleuriste', 'Fleuriste'], ['jouets', 'Jouets'], ['disquaire', 'Disquaire'], ['papeterie', 'Papeterie'], ['chaussures', 'Chaussures'],
  ['vetements', 'Vêtements'], ['bijouterie', 'Bijouterie'], ['opticien', 'Opticien'], ['bar', 'Bar et cave'], ['emporter', 'À emporter'],
];
export const FAMILLES_ALIMENTS = [
  ['fruits', 'Fruits'], ['legumes', 'Légumes'], ['viandes', 'Viandes'], ['poissons', 'Poissons et fruits de mer'], ['boulangerie', 'Boulangerie'],
  ['fromages', 'Fromages et œufs'], ['plats', 'Plats'], ['desserts', 'Desserts'], ['boissons', 'Boissons servies'],
];
export const LIEUX_ANIMAUX = [
  ['foret', 'Forêt'], ['ville', 'Ville'], ['domestiques', 'Domestiques'], ['oiseaux', 'Oiseaux'], ['aquatiques', 'Aquatiques'], ['insectes', 'Petites bêtes'],
];
export const FAMILLES_VEGETATION = [
  ['arbres', 'Arbres'], ['coniferes', 'Conifères'], ['tropical', 'Palmiers et bambous'], ['fruitiers', 'Arbres fruitiers'], ['buissons', 'Buissons et haies'],
  ['fleurs', 'Fleurs'], ['herbes', 'Herbes et fougères'], ['champignons', 'Champignons'], ['bois_mort', 'Souches et bois mort'], ['rochers', 'Rochers et mousse'],
  ['eau', 'Plantes d’eau'], ['lianes', 'Lierres et lianes'], ['cultures', 'Cultures'],
];
export const lieuxDe = (cat) => ({ exterieur: FAMILLES_EXTERIEUR, produit: MAGASINS, aliment: FAMILLES_ALIMENTS, animal: LIEUX_ANIMAUX, vegetation: FAMILLES_VEGETATION, batiment: [...LIEUX, ...LIEUX_BATIMENTS], porte: [...LIEUX, ...LIEUX_BATIMENTS] }[cat] || LIEUX);
/** Catégories dont les onglets sont les lieux ; les bâtiments ont les leurs, mais sont trop peu nombreux dans chacun. */
export const parLieu = (cat) => ['meuble', 'exterieur', 'produit', 'aliment', 'animal', 'vegetation'].includes(cat);
export const aDesLieux = (cat) => parLieu(cat) || cat === 'batiment' || cat === 'porte';

export const STYLES = [
  ['', 'Aucun'], ['techwear', 'Techwear'], ['streetwear', 'Streetwear'], ['chic', 'City chic'], ['sport', 'Sport'],
];
export const STYLES_DECO = [
  ['', 'Aucun'], ['moderne', 'Moderne'], ['scandinave', 'Scandinave'], ['industriel', 'Industriel'],
  ['classique', 'Classique'], ['retro', 'Rétro'], ['neon', 'Néon'], ['futuriste', 'Futuriste'], ['realiste', 'Réaliste'], ['naturel', 'Naturel'], ['anime', 'Anime'],
];
export const nomStyle = (s) => libelle([...STYLES, ...STYLES_DECO], s);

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
  const a = { statut: 'a_voir', notes: '', tags: [], corps: [], lieux: [], style: '', marque: '', fichiers: [], ...base };
  for (const champ of ['nom', 'cat', 'style', 'statut', 'notes', 'tags', 'corps', 'lieux', 'marque', 'favori', 'retire', 'image', 'fichiers']) {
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

/** Vrai si l'asset passe tous les filtres. `mode` : clé de MODES, 'tout', 'favoris' ou 'retires' ; `cat` : catégorie ou lieu. */
export function passe(a, { mode = 'tout', cat = '', texte = '', statut = '', style = '', corps = '', famille = '', marque = '' } = {}) {
  if (mode === 'retires') { if (!a.retire) return false; } else if (a.retire) return false;
  if (mode === 'favoris' && !a.favori) return false;
  if (!GLOBAUX.includes(mode) && modeDe(a.cat) !== mode) return false;
  if (cat && !(parLieu(a.cat) ? a.lieux.includes(cat) : a.cat === cat)) return false;
  if (statut && a.statut !== statut) return false;
  if (style && a.style !== style) return false;
  if (famille && a.famille !== famille) return false;
  if (marque && a.marque !== marque) return false;
  if (corps && !a.corps.includes(corps)) return false;
  if (!texte.trim()) return true;
  const foin = plat([a.nom, a.id, libelle(CATEGORIES, a.cat), nomStyle(a.style), a.famille || '', a.marque, a.notes, ...a.tags,
    ...a.lieux.map((l) => libelle(lieuxDe(a.cat), l)),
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
