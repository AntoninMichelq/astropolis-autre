import { STATUTS, CATEGORIES, MODES, STYLES, STYLES_DECO, nomStyle, modeDe, parLieu, aDesLieux, lieuxDe, libelle, emplacement, nomEmplacement, fusionner, passe, compter, estCouleur } from './fiches.js';
import { Magasin } from './magasin.js';

const $ = (id) => document.getElementById(id);
const esc = (t) => String(t ?? '').replace(/[&<>"']/g, (c) => `&#${c.charCodeAt(0)};`);
const magasin = new Magasin();
const ETOILE = '<path d="m12 3 2.7 5.8 6.3.8-4.6 4.4 1.2 6.3L12 17.2l-5.6 3.1 1.2-6.3L3 9.6l6.3-.8z"/>';
/** Les fichiers pour Unreal sont sur une branche à part du repo : ils pèsent trop lourd pour le site. */
const UNREAL = 'https://raw.githubusercontent.com/AntoninMichelq/astropolis-autre/unreal/';
const CORRECTIF = 'https://github.com/AntoninMichelq/astropolis-autre/tree/unreal/habits/correctif';
const SEXES = [['femme', 'Femme'], ['homme', 'Homme']];

let catalogue = { planches: {}, tenues: [], assets: [] };
let bases = new Map();
let assets = [], parId = new Map(), tenues = [];
const SANS_FILTRE = { cat: '', texte: '', statut: '', style: '', corps: '', famille: '', marque: '' };
let filtres = { mode: 'habits', ...SANS_FILTRE }; // cat : une catégorie, un lieu ou 'tenues'
let affiches = 0;        // cartes déjà dessinées, la suite vient au défilement
let ouvert = null;       // { type: 'asset' | 'tenue', id }
let coloris = '';        // coloris affiché dans la fiche
let sexe = 'femme', porte = false;
let clip = ''; // animation jouée par un animal, la première par défaut
let enMouvement = false; // pièces mobiles du meuble ouvertes ou en marche
let selection = null;    // Set quand on choisit plusieurs assets
let scene = null, scenePrete = null;

/* ---------- données ---------- */

function recalculer() {
  const { fiches, tenues: enregistrees } = magasin.donnees;
  const ajouts = Object.entries(fiches).filter(([id, f]) => f.ajout && !bases.has(id)).map(([id]) => ({ id }));
  assets = [...catalogue.assets, ...ajouts].map((b) => fusionner(b, fiches[b.id]));
  parId = new Map(assets.map((a) => [a.id, a]));
  const base = catalogue.tenues.map((t) => ({ ...t, ...enregistrees[t.id] }));
  const ids = new Set(base.map((t) => t.id));
  tenues = [...base, ...Object.entries(enregistrees).filter(([id]) => !ids.has(id)).map(([id, t]) => ({ ...t, id }))]
    .filter((t) => !t.retire && Array.isArray(t.pieces));
}

function modifierFiche(id, champs, fusion = '') {
  const f = { ...magasin.lire('fiches', id), ...champs };
  for (const k of Object.keys(f)) if (f[k] === undefined) delete f[k];
  const vide = !Object.keys(f).some((k) => k !== 'maj');
  return ecrire([['fiches', id, vide ? null : { ...f, maj: Date.now() }]], fusion);
}

function modifierTenue(id, champs, fusion = '') {
  const { id: _, ...t } = tenues.find((x) => x.id === id);
  return ecrire([['tenues', id, { ...t, ...champs, maj: Date.now() }]], fusion);
}

function ecrire(changements, fusion) {
  const ok = magasin.ecrire(changements, { fusion });
  if (!ok) dire('Patiente, l’enregistrement n’est pas encore prêt');
  return ok;
}

const visibles = () => assets.filter((a) => passe(a, filtres));
const varianteDe = (a, id) => a.variantes?.find((v) => v.id === id) || a.variantes?.find((v) => !v.masque) || a.variantes?.[0];

/* ---------- images ---------- */

function decoupe(feuille, i, a) {
  const lignes = catalogue.planches[feuille];
  if (i == null || !lignes) return `<span class="mot">${esc(a.nom)}</span>`;
  const x = (i % 12) / 11 * 100, y = lignes > 1 ? Math.floor(i / 12) / (lignes - 1) * 100 : 0;
  return `<span class="mini" style="background:url(images/planche_${esc(feuille)}.webp) ${x}% ${y}%/1200% ${lignes * 100}%"></span>`;
}

/** Vignette d'un coloris. Le premier coloris a sa case dans une planche à part, plus légère, avec une vue par corps. */
function mini(a, v, s) {
  if (v?.photo) return `<img class="mini" src="${esc(adresse(v.photo))}" alt="">`;
  const origine = bases.get(a.id);
  if (!origine?.variantes || v && v.id !== origine.variantes[0].id && v.case != null) return decoupe(a.feuille, v?.case, a);
  const [feuille, i, vues] = origine.une;
  return decoupe(feuille, s === 'homme' && vues > 1 ? i + 1 : i, a);
}

const adresse = (i) => (/^((interieurs\/)?images\/|\/_blob\/|data:image\/)/.test(i) ? i : '');

function apercu(a) {
  if (a.variantes) return mini(a, varianteDe(a), filtres.corps || (a.corps.includes('femme') ? 'femme' : 'homme'));
  if (a.image) return `<img src="${esc(adresse(a.image))}" alt="" loading="lazy">`;
  return `<span class="mot">${esc(a.nom)}</span>`;
}

const pile = (t) => `<span class="pile">${t.pieces.filter(([p]) => parId.has(p)).slice(0, 4)
  .map(([p, c]) => mini(parId.get(p), varianteDe(parId.get(p), c), t.sexe)).join('')}</span>`;

/* ---------- liste ---------- */

const TOUJOURS = ['habits', 'meubles', 'batiments', 'exterieur']; // modes montrés même vides
const boutons = (lignes, attribut, choisi) => lignes.map(([k, nom, nb]) =>
  `<button data-${attribut}="${esc(k)}" aria-current="${k === choisi}">${esc(nom)}<small>${nb}</small></button>`).join('');

/** Onglets d'un mode : ses catégories, ou les lieux pour les meubles et l'extérieur. */
function onglets(mode) {
  const l = assets.filter((a) => passe(a, { mode }));
  const n = new Map();
  for (const a of l) for (const k of parLieu(a.cat) ? a.lieux : [a.cat]) n.set(k, (n.get(k) || 0) + 1);
  const [, , [premiere]] = MODES.find(([k]) => k === mode);
  const connus = parLieu(premiere) ? lieuxDe(premiere) : CATEGORIES;
  const cles = [...connus.map(([k]) => k).filter((k) => n.has(k)), ...[...n.keys()].filter((k) => !connus.some(([c]) => c === k))];
  const lignes = cles.map((k) => [k, libelle(connus, k), n.get(k)]);
  if (mode === 'habits') lignes.push(['tenues', 'Tenues', tenues.length]);
  return lignes.length > 1 ? [['', 'Tout', l.length], ...lignes] : [];
}

function dessinerCategories() {
  const n = (mode) => assets.filter((a) => passe(a, { mode })).length;
  const retires = n('retires');
  $('categories').innerHTML = boutons([
    ...MODES.map(([k, nom]) => [k, nom, n(k)]).filter(([k, , nb]) => nb || TOUJOURS.includes(k)),
    ['tout', 'Tout', n('tout')], ['favoris', 'Favoris', n('favoris')],
    ...(retires || filtres.mode === 'retires' ? [['retires', 'Retirés', retires]] : []),
  ], 'mode', filtres.mode);
  const sous = MODES.some(([k]) => k === filtres.mode) ? onglets(filtres.mode) : [];
  $('sous').hidden = !sous.length;
  const place = $('sous').scrollLeft;
  $('sous').innerHTML = boutons(sous, 'cat', filtres.cat);
  $('sous').scrollLeft = place;
}

function dessinerStatuts() {
  const base = assets.filter((a) => passe(a, { ...filtres, statut: '' }));
  const n = compter(base);
  $('statuts').innerHTML = `<span class="jauge">${base.length ? STATUTS.map(([k]) => `<i style="--c:var(--${k});flex:${n[k]}"></i>`).join('') : ''}</span>`
    + STATUTS.map(([k, nom]) => `<button data-statut="${k}" style="--c:var(--${k})" aria-pressed="${filtres.statut === k}"><b>${n[k]}</b><i class="point"></i>${nom}</button>`).join('');
}

function carte(a) {
  const nb = a.variantes?.filter((v) => !v.masque).length;
  const actif = selection ? `aria-pressed="${selection.has(a.id)}"` : `aria-current="${ouvert?.id === a.id}"`;
  return `<button class="carte" data-asset="${esc(a.id)}" ${actif}><span class="case">${apercu(a)}`
    + `<i class="point st" style="--c:var(--${esc(a.statut)})" title="${esc(libelle(STATUTS, a.statut))}"></i>`
    + (nb > 1 ? `<span class="nb" title="${nb} coloris">${nb}</span>` : '')
    + (a.favori ? `<svg class="fav" viewBox="0 0 24 24">${ETOILE}</svg>` : '') + `</span>${esc(a.nom)}</button>`;
}

const PAGE = 90;

/** Listes de filtres : seulement ce qui existe dans ce qui est affiché. Une liste vide disparaît. */
function dessinerFiltres() {
  const lister = (champ, id, tous, nommer) => {
    const l = [...new Set(assets.filter((a) => passe(a, { ...filtres, [champ]: '' })).map((a) => a[champ]).filter(Boolean))]
      .map((k) => [k, nommer(k)]).sort((a, b) => a[1].localeCompare(b[1], 'fr'));
    if (filtres[champ] && !l.some(([k]) => k === filtres[champ])) l.unshift([filtres[champ], nommer(filtres[champ])]);
    $(id).hidden = !l.length;
    $(id).innerHTML = options([['', tous], ...l], filtres[champ]);
  };
  lister('famille', 'f-famille', 'Toutes les familles', (k) => k);
  lister('style', 'f-style', 'Tous les styles', nomStyle);
  lister('marque', 'f-marque', 'Toutes les marques', nomMarque);
  $('f-corps').hidden = !filtres.corps && !assets.some((a) => a.corps.length && passe(a, { mode: filtres.mode }));
  $('f-corps').value = filtres.corps;
}

const nomMarque = (k) => catalogue.marques?.find((m) => m.id === k)?.nom || libelle([], k);

function suite() {
  const l = visibles();
  if (filtres.cat === 'tenues' || affiches >= l.length) return;
  $('grille').insertAdjacentHTML('beforeend', l.slice(affiches, affiches + PAGE).map(carte).join(''));
  affiches += PAGE;
}

function dessinerGrille(debut = false) {
  if (debut) affiches = PAGE;
  const enTenues = filtres.cat === 'tenues';
  $('barre').hidden = enTenues || !assets.some((a) => passe(a, { mode: filtres.mode }));
  const focus = document.activeElement?.closest?.('#grille [data-asset]')?.dataset.asset;
  if (enTenues) {
    $('grille').innerHTML = tenues.map((t) => `<button class="carte" data-tenue="${esc(t.id)}" aria-current="${ouvert?.id === t.id}"><span class="case">${pile(t)}</span>${esc(t.nom)}, ${esc(t.sexe)}</button>`).join('')
      || '<div class="vide">Aucune tenue. Touche Ajouter pour en composer une.</div>';
  } else {
    const l = visibles();
    $('grille').innerHTML = l.slice(0, affiches).map(carte).join('')
      || (assets.some((a) => passe(a, { mode: filtres.mode }))
        ? '<div class="vide">Rien ne correspond à ces filtres.<button class="doux" data-effacer>Effacer les filtres</button></div>'
        : `<div class="vide">${filtres.mode === 'favoris' ? 'Aucun favori. Touche l’étoile d’une fiche pour la retrouver ici.' : 'Rien ici pour l’instant.'}</div>`);
  }
  if (focus) $('grille').querySelector(`[data-asset="${CSS.escape(focus)}"]`)?.focus({ preventScroll: true });
}

function dessinerLot() {
  $('lot').hidden = !selection;
  $('choisir').setAttribute('aria-pressed', !!selection);
  $('choisir').textContent = selection ? 'Terminer' : 'Sélectionner';
  if (!selection) return;
  const options = (l) => l.map(([k, n]) => `<option value="${k}">${n}</option>`).join('');
  const n = selection.size, off = n ? '' : 'disabled';
  $('lot').innerHTML = `<strong>${n ? `${n} sélectionné${n > 1 ? 's' : ''}` : 'Touche les assets à modifier'}</strong>
    <button type="button" data-lot="tous">Tout prendre</button>
    <select id="l-statut" data-lot="statut" aria-label="Statut" ${off}><option value="">Statut</option>${options(STATUTS)}</select>
    <select id="l-cat" data-lot="cat" aria-label="Catégorie" ${off}><option value="">Catégorie</option>${options(CATEGORIES)}</select>
    <button type="button" data-lot="retire" ${off}>${filtres.mode === 'retires' ? 'Remettre' : 'Retirer'}</button>`;
}

function dessinerListe(debut = false) { dessinerCategories(); dessinerStatuts(); dessinerFiltres(); dessinerGrille(debut); dessinerLot(); }

/* ---------- fiche ---------- */

const options = (liste, choisi) => liste.map(([k, n]) => `<option value="${esc(k)}" ${k === choisi ? 'selected' : ''}>${esc(n)}</option>`).join('');
const poids = (o) => (o > 1e6 ? `${(o / 1e6).toFixed(1).replace('.', ',')} Mo` : `${Math.max(1, Math.round(o / 1e3))} ko`);

const telecharger = ([f, t]) => `<li><span>${esc(f.split('/').at(-1))} <small>${poids(t)}</small></span><a class="doux" href="${UNREAL}${f.split('/').map(encodeURIComponent).join('/')}" target="_blank" rel="noopener">Télécharger</a></li>`;

function champsAsset(a) {
  const v = varianteDe(a, coloris);
  const categories = CATEGORIES.some(([k]) => k === a.cat) ? CATEGORIES : [...CATEGORIES, [a.cat, libelle(CATEGORIES, a.cat)]];
  const versions = a.reel && !a.zones; // des images par version, pas de teintes à régler
  const visiblesV = a.variantes?.filter((x) => !x.masque).length;
  const infos = [a.contenance, a.prix && `${a.prix.toFixed(2).replace('.', ',')} €`, a.dimensions && `${a.dimensions.join(' × ')} cm (largeur, profondeur, hauteur)`, a.triangles && `${a.triangles.toLocaleString('fr-FR')} triangles`].filter(Boolean).join(', ');
  const enLieux = aDesLieux(a.cat), styles = enLieux ? STYLES_DECO : STYLES;
  const lieux = [...lieuxDe(a.cat), ...a.lieux.filter((l) => !lieuxDe(a.cat).some(([k]) => k === l)).map((l) => [l, libelle([], l)])];
  const marque = catalogue.marques?.find((m) => m.id === a.marque);
  const marques = (catalogue.marques || []).filter((m) => m === marque || (a.cat === 'produit' || m.pour === 'produits' ? a.cat === 'produit' && m.pour === 'produits' : enLieux ? m.pour && m.pour !== 'habits' : (m.pour || 'habits') === modeDe(a.cat)));
  const estTexture = ([f]) => a.reel && !f.endsWith('.fbx');
  const modeles = (a.unreal || []).filter((f) => !estTexture(f)), textures = (a.unreal || []).filter(estTexture);
  const exportes = new Set((a.unreal || []).map(([f]) => f.split('/').at(-1)));
  const autres = a.fichiers.filter((f) => !exportes.has(f.split('/').at(-1)));
  return `
  <div class="titre"><input id="c-nom" data-champ="nom" value="${esc(a.nom)}" aria-label="Nom" maxlength="80">
    <button id="favori" class="rond" data-action="favori" aria-pressed="${!!a.favori}" aria-label="Favori"><svg viewBox="0 0 24 24">${ETOILE}</svg></button></div>
  <div class="choix" role="group" aria-label="Statut">${STATUTS.map(([k, n]) => `<button data-mettre="${k}" style="--c:var(--${k})" aria-pressed="${a.statut === k}"><i class="point"></i>${n}</button>`).join('')}</div>
  ${a.liens ? `<div class="rang">${a.liens.map(([texte, url]) => `<a class="doux" href="${esc(url)}" target="_blank" rel="noopener">${esc(texte)}</a>`).join('')}</div>` : ''}
  ${a.unreal ? `<section><h2>Pour Unreal</h2><ul>${modeles.map(telecharger).join('')}</ul>${textures.length ? `<details><summary>${textures.length > 1 ? `${textures.length} textures` : '1 texture'} à poser dessus</summary><ul>${textures.map(telecharger).join('')}</ul></details>` : ''}${a.correctif ? `<p>Avant l’import, passer ce haut au <a href="${CORRECTIF}" target="_blank" rel="noopener">correctif des hauts</a>. Sinon, le bas peut le traverser sous une veste.</p>` : ''}</section>` : ''}
  ${v ? `<section><h2>${versions ? 'Versions' : 'Coloris'}</h2><div class="coloris">${a.variantes.map((x) => `<button data-coloris="${esc(x.id)}" aria-pressed="${x === v}" class="${x.masque ? 'cache' : ''}"><span class="case">${mini(a, x, sexe)}</span>${esc(x.nom)}</button>`).join('')}</div>
    <div class="edition"><label><span>${versions ? 'Nom de la version' : 'Nom du coloris'}</span><input id="c-coloris" data-variante="nom" value="${esc(v.nom)}" maxlength="40"></label>
      ${versions ? '' : `<div class="teintes">${['Principale', 'Secondaire', 'Accent'].slice(0, v.couleurs.length).map((n, i) => (a.zones && !a.zones.includes(i) ? '' : `<label><span>${n}</span><input type="color" id="c-teinte-${i}" data-teinte="${i}" value="${esc(v.couleurs[i])}"></label>`)).join('')}</div>`}
      <div class="rang">${versions ? '' : '<button class="doux" data-action="nouveau-coloris">Nouveau coloris à partir de celui-ci</button>'}
      ${v.ajout ? '<button class="doux danger" data-action="supprimer-coloris">Supprimer</button>'
    : `<button class="doux" data-action="masquer-coloris" ${!v.masque && visiblesV < 2 ? 'disabled' : ''}>${v.masque ? 'Remettre' : 'Retirer'} ${versions ? 'cette version' : 'ce coloris'}</button>`}</div></div></section>` : ''}
  <div class="deux"><label><span>Catégorie</span><select id="c-cat" data-champ="cat">${options(categories, a.cat)}</select></label>
    <label><span>Style</span><select id="c-style" data-champ="style">${options(styles.some(([k]) => k === a.style) ? styles : [...styles, [a.style, nomStyle(a.style)]], a.style)}</select></label></div>
  ${marques.length ? `<label><span>Marque</span><select id="c-marque" data-champ="marque">${options([['', 'Aucune'], ...marques.map((m) => [m.id, m.nom])], a.marque)}</select></label>
  ${marque ? `<div class="marque">${marque.logo ? `<img src="${esc(adresse(marque.logo))}" alt="Logo ${esc(marque.nom)}">` : ''}<p>${esc(marque.phrase)}${a.logo ? '<br>Le logo est visible sur le modèle.' : ''}</p></div>` : ''}` : ''}
  ${enLieux ? `<div><span class="etiquette">${{ exterieur: 'Familles', aliment: 'Familles', animal: 'Familles', vegetation: 'Familles', produit: 'Magasins' }[a.cat] || 'Où le placer'}</span><div class="coches">${lieux.map(([k, n]) => `<label><input type="checkbox" data-lieu-asset="${esc(k)}" ${a.lieux.includes(k) ? 'checked' : ''}>${esc(n)}</label>`).join('')}</div></div>`
    : modeDe(a.cat) === 'habits' || a.corps.length ? `<div><span class="etiquette">Pour qui</span><div class="coches">${SEXES.map(([k, n]) => `<label><input type="checkbox" id="c-corps-${k}" data-corps="${k}" ${a.corps.includes(k) ? 'checked' : ''}>${n}</label>`).join('')}</div></div>` : ''}
  <label><span>Étiquettes, séparées par des virgules</span><input id="c-tags" data-champ="tags" value="${esc(a.tags.join(', '))}"></label>
  <label><span>Notes</span><textarea id="c-notes" data-champ="notes" placeholder="Ce qu’il faut corriger, où l’utiliser…">${esc(a.notes)}</textarea></label>
  ${a.planche ? ajoutTenue(a) : ''}
  ${autres.length ? `<section><h2>${a.unreal ? 'Autres fichiers du projet' : 'Fichiers du projet'}</h2><ul>${autres.map((f) => `<li><span>${esc(f)}</span><button class="doux" data-copier="${esc(f)}">Copier</button></li>`).join('')}</ul></section>` : ''}
  ${infos ? `<p>${infos}</p>` : ''}
  <div class="rang"><button class="doux ${a.retire ? '' : 'danger'}" data-action="retirer">${a.retire ? 'Remettre dans l’inventaire' : 'Retirer de l’inventaire'}</button>
    ${bases.has(a.id) && a.modifie ? '<button class="doux" data-action="origine">Revenir à la fiche d’origine</button>' : ''}</div>`;
}

function ajoutTenue(a) {
  const l = tenues.filter((t) => a.corps.includes(t.sexe));
  return `<label><span>Mettre dans une tenue</span><select id="c-tenue" data-dans-tenue><option value="">Choisir une tenue</option>${l.map((t) => `<option value="${esc(t.id)}">${esc(t.nom)}, ${esc(t.sexe)}</option>`).join('')}</select></label>`;
}

function parFamille(liste, choisi) {
  const groupes = Map.groupBy ? Map.groupBy(liste, (a) => a.famille || 'Autres') : new Map([['Modèles', liste]]);
  return [...groupes].sort(([a], [b]) => a.localeCompare(b, 'fr'))
    .map(([nom, l]) => `<optgroup label="${esc(nom)}">${options(l.map((a) => [a.id, a.nom]), choisi)}</optgroup>`).join('');
}

function champsTenue(t) {
  const habits = assets.filter((a) => a.planche && bases.get(a.id)?.corps.includes(t.sexe));
  const lieux = [...new Set(habits.map(emplacement))];
  return `<input id="c-nom" data-tenue-nom value="${esc(t.nom)}" aria-label="Nom de la tenue" maxlength="80">
  <section>${lieux.map((lieu) => {
    const p = t.pieces.find(([id]) => parId.get(id) && emplacement(parId.get(id)) === lieu), a = p && parId.get(p[0]);
    const choix = habits.filter((x) => emplacement(x) === lieu && (!x.retire || x === a))
    return `<div class="slot"><span class="case">${a ? mini(a, varianteDe(a, p[1]), t.sexe) : ''}</span><span class="etiquette">${esc(nomEmplacement(lieu))}</span>
      <select data-lieu="${esc(lieu)}" id="t-${esc(lieu)}" aria-label="${esc(nomEmplacement(lieu))}"><option value="">Rien</option>${parFamille(choix, a?.id)}</select>
      <select data-lieu-coloris="${esc(lieu)}" id="tc-${esc(lieu)}" aria-label="Coloris" ${a ? '' : 'disabled'}>${a ? options(a.variantes.filter((v) => !v.masque || v.id === p[1]).map((v) => [v.id, v.nom]), varianteDe(a, p[1]).id) : ''}</select></div>`;
  }).join('')}</section>
  <div class="rang"><button class="doux" data-action="copier-tenue">Dupliquer la tenue</button><button class="doux danger" data-action="supprimer-tenue">Supprimer la tenue</button></div>`;
}

/** Libellés du bouton des pièces mobiles, au repos puis actionnées. */
function verbeMobiles(mobiles) {
  const l = mobiles.filter((m) => m.ouvrir !== false);
  if (l.some((m) => /^(porte|tiroir|couvercle|capot|abattant|trappe|volet|battant|vantail|bac|rideau)(_|$)/.test(m.nom))) return ['Ouvrir', 'Fermer'];
  return l.every((m) => m.libre) ? ['Lancer', 'Arrêter'] : ['Actionner', 'Remettre'];
}

function dessinerVues(a) {
  const duo = (l, val, attr) => `<div class="duo">${l.map(([k, n]) => `<button data-${attr}="${k}" aria-pressed="${k === val}">${n}</button>`).join('')}</div>`;
  const base = bases.get(a.id);
  $('vues').innerHTML = a.planche ? duo([['seul', 'Pièce'], ['porte', 'Portée']], porte ? 'porte' : 'seul', 'vue')
    + (base.corps.length > 1 ? duo(SEXES, sexe, 'sexe') : '')
    : a.paquet ? duo([['seul', { batiment: 'Bâtiment', porte: 'Porte', exterieur: 'Objet', produit: 'Produit', aliment: 'Aliment', animal: 'Animal', vegetation: 'Plante' }[a.cat] || 'Meuble'], ['porte', 'À côté d’un perso']], porte ? 'porte' : 'seul', 'vue')
      + (base.mobiles ? `<div class="duo"><button data-mobiles aria-pressed="${enMouvement}">${verbeMobiles(base.mobiles)[+enMouvement]}</button></div>` : '')
      + (base.animations ? duo(base.animations.map((n) => [n, n]), clip || base.animations[0], 'clip') : '') : '';
  const joue = $('vues').querySelector('[data-clip][aria-pressed=true]');
  if (joue) joue.parentElement.scrollLeft = joue.offsetLeft - 60; // la liste des animations peut dépasser l'écran
}

function dessinerFiche() {
  $('fiche').hidden = !ouvert;
  $('page').classList.toggle('ouverte', !!ouvert);
  if (!ouvert) return;
  const element = ouvert.type === 'asset' ? parId.get(ouvert.id) : tenues.find((t) => t.id === ouvert.id);
  if (!element) { fermer(); return; }
  $('champs').innerHTML = ouvert.type === 'asset' ? champsAsset(element) : champsTenue(element);
  if (ouvert.type === 'asset') dessinerVues(element); else $('vues').innerHTML = '';
  if (!magasin.pret) for (const c of $('champs').querySelectorAll('input,select,textarea,button:not([data-coloris],[data-copier])')) c.disabled = true;
}

/** Vrai pendant une frappe ou un choix de couleur : redessiner la fiche ferait perdre le champ. */
const enSaisie = () => document.activeElement?.closest?.('#champs')
  && document.activeElement.matches('textarea,input:not([type=checkbox])');

/* ---------- 3D ---------- */

function preparerScene() {
  scenePrete ||= import('./scene3d.js').then(({ Scene3D }) => { scene = new Scene3D($('scene')); });
  return scenePrete;
}

let demande = 0;
async function montrer(garderVue = false) {
  if (!ouvert) return;
  const ceTour = ++demande;
  let reglage;
  if (ouvert.type === 'tenue') {
    const t = tenues.find((x) => x.id === ouvert.id);
    if (!t) return;
    reglage = { sexe: t.sexe, pieces: t.pieces.filter(([id]) => bases.get(id)?.corps.includes(t.sexe)).map(([id, c]) => piece(parId.get(id), c, t.sexe)) };
  } else {
    const a = parId.get(ouvert.id);
    if (!a) return;
    if (a.planche) reglage = { sexe, seul: !porte, pieces: [piece(a, coloris, sexe)] };
    else if (a.paquet) reglage = { sexe, seul: !porte, objet: true, pieces: [piece(a, coloris, sexe)] };
    else if (a.modele) reglage = { sexe: a.corps[0] || a.modele.slice(6), pieces: [] };
    else {
      $('scene').hidden = true; $('charge').hidden = true;
      $('photo').hidden = !a.image;
      if (a.image) $('photo').src = adresse(a.image);
      $('grand').hidden = !!a.image || !a.variantes; // version claude.ai : pas de place pour tous les modèles
      if (!$('grand').hidden) $('grand').innerHTML = mini(a, varianteDe(a, coloris));
      return;
    }
  }
  $('photo').hidden = $('grand').hidden = true; $('scene').hidden = false;
  const lent = setTimeout(() => { if (ceTour === demande) { $('charge').textContent = 'Chargement du modèle…'; $('charge').hidden = false; } }, 200);
  let rate;
  try { await preparerScene(); if (ceTour === demande) rate = await scene.montrer({ ...reglage, garderVue }); } catch { rate = 1; }
  clearTimeout(lent);
  if (ceTour !== demande) return;
  const mobiles = ouvert.type === 'asset' && bases.get(ouvert.id)?.mobiles;
  if (mobiles && !rate) scene.animer(ouvert.id, mobiles, enMouvement, true);
  const animations = ouvert.type === 'asset' && bases.get(ouvert.id)?.animations;
  if (animations && !rate) scene.jouer(ouvert.id, clip || animations[0]);
  $('charge').textContent = 'Le modèle 3D n’a pas pu se charger';
  $('charge').hidden = !rate;
}
const nomModele = (a, s) => (bases.get(a.id)?.planche ? `${s}_${a.id}` : a.id);
const piece = (a, c, s) => ({ asset: { ...a, cache: bases.get(a.id).cache }, modele: nomModele(a, s), couleurs: varianteDe(a, c).couleurs, textures: varianteDe(a, c).textures });

/* ---------- navigation ---------- */

const enHash = (id) => id.replace(/_/g, '-');
function ouvrir(type, id) {
  location.hash = `${type === 'asset' ? 'a' : 't'}-${enHash(id)}`;
}
const hashListe = () => `m-${filtres.mode}${filtres.cat ? `--${enHash(filtres.cat)}` : ''}`;
function fermer() { location.hash = hashListe(); }

/** Change de mode en gardant la recherche et le statut ; les autres filtres n'ont pas de sens d'un mode à l'autre. */
function changerMode(mode, cat = '') {
  if (mode !== filtres.mode) Object.assign(filtres, { style: '', corps: '', marque: '' });
  Object.assign(filtres, { mode, cat, famille: '' });
}

function suivreHash() {
  const [, type, cle] = /^#([atm])-(.+)$/.exec(location.hash) || [];
  const avant = ouvert?.id;
  if (type === 'a') { const a = assets.find((x) => enHash(x.id) === cle); ouvert = a ? { type: 'asset', id: a.id } : null; if (a && MODES.some(([k]) => k === filtres.mode) && modeDe(a.cat) !== filtres.mode) changerMode(modeDe(a.cat)); }
  else if (type === 't') { const t = tenues.find((x) => enHash(x.id) === cle); ouvert = t ? { type: 'tenue', id: t.id } : null; if (t) changerMode('habits', 'tenues'); }
  else {
    ouvert = null;
    const [mode, cat = ''] = (type === 'm' ? cle : '').split('--');
    if ([...MODES.map(([k]) => k), 'tout', 'favoris', 'retires'].includes(mode) && location.hash !== `#${hashListe()}`) {
      changerMode(mode, onglets(mode).map(([k]) => k).find((k) => enHash(k) === cat) || '');
    }
  }
  if (ouvert && ouvert.id !== avant) {
    enMouvement = false; clip = '';
    const a = bases.get(ouvert.id);
    if (a?.variantes) { coloris = varianteDe(parId.get(a.id)).id; if (a.planche && !a.corps.includes(sexe)) [sexe] = a.corps; }
    $('fiche').scrollTop = 0;
  }
  dessinerListe(); dessinerFiche();
  if (ouvert?.id !== avant) { demande++; montrer(); }
}

function passer(pas) {
  const l = ouvert.type === 'tenue' ? tenues : visibles();
  if (!l.length) return;
  const i = l.findIndex((x) => x.id === ouvert.id);
  // L'asset peut être sorti du filtre après un changement de statut : on repart de sa place dans le catalogue.
  let j = i + pas;
  if (i < 0) {
    const place = assets.findIndex((x) => x.id === ouvert.id);
    const apres = l.findIndex((x) => assets.indexOf(x) > place);
    j = pas > 0 ? (apres < 0 ? 0 : apres) : (apres < 0 ? l.length : apres) - 1;
  }
  ouvrir(ouvert.type, l[(j + l.length) % l.length].id);
}

/* ---------- messages ---------- */

let minuterie;
function dire(t) {
  $('mot').textContent = t; $('mot').classList.add('vu');
  clearTimeout(minuterie); minuterie = setTimeout(() => $('mot').classList.remove('vu'), 2600);
}

function dessinerEtat(texte) {
  const n = assets.filter((a) => !a.retire).length;
  const modes = {
    connexion: `${n} assets. Ouverture de tes fiches…`,
    base: `${n} assets, modifications enregistrées`,
    local: `${n} assets, modifications gardées dans ce navigateur seulement`,
    panne: 'Enregistrement injoignable : tu peux regarder, pas modifier',
  };
  $('etat').textContent = texte || modes[magasin.mode];
  $('etat').classList.toggle('alerte', !!texte || magasin.mode === 'panne');
  $('annuler').disabled = !magasin.pile.length;
  $('sauvegarde').hidden = magasin.mode !== 'local';
  $('ajouter').disabled = $('choisir').disabled = !magasin.pret;
}

/* ---------- coloris ---------- */

function modifierColoris(a, id, champs, fusion) {
  const modifs = { ...magasin.lire('fiches', a.id)?.coloris };
  if (champs) modifs[id] = { ...modifs[id], ...champs }; else delete modifs[id];
  return modifierFiche(a.id, { coloris: Object.keys(modifs).length ? modifs : undefined }, fusion);
}

let teinteEnCours = null;
function enregistrerTeinte() {
  if (!teinteEnCours) return;
  clearTimeout(teinteEnCours.t);
  const { id, variante, couleurs } = teinteEnCours;
  teinteEnCours = null;
  const a = parId.get(id);
  const photo = ouvert?.id === id && scene ? scene.photo(nomModele(a, sexe)) : null;
  modifierColoris(a, variante, { couleurs, ...(photo ? { photo } : {}) }, `teinte ${id} ${variante}`);
}

/* ---------- ajout ---------- */

function formulaireAjout() {
  const tenue = filtres.cat === 'tenues';
  $('f-creer').innerHTML = tenue ? `<h2>Nouvelle tenue</h2>
    <label><span>Nom</span><input id="n-nom" required maxlength="80"></label>
    <label><span>Pour</span><select id="n-sexe">${options(SEXES, sexe)}</select></label>`
    : `<h2>Nouvel asset</h2>
    <label><span>Nom</span><input id="n-nom" required maxlength="80"></label>
    <div class="deux"><label><span>Catégorie</span><select id="n-cat">${options(CATEGORIES, CATEGORIES.some(([k]) => k === filtres.cat) ? filtres.cat : MODES.find(([k]) => k === filtres.mode)?.[2][0] || 'objet')}</select></label>
    <label><span>Style</span><select id="n-style">${options([...STYLES, ...STYLES_DECO.slice(1)], '')}</select></label></div>
    <label><span>Image, facultative</span><input id="n-image" type="file" accept="image/*"></label>
    <label><span>Chemin du fichier, facultatif</span><input id="n-fichier" autocomplete="off"></label>`;
  $('f-creer').innerHTML += '<div class="rang"><button class="plein">Créer</button><button type="button" class="doux" data-fermer>Annuler</button></div>';
  $('creer').showModal();
}

async function reduire(fichier, cote) {
  const url = URL.createObjectURL(fichier);
  try {
    const img = new Image();
    img.src = url;
    await img.decode();
    const k = Math.min(1, cote / Math.max(img.naturalWidth, img.naturalHeight));
    const c = document.createElement('canvas');
    c.width = Math.round(img.naturalWidth * k); c.height = Math.round(img.naturalHeight * k);
    c.getContext('2d').drawImage(img, 0, 0, c.width, c.height);
    return c;
  } finally { URL.revokeObjectURL(url); }
}

async function enregistrerImage(fichier) {
  if (window.claude?.use) {
    const depot = await window.claude.use('assets');
    if (!depot) throw new Error('dépôt indisponible');
    const c = await reduire(fichier, 1400);
    const blob = await new Promise((ok) => c.toBlob(ok, 'image/jpeg', 0.85));
    return `/_blob/${(await depot.upload(blob)).id}`;
  }
  return (await reduire(fichier, 480)).toDataURL('image/jpeg', 0.8);
}

async function creer(e) {
  e.preventDefault();
  const nom = $('n-nom').value.trim();
  if (!nom) return;
  const cle = Date.now().toString(36);
  if ($('n-sexe')) {
    if (ecrire([['tenues', `tenue_${cle}`, { nom, sexe: $('n-sexe').value, pieces: [], maj: Date.now() }]])) { $('creer').close(); ouvrir('tenue', `tenue_${cle}`); }
    return;
  }
  const bouton = $('f-creer').querySelector('.plein');
  bouton.disabled = true;
  let image;
  const fichier = $('n-image').files[0];
  if (fichier) {
    bouton.textContent = 'Envoi de l’image…';
    try { image = await enregistrerImage(fichier); } catch { dire('L’image n’a pas pu être envoyée'); bouton.disabled = false; bouton.textContent = 'Créer'; return; }
  }
  const chemin = $('n-fichier').value.trim(), id = `ajout_${cle}`;
  const ok = ecrire([['fiches', id, {
    ajout: true, nom, cat: $('n-cat').value, style: $('n-style').value, corps: [], ...(parLieu($('n-cat').value) && lieuxDe($('n-cat').value).some(([k]) => k === filtres.cat) ? { lieux: [filtres.cat] } : {}), fichiers: chemin ? [chemin] : [], ...(image ? { image } : {}), maj: Date.now(),
  }]]);
  bouton.disabled = false; bouton.textContent = 'Créer';
  if (ok) { $('creer').close(); ouvrir('asset', id); }
}

/* ---------- sauvegarde ---------- */

function sauvegarder() {
  const lien = document.createElement('a');
  lien.href = URL.createObjectURL(new Blob([JSON.stringify(magasin.donnees)], { type: 'application/json' }));
  lien.download = `inventaire-astropolis-${new Date().toLocaleDateString('sv')}.json`;
  lien.click();
  setTimeout(() => URL.revokeObjectURL(lien.href), 60000);
}

async function restaurer(e) {
  const fichier = e.target.files[0];
  e.target.value = '';
  if (!fichier) return;
  let ok = false;
  try { ok = magasin.restaurer(JSON.parse(await fichier.text())); } catch { /* fichier illisible */ }
  dire(ok ? 'Sauvegarde remise en place' : 'Ce fichier n’est pas une sauvegarde de l’inventaire');
}

/* ---------- actions de la fiche ---------- */

const actions = {
  favori: (a) => modifierFiche(a.id, { favori: a.favori ? undefined : true }),
  retirer: (a) => {
    if (modifierFiche(a.id, { retire: a.retire ? undefined : true })) dire(a.retire ? 'Remis dans l’inventaire' : 'Retiré. Tu le retrouves dans Retirés');
  },
  origine: (a) => { if (ecrire([['fiches', a.id, null]])) { coloris = bases.get(a.id).variantes?.[0].id || ''; dire('Fiche d’origine remise'); montrer(true); } },
  'nouveau-coloris': (a) => {
    const v = varianteDe(a, coloris), id = `perso_${Date.now().toString(36)}`;
    const photo = scene?.photo(nomModele(a, sexe));
    if (modifierColoris(a, id, { ajout: true, nom: `${v.nom} bis`, couleurs: [...v.couleurs], ...(photo ? { photo } : {}) })) {
      coloris = id; dessinerFiche(); $('c-coloris').focus(); $('c-coloris').select();
    }
  },
  'masquer-coloris': (a) => { const v = varianteDe(a, coloris); modifierColoris(a, v.id, { masque: !v.masque }); },
  'supprimer-coloris': (a) => {
    const id = varianteDe(a, coloris).id;
    coloris = a.variantes.find((v) => v.id !== id && !v.masque)?.id || a.variantes[0].id;
    if (modifierColoris(a, id, null)) { dire('Coloris supprimé'); montrer(true); }
  },
};

const actionsTenue = {
  'copier-tenue': (t) => {
    const id = `tenue_${Date.now().toString(36)}`;
    if (ecrire([['tenues', id, { nom: `${t.nom} bis`, sexe: t.sexe, pieces: t.pieces, maj: Date.now() }]])) ouvrir('tenue', id);
  },
  'supprimer-tenue': (t) => {
    const origine = catalogue.tenues.some((x) => x.id === t.id);
    const ok = origine ? modifierTenue(t.id, { retire: true }) : ecrire([['tenues', t.id, null]]);
    if (ok) dire('Tenue supprimée');
  },
};

/** Met une pièce dans une tenue, à la place de celle du même emplacement. Les pièces dont le modèle n'existe plus sont gardées. */
function poser(t, lieu, id, c) {
  const autres = t.pieces.filter(([p]) => !parId.get(p) || emplacement(parId.get(p)) !== lieu);
  return modifierTenue(t.id, { pieces: id ? [...autres, [id, c]] : autres });
}

/* ---------- événements ---------- */

function brancher() {
  const naviguer = (nav, attribut, cible) => $(nav).addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    changerMode(...cible(b.dataset[attribut]));
    affiches = PAGE;
    if (selection) selection = filtres.cat === 'tenues' ? null : new Set();
    location.hash = hashListe();
    suivreHash(); // sans attendre hashchange, pour faire défiler jusqu'au bon onglet
    document.querySelector('main').scrollTop = 0;
    $(nav).querySelector('[aria-current=true]')?.scrollIntoView({ inline: 'center', block: 'nearest' });
  });
  naviguer('categories', 'mode', (mode) => { $('sous').scrollLeft = 0; return [mode]; });
  naviguer('sous', 'cat', (cat) => [filtres.mode, cat]);
  $('statuts').addEventListener('click', (e) => {
    const b = e.target.closest('[data-statut]');
    if (b) { filtres.statut = filtres.statut === b.dataset.statut ? '' : b.dataset.statut; dessinerListe(true); }
  });
  $('recherche').addEventListener('input', (e) => { filtres.texte = e.target.value; dessinerStatuts(); dessinerFiltres(); dessinerGrille(true); });
  $('f-corps').addEventListener('change', (e) => { filtres.corps = e.target.value; if (filtres.corps) sexe = filtres.corps; dessinerListe(true); });
  $('f-style').addEventListener('change', (e) => { filtres.style = e.target.value; dessinerListe(true); });
  $('f-famille').addEventListener('change', (e) => { filtres.famille = e.target.value; dessinerListe(true); });
  $('f-marque').addEventListener('change', (e) => { filtres.marque = e.target.value; dessinerListe(true); });
  new IntersectionObserver((l) => { if (l.at(-1).isIntersecting) suite(); }, { root: document.querySelector('main'), rootMargin: '1200px' }).observe($('suite'));
  $('grille').addEventListener('click', (e) => {
    if (e.target.closest('[data-effacer]')) {
      filtres = { mode: filtres.mode, ...SANS_FILTRE };
      $('recherche').value = '';
      dessinerListe(true); return;
    }
    const b = e.target.closest('.carte');
    if (!b) return;
    if (b.dataset.tenue) { ouvrir('tenue', b.dataset.tenue); return; }
    if (!selection) { ouvrir('asset', b.dataset.asset); return; }
    if (!selection.delete(b.dataset.asset)) selection.add(b.dataset.asset);
    b.setAttribute('aria-pressed', selection.has(b.dataset.asset)); dessinerLot();
  });
  $('choisir').addEventListener('click', () => {
    selection = selection ? null : new Set();
    if (selection && filtres.cat === 'tenues') filtres.cat = '';
    if (ouvert) fermer(); else dessinerListe();
  });
  $('lot').addEventListener('click', (e) => {
    const quoi = e.target.dataset.lot;
    if (quoi === 'tous') { selection = new Set(visibles().map((a) => a.id)); dessinerGrille(); dessinerLot(); }
    if (quoi === 'retire') changerLot({ retire: filtres.mode === 'retires' ? undefined : true });
  });
  $('lot').addEventListener('change', (e) => { if (e.target.value) changerLot({ [e.target.dataset.lot]: e.target.value }); });
  $('annuler').addEventListener('click', () => { if (magasin.annuler()) { dire('Annulé'); montrer(true); } });
  $('sauver').addEventListener('click', sauvegarder);
  $('restaurer').addEventListener('change', restaurer);
  $('ajouter').addEventListener('click', formulaireAjout);
  $('f-creer').addEventListener('submit', creer);
  $('f-creer').addEventListener('click', (e) => { if (e.target.closest('[data-fermer]')) $('creer').close(); });

  $('fermer').addEventListener('click', fermer);
  $('vue').addEventListener('click', (e) => {
    const b = e.target.closest('button');
    if (!b) return;
    if (b.dataset.pas) { passer(+b.dataset.pas); return; }
    if (b.dataset.clip) {
      clip = b.dataset.clip;
      dessinerVues(parId.get(ouvert.id)); scene?.jouer(ouvert.id, clip);
      return;
    }
    if (b.dataset.mobiles !== undefined) {
      enMouvement = !enMouvement;
      dessinerVues(parId.get(ouvert.id)); scene?.animer(ouvert.id, bases.get(ouvert.id).mobiles, enMouvement);
      return;
    }
    if (b.dataset.vue) porte = b.dataset.vue === 'porte'; else if (b.dataset.sexe) sexe = b.dataset.sexe; else return;
    dessinerFiche(); montrer(true);
  });
  $('champs').addEventListener('click', clicFiche);
  $('champs').addEventListener('input', saisieFiche);
  $('champs').addEventListener('change', choixFiche);
  $('champs').addEventListener('focusout', () => setTimeout(() => { if (ouvert && !enSaisie()) { enregistrerTeinte(); dessinerFiche(); } }, 150));
  document.addEventListener('keydown', (e) => { if (e.key === 'Escape' && ouvert && !$('creer').open) fermer(); });
  addEventListener('hashchange', () => { enregistrerTeinte(); suivreHash(); });
  addEventListener('pagehide', () => { enregistrerTeinte(); magasin.vider(); });
}

