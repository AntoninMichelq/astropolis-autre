"""Forme d'un livre, sans Blender : coupe dans le plan XZ, os, poids et poses.

Le livre est posé fermé sur sa quatrième de couverture. Le dos est à x = 0, le haut des pages vers +Y,
la première de couverture vers +Z. Tout est en centimètres et en radians.
Chaque feuille est une courbe de longueur fixe qui part du dos : raide près du dos, puis à plat sur la pile.
"""
import numpy as np

SEGMENTS = 8            # os par feuille
DEBUT, FIN = .04, .96   # part du bloc tournée à gauche, au premier et au dernier écran
UNI = (.02, .03)        # point de la jaquette toujours uni
MOTIF = 6               # côté du motif de garde, en cm
LEVEE = .035             # la feuille mobile reste juste au-dessus de la pile
RAIDEUR = .84           # pente au dos, en part de l'angle droit
RELIURES = {            # carton, débord, rainure
    "relie": (.26, .32, .5), "toile": (.24, .28, .45), "cuir": (.16, .16, .3),
    "broche": (.05, 0, .06), "magazine": (.025, 0, .03),
}


def lisse(x):
    x = np.clip(x, 0, 1)
    return x * x * (3 - 2 * x)


class Livre:
    def __init__(self, largeur, hauteur, epaisseur, reliure, signet=None, **_):
        self.signet = signet
        self.L, self.H, self.E = largeur, hauteur, epaisseur
        self.carton, self.debord, self.rainure = RELIURES[reliure]
        self.reliure = reliure
        self.marge = self.carton + .03                 # du dos extérieur au départ des pages
        self.dos = self.E + 2 * self.carton            # largeur du dos
        self.plat = self.marge + self.L + self.debord  # largeur d'un plat
        self.joints = self.L * (np.arange(SEGMENTS + 1) / SEGMENTS) ** 1.6

    # --- courbes
    def _pente(self, depart, montee):
        """Angles des segments d'une feuille qui part à `depart` et monte de `montee` en se couchant."""
        n = 400
        t = (np.arange(n) + .5) * self.L / n
        if depart < 1e-4 or montee < 1e-4:
            return np.zeros(SEGMENTS)
        bas, haut = 1e-4, 60.
        for _ in range(60):
            m = (bas + haut) / 2
            if np.sin(depart * np.exp(-t / m)).sum() * self.L / n < montee:
                bas = m
            else:
                haut = m
        a = depart * np.exp(-t / bas)
        x = np.r_[0, np.cumsum(np.cos(a))] * self.L / n
        z = np.r_[0, np.cumsum(np.sin(a))] * self.L / n
        g = np.linspace(0, self.L, n + 1)
        return np.arctan2(np.diff(np.interp(self.joints, g, z)), np.diff(np.interp(self.joints, g, x)))

    def _pile(self, angle_dos, distance):
        """Dessus d'une pile, dans le repère de son plat. `distance` : place de la feuille le long du dos."""
        b = angle_dos
        p = distance * np.array([np.cos(b), np.sin(b)]) + self.marge * np.array([np.sin(b), -np.cos(b)])
        return p, self._pente(max(0, b - np.pi / 2) * RAIDEUR, max(0, distance - p[1]))

    def pose(self, ouverture, part, tour=0., tour_haut=None, frisson=0.):
        """ouverture 0 (fermé) à 1 (à plat) ; part : bloc à gauche ; tour 0 (à droite) à 1 (à gauche).
        Renvoie {os: (x, z, angle)}, l'angle étant celui de la direction dans le plan XZ."""
        tour_haut = tour if tour_haut is None else tour_haut
        alpha = np.pi * ouverture
        sigma = np.pi / 2 + np.pi / 2 * float(lisse((alpha - np.pi / 3) / (2 * np.pi / 3)))
        charniere = self.dos * np.array([np.cos(sigma), np.sin(sigma)])
        out = {"root": (0, 0, 0), "couv_arriere": (0, 0, 0), "dos": (0, 0, sigma), "couv_avant": (*charniere, alpha)}
        pd, ad = self._pile(sigma, self.carton + (1 - part) * self.E)
        pg, ag = self._pile(alpha - sigma + np.pi, self.carton + part * self.E)
        e1, e2 = np.array([np.cos(alpha), np.sin(alpha)]), np.array([np.sin(alpha), -np.cos(alpha)])
        pg, ag = charniere + pg[0] * e1 + pg[1] * e2, alpha - ag
        self._chaine(out, "droite", pd, ad)
        self._chaine(out, "gauche", pg, ag)
        milieu = (self.joints[1:] + self.joints[:-1]) / 2 / self.L
        for nom, q in (("feuille_bas", tour), ("feuille_haut", tour_haut)):
            e = float(lisse(q))
            pli = 1.5 * np.sin(np.pi * e) * np.cos(np.pi * e) * milieu ** .8
            a = ad + (ag - ad) * e + pli * min(1, ouverture * 2)
            a = a + frisson * milieu ** 2
            self._chaine(out, nom, (pd[0], pd[1] + LEVEE * min(1, ouverture * 4)), a)
        return out

    def _chaine(self, out, nom, p, angles):
        x, z = p
        for i, a in enumerate(angles):
            out[f"{nom}_{i + 1}"] = (x, z, a)
            d = self.joints[i + 1] - self.joints[i]
            x, z = x + d * np.cos(a), z + d * np.sin(a)
        out[f"_{nom}_bout"] = (x, z, 0)

    def parents(self):
        p = {"root": None, "couv_arriere": "root", "dos": "root", "couv_avant": "dos"}
        for nom, pere in (("gauche", "couv_avant"), ("droite", "couv_arriere"), ("feuille_bas", "dos"), ("feuille_haut", "dos")):
            for i in range(1, SEGMENTS + 1):
                p[f"{nom}_{i}"] = pere if i == 1 else f"{nom}_{i - 1}"
        return p

    # --- animations : (nom, durée en secondes, pose selon le temps de 0 à 1)
    def animations(self):
        def ouvrir(k, s):
            o = float(lisse(k) * .35 + lisse(min(1, k * 1.08)) * .65)
            return dict(ouverture=o, part=s, frisson=.35 * np.sin(np.pi * k) ** 2 * k)

        def fermer(k, s):
            o = 1 - float(lisse(k))
            return dict(ouverture=o, part=s, frisson=.2 * np.sin(np.pi * k) ** 2 * (1 - k))

        def suivante(k, s):
            return dict(ouverture=1, part=s, tour=min(1, k * 1.12), tour_haut=max(0, k * 1.12 - .12))

        def precedente(k, s):
            return dict(ouverture=1, part=s, tour=1 - min(1, k * 1.12), tour_haut=1 - max(0, k * 1.12 - .12))

        def lecture(k, s):
            return dict(ouverture=1, part=s, frisson=.02 * (1 - np.cos(2 * np.pi * k)))

        for nom, duree, f in (("Ouvrir", 1.4, ouvrir), ("Lecture", 4., lecture), ("PageSuivante", .9, suivante),
                              ("PagePrecedente", .9, precedente), ("Fermer", 1.2, fermer)):
            for bout, s in (("Debut", DEBUT), ("Fin", FIN)):
                yield f"{nom}_{bout}", duree, (lambda k, f=f, s=s: f(k, s))

    # --- maillage au repos (livre fermé, bloc coupé en deux)
    def maillage(self):
        m = Maillage()
        self._couverture(m)
        self._piles(m)
        self._feuille(m)
        if self.signet:
            self._signet(m)
        return m

    def _couverture(self, m):
        """Une bande continue : quatrième, dos, première. Chaque colonne a un point dehors et un point dedans."""
        c, S, P, r = self.carton, self.dos, self.plat, self.rainure
        fin = min(.35 * c, .1)
        creux = .3 * c if self.reliure in ("relie", "toile") else 0
        ar, do, av = {"couv_arriere": 1.}, {"dos": 1.}, {"couv_avant": 1.}
        b = min(.06, c * .3)
        plat = [(P, b, c - b), (P - b, 0, c)]
        plat += [(x, 0, c) for x in np.linspace(P - b, c + r + .5, 5)[1:]]
        plat += [(c + r + .25, creux, c), (c + r * .6, creux, c * .8), (c + r * .3, 0, c * .6)] if creux else [(c + r, 0, c)]
        col = [((x, d), (x, i), ar) for x, d, i in plat]
        col += [((0, 0), (fin, fin), {"couv_arriere": .5, "dos": .5})]
        h = min(S * .2, c + r * .4)
        col += [((0, z), (c, z), do) for z in np.linspace(h, S - h, 4)]
        col += [((0, S), (fin, S - fin), {"couv_avant": .5, "dos": .5})]
        col += [((x, S - d), (x, S - i), av) for x, d, i in plat[::-1]]
        dehors, dedans = np.array([k[0] for k in col], float), np.array([k[1] for k in col], float)
        w = [k[2] for k in col]
        s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(dehors, axis=0), axis=1))]
        u = s / s[-1]
        self.jaquette = float(s[-1])
        hy = self.H / 2 + self.debord
        ys, serre = [-hy, -hy + b, hy - b, hy], [b, 0, 0, b]
        dir_ = dedans - dehors
        dir_ = dir_ / np.linalg.norm(dir_, axis=1)[:, None]
        n = len(col)
        ext = [[(dehors[i] + dir_[i] * k, y) for i in range(n)] for y, k in zip(ys, serre)]
        int_ = [[(dedans[i] - dir_[i] * k, y) for i in range(n)] for y, k in zip(ys, serre)]
        uv = lambda y: (y + hy) / (2 * hy)
        m.grille([[(p, y) for p, y in r_] for r_ in ext], [[(u[i], uv(y)) for i in range(n)] for y in ys], [w] * 4, "couverture", retourne=True)
        # dedans : couleur unie de la couverture, prise dans un coin de la quatrième, puis la garde collée aux dimensions d'une page
        m.grille(int_, [[UNI] * n] * 4, [w] * 4, "couverture")
        x = np.linspace(self.marge, self.marge + self.L, 3)
        for z, poids, ret in ((c + .008, ar, True), (S - c - .008, av, False)):
            m.grille([[((xi, z), y) for xi in x] for y in (-self.H / 2, self.H / 2)], [[(xi / MOTIF, y / MOTIF) for xi in x] for y in (-self.H / 2, self.H / 2)], [[poids] * 3] * 2, "garde", retourne=ret)
        # chants : ils prennent la couleur du bord de la couverture
        for j, ret in ((0, False), (3, True)):
            m.grille([ext[j], int_[j]], [[(u[i], abs(uv(ys[j]) - .004)) for i in range(n)]] * 2, [w, w], "couverture", retourne=ret)
        for i, ret in ((0, True), (n - 1, False)):
            m.grille([[ext[j][i] for j in range(4)], [int_[j][i] for j in range(4)]], [[(abs(u[i] - .002), uv(y)) for y in ys]] * 2, [[w[i]] * 4] * 2, "couverture", retourne=ret)

    def _colonnes(self, chaine):
        """Positions le long de la feuille et poids : aux joints la moitié de chaque os, au milieu l'os seul."""
        t, w = [0.], [{f"{chaine}_1": 1.}]
        for i in range(SEGMENTS):
            a, b = self.joints[i], self.joints[i + 1]
            t += [(a + b) / 2, b]
            w += [{f"{chaine}_{i + 1}": 1.}, {f"{chaine}_{i + 1}": .5, f"{chaine}_{i + 2}": .5} if i + 1 < SEGMENTS else {f"{chaine}_{i + 1}": 1.}]
        return np.array(t), w

    def _piles(self, m):
        y = self.H / 2
        c = self.carton
        for chaine, couv, page, s in (("droite", "couv_arriere", "page_droite", -1), ("gauche", "couv_avant", "page_gauche", 1)):
            t, w = self._colonnes(chaine)
            x = self.marge + t
            base = c if s < 0 else self.dos - c
            ep = self.E / 2
            niv = [0, .25, .5, .75, 1]              # 0 : dessus de la pile, 1 : contre le plat
            z = [base + (1 - k) * ep * -s for k in niv]
            poids = [[melange(wi, {couv: 1.}, k) for wi in w] for k in niv]
            u = t / self.L if s < 0 else 1 - t / self.L
            m.grille([[((xi, z[0]), yy) for xi in x] for yy in (-y, y)], [[(ui, v) for ui in u] for v in (0, 1)], [poids[0]] * 2, page, retourne=s < 0)
            for yy, ret in ((-y, s > 0), (y, s < 0)):
                m.grille([[((xi, zi), yy) for xi in x] for zi in z], [[(ti / 10, k) for ti in t] for k in niv], poids, "tranche", retourne=ret)
            m.grille([[((x[-1], zi), yy) for yy in (-y, y)] for zi in z], [[(yy / 10, k) for yy in (-y, y)] for k in niv], [[p[-1]] * 2 for p in poids], "tranche", retourne=s > 0)

    def _feuille(self, m):
        t, wb = self._colonnes("feuille_bas")
        _, wh = self._colonnes("feuille_haut")
        x, z = self.marge + t, self.carton + self.E / 2
        ks = np.linspace(0, 1, 7)
        P = [[((xi, z), (k - .5) * self.H) for xi in x] for k in ks]
        W = [[melange(a, b, k) for a, b in zip(wb, wh)] for k in ks]
        m.grille(P, [[(ti / self.L, k) for ti in t] for k in ks], W, "feuille_recto", retourne=True)
        m.grille(P, [[(1 - ti / self.L, k) for ti in t] for k in ks], W, "feuille_verso")


    def _signet(self, m):
        """Ruban glissé sous la feuille mobile, qui dépasse en bas du livre."""
        a, b = self.joints[1], self.joints[2]
        x, z = self.marge + (a + b) / 2, self.carton + self.E / 2
        ys = [self.H * .3, -self.H / 2, -self.H / 2 - self.debord - .6, -self.H / 2 - self.debord - 2.2]
        w = {"droite_2": 1.}
        for d, ret in ((.015, True), (.012, False)):
            m.grille([[((x + dx, z + d), y) for dx in (-.22, .22)] for y in ys], [[(u, i / 3) for u in (0, 1)] for i in range(4)], [[w, w]] * 4, "signet", retourne=ret)


def melange(a, b, k):
    out = {n: v * (1 - k) for n, v in a.items()}
    for n, v in b.items():
        out[n] = out.get(n, 0) + v * k
    return {n: v for n, v in out.items() if v > 1e-6}


class Maillage:
    """Grilles de quadrilatères : positions, UV, poids et matière."""

    def __init__(self):
        self.pts, self.uv, self.poids, self.faces, self.mat, self.iles = [], [], [], [], [], 0

    def grille(self, P, UV, W, matiere, retourne=False):
        n, k = len(P), len(P[0])
        d = len(self.pts)
        for j in range(n):
            for i in range(k):
                (x, z), y = P[j][i]
                self.pts.append((float(x), float(y), float(z)))
                self.uv.append(tuple(map(float, UV[j][i])))
                self.poids.append(W[j][i])
        for j in range(n - 1):
            for i in range(k - 1):
                q = [d + j * k + i, d + (j + 1) * k + i, d + (j + 1) * k + i + 1, d + j * k + i + 1]
                self.faces.append(q[::-1] if retourne else q)
                self.mat.append(matiere)
