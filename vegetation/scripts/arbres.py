"""Arbres feuillus : charpente par colonisation de l'espace, houppier en masses arrondies, quatre niveaux de détail."""
import numpy as np
from scipy.cluster.vq import kmeans2
from kitv import *


def houppier(g, z0, z1, rx, nb=9, rp=.42, forme='boule', creux=.5):
    """masses de feuillage : centres et rayons. forme = boule, large, haut, parasol, colonne, cone, pleureur"""
    h = z1 - z0; C = []; R = []; lar = {'boule': lambda t: np.sqrt(np.clip(1 - (2 * t - 1) ** 2, 0, 1)), 'large': lambda t: np.clip(np.sin(pi * t ** .75), 0, 1) ** .7, 'haut': lambda t: np.clip(np.sin(pi * t ** .8), 0, 1) ** .6, 'parasol': lambda t: .35 + .65 * t, 'colonne': lambda t: np.clip(np.sin(pi * t), 0, 1) ** .35, 'cone': lambda t: (1 - t) ** .8 * np.minimum(t * 6 + .3, 1), 'pleureur': lambda t: np.clip(np.sin(pi * (t * .7 + .2)), 0, 1)}[forme]
    cand = []
    for _ in range(nb * 60): t = g.uniform(.10, .93); a = g.uniform(0, 2 * pi); w = float(lar(np.array(t))); q = g.uniform(creux, 1) if g.random() < .85 else g.uniform(0, creux); cand.append((np.cos(a) * w * rx * q * .78, np.sin(a) * w * rx * q * .78, z0 + h * t))
    cand = np.array(cand); I = [int(cand[:, 2].argmax())]; d = np.linalg.norm((cand - cand[I[0]]) * [1, 1, 1.25], axis=1)
    for _ in range(nb - 1): I.append(int((d * g.uniform(.85, 1, len(d))).argmax())); d = np.minimum(d, np.linalg.norm((cand - cand[I[-1]]) * [1, 1, 1.25], axis=1))
    R = rp * rx * g.uniform(.8, 1.2, nb); return cand[I], R


def colonise(A, tronc, D, di, dk, g, tropisme=.0, tours=140):
    P = [np.array(p, float) for p in tronc]; par = [-1] + list(range(len(P) - 1)); A = A.copy()
    for _ in range(tours):
        if not len(A): break
        X = np.array(P); d, i = cKDTree(X).query(A); k = d < di
        if not k.any(): 
            j = d.argmin(); q = X[i[j]]; P.append(q + unit(A[j] - q) * D); par.append(int(i[j])); continue
        S = np.zeros((len(X), 3)); np.add.at(S, i[k], unit(A[k] - X[i[k]])); u = np.unique(i[k]); N = X[u] + D * unit(unit(S[u]) + [0, 0, tropisme] + g.normal(0, .10, (len(u), 3))); ok = cKDTree(X).query(N)[0] > D * .45
        if not ok.any(): A = A[~(k & (d < dk * 1.6))] if (k & (d < dk * 1.6)).any() else A[:0]; continue
        for a, b in zip(u[ok], N[ok]): P.append(b); par.append(int(a))
        A = A[cKDTree(np.array(P)).query(A)[0] > dk]
    return np.array(P), np.array(par)


def rayons(par, r0, rt):
    """section du parent = somme des sections des enfants, avec l'exposant qui donne le tronc voulu"""
    def f(e):
        s = np.zeros(len(par))
        for i in range(len(par) - 1, -1, -1):
            s[i] = s[i] or r0 ** e
            if par[i] >= 0: s[par[i]] += s[i]
        return s ** (1 / e)
    a, b = 1.3, 6.
    for _ in range(18): m = (a + b) / 2; a, b = (m, b) if f(m)[0] > rt else (a, m)
    return f(b)