function changerLot(champs) {
  const changements = [...selection].map((id) => {
    const f = { ...magasin.lire('fiches', id), ...champs, maj: Date.now() };
    for (const k of Object.keys(f)) if (f[k] === undefined) delete f[k];
    return ['fiches', id, f];
  });
  if (!ecrire(changements)) return;
  dire(`${changements.length} asset${changements.length > 1 ? 's modifiés' : ' modifié'}`);
  selection = new Set();
  dessinerListe();
}

async function clicFiche(e) {
  const b = e.target.closest('button');
  if (!b || !ouvert) return;
  if (b.dataset.copier) {
    try { await navigator.clipboard.writeText(b.dataset.copier); dire('Chemin copié'); } catch { dire('Copie refusée par le navigateur'); }
    return;
  }
  if (ouvert.type === 'tenue') { actionsTenue[b.dataset.action]?.(tenues.find((t) => t.id === ouvert.id)); return; }
  enregistrerTeinte();
  const a = parId.get(ouvert.id);
  if (b.dataset.mettre) modifierFiche(a.id, { statut: b.dataset.mettre });
  else if (b.dataset.coloris) { coloris = b.dataset.coloris; dessinerFiche(); const v = varianteDe(a, coloris); if (a.reel && !a.zones) montrer(true); else scene?.recolorer(nomModele(a, sexe), v.couleurs); }
  else actions[b.dataset.action]?.(a);
}

