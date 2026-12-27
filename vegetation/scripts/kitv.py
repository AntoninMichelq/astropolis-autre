"""Maillage d'une plante : tubes, cartes de feuillage, lames, surfaces de révolution, coques de mousse.
Unités : cm, Z vers le haut. Couleurs de sommets : R occlusion, G phase du vent, B souplesse, A opacité des bords."""
import numpy as np
from math import pi
from scipy.spatial import cKDTree
from scipy import ndimage as nd
Z3 = np.array([0., 0, 1])


def unit(v): v = np.asarray(v, float); return v / np.maximum(np.linalg.norm(v, axis=-1, keepdims=True), 1e-9)
def repere(d):
    """deux axes perpendiculaires à d"""
    d = unit(d); r = np.where(np.abs(d[..., 2:3]) < .95, Z3, np.array([1., 0, 0])); a = unit(np.cross(r, d)); return a, np.cross(d, a)


class Plante:
    def __init__(s, graine=0): s.g = np.random.default_rng(graine); s.parts = []; s.mat = {}; s.ucx = []; s.points = []

    def ajoute(s, P, F, UV, mat, N=None, ao=1., ph=0., fl=0., al=1.):
        P, F, UV = np.asarray(P, float), np.asarray(F, int), np.asarray(UV, float); n = len(P)
        if F.shape[1] == 4: F = np.concatenate([F[:, [0, 1, 2]], F[:, [0, 2, 3]]])
        A = P[F]; ar = np.linalg.norm(np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]), axis=1); F = F[ar > 2e-4]
        if N is None:
            A = P[F]; f = np.cross(A[:, 1] - A[:, 0], A[:, 2] - A[:, 0]); _, w = np.unique(np.round(P, 3), axis=0, return_inverse=True); w = w.reshape(-1); N = np.zeros((w.max() + 1, 3))
            for j in range(3): np.add.at(N, w[F[:, j]], f)
            N = unit(N[w])
        C = np.empty((n, 4)); C[:, 0], C[:, 1], C[:, 2], C[:, 3] = ao, ph, fl, al; s.parts.append([P, unit(N), UV, C, F, mat]); return s.parts[-1]

    def tube(s, P, r, cotes, mat, tuile=60., ph=0., fl=(0, 0), pied=0., bosse=0., v0=0., ferme=False, tour=None, ao=1., graine=0):
        """tube le long de P ; pied = évasement et racines à la base ; tuile = cm par répétition de texture"""
        P, r = np.asarray(P, float), np.broadcast_to(np.asarray(r, float), (len(P),)); d = unit(np.gradient(P, axis=0)); n = len(P); a = np.empty((n, 3)); a[0] = repere(d[0])[0]
        for i in range(1, n): a[i] = unit(a[i - 1] - d[i] * (a[i - 1] @ d[i]))
        b = np.cross(d, a); t = np.linspace(0, 2 * pi, cotes + 1); R = np.repeat(r[:, None], cotes + 1, 1); L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
        if pied:
            k = np.random.default_rng(graine); f = np.exp(-L / (r[0] * 2.2))[:, None]; f2 = np.exp(-L / (r[0] * .95))[:, None]; q = k.integers(4, 7); R = R * (1 + pied * f * .45 + pied * f2 * (.55 + .75 * np.cos(q * t + k.uniform(0, 6)) * np.abs(np.cos(q * t * .5)) + .25 * np.cos(3 * t + k.uniform(0, 6))))
        if bosse: k = np.random.default_rng(graine + 1); R = R * (1 + bosse * sum(np.cos(m * t + k.uniform(0, 6) + L[:, None] / max(r[0], 1) * k.uniform(-.5, .5)) / m ** .7 * np.sin(L[:, None] / (r[0] * k.uniform(2, 5)) + k.uniform(0, 6)) for m in (2, 3, 5)))
        R[:, -1] = R[:, 0]; V = P[:, None] + R[..., None] * (a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]); tour = tour or max(1, round(2 * pi * r.max() / tuile)); U = np.stack([np.broadcast_to(t / (2 * pi) * tour, R.shape), np.broadcast_to((L / tuile + v0)[:, None], R.shape)], -1)
        i, j = np.meshgrid(np.arange(n - 1), np.arange(cotes), indexing='ij'); q = (i * (cotes + 1) + j).ravel(); F = np.c_[q, q + 1, q + cotes + 2, q + cotes + 1]; q0 = s.ajoute(V.reshape(-1, 3), F, U.reshape(-1, 2), mat, ao=np.repeat(np.broadcast_to(ao, (n,)), cotes + 1), ph=ph, fl=np.repeat(np.linspace(fl[0], fl[1], n) if np.shape(fl) == (2,) else fl, cotes + 1))
        if ferme: s.disque(P[-1], d[-1], R[-1, :-1], a[-1], b[-1], mat if ferme is True else ferme, fl=fl[1], ph=ph)
        return V

    def disque(s, c, d, R, a, b, mat, bombe=0., fl=0., ph=0., ao=1.):
        n = len(R); t = np.arange(n) * 2 * pi / n; e = np.c_[np.cos(t), np.sin(t)]; V = np.r_[[c + d * bombe], c + (a * e[:, :1] + b * e[:, 1:]) * np.asarray(R)[:, None]]; m = R.max() if hasattr(R, 'max') else max(R); U = np.r_[[[.5, .5]], .5 + e * .47 * (np.asarray(R) / m)[:, None]]; k = np.arange(n); s.ajoute(V, np.c_[k * 0, k + 1, (k + 1) % n + 1], U, mat, fl=fl, ph=ph, ao=ao)

    def cartes(s, p, d, h, t, case, mat, centre=None, gonfle=.75, ao=1., ph=0., fl=0., dfl=.25, plie=.18, seg=2, larg=1., grille=2):
        """cartes carrées : p attache, d direction du rameau, h normale voulue, t taille, case = numéro dans la planche.
        centre : point d'où partent les normales douces (donne le volume du feuillage)"""
        p, d, h = np.atleast_2d(p).astype(float), unit(np.atleast_2d(d)), np.atleast_2d(h).astype(float); n = len(p); t = np.broadcast_to(t, (n,)).astype(float); case = np.broadcast_to(case, (n,)); c = unit(np.cross(d, h)); h = np.cross(c, d)
        if centre is not None: o = unit(p + d * t[:, None] * .5 - centre); f = (h * o).sum(1) < 0; c[f] *= -1; h[f] *= -1
        v = np.linspace(0, 1, seg + 1); x = np.array([-.5, .5]); vv, xx = np.meshgrid(v, x, indexing='ij'); vv, xx = vv.ravel(), xx.ravel(); m = len(vv)
        P = p[:, None] + (d[:, None] * vv[None, :, None] + c[:, None] * (xx * larg)[None, :, None] - h[:, None] * (plie * vv ** 2)[None, :, None]) * t[:, None, None]; N = np.repeat(h[:, None], m, 1)
        if centre is not None: o = unit(P - np.broadcast_to(centre, p.shape)[:, None]); N = unit(N * (1 - gonfle) + o * gonfle)
        u0, v0 = case % grille / grille, 1 - (case // grille + 1) / grille; e = .006 / grille; U = np.stack([u0[:, None] + e + (xx + .5) * (1 / grille - 2 * e), v0[:, None] + e + vv * (1 / grille - 2 * e)], -1)
        q = (np.arange(n)[:, None] * m + np.arange(seg) * 2).ravel(); F = np.c_[q, q + 1, q + 3, q + 2]; g = lambda a: np.repeat(np.broadcast_to(a, (n,)), m)
        return s.ajoute(P.reshape(-1, 3), F, U.reshape(-1, 2), mat, N.reshape(-1, 3), ao=g(ao), ph=g(ph), fl=np.clip(g(fl) + np.tile(vv, n) * dfl, 0, 1))

    def lame(s, p, d, h, l, w, mat, uv=(0, 0, 1, 1), seg=5, tombe=.3, pli=.25, prof=None, ph=0., fl=(0, .6), ao=(1, 1), vrille=0., creux=0., lisse=None, large=3, haut_n=0.):
        """feuille, pétale ou brin : grille courbe portant une case de texture. tombe = courbure (en longueurs), pli = V au milieu"""
        w = w * getattr(uv, 'f', 1); d, h = unit(d), np.asarray(h, float); c = unit(np.cross(d, h)); h = np.cross(c, d); t = np.linspace(0, 1, seg + 1); a = -tombe * t * 1.0; dt = np.gradient(t); D = d * np.cos(a)[:, None] + h * np.sin(a)[:, None]; H = h * np.cos(a)[:, None] - d * np.sin(a)[:, None]; Q = np.r_[[np.zeros(3)], np.cumsum((D[1:] + D[:-1]) / 2 * (l / seg), 0)] + p; W = w * (np.ones(seg + 1) if prof is None else prof(t))
        x = np.linspace(-.5, .5, large); an = vrille * t; cc = c[None] * np.cos(an)[:, None] + H * np.sin(an)[:, None]; hh = H * np.cos(an)[:, None] - c[None] * np.sin(an)[:, None]; y = np.abs(x) * pli + creux * (x * 2) ** 2 * .5
        V = Q[:, None] + cc[:, None] * (x[None, :] * W[:, None])[..., None] + hh[:, None] * (y[None, :] * W[:, None])[..., None]; U = np.stack(np.broadcast_arrays(uv[0] + (x[None] + .5) * (uv[2] - uv[0]), uv[1] + t[:, None] * (uv[3] - uv[1])), -1); i, j = np.meshgrid(np.arange(seg), np.arange(large - 1), indexing='ij'); q = (i * large + j).ravel(); F = np.c_[q, q + 1, q + large + 1, q + large]
        k = s.ajoute(V.reshape(-1, 3), F, U.reshape(-1, 2), mat, ao=np.repeat(np.interp(t, np.linspace(0, 1, len(ao)), ao), large), ph=ph, fl=np.repeat(fl[0] + (fl[1] - fl[0]) * t ** 1.5, large))
        if haut_n: k[1] = unit(k[1] * np.sign((k[1] @ Z3)[:, None] + 1e-6) * (1 - haut_n) + Z3 * haut_n)
        return Q

    def tour(s, prof, cotes, mat, c=(0, 0, 0), incl=None, uv='polaire', deform=None, tuile=30., fl=0., ph=0., ao=None):
        """surface de révolution : prof = [(rayon, hauteur)], incl = matrice 3x3, deform(P, t, k) facultatif"""
        q = np.asarray(prof, float); n = len(q); t = np.linspace(0, 2 * pi, cotes + 1); P = np.stack([q[:, :1] * np.cos(t), q[:, :1] * np.sin(t), np.broadcast_to(q[:, 1:], (n, cotes + 1))], -1)
        if deform is not None: P = deform(P, t, np.linspace(0, 1, n)); P[:, -1] = P[:, 0]
        L = np.r_[0, np.cumsum(np.linalg.norm(np.diff(q, axis=0), axis=1))]
        if uv == 'polaire': k = L / L[-1] * .5; U = np.stack([.5 + k[:, None] * np.cos(t), .5 + k[:, None] * np.sin(t)], -1)
        else: U = np.stack(np.broadcast_arrays(t[None] / (2 * pi) * max(1, round(2 * pi * q[:, 0].max() / tuile)), (L / tuile)[:, None]), -1)
        P = P.reshape(-1, 3); P = P if incl is None else P @ np.asarray(incl).T; i, j = np.meshgrid(np.arange(n - 1), np.arange(cotes), indexing='ij'); k = (i * (cotes + 1) + j).ravel(); F = np.c_[k, k + 1, k + cotes + 2, k + cotes + 1]
        return s.ajoute(P + np.asarray(c, float), F, U.reshape(-1, 2), mat, fl=fl, ph=ph, ao=1. if ao is None else np.repeat(np.broadcast_to(ao, (n,)), cotes + 1))

    def coque(s, source, mat, haut=.35, bord=.35, ep=.6, tuile=35., bruit=None, sens=Z3, zmin=None):
        """mousse ou neige : copie décollée des faces tournées vers `sens`, à bords effacés par l'alpha"""
        P, N, _, C, F, _ = source; e = N @ unit(sens) + (0 if bruit is None else bruit(P)); 
        if zmin is not None: e = e - np.clip(zmin - P[:, 2], 0, 1e9) * .05
        a = np.clip((e - haut) / bord, 0, 1); g = (a[F] > 0).any(1); u, i = np.unique(F[g], return_inverse=True)
        if not len(u): return
        Q = P[u] + N[u] * (ep * (.25 + .75 * a[u]))[:, None]; ax = np.abs(N[u]).argmax(1); U = np.where((ax == 0)[:, None], Q[:, [1, 2]], np.where((ax == 1)[:, None], Q[:, [0, 2]], Q[:, [0, 1]])) / tuile
        U = Q[:, :2] / tuile + Q[:, 2:] * [.35, .2] / tuile; return s.ajoute(Q, i.reshape(-1, 3), U, mat, N[u], ao=C[u, 0], ph=C[u, 1], fl=C[u, 2], al=a[u])

    def fini(s):
        o = np.cumsum([0] + [len(p[0]) for p in s.parts]); s.P, s.N, s.UV, s.C = (np.concatenate([p[k] for p in s.parts]) for k in range(4)); s.T = np.concatenate([p[4] + a for p, a in zip(s.parts, o)]); s.M = np.concatenate([[p[5]] * len(p[4]) for p in s.parts]); s.C = np.clip(s.C, 0, 1); s.N = np.nan_to_num(s.N); s.N[np.linalg.norm(s.N, axis=1) < .5] = Z3; return s


def densite_ao(P, W, Q, pas=30., k=.5, portee=8):
    """occlusion des points Q dans un nuage de feuilles P de poids W (surface en cm²)"""
    lo = np.minimum(P.min(0), Q.min(0)) - pas * 3; n = tuple(((np.maximum(P.max(0), Q.max(0)) - lo) / pas).astype(int) + 4); G = np.zeros(n); i = ((P - lo) / pas).astype(int); np.add.at(G, tuple(i.T), W / pas ** 2); G = nd.gaussian_filter(G, .8); O = np.zeros(len(Q)); a = np.arange(12) * 2.39996; z = 1 - (np.arange(12) + .5) / 12 * 1.25; D = np.c_[np.sqrt(1 - z ** 2) * np.cos(a), np.sqrt(1 - z ** 2) * np.sin(a), z]; w = .35 + np.clip(z, 0, 1)
    for d, x in zip(D, w): s = sum(nd.map_coordinates(G, ((Q + d * pas * (j + .8) - lo) / pas).T, order=1) for j in range(portee)); O += x * np.exp(-k * s)
    return O / w.sum()
