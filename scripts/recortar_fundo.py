"""Tira o fundo (rembg) das imagens de recortar/ e salva PNG transparente em recortes/<modelo>-<nome>.png."""
import glob
import os
import sys

from PIL import Image
from rembg import new_session, remove

os.makedirs("recortes", exist_ok=True)
for modelo in sys.argv[1:]:
    sess = new_session(modelo)
    for f in sorted(glob.glob("recortar/*")):
        im = Image.open(f).convert("RGB")
        out = remove(im, session=sess, post_process_mask=True)
        nome = os.path.splitext(os.path.basename(f))[0]
        out.save(f"recortes/{modelo}-{nome}.png")
        print(modelo, nome, out.size, flush=True)