function saisieFiche(e) {
  const c = e.target;
  if (c.dataset.tenueNom !== undefined) { if (c.value.trim()) modifierTenue(ouvert.id, { nom: c.value.trim() }, `nom ${ouvert.id}`); return; }
  if (ouvert.type !== 'asset') return;
  const a = parId.get(ouvert.id), champ = c.dataset.champ;
  if (c.dataset.teinte) {
    if (!estCouleur(c.value)) return;
    const v = varianteDe(a, coloris);
    const couleurs = [...(teinteEnCours?.couleurs || v.couleurs)];
    couleurs[c.dataset.teinte] = c.value;
    clearTimeout(teinteEnCours?.t);
    teinteEnCours = { id: a.id, variante: v.id, couleurs, t: setTimeout(enregistrerTeinte, 400) };
    scene?.recolorer(nomModele(a, sexe), couleurs);
  } else if (c.dataset.variante) {
    if (c.value.trim()) modifierColoris(a, varianteDe(a, coloris).id, { nom: c.value.trim() }, `coloris ${a.id} ${coloris}`);
  } else if (champ === 'nom') { if (c.value.trim()) modifierFiche(a.id, { nom: c.value.trim() }, `nom ${a.id}`); }
  else if (champ === 'notes') modifierFiche(a.id, { notes: c.value }, `notes ${a.id}`);
  else if (champ === 'tags') modifierFiche(a.id, { tags: c.value.split(',').map((t) => t.trim()).filter(Boolean) }, `tags ${a.id}`);
}

