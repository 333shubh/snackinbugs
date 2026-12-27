"""Prints flat artwork onto a painted surface so the paint and paper grain show through.

from place_print import place
place(image, print_rgba, quad)  # quad = top-left, top-right, bottom-right, bottom-left in pixels
"""
import numpy as np
from PIL import Image, ImageFilter

def _coeffs(dst, src):
    a, b = [], []
    for (x, y), (u, v) in zip(dst, src):
        a += [[x, y, 1, 0, 0, 0, -u*x, -u*y], [0, 0, 0, x, y, 1, -v*x, -v*y]]
        b += [u, v]
    return np.linalg.solve(np.array(a, float), np.array(b, float))

def as_ink(img):
    """Turns artwork on a pale card into ink with a clear background, so only the drawing prints."""
    a = np.asarray(img.convert("RGB"), float)
    paper = np.median(np.concatenate([a[:, :12].reshape(-1, 3), a[:, -12:].reshape(-1, 3)]), axis=0)
    away = np.abs(a - paper).max(2)
    alpha = np.clip((away - 16) / 30, 0, 1) * 255
    return Image.fromarray(np.dstack([a, alpha]).round().astype("uint8"), "RGBA")

def place(img, art, quad, strength=.94, grain=.9, mask=None):
    """Returns img with art printed on it. mask (L image) limits where ink can land."""
    img = img.convert("RGB"); w, h = art.size
    S = 2                                       # warp at double size for clean edges
    big = art.transform((img.width*S, img.height*S), Image.PERSPECTIVE,
        _coeffs([(x*S, y*S) for x, y in quad], [(0, 0), (w, 0), (w, h), (0, h)]), Image.BICUBIC)
    warped = big.resize(img.size, Image.LANCZOS)
    a = np.asarray(warped, float); base = np.asarray(img, float)
    lum = base.mean(2); soft = np.asarray(img.convert("L").filter(ImageFilter.GaussianBlur(9)), float)
    tooth = np.clip(1 + (lum - soft) / 255 * 3.2 * grain, .72, 1.12)   # grain of the painted paper
    alpha = np.clip(a[..., 3] / 255 * strength / tooth, 0, 1)
    if mask is not None: alpha *= np.asarray(mask.convert("L"), float) / 255
    ink = np.clip(a[..., :3] * tooth[..., None] + (lum - soft)[..., None] * .5, 0, 255)
    out = base * (1 - alpha[..., None]) + ink * alpha[..., None]
    return Image.fromarray(out.round().astype("uint8"))
