"""Lista todas as fotos de produto da loja e mede o tamanho original de cada uma.

Gera lista.json com uma entrada por foto (sem repetir a mesma imagem_id).
"""
import io
import json
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

import requests
from PIL import Image

LOJA = "https://lojavirtual.liliaminteriores.com.br"
CDN = "https://cdn.awsli.com.br/"
UA = {"User-Agent": "Mozilla/5.0 (liliam-fotos; ajuste de fotos)"}
LIMITE = 1000  # fotos com o lado maior abaixo disso serao aumentadas
MINIMO = 300   # abaixo disso a foto e pequena demais para a IA salvar

s = requests.Session()
s.headers.update(UA)


def get(url, **kw):
    for tentativa in range(4):
        try:
            r = s.get(url, timeout=60, **kw)
            r.raise_for_status()
            return r
        except Exception as e:  # noqa: BLE001
            if tentativa == 3:
                raise
            time.sleep(2 + tentativa * 3)


def produtos():
    xml = get(LOJA + "/sitemap/product-1.xml").text
    return re.findall(r"<loc>([^<]+)</loc>", xml)


def fotos_da_pagina(url):
    html = get(url).text
    vistos = {}
    for m in re.finditer(r"<a[^>]+>", html):
        tag = m.group(0)
        g = re.search(r'data-imagem-grande="([^"]+)"', tag)
        i = re.search(r'data-imagem-id="(\d+)"', tag)
        if g and i and i.group(1) not in vistos:
            caminho = re.sub(r"^https?://cdn\.awsli\.com\.br/(\d+x\d+/)?", "", g.group(1))
            vistos[i.group(1)] = caminho
    nome = re.search(r"<h1[^>]*>(.*?)</h1>", html, re.S)
    nome = re.sub(r"<[^>]+>|\s+", " ", nome.group(1)).strip() if nome else ""
    return nome, list(vistos.items())


def medir(caminho):
    r = get(CDN + caminho)
    im = Image.open(io.BytesIO(r.content))
    return im.size, im.mode, len(r.content)


def main():
    urls = produtos()
    print(f"{len(urls)} produtos", flush=True)
    entradas, ja = [], set()
    for url in urls:
        nome, fotos = fotos_da_pagina(url)
        for posicao, (imagem_id, caminho) in enumerate(fotos):
            if imagem_id in ja:
                continue
            ja.add(imagem_id)
            m = re.search(r"/produto/(\d+)/", caminho)
            entradas.append({
                "pagina": url.replace(LOJA, ""),
                "produto_nome": nome,
                "produto_id_caminho": m.group(1) if m else None,
                "imagem_id": imagem_id,
                "posicao": posicao,
                "caminho": caminho,
            })
    with ThreadPoolExecutor(8) as ex:
        medidas = list(ex.map(lambda e: medir(e["caminho"]), entradas))
    for e, ((w, h), modo, bytes_) in zip(entradas, medidas):
        lado = max(w, h)
        e.update(largura=w, altura=h, modo=modo, bytes=bytes_)
        if lado >= LIMITE:
            e["acao"] = "manter"
        elif lado < MINIMO:
            e["acao"] = "pequena_demais"
        else:
            e["acao"] = "aumentar"
    json.dump(entradas, open("lista.json", "w"), ensure_ascii=False, indent=1)
    resumo = {}
    for e in entradas:
        resumo[e["acao"]] = resumo.get(e["acao"], 0) + 1
    print(json.dumps(resumo), flush=True)


if __name__ == "__main__":
    sys.exit(main())