function choixFiche(e) {
  const c = e.target;
  if (ouvert.type === 'tenue') {
    const t = tenues.find((x) => x.id === ouvert.id);
    const { lieu, lieuColoris } = c.dataset;
    if (lieu && poser(t, lieu, c.value, c.value && varianteDe(parId.get(c.value)).id)) montrer(true);
    if (lieuColoris) {
      const [id] = t.pieces.find(([p]) => parId.get(p) && emplacement(parId.get(p)) === lieuColoris);
      if (poser(t, lieuColoris, id, c.value)) montrer(true);
    }
    return;
  }
  const a = parId.get(ouvert.id);
  if (['cat', 'style', 'marque'].includes(c.dataset.champ)) modifierFiche(a.id, { [c.dataset.champ]: c.value });
  else if (c.dataset.lieuAsset) modifierFiche(a.id, { lieux: c.checked ? [...a.lieux, c.dataset.lieuAsset] : a.lieux.filter((l) => l !== c.dataset.lieuAsset) });
  else if (c.dataset.corps) modifierFiche(a.id, { corps: SEXES.map(([k]) => k).filter((k) => $(`c-corps-${k}`).checked) });
  else if (c.dataset.dansTenue !== undefined && c.value) {
    const t = tenues.find((x) => x.id === c.value);
    if (poser(t, emplacement(a), a.id, varianteDe(a, coloris).id)) dire(`Ajouté à ${t.nom}`);
  }
}

