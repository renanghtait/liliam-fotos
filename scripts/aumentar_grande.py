"""Aumenta 4x (Real-ESRGAN x4plus, em blocos) as imagens de entrada/ e salva em 2x em saida-grande/ (para banners)."""
import glob, os
import numpy as np, torch
from PIL import Image
from spandrel import ModelLoader
torch.set_num_threads(os.cpu_count() or 4)
modelo = ModelLoader().load_from_file("RealESRGAN_x4plus.pth").model.eval()
os.makedirs("saida-grande", exist_ok=True)
T, P = 192, 16
for f in sorted(glob.glob("entrada/*")):
    nome = os.path.splitext(os.path.basename(f))[0]
    if os.path.exists(f"saida-grande/{nome}.png"): continue
    im = np.asarray(Image.open(f).convert("RGB"), dtype=np.float32) / 255.0
    h, w, _ = im.shape
    out = np.zeros((h * 4, w * 4, 3), np.float32)
    for y in range(0, h, T):
        for x in range(0, w, T):
            y0, x0 = max(y - P, 0), max(x - P, 0)
            y1, x1 = min(y + T + P, h), min(x + T + P, w)
            t = torch.from_numpy(im[y0:y1, x0:x1]).permute(2, 0, 1).unsqueeze(0)
            with torch.inference_mode():
                r = modelo(t).squeeze(0).clamp(0, 1).permute(1, 2, 0).numpy()
            yy, xx = (y - y0) * 4, (x - x0) * 4
            hh, ww = min(T, h - y) * 4, min(T, w - x) * 4
            out[y * 4:y * 4 + hh, x * 4:x * 4 + ww] = r[yy:yy + hh, xx:xx + ww]
    big = Image.fromarray((out * 255 + 0.5).astype(np.uint8))
    big = big.resize((w * 2, h * 2), Image.LANCZOS)
    big.save(f"saida-grande/{nome}.png")
    print(nome, (w, h), "->", big.size, flush=True)
