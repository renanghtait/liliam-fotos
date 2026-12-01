"""Aumenta com Real-ESRGAN (x4plus) as fotos marcadas em lista.json e salva com lado maior = 1024 px.

Uso: python scripts/aumentar.py <parte> <total_de_partes>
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

CDN = "https://cdn.awsli.com.br/"
MODELO = "RealESRGAN_x4plus.pth"
ALVO = 1024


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


def aumentar_rgb(modelo, im):
    arr = np.asarray(im.convert("RGB"), dtype=np.float32) / 255.0
    t = torch.from_numpy(arr).permute(2, 0, 1).unsqueeze(0)
    with torch.inference_mode():
        out = modelo(t)
    out = out.squeeze(0).clamp(0, 1).permute(1, 2, 0).numpy()
    return Image.fromarray((out * 255.0 + 0.5).astype(np.uint8), "RGB")


def tamanho_final(w, h):
    if w >= h:
        return ALVO, round(h * ALVO / w)
    return round(w * ALVO / h), ALVO


def main():
    parte, total = int(sys.argv[1]), int(sys.argv[2])
    torch.set_num_threads(os.cpu_count() or 4)
    lista = json.load(open("lista.json"))
    fila = [e for e in lista if e["acao"] == "aumentar"]
    fila = [e for i, e in enumerate(fila) if i % total == parte]
    print(f"parte {parte}/{total}: {len(fila)} fotos", flush=True)
    modelo = ModelLoader().load_from_file(MODELO).model.eval()
    os.makedirs("saida", exist_ok=True)
    for n, e in enumerate(fila, 1):
        inicio = time.time()
        im = Image.open(io.BytesIO(baixar(CDN + e["caminho"])))
        im.load()
        tem_alfa = im.mode in ("RGBA", "LA") or (im.mode == "P" and "transparency" in im.info)
        grande = aumentar_rgb(modelo, im)
        w, h = tamanho_final(*im.size)
        final = grande.resize((w, h), Image.LANCZOS)
        if tem_alfa:
            alfa = im.convert("RGBA").getchannel("A").resize((w, h), Image.LANCZOS)
            final = final.convert("RGBA")
            final.putalpha(alfa)
            destino = f"saida/{e['imagem_id']}.png"
            final.save(destino, optimize=True)
        else:
            destino = f"saida/{e['imagem_id']}.jpg"
            final.save(destino, quality=92, optimize=True, progressive=True, subsampling=0)
        print(f"[{n}/{len(fila)}] {e['imagem_id']} {im.size} -> {final.size} em {time.time() - inicio:.0f}s", flush=True)


if __name__ == "__main__":
    main()
