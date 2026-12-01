"""Devolve a trama do tecido: soma ao resultado da IA o detalhe fino (passa-alta) da foto original ampliada.

Rodado localmente sobre saida-textura/ -> saida-textura-final/.
"""
import glob
import json
import os

import numpy as np
from PIL import Image
from scipy.ndimage import gaussian_filter

os.makedirs("saida-textura-final", exist_ok=True)
for e in json.load(open("grupos.json")):
    if e["grupo"] != "trama":
        continue
    iid = e["imagem_id"]
    a = Image.open(glob.glob(f"antes/{iid}.*")[0])
    alfa = a.mode in ("RGBA", "LA") or (a.mode == "P" and "transparency" in a.info)
    ia = Image.open(f"saida-textura/{iid}." + ("png" if alfa else "jpg"))
    w, h = ia.size
    up = np.asarray(a.convert("RGB").resize((w, h), Image.LANCZOS), dtype=np.float32)
    det = up - np.stack([gaussian_filter(up[..., i], 1.6) for i in range(3)], -1)
    out = Image.fromarray(np.clip(np.asarray(ia.convert("RGB"), dtype=np.float32) + det, 0, 255).astype(np.uint8))
    if alfa:
        out = out.convert("RGBA")
        out.putalpha(ia.getchannel("A"))
        out.save(f"saida-textura-final/{iid}.png", optimize=True)
    else:
        out.save(f"saida-textura-final/{iid}.jpg", quality=92, optimize=True, progressive=True, subsampling=0)
