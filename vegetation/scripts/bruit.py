"""Bruits raccordables et outils d'image (numpy). Tableaux [ligne, colonne], valeurs 0..1, v vers le bas."""
import numpy as np
from scipy import ndimage as nd
from scipy.spatial import cKDTree
from PIL import Image


def norme(a, lo=0., hi=1.):
    a = a - a.min(); return lo + (hi - lo) * a / max(a.max(), 1e-9)


def egal(a):
    """répartition uniforme : chaque valeur devient son rang"""
    r = np.empty(a.size); r[np.argsort(a, None)] = np.linspace(0, 1, a.size); return r.reshape(a.shape)


def fft(n, graine, f0=4, pente=1.8, ax=1., ay=1., f1=None):
    """bruit fractal périodique ; f0 = fréquence de départ, ax ou ay < 1 = étiré dans ce sens"""
    h, w = (n, n) if np.isscalar(n) else n; g = np.random.default_rng(graine)
    kx = np.fft.fftfreq(w) * w / ax; ky = np.fft.fftfreq(h) * h / ay; k = np.hypot(kx[None], ky[:, None])
    s = np.where(k > 0, (np.maximum(k, 1e-6) / f0) ** -pente, 0) * (1 - np.exp(-(k / f0) ** 4))
    if f1: s = s * np.exp(-(k / f1) ** 2)
    return egal(np.fft.ifft2(np.fft.fft2(g.standard_normal((h, w))) * s).real)


def tordre(a, dx, dy):
    """déplace l'image de dx, dy pixels, avec raccord"""
    y, x = np.mgrid[:a.shape[0], :a.shape[1]].astype('f4'); f = lambda b: nd.map_coordinates(b, [y + dy, x + dx], order=1, mode='grid-wrap')
    return f(a) if a.ndim == 2 else np.stack([f(a[..., i]) for i in range(a.shape[2])], -1)


def cellules(n, nb, graine, ax=1., ay=1., gigue=1.):
    """Voronoï périodique : distance au 1er, au 2e point, numéro de cellule. ax/ay étirent les cellules."""
    h, w = (n, n) if np.isscalar(n) else n; g = np.random.default_rng(graine); p = g.random((nb, 2))
    q = np.concatenate([p + [i, j] for i in (-1, 0, 1) for j in (-1, 0, 1)]); num = np.tile(np.arange(nb), 9)
    e = np.array([1 / ax, 1 / ay]); y, x = np.mgrid[:h, :w]; c = np.stack([(x + .5) / w, (y + .5) / h], -1).reshape(-1, 2)
    d, i = cKDTree(q * e).query(c * e, k=2, workers=4); return d[:, 0].reshape(h, w), d[:, 1].reshape(h, w), num[i[:, 0]].reshape(h, w)


def doux(a, s): return nd.gaussian_filter(a, s if np.isscalar(s) or len(s) == a.ndim else (*s, 0), mode='wrap')
def marche(a, lo, hi): t = np.clip((a - lo) / (hi - lo), 0, 1); return t * t * (3 - 2 * t)
def rampe(t, *arrets):
    """dégradé : (position, '#couleur'), ..."""
    x = [a[0] for a in arrets]; c = np.array([[int(a[1][i:i + 2], 16) / 255 for i in (1, 3, 5)] for a in arrets]); return np.stack([np.interp(t, x, c[:, k]) for k in range(3)], -1)
def melange(a, b, t): t = np.asarray(t); return a * (1 - t[..., None]) + np.asarray(b) * t[..., None] if a.ndim == 3 else a * (1 - t) + b * t


def normale(h, force):
    """carte de normales OpenGL (vert vers le haut) à partir d'un relief raccordable, force en pixels"""
    dx = (np.roll(h, -1, 1) - np.roll(h, 1, 1)) * .5 * force; dy = (np.roll(h, -1, 0) - np.roll(h, 1, 0)) * .5 * force
    n = np.stack([-dx, dy, np.ones_like(h)], -1); return n / np.linalg.norm(n, axis=-1, keepdims=True)


def creux(h, s=(3, 9, 24), force=2.2):
    """occlusion approchée : plus bas que ses voisins = sombre"""
    o = sum(np.clip(doux(h, x) - h, 0, None) for x in s) / len(s); return np.clip(1 - o * force * 2, 0, 1)


def img(a): return Image.fromarray((np.clip(a, 0, 1) * 255 + .5).astype('u1'))
def baver(rgb, al, seuil=.5):
    """étale la couleur hors du masque, pour les mipmaps"""
    i = nd.distance_transform_edt(al < seuil, return_distances=False, return_indices=True); return rgb[i[0], i[1]]
