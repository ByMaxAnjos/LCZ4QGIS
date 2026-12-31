# Manual do LCZ4QGIS

Manual em português do plugin, publicado em dois formatos:

- `index.html` — manual navegável, com busca na referência, sumário lateral, links para PDF e layout responsivo.
- `LCZ4QGIS-Manual.pdf` — versão A4 para leitura offline e impressão, com sumário, cabeçalho, numeração de páginas e marcadores.

## Regerar

```bash
python3 manual/build.py            # HTML + PDF (PDF requer playwright e Chromium)
python3 manual/build.py --no-pdf   # apenas HTML
```

O HTML não carrega fontes, scripts nem folhas de estilo externas. As imagens ficam em `manual/assets/`.

## Estrutura

- `chapters.py` — textos narrativos: apresentação, instalação, primeiros passos, fundamentos, interface, oito trilhas, automação, solução de problemas e boas práticas.
- `reference.py` — fichas em português das 41 ferramentas.
- `data.py` — classes LCZ, famílias de parâmetros, glossário e referências.
- `build.py` — monta o HTML, gera o PDF e adiciona os marcadores.
- `styles.css`, `manual.js` — apresentação e interações (busca, cópia, navegação móvel).

O manual usa o template visual do LCZ (fundo `#f5f5f7`, tinta `#1d1d1f`, linhas `#d2d2d7`, verde `#0b6b46`, tipografia do sistema e mosaico com a paleta oficial de 17 classes). As fichas de ferramentas vêm de `reference.py`; as tabelas **Parâmetros da função** e **Parâmetros gerados** são expandidas automaticamente de `lcz4qgis/specs.py` por `lcz4qgis/specdocs.py`, a mesma fonte usada pelo Help do plugin e por `docs/ALGORITHMS.md`. Códigos-fonte, cadernos de LCZ4py e links de dados são resolvidos por `lcz4qgis/docs.py`.

## Imagens

- `vaduz-map.png`, `vaduz-area.png` — saídas reais do LCZ4py 0.2.0 sobre o mapa LCZ de Vaduz, Liechtenstein.
- `berlin-uhi.png` — saída real de `lcz_uhi_intensity` com o conjunto de exemplo de Berlim.
- `sentinel2-juiz-de-fora.png` — composição Sentinel-2 L2A do caderno 04 do LCZ4py.
- `settings-light.png`, `settings-dark.png`, `help-panel.png`, `figure-viewer.png` — capturas da interface do plugin no QGIS.
- `lcz.svg` — ícone do plugin.
