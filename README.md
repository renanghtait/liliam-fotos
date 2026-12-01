# liliam-fotos

Fotos dos produtos da Liliam Interiores (lojavirtual.liliaminteriores.com.br) aumentadas com IA (Real-ESRGAN x4plus).

- `scripts/listar.py` – lista as fotos de todos os produtos e mede o tamanho original.
- `scripts/aumentar.py` – aumenta as fotos abaixo de 1000 px e salva com o lado maior em 1024 px.
- `lista.json` – resultado da listagem (o que foi aumentado, o que ficou igual, o que é pequeno demais).
- `saida/` – fotos prontas, com o nome igual ao id da imagem na Loja Integrada.

Para rodar de novo: Actions → "Aumentar fotos com IA" → Run workflow.
