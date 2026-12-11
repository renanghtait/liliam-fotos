"""Aumenta 4x (Real-ESRGAN x4plus) as imagens de entrada/ e salva em tamanho cheio em saida-grande/ (para banners)."""
import glob
import os

import numpy as np
import torch
from PIL import Image
from spandrel import ModelLoader

torch.set_num_threads(os.cpu_count() or 4)
modelo = ModelLoader().load_from_file("RealESRGAN_x4plus.pth").model.eval()
os.makedirs("saida-grande", exist_ok=True)
for f in sorted(glob.glob("entrada/*")):
    im = Image.open(f).convert("RGB")
    t = torch.from_numpy(np.asarray(im, dtype=np.float32) / 255.0).permute(2, 0, 1).unsqueeze(0)
    with torch.inference_mode():
        out = modelo(t).squeeze(0).clamp(0, 1).permute(1, 2, 0).numpy()
    nome = os.path.splitext(os.path.basename(f))[0]
    Image.fromarray((out * 255 + 0.5).astype(np.uint8)).save(f"saida-grande/{nome}.png")
    print(nome, im.size, "->", (out.shape[1], out.shape[0]), flush=True)
