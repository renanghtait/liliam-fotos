"""Ajuda com fotos recortadas (fundo transparente).

Antes de passar pela IA, as areas transparentes recebem a cor da borda do movel
(em vez de preto), para nao surgir um contorno escuro em volta do produto.
"""
import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter


def espalhar_cor(im_rgba):
    rgba = np.asarray(im_rgba.convert("RGBA"), dtype=np.float32) / 255.0
    rgb, a = rgba[..., :3], rgba[..., 3:4]
    cheio = (a > 0.98).astype(np.float32)
    base = rgb * cheio
    preenchido = rgb.copy()
    falta = (a <= 0.98)[..., 0]
    for raio in (2, 4, 8, 16, 32, 64, 128):
        def borrar(x):
            return np.stack([gaussian_filter(x[..., i], raio) for i in range(x.shape[-1])], -1)
        num = borrar(base)
        den = borrar(cheio)
        cor = num / np.maximum(den, 1e-6)
        ok = (den[..., 0] > 1e-3) & falta
        preenchido[ok] = cor[ok]
        falta &= ~ok
        if not falta.any():
            break
    misto = rgb * a + preenchido * (1 - a)
    return Image.fromarray((np.clip(misto, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB")


def tem_alfa(im):
    return im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
