"""Confere na loja quais fotos antigas ainda estao na galeria e se as novas estao no lugar."""
import json
import re
import requests

LOJA = "https://lojavirtual.liliaminteriores.com.br"
s = requests.Session()
s.headers["User-Agent"] = "Mozilla/5.0 (liliam-fotos)"
trocas = {}
for f in ("trocas-liso.json", "trocas-textura.json"):
    for pid, m in json.load(open(f)).items():
        trocas.setdefault(pid, {}).update(m)
urls = re.findall(r"<loc>([^<]+)</loc>", s.get(LOJA + "/sitemap/product-1.xml", timeout=60).text)
resultado = {"antigas_ainda_no_site": {}, "novas_faltando": {}, "produtos_conferidos": 0}
for u in urls:
    h = s.get(u, timeout=60).text
    m = re.search(r"var PRODUTO_ID = '(\d+)'", h)
    if not m or m.group(1) not in trocas:
        continue
    pid = m.group(1)
    ids = set(re.findall(r'data-imagem-id="(\d+)"', h))
    resultado["produtos_conferidos"] += 1
    velhas = [v for v in trocas[pid] if v in ids]
    faltam = [n for n in trocas[pid].values() if n not in ids]
    if velhas:
        resultado["antigas_ainda_no_site"][pid] = velhas
    if faltam:
        resultado["novas_faltando"][pid] = faltam
json.dump(resultado, open("conferencia.json", "w"), indent=1)
print(json.dumps(resultado))
