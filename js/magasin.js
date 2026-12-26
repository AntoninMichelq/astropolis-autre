/* Enregistrement des fiches et des tenues.
   Dans l'artifact : base de données partagée entre les appareils.
   Ailleurs (site ouvert depuis le repo) : mémoire du navigateur. */
const CLE = 'astropolis-inventaire';
const COLLECTIONS = ['fiches', 'tenues'];

export class Magasin extends EventTarget {
  mode = 'connexion'; // connexion, base, local, panne
  donnees = { fiches: {}, tenues: {} };
  pile = [];
  #db = null;
  #prets = new Set();
  #attente = new Map();
  #enCours = new Set();

  get pret() { return this.mode === 'base' || this.mode === 'local'; }

  async ouvrir() {
    if (!window.claude?.use) return this.#local();
    const lent = setTimeout(() => this.#mode('panne'), 12000);
    this.#db = await window.claude.use('db').catch(() => null);
    if (!this.#db) { clearTimeout(lent); return this.#local(); }
    for (const col of COLLECTIONS) {
      this.#db.collection(col).onSnapshot((snap) => {
        const recu = Object.fromEntries(snap.docs.map((d) => [d.id, d.data()]));
        // Une écriture en attente ici est plus récente que ce que la base renvoie.
        for (const cle of new Set([...this.#attente.keys(), ...this.#enCours])) {
          const [c, id] = cle.split('/');
          if (c !== col) continue;
          if (this.donnees[col][id]) recu[id] = this.donnees[col][id]; else delete recu[id];
        }
        this.donnees[col] = recu;
        if (!snap.metadata.fromCache) {
          this.#prets.add(col);
          if (this.#prets.size === COLLECTIONS.length) { clearTimeout(lent); this.#mode('base'); }
        }
        this.#dire('change');
      }, () => { clearTimeout(lent); this.#mode('panne'); });
    }
  }

  lire(col, id) { return this.donnees[col][id]; }

  /** Change un ou plusieurs documents. `valeur` null efface. Les frappes proches d'un même champ s'annulent ensemble. */
  ecrire(changements, { fusion = '' } = {}) {
    if (!this.pret) return false;
    const avant = changements.map(([col, id]) => [col, id, this.donnees[col][id] ?? null]);
    const dernier = this.pile.at(-1);
    if (fusion && dernier?.fusion === fusion && Date.now() - dernier.t < 4000) dernier.t = Date.now();
    else this.pile.push({ avant, fusion, t: Date.now() });
    if (this.pile.length > 50) this.pile.shift();
    this.#appliquer(changements);
    return true;
  }

  /** Remet une sauvegarde à la place de tout ce qui est enregistré ici. Peut être annulé. */
  restaurer(sauvegarde) {
    const objet = (x) => x && typeof x === 'object' && !Array.isArray(x);
    if (!COLLECTIONS.every((c) => objet(sauvegarde?.[c]) && Object.values(sauvegarde[c]).every(objet))) return false;
    return this.ecrire(COLLECTIONS.flatMap((c) => [...new Set([...Object.keys(this.donnees[c]), ...Object.keys(sauvegarde[c])])]
      .map((id) => [c, id, sauvegarde[c][id] ?? null])));
  }

  annuler() {
    const p = this.pile.pop();
    if (p) this.#appliquer(p.avant);
    return !!p;
  }

  /** Envoie tout de suite ce qui attend, par exemple quand la page se ferme. */
  vider() { for (const cle of [...this.#attente.keys()]) this.#envoyer(cle); }

  #appliquer(changements) {
    for (const [col, id, valeur] of changements) {
      if (valeur) this.donnees[col] = { ...this.donnees[col], [id]: valeur };
      else { const { [id]: _, ...reste } = this.donnees[col]; this.donnees[col] = reste; }
      if (this.mode === 'base') this.#planifier(`${col}/${id}`);
    }
    if (this.mode === 'local') {
      try { localStorage.setItem(CLE, JSON.stringify(this.donnees)); } catch { this.#dire('erreur'); }
    }
    this.#dire('change');
  }

  #planifier(cle) {
    clearTimeout(this.#attente.get(cle));
    this.#attente.set(cle, setTimeout(() => this.#envoyer(cle), 500));
  }

  async #envoyer(cle, essai = 0) {
    clearTimeout(this.#attente.get(cle));
    if (this.#enCours.has(cle)) { this.#planifier(cle); return; } // une écriture à la fois par document
    this.#attente.delete(cle);
    this.#enCours.add(cle);
    const [col, id] = cle.split('/');
    const valeur = this.donnees[col][id];
    const doc = this.#db.doc(cle);
    let echec = null;
    try { await (valeur ? doc.set(valeur) : doc.delete()); } catch (e) { echec = e; }
    this.#enCours.delete(cle);
    if (!echec) { if (!this.#attente.size && !this.#enCours.size) this.#dire('enregistre'); return; }
    if (echec.code === 'unavailable' && essai < 2 && !this.#attente.has(cle)) {
      this.#attente.set(cle, setTimeout(() => this.#envoyer(cle, essai + 1), 1000 + Math.random() * 1500));
    } else this.#dire('erreur');
  }

  #local() {
    try {
      const d = JSON.parse(localStorage.getItem(CLE));
      if (d?.fiches && d?.tenues) this.donnees = { fiches: d.fiches, tenues: d.tenues };
    } catch { /* première visite */ }
    this.#mode('local');
    this.#dire('change');
  }

  #mode(m) { this.mode = m; this.#dire('mode'); }
  #dire(nom) { this.dispatchEvent(new Event(nom)); }
}
