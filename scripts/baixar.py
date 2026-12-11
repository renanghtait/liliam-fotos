"""Baixa as URLs de baixar/urls.txt (linhas 'nome url') para baixados/."""
import os, urllib.request
os.makedirs("baixados", exist_ok=True)
for linha in open("baixar/urls.txt"):
    p = linha.split()
    if len(p) != 2: continue
    nome, url = p
    ext = os.path.splitext(url.split("?")[0])[1] or ".jpg"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    open(f"baixados/{nome}{ext}", "wb").write(urllib.request.urlopen(req, timeout=60).read())
    print(nome, flush=True)
