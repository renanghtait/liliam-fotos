"""Versao que preserva a textura do tecido: Real-ESRGAN general-x4v3 com pouca reducao de ruido.

Mistura (DNI) os pesos do modelo general-x4v3 com o wdn-x4v3 (sem reducao de ruido).
REDUCAO=0.25 -> 25% general + 75% wdn: mantem a trama e o grao do tecido.
Uso: python scripts/aumentar_textura.py
"""
import io
import json
import os
import sys
import time

import numpy as np
import requests
import torch
from PIL import Image
from spandrel import ModelLoader

sys.path.insert(0, os.path.dirname(__file__))
from recorte import espalhar_cor  # noqa: E402

CDN = "https://cdn.awsli.com.br/"
ALVO = 1024
REDUCAO = float(os.environ.get("REDUCAO", "0.25"))


def baixar(url):
    for t in range(4):
        try:
            r = requests.get(url, timeout=60, headers={"User-Agent": "Mozilla/5.0 (liliam-fotos)"})
            r.raise_for_status()
            return r.content
        except Exception:  # noqa: BLE001
            if t == 3:
                raise
            time.sleep(3 + 3 * t)


def pesos(caminho):
    sd = torch.load(caminho, map_location="cpu", weights_only=True)
    for chave in ("params_ema", "params"):
        if chave in sd:
            return sd[chave]
    return sd


def main():
    torch.set_num_threads(os.cpu_count() or 4)
    a, b = pesos("realesr-general-x4v3.pth"), pesos("realesr-general-wdn-x4v3.pth")
    misto = {k: REDUCAO * a[k] + (1 - REDUCAO) * b[k] for k in a}
    modelo = ModelLoader().load_from_state_dict(misto).model.eval()
    grupos = json.load(open("grupos.json"))
    fila = [e for e in grupos if e["grupo"] == "trama"]
    os.makedirs("saida-textura", exist_ok=True)
    print(f"{len(fila)} fotos, reducao de ruido {REDUCAO}", flush=True)
    for n, e in enumerate(fila, 1):
        inicio = time.time()
        im = Image.open(io.BytesIO(baixar(CDN + e["caminho"])))
        im.load()
        def roda(img_rgb):
            arr = np.asarray(img_rgb, dtype=np.float32) / 255.0
            t = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0)
            with torch.inference_mode():
                out = modelo(t).squeeze(0).clamp(0, 1).permute(1, 2, 0).numpy()
            return Image.fromarray((out * 255 + 0.5).astype(np.uint8), "RGB")

        w, h = im.size
        tam = (ALVO, round(h * ALVO / w)) if w >= h else (round(w * ALVO / h), ALVO)
        tem_alfa = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        final = roda(espalhar_cor(im) if tem_alfa else im.convert("RGB")).resize(tam, Image.LANCZOS)
        if tem_alfa:
            # o recorte (fundo transparente) tambem passa pela IA, para a borda ficar nitida
            alfa = im.convert("RGBA").getchannel("A")
            alfa_grande = roda(Image.merge("RGB", (alfa, alfa, alfa))).convert("L").resize(tam, Image.LANCZOS)
            final = final.convert("RGBA")
            final.putalpha(alfa_grande)
            final.save(f"saida-textura/{e['imagem_id']}.png", optimize=True)
        else:
            final.save(f"saida-textura/{e['imagem_id']}.jpg", quality=92, optimize=True, progressive=True, subsampling=0)
        print(f"[{n}/{len(fila)}] {e['imagem_id']} {im.size} -> {tam} em {time.time() - inicio:.0f}s", flush=True)


if __name__ == "__main__":
    main()
