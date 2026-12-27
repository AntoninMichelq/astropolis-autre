"""Planche de rameaux sous la neige : même découpe que le sapin, un peu gonflée, presque blanche."""
import numpy as np, scipy.ndimage as nd
from PIL import Image
a = np.asarray(Image.open('../tex/T_feuilles_sapin_C.png')).astype('f4') / 255; l = a[..., :3].mean(-1); al = np.clip(nd.gaussian_filter(nd.grey_dilation(a[..., 3], 9), 2.5) * 1.5 - .25, 0, 1)
h = nd.gaussian_filter(al, 7) * .7 + nd.gaussian_filter(al * (.5 + .5 * l), 2) * .3; c = np.clip(.80 + .22 * h + .05 * (nd.gaussian_filter(l, 1.5) - .5), 0, 1); C = np.stack([c * .97, c * .985, np.clip(c * 1.02, 0, 1), al], -1)
gy, gx = np.gradient(h * 26); N = np.stack([-gx, gy, np.ones_like(h)], -1); N /= np.linalg.norm(N, axis=-1, keepdims=True)
Image.fromarray((C * 255).astype('u1'), 'RGBA').save('../tex/T_feuilles_sapin_neige_C.png'); Image.fromarray(((N * .5 + .5) * 255).astype('u1')).save('../tex/T_feuilles_sapin_neige_N.png')