/* ---------- démarrage ---------- */

function apresChangement() {
  recalculer();
  if (ouvert?.type === 'asset' && !parId.has(ouvert.id) || ouvert?.type === 'tenue' && !tenues.some((t) => t.id === ouvert.id)) { fermer(); return; }
  dessinerListe(); dessinerEtat();
  if (!enSaisie()) dessinerFiche();
}

async function demarrer(reprise) {
  try {
    const r = await fetch('donnees/catalogue.json');
    if (!r.ok) throw new Error(r.status);
    catalogue = await r.json();
  } catch {
    $('etat').textContent = 'Le catalogue n’a pas pu se charger. Vérifie ta connexion puis recharge la page.';
    $('etat').classList.add('alerte');
    return;
  }
  bases = new Map(catalogue.assets.map((a) => [a.id, a]));
  if (reprise?.filtres) {
    filtres = { ...filtres, ...reprise.filtres };
    $('recherche').value = filtres.texte;
  }
  brancher();
  window.claude?.hot?.snapshot?.(() => ({ filtres }));
  affiches = PAGE;
  recalculer(); suivreHash(); dessinerEtat();
  let premier = true;
  magasin.addEventListener('change', () => {
    apresChangement();
    // Un lien direct peut viser un élément créé par l'utilisateur, connu seulement une fois la base lue.
    if (premier) { premier = false; if (!ouvert && /^#[at]-/.test(location.hash)) suivreHash(); else if (ouvert) montrer(true); }
  });
  magasin.addEventListener('mode', () => { dessinerEtat(); if (!enSaisie()) dessinerFiche(); });
  magasin.addEventListener('enregistre', () => dessinerEtat());
  magasin.addEventListener('erreur', () => dessinerEtat('La dernière modification n’a pas pu être enregistrée'));
  magasin.ouvrir();
}

if (window.claude?.hot?.ready) window.claude.hot.ready(demarrer); else demarrer(window.claude?.hot?.data);