def brins(par, r):
    """découpe l'arbre en lignes : le plus gros enfant continue, les autres ouvrent une branche"""
    enf = [[] for _ in par]
    for i, p in enumerate(par):
        if p >= 0: enf[p].append(i)
    L = []; pile = [(0, -1, 0, -1)]
    while pile:
        i, p, niv, pere = pile.pop(); l = ([p] if p >= 0 else []) + [i]; k = len(L); L.append(None)
        while enf[i]:
            c = sorted(enf[i], key=lambda x: -r[x]); pile += [(x, i, niv + 1, k) for x in c[1:]]; i = c[0]; l.append(i)
        L[k] = (l, niv, pere)
    return L


class Arbre:
    """charpente calculée une fois, puis un maillage par niveau de détail"""
    def __init__(s, graine, h=900, rt=22, z0=.28, rx=320, nb=10, rp=.42, forme='boule', na=900, D=24, tropisme=.05, courbe=.06, troncs=1, carte=78, ncartes=2100, feuilles='chene', ecorce='chene', pied=.8, bosse=.05, desc=0., tuile=70, fleurs=None, part_fleurs=0., nue=False, incline=0., gonfle=.72, creux=.5, seg_c=2, dens=.5, rideau=0, brindilles=False):
        g = s.g = np.random.default_rng(graine); s.__dict__.update({k: v for k, v in locals().items() if k not in ('s', 'g')}); C, R = houppier(g, h * z0, h - rp * rx * .75, rx, nb, rp, forme, creux); s.C, s.R = C, R
        u = unit(g.normal(size=(na, 3))); q = g.choice(nb, na, p=R ** 2 / (R ** 2).sum()); A = C[q] + u * (R[q] * g.uniform(.35, 1, na) ** .4)[:, None] * [1, 1, .88]; A = A[A[:, 2] > h * z0 * .75]
        n = max(3, int(h * z0 / D)); z = np.arange(n) * D; f = g.uniform(0, 6); T = np.c_[np.sin(z / h * 5 + f) * courbe * h * z / h, np.cos(z / h * 4 + f) * courbe * h * z / h * .8, z]; T[:, 0] += incline * z; T -= T[0]
        P, par = colonise(A, T, D, D * 9, D * 1.7, g, tropisme); r = rayons(par, .45, rt); B = brins(par, r)
        for _ in range(3):
            Q = P.copy()
            for l, _n, _p in B:
                if len(l) > 2: Q[l[1:-1]] = P[l[1:-1]] * .4 + (P[l[:-2]] + P[l[2:]]) * .3
            P = Q
        P[0] = T[0]; dist = np.zeros(len(P))
        for i in range(1, len(P)): dist[i] = dist[par[i]] + np.linalg.norm(P[i] - P[par[i]])
        s.P, s.par, s.r, s.B = P, par, r, B; s.fl = np.clip((dist - h * z0 * .6) / (dist.max() - h * z0 * .6), 0, 1) ** 1.3 * .7; ph = np.zeros(len(B)); s.ph = np.zeros(len(P))
        for k, (l, niv, pere) in enumerate(B): ph[k] = 0 if k == 0 else g.random() if niv <= 2 else ph[pere]; s.ph[l[1:] if pere >= 0 else l] = ph[k]
        enf = np.bincount(par[1:], minlength=len(P)); fin = r < max(1.6, np.quantile(r, .72)); w = fin * (1 + 2.5 * (enf == 0)); w = w * (P[:, 2] > h * z0 * .95); m = ncartes; i = g.choice(len(P), m, p=w / w.sum()); dP = unit(P - P[np.maximum(par, 0)]); d = dP[i]; c = C[cKDTree(C / 1.).query(P[i])[1]]; out = unit(P[i] - c); s.ip = i; s.cc = c
        d = unit(d * .7 + out * .8 + unit(g.normal(size=(m, 3))) * .55 + [0, 0, .15 - desc]); s.cp = P[i] - d * 4 + g.normal(0, 5, (m, 3)); s.cd = d; hh = unit(out * .75 + [0, 0, .55] + unit(g.normal(size=(m, 3))) * .7); s.ch = hh; s.ct = carte * g.uniform(.75, 1.18, m); s.case = g.integers(0, 3, m); s.fleur = g.random(m) < part_fleurs
        if rideau:  # branches pleureuses : chaînes de cartes qui pendent
            k = np.repeat(np.arange(m), 1 + g.integers(rideau // 2, rideau + 1, m)); j = np.concatenate([np.arange(q) for q in np.bincount(k)]); dn = unit(out[k] * [.32, .32, 0] * np.exp(-j * .7)[:, None] + g.normal(0, .07, (len(k), 3)) - Z3); base = s.cp[k] - Z3 * (j * carte * .72)[:, None] + out[k] * [1, 1, 0] * (carte * .25 * np.minimum(j, 1))[:, None]; ok = base[:, 2] - carte > h * .05; k, j, dn, base = k[ok], j[ok], dn[ok], base[ok]
            s.cp, s.cd, s.ch = base, np.where((j == 0)[:, None], d[k], dn), unit(out[k] * [1, 1, .3] + g.normal(0, .35, (len(k), 3))); d = s.cd; c = c[k] - Z3 * (j * carte * .5)[:, None]; s.ct, s.case, s.fleur, s.ip = s.ct[k], s.case[k], s.fleur[k], s.ip[k]; m = len(k)
        G = np.array([0, 0, (P[:, 2].max() + h * z0) / 2]); s.centre = c * .72 + G * .28; W = s.ct ** 2 * .45; s.milieu = s.cp + d * s.ct[:, None] * .5; s.ao = densite_ao(s.milieu, W, s.milieu, carte * .45, dens); s.nuage = (s.milieu, W)

    def mailler(s, lod=0):
        m = Plante(1); rmin = [.8, 2.2, 5.5, s.rt * .30][lod] * (min(1, s.rt / 20) if not s.nue else min(1, s.rt / 20) * .62); m.mat = {}
        for k, (l, niv, pere) in enumerate(s.B):
            r = s.r[l].copy(); P = s.P[l]
            if pere >= 0: r[0] = min(r[0], r[1] * 1.45)
            if r[1 if len(r) > 1 else 0] < rmin or len(l) < 2 or (s.rt < 6 and lod == 3 and k >= 4) or (s.rt < 6 and lod == 2 and k >= 14): continue
            j = np.nonzero(r >= rmin * .55)[0][-1] + 1; P, r = P[:max(j, 2)], r[:max(j, 2)]; pas = [1, 2, 3, 5][lod]; e = np.unique(np.r_[0, np.arange(1 if niv else 0, len(P), pas), len(P) - 1]); r[-1] *= .6; pi_ = s.pied if k == 0 else 0
            if k == 0 and lod < 3: z = np.array([0, .12, .3, .55, .85]) * s.D * 1.6 if lod == 0 else np.array([0, .3]) * s.D * 1.6; Pz = np.c_[np.interp(z, P[:, 2], P[:, 0]), np.interp(z, P[:, 2], P[:, 1]), z]; q = P[e][P[e][:, 2] > z[-1] + 5]; rr = r[e][P[e][:, 2] > z[-1] + 5]; Pe = np.r_[Pz, q]; re = np.r_[np.interp(z, P[:, 2], r), rr]; fl = np.interp(Pe[:, 2], P[:, 2], s.fl[l][:len(P)]) if (np.diff(P[:, 2]) > 0).all() else np.linspace(0, s.fl[l][len(P) - 1], len(Pe))
            else: Pe, re, fl = P[e], r[e], s.fl[l][:len(P)][e]
            co = int(np.clip([re[0] * .75 + 4, re[0] * .35 + 4, re[0] * .16 + 3, 4][lod], 3, [18, 10, 6, 4][lod])); q = densite_ao(*s.nuage, Pe, 60, .25, 5) * .75 + .25; q[Pe[:, 2] < 12] *= .75
            m.tube(Pe, re, co, 'ecorce', s.tuile, s.ph[l[-1]] if niv else 0, fl, pi_, s.bosse if re[0] > 3 and lod < 2 else 0, ao=q, graine=k)
        if s.brindilles and lod < 3:
            g = np.random.default_rng(11); H = s.h; r_ = s.r; I = np.nonzero((r_ < s.rt * .22) & (s.P[:, 2] > H * s.z0))[0]; n = [950, 420, 130][lod]; i = g.choice(I, n); dP = unit(s.P[i] - s.P[np.maximum(s.par[i], 0)]); d = unit(dP + g.normal(0, .75, (n, 3)) + [0, 0, .12]); L = H * g.uniform(.030, .085, n) * [1, 1.15, 1.5][lod]; d2 = unit(d + g.normal(0, .38, (n, 3)) + [0, 0, .15]); p0 = s.P[i]; p1 = p0 + d * L[:, None] * .5; p2 = p1 + d2 * L[:, None] * .5; e = max(.16, H * .00042) * [1, 1.5, 2.6][lod]; a = unit(np.cross(d, unit(g.normal(size=(n, 3))))); b = np.cross(d, a); t = np.arange(3) * 2 * pi / 3; K = a[:, None] * np.cos(t)[None, :, None] + b[:, None] * np.sin(t)[None, :, None]
            V = np.concatenate([p[:, None] + K * e * q for p, q in ((p0, 1.5), (p1, 1.05), (p2, .35))], 1).reshape(-1, 3); q = (np.arange(n)[:, None] * 9 + np.arange(6)).ravel(); j = np.arange(n * 6) % 3; F = np.c_[q, q - j + (j + 1) % 3, q - j + (j + 1) % 3 + 3, q + 3]; m.ajoute(V, F, np.c_[np.tile(t / 6.3 * .3, n * 3), np.tile(np.repeat([0, .5, 1], 3), n) * np.repeat(L, 9) / s.tuile], 'ecorce', np.tile(K, (1, 3, 1)).reshape(-1, 3), ao=.85, ph=np.repeat(s.ph[i], 9), fl=np.repeat(s.fl[i], 9))
        if s.nue: return m.fini()
        s.ncartes_ = len(s.cp); n = len(s.cp); aire = (s.ct ** 2).sum(); o = .46 + .54 * np.clip((s.ao - np.quantile(s.ao, .04)) / (np.quantile(s.ao, .96) - np.quantile(s.ao, .04)), 0, 1) ** .8
        def pose(I, t, case, mat): m.cartes(s.cp[I], s.cd[I], s.ch[I], t, case, mat, s.centre[I], s.gonfle, o[I], s.ph[s.ip[I]], s.fl[s.ip[I]], seg=s.seg_c if lod == 0 else 1)
        F = s.fleur
        if lod < 2:
            I = np.arange(n)[::1 if lod == 0 else 3]; t = s.ct[I] * (1 if lod == 0 else 1.55)
            for f, mat in ((False, 'zone_1'), (True, 'zone_2')):
                k = F[I] == f
                if k.any(): pose(I[k], t[k], s.case[I[k]], mat)
        else:
            for f, mat in ((False, 'zone_1'), (True, 'zone_2')):
                k = F == f; nb = int([0, 0, min(300, s.ncartes_ * .16), min(110, s.ncartes_ * .06)][lod] * k.mean())
                if nb < 4: continue
                X = s.milieu[k]; c, e = kmeans2(X, nb, seed=1, minit='++'); d = np.linalg.norm(X - c[e], axis=1); t = np.sqrt(np.bincount(e, d ** 2, nb) / np.maximum(np.bincount(e, None, nb), 1)) * 1.9 + s.carte * .75; ok = np.bincount(e, None, nb) > 0; c, t = c[ok], t[ok]; j = cKDTree(s.milieu).query(c)[1]; g = np.random.default_rng(3); out = unit(c - s.centre[j]); d = unit(np.cross(out, unit(g.normal(size=c.shape)))); m.cartes(c - d * t[:, None] / 2, d, out * [0, 0, .75, .55][lod] + unit(g.normal(size=c.shape)) * .8, t, 3, mat, s.centre[j], .85, o[j], s.ph[s.ip[j]], s.fl[s.ip[j]], seg=1, plie=0)
        return m.fini()
