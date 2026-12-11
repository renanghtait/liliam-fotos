"""Tira o fundo (rembg) das imagens de recortar/ e salva PNG transparente em recortes/<modelo>-<nome>.png."""
import glob
import io
import os
import sys

import requests

from PIL import Image
from rembg import new_session, remove

os.makedirs("recortes", exist_ok=True)
for modelo in sys.argv[1:]:
    sess = new_session(modelo)
    entradas = [(f, None) for f in sorted(glob.glob("recortar/*")) if not f.endswith(".txt")]
    if os.path.exists("recortar/urls.txt"):
        for linha in open("recortar/urls.txt"):
            if linha.strip():
                nome, url = linha.split()
                entradas.append((nome, url))
    for f, url in entradas:
        if url:
            im = Image.open(io.BytesIO(requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0"}).content)).convert("RGB")
        else:
            im = Image.open(f).convert("RGB")
        out = remove(im, session=sess, post_process_mask=True)
        nome = os.path.splitext(os.path.basename(f))[0]
        out.save(f"recortes/{modelo}-{nome}.png")
        print(modelo, nome, out.size, flush=True)
