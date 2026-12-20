#!/usr/bin/env python3
"""Gera manual/index.html e manual/LCZ4QGIS-Manual.pdf.

Uso:
    python3 manual/build.py            # HTML + PDF
    python3 manual/build.py --no-pdf   # só HTML

O HTML é autocontido (CSS, JS, imagens e dados locais, sem CDN). O PDF é
impresso pelo Chromium via Playwright, com cabeçalho e numeração de páginas.
"""
from __future__ import annotations

import argparse
import html
import re
import sys
import unicodedata
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.path.insert(0, str(HERE))
sys.path.insert(0, str(ROOT))

import chapters  # noqa: E402
import data as manual_data  # noqa: E402
import reference  # noqa: E402
from lcz4qgis import brand, docs, specdocs, specs  # noqa: E402

def _plugin_version():
    text = (ROOT / "lcz4qgis" / "metadata.txt").read_text(encoding="utf-8")
    match = re.search(r"^version\s*=\s*(\S+)", text, flags=re.MULTILINE)
    return match.group(1) if match else "dev"


VERSION = _plugin_version()


# --------------------------------------------------------------------------
# small helpers
# --------------------------------------------------------------------------
def esc(text):
    return html.escape(text, quote=True)


def inline(text):
    """Escape text, then allow **bold** and `code`."""
    out = html.escape(text, quote=False)
    out = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", out)
    out = re.sub(r"`([^`]+)`", r"<code>\1</code>", out)
    return out


def fold(text):
    norm = unicodedata.normalize("NFD", text)
    return re.sub(r"[\u0300-\u036f]", "", norm).lower()


def short_url(url):
    if "doi.org/" in url:
        return "doi:" + url.split("doi.org/", 1)[1]
    label = re.sub(r"^https?://(www\.)?", "", url).rstrip("/")
    return label if len(label) <= 46 else label[:43] + "…"


GROUP_INFO = {
    specs.G1: ("mapas", "1 · Mapas LCZ", "Mapas globais, regionais (Europa e EUA) e do LCZ Generator."),
    specs.G2: ("visualizacao", "2 · Visualização e área", "Mapas, áreas por classe e comparação de variáveis contínuas."),
    specs.G3: ("parametros", "3 · Parâmetros morfológicos", "Tabela de parâmetros LCZ e Parâmetros do Dossel Urbano observados."),
    specs.G4: ("sensoriamento", "4 · Sensoriamento remoto", "LST, imagens do Planetary Computer, índices espectrais e estatísticas."),
    specs.G5: ("grade", "5 · Clima e ambiente em grade", "Altura de dossel, chuva, ERA5-Land, PDSI, poluição e estatísticas zonais."),
    specs.G6: ("series", "6 · Séries temporais e anomalias", "Séries por LCZ, anomalias por estação e mapas de anomalia."),
    specs.G7: ("icu", "7 · Ilha de calor urbana", "ICU de dossel por estações e ICU de superfície por LST."),
    specs.G8: ("interpolacao", "8 · Interpolação e geoestatística", "Variograma, krigagem, RBF, IDW, ML + UCP e validação."),
    specs.G9: ("conforto", "9 · Métricas climáticas, conforto e seca", "DTR, graus-hora, UTCI, fluxo de calor antropogênico e índices de seca SPI e SPEI."),
}

KIND_PT = {"raster": "GeoTIFF", "vector": "GeoPackage", "figure": "PNG", "table": "CSV"}

PAGE_PARTS = [
    ("Comece aqui", ["sobre", "apresentacao", "instalacao", "primeiros-passos"]),
    ("Fundamentos", ["fundamentos", "interface"]),
    ("Trilhas de aprendizagem", [t["id"] for t in chapters.TRACKS]),
    ("Referência", ["referencia"]),
    ("Uso avançado", ["receitas", "solucao", "boas-praticas"]),
    ("Apêndices", ["glossario", "referencias", "apendice-matriz", "apendice-parametros"]),
]

TITLES = {
    "sobre": ("Comece aqui", "Sobre este manual"),
    "apresentacao": ("Comece aqui", "O que é o LCZ4QGIS"),
    "instalacao": ("Comece aqui", "Instalação e configuração"),
    "primeiros-passos": ("Comece aqui", "Primeiro mapa em cinco minutos"),
    "fundamentos": ("Fundamentos", "Conceitos, dados e escalas"),
    "interface": ("Fundamentos", "Interface, ajuda e parâmetros"),
    "receitas": ("Uso avançado", "Lote, Model Designer, linha de comando e relatórios"),
    "solucao": ("Uso avançado", "Solução de problemas"),
    "boas-praticas": ("Uso avançado", "Boas práticas e limites de interpretação"),
    "glossario": ("Apêndices", "Glossário"),
    "referencias": ("Apêndices", "Referências"),
    "apendice-matriz": ("Apêndices", "Apêndice A. Matriz das 41 ferramentas"),
    "apendice-parametros": ("Apêndices", "Apêndice B. Famílias de parâmetros LCZ"),
}

NAV_LABEL = {
    "sobre": "Sobre este manual",
    "apresentacao": "O que é o LCZ4QGIS",
    "instalacao": "Instalação e configuração",
    "primeiros-passos": "Primeiro mapa em 5 minutos",
    "fundamentos": "Conceitos, dados e escalas",
    "interface": "Interface, ajuda e parâmetros",
    "referencia": "Todos os 41 algoritmos",
    "receitas": "Lote, Modelador, CLI e relatórios",
    "solucao": "Solução de problemas",
    "boas-praticas": "Boas práticas e limites",
    "glossario": "Glossário",
    "referencias": "Referências",
    "apendice-matriz": "Apêndice A. Matriz de ferramentas",
    "apendice-parametros": "Apêndice B. Parâmetros LCZ",
}


# --------------------------------------------------------------------------
# generated sections
# --------------------------------------------------------------------------
def _key_html(row):
    key = "<code>%s</code>" % esc(row["key"])
    kw = row.get("kw")
    if kw and kw != row["key"].lower():
        key += ' <span class="kw-map">&rarr; %s</span>' % esc(kw)
    return key


def _param_table(spec):
    rows = specdocs.param_rows(spec)
    out = ['<div class="tool-block tool-params"><p class="tool-label">Parâmetros da função</p>',
           '<div class="table-wrap param-wrap"><table class="param-table"><thead><tr>',
           '<th>Parâmetro</th><th>Tipo</th><th>Obrigatório</th><th>Padrão e opções</th>',
           '</tr></thead><tbody>']
    for r in rows:
        advanced = ' <span class="tag">avançado</span>' if r["advanced"] else ""
        out.append(
            '<tr><td><strong>%s</strong>%s<br>%s</td><td>%s</td><td>%s</td><td>%s</td></tr>' % (
                esc(r["label"]), advanced, _key_html(r), esc(specdocs.type_label(r, "pt")),
                esc(specdocs.requirement_text(r, "pt")), esc(specdocs.detail_text(r, "pt"))))
    out.append('</tbody></table></div></div>')
    return "\n".join(out)


def _output_table(spec):
    rows = specdocs.output_rows(spec)
    out = ['<div class="tool-block tool-outputs"><p class="tool-label">Parâmetros gerados</p>']
    if not rows:
        return "\n".join(out + ['<p>Nenhum arquivo gerado; a ferramenta apenas remove os arquivos de cache.</p></div>'])
    out += ['<div class="table-wrap param-wrap"><table class="param-table"><thead><tr>',
            '<th>Saída</th><th>Chave</th><th>Formato</th><th>Observação</th>',
            '</tr></thead><tbody>']
    for r in rows:
        notes = []
        if r["optional"]:
            notes.append("opcional")
        if r["implicit"]:
            notes.append("relatório HTML opcional com figuras e tabelas incorporadas")
        if r["colormap"]:
            notes.append("tabela de cores LCZ incluída")
        if r["has_bands"]:
            notes.append("nomes das bandas gravados no GeoTIFF")
        out.append('<tr><td><strong>%s</strong></td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>' % (
            esc(r["label"]), esc(r["key"]), esc(r["format"]), esc("; ".join(notes) or "—")))
    out.append('</tbody></table></div></div>')
    return "\n".join(out)


def build_reference():
    titles = {s["func"]: s["title"] for s in specs.SPECS}
    out = [
        '<span class="eyebrow">Referência</span>',
        '<h2 id="referencia-title">As 41 ferramentas</h2>',
        '<p class="lede">Cada ficha traz o que a ferramenta faz, quando usar, todos os parâmetros de entrada (inclusive os avançados), os parâmetros gerados em cada saída, um exemplo no QGIS e links para código-fonte, cadernos de LCZ4py e fontes de dados.</p>',
        '<aside class="note note-dica"><div class="note-title">Figuras para publicação</div>'
        '<div class="note-body">As 17 ferramentas que geram figura têm, nos parâmetros avançados, <strong>Figure style</strong> '
        '(<code>default</code>, <code>nature</code>, <code>science</code> ou <code>generic_bw</code>) e '
        '<strong>Print resolution (DPI)</strong>. O padrão é <strong>300 DPI</strong>, adequado à maioria das revistas; '
        'use <code>600</code> para traços finos, mapas com muitos detalhes ou impressão em alta qualidade. O intervalo aceito é '
        'de 72 a 1200 DPI. O estilo define tamanho físico e tipografia; o DPI define a resolução final do PNG.</div></aside>',
        '<div class="ref-tools screen-only">',
        '<input class="tool-search" id="tool-search" type="search" placeholder="Buscar por ferramenta, função ou palavra-chave" aria-label="Buscar ferramentas" autocomplete="off">',
        '<span class="tool-count" id="tool-count">41 ferramentas</span>',
        '</div>',
        '<div class="ref-jump">',
    ]
    groups = []
    for spec in specs.SPECS:
        if spec["group"] not in groups:
            groups.append(spec["group"])
    for group in groups:
        gid, gname, _ = GROUP_INFO[group]
        out.append('<a href="#grp-%s">%s</a>' % (gid, esc(gname.split(" · ", 1)[1])))
    out.append('</div>')
    out.append('<div class="empty-state" id="tool-empty">Nenhuma ferramenta corresponde à busca. '
               '<button type="button" class="copy-btn" data-clear-search style="border-color:#d2d2d7;color:#1d1d1f">Limpar busca</button></div>')

    link_labels = {
        "Source code (LCZ4py)": "Código-fonte (LCZ4py)",
        "Tutorial notebook (English, Colab)": "Tutorial em inglês (Colab)",
        "Tutorial notebook (português, Colab)": "Tutorial em português (Colab)",
        "Example station dataset — Berlin (CSV)": "Conjunto de exemplo — Berlim (CSV)",
        "Anjos et al. (2025), LCZ4r / LCZ4py workflow paper": "Anjos et al. (2025), artigo do LCZ4r / LCZ4py",
        "WUDAPT — LCZ scheme": "WUDAPT — esquema LCZ",
        "Global LCZ map archive (Zenodo)": "Mapa LCZ global (Zenodo)",
        "Stewart & Oke (2012), the LCZ scheme": "Stewart & Oke (2012), esquema LCZ",
        "European LCZ map archive (Zenodo)": "Mapa LCZ europeu (Zenodo)",
        "CONUS LCZ map archive (Zenodo)": "Mapa LCZ CONUS (Zenodo)",
        "LCZ Generator factsheets": "Factsheets do LCZ Generator",
        "Demuzere et al. (2021), LCZ Generator paper": "Demuzere et al. (2021), artigo do LCZ Generator",
        "Meta/WRI Canopy Height Map v2 (AWS Open Data)": "Mapa de altura do dossel Meta/WRI v2 (AWS Open Data)",
        "Sentinel-3 SLSTR LST on Planetary Computer": "LST Sentinel-3 SLSTR no Planetary Computer",
        "Landsat Collection 2 on Planetary Computer": "Landsat Collection 2 no Planetary Computer",
        "Voogt & Oke (2003), thermal remote sensing of urban climates": "Voogt & Oke (2003), sensoriamento termal de climas urbanos",
        "Planetary Computer datasets": "Conjuntos do Planetary Computer",
        "Sentinel-2 Level-2A on Planetary Computer": "Sentinel-2 Level-2A no Planetary Computer",
        "STAC specification": "Especificação STAC",
        "USGS — Landsat spectral indices": "USGS — índices espectrais Landsat",
        "CHIRPS rainfall data (UC Santa Barbara)": "Dados de chuva CHIRPS (UC Santa Barbara)",
        "Funk et al. (2015), CHIRPS dataset paper": "Funk et al. (2015), artigo do CHIRPS",
        "ERA5-Land daily aggregates for Latin America (Zenodo)": "ERA5-Land diário para a América Latina (Zenodo)",
        "Copernicus CDS — how to get an API key": "Copernicus CDS — como obter a chave da API",
        "ERA5-Land monthly means dataset": "Conjunto ERA5-Land de médias mensais",
        "TerraClimate datasets": "Conjuntos TerraClimate",
        "Abatzoglou et al. (2018), TerraClimate paper": "Abatzoglou et al. (2018), artigo do TerraClimate",
        "GHAP dataset (Zenodo)": "Conjunto GHAP (Zenodo)",
        "NASA MERRA-2 project": "Projeto NASA MERRA-2",
        "scikit-learn — Random Forest user guide": "scikit-learn — guia do Random Forest",
        "contextily documentation (basemaps)": "Documentação do contextily (basemaps)",
        "WMO — Standardized Precipitation Index user guide": "WMO — guia do Standardized Precipitation Index",
        "Vicente-Serrano et al. (2010), SPEI paper": "Vicente-Serrano et al. (2010), artigo do SPEI",
        "GHSL — Global Human Settlement Layer (European Commission JRC)": "GHSL — Global Human Settlement Layer (Comissão Europeia JRC)",
        "WUMPOD layers (Zenodo)": "Camadas WUMPOD (Zenodo)",
        "LCZ4py repository": "Repositório LCZ4py",
    }

    for group in groups:
        gid, gname, gdesc = GROUP_INFO[group]
        out.append('<section class="ref-group" id="grp-%s" aria-label="%s">' % (gid, esc(gname)))
        out.append('<h3>%s</h3><p>%s</p>' % (esc(gname), esc(gdesc)))
        for spec in (s for s in specs.SPECS if s["group"] == group):
            func = spec["func"]
            doc = reference.REF[func]
            param_text = " ".join(
                " ".join([r["label"], r["key"], specdocs.type_label(r, "pt"), specdocs.detail_text(r, "pt")])
                for r in specdocs.param_rows(spec))
            output_text = " ".join(
                " ".join([r["label"], r["key"], r["format"]]) for r in specdocs.output_rows(spec))
            search = " ".join([spec["title"], func, group, doc["summary"], doc["when"],
                               doc["result"], " ".join(doc["steps"]), doc.get("watch", ""),
                               param_text, output_text])
            related = []
            for other in docs.DOCS.get(func, {}).get("related", ()):
                if other in titles:
                    related.append('<a href="#tool-%s">%s</a>' % (other, esc(titles[other])))
            links = []
            for label, url in docs.links_for(func):
                label = link_labels.get(label, label)
                links.append('<a href="%s">%s</a>' % (esc(url), esc(label)))
            out.append('<article class="tool" id="tool-%s" data-search="%s">' % (func, esc(fold(search))))
            out.append('<div class="tool-top"><h4>%s</h4><span class="tool-fn">%s()</span></div>' % (esc(spec["title"]), esc(func)))
            out.append('<p class="tool-summary">%s</p>' % inline(doc["summary"]))
            out.append('<div class="tool-block"><p class="tool-label">Quando usar</p><p>%s</p></div>' % inline(doc["when"]))
            out.append(_param_table(spec))
            out.append(_output_table(spec))
            out.append('<div class="tool-block"><p class="tool-label">Exemplo no QGIS</p><ol>')
            for step in doc["steps"]:
                out.append('<li>%s</li>' % inline(step))
            out.append('</ol></div>')
            out.append('<div class="tool-block"><p class="tool-label">O que você recebe</p><p>%s</p></div>' % inline(doc["result"]))
            if doc.get("watch"):
                out.append('<div class="tool-watch"><b>Atenção.</b> %s</div>' % inline(doc["watch"]))
            out.append('<div class="tool-foot">')
            if related:
                out.append('<div class="tool-related">Veja também: %s</div>' % " · ".join(related))
            out.append('<div class="tool-links">%s</div>' % "".join(links))
            out.append('</div></article>')
        out.append('</section>')
    return "\n".join(out)


def build_glossary():
    rows = ['<div class="table-wrap"><table class="glossary-table"><thead><tr><th>Termo</th><th>Definição</th></tr></thead><tbody>']
    for term, definition in sorted(manual_data.GLOSSARY, key=lambda item: fold(item[0])):
        rows.append('<tr><td>%s</td><td>%s</td></tr>' % (esc(term), inline(definition)))
    rows.append('</tbody></table></div>')
    return "\n".join(rows)


def build_references():
    out = ['<div class="refs">']
    for heading, items in manual_data.REFERENCES:
        out.append('<h3>%s</h3><ol>' % esc(heading))
        for label, url in items:
            out.append('<li>%s <a href="%s">%s</a></li>' % (esc(label), esc(url), esc(short_url(url))))
        out.append('</ol>')
    out.append('</div>')
    return "\n".join(out)


def outputs_summary(spec):
    outs = spec.get("outputs") or []
    if not outs:
        return "Nenhum arquivo; limpa o cache."
    parts = []
    for o in outs:
        kind = KIND_PT.get(o["kind"], o["kind"])
        parts.append("%s (%s%s)" % (o["label"], kind, ", opcional" if o.get("optional") else ""))
    return "; ".join(parts)


def build_matrix():
    rows = ['<div class="table-wrap"><table><thead><tr><th>Grupo</th><th>Ferramenta no QGIS</th><th>Função LCZ4py</th><th>Saídas</th></tr></thead><tbody>']
    for spec in specs.SPECS:
        _, gname, _ = GROUP_INFO[spec["group"]]
        rows.append('<tr><td>%s</td><td><a href="#tool-%s">%s</a></td><td><code>%s()</code></td><td>%s</td></tr>' % (
            esc(gname.split(" · ", 1)[1]), spec["func"], esc(spec["title"]), esc(spec["func"]),
            esc(outputs_summary(spec))))
    rows.append('</tbody></table></div>')
    return "\n".join(rows)


def build_params_appendix():
    out = [
        '<p>Os 34 parâmetros de <strong>Get LCZ parameters</strong> são organizados em onze famílias com variantes mínima, máxima e média (a razão de aspecto entra como <code>AR_min</code>, <code>AR_max</code> e <code>aspect_mean</code>) mais o comprimento de rugosidade <code>z0</code>, totalizando 34 valores por pixel.</p>',
        '<div class="table-wrap"><table><thead><tr><th>Família</th><th>Parâmetro</th><th>Nomes na pilha</th><th>Unidade</th><th>Significado</th></tr></thead><tbody>',
    ]
    for p in manual_data.PARAM_FAMILIES:
        out.append('<tr><td><strong>%s</strong></td><td>%s</td><td><code>%s</code></td><td>%s</td><td>%s</td></tr>' % (
            esc(p[0]), esc(p[1]), esc(p[2]), esc(p[3]), esc(p[4])))
    out.append('</tbody></table></div>')
    return "\n".join(out)


# --------------------------------------------------------------------------
# assemble page
# --------------------------------------------------------------------------
def build_html():
    parts_html = []
    for part, ids in PAGE_PARTS:
        for cid in ids:
            if cid == "referencia":
                parts_html.append((
                    '<section class="chapter" id="referencia" data-part="%s">\n%s\n</section>' % (part, build_reference())))
            elif cid == "glossario":
                parts_html.append((
                    '<section class="chapter" id="glossario" data-part="%s"><span class="eyebrow">Apêndices</span>'
                    '<h2>Glossário</h2><p class="lede">Definições curtas dos termos usados nas ferramentas e nas trilhas.</p>%s</section>'
                    % (part, build_glossary())))
            elif cid == "referencias":
                parts_html.append((
                    '<section class="chapter" id="referencias" data-part="%s"><span class="eyebrow">Apêndices</span>'
                    '<h2>Referências</h2><p class="lede">Fontes metodológicas, conjuntos de dados, serviços e documentação do LCZ4py e do QGIS.</p>%s</section>'
                    % (part, build_references())))
            elif cid == "apendice-matriz":
                parts_html.append((
                    '<section class="chapter" id="apendice-matriz" data-part="%s"><span class="eyebrow">Apêndices</span>'
                    '<h2>Apêndice A. Matriz das 41 ferramentas</h2>'
                    '<p class="lede">Correspondência entre o nome exibido no QGIS, a função do LCZ4py e as saídas geradas.</p>%s</section>'
                    % (part, build_matrix())))
            elif cid == "apendice-parametros":
                parts_html.append((
                    '<section class="chapter" id="apendice-parametros" data-part="%s"><span class="eyebrow">Apêndices</span>'
                    '<h2>Apêndice B. Famílias de parâmetros LCZ</h2>%s</section>'
                    % (part, build_params_appendix())))
            elif cid in ("sobre", "apresentacao", "instalacao", "primeiros-passos", "fundamentos", "interface",
                         "receitas", "solucao", "boas-praticas"):
                eyebrow, title = TITLES[cid]
                body = {
                    "sobre": chapters.SOBRE, "apresentacao": chapters.APRESENTACAO, "instalacao": chapters.INSTALACAO,
                    "primeiros-passos": chapters.PRIMEIROS_PASSOS, "fundamentos": chapters.FUNDAMENTOS,
                    "interface": chapters.INTERFACE, "receitas": chapters.RECEITAS, "solucao": chapters.SOLUCAO,
                    "boas-praticas": chapters.BOAS_PRATICAS,
                }[cid]
                cls = "chapter first-chapter" if cid == "sobre" else "chapter"
                parts_html.append((
                    '<section class="%s" id="%s" data-part="%s"><span class="eyebrow">%s</span><h2>%s</h2>%s</section>'
                    % (cls, cid, esc(part), esc(eyebrow), esc(title), body)))
            else:
                track = next(t for t in chapters.TRACKS if t["id"] == cid)
                parts_html.append((
                    '<section class="chapter" id="%s" data-part="%s">%s</section>'
                    % (cid, esc(part), track["html"])))

    # ---- cover mosaic (deterministic, inspired by the LCZ landing template) ----
    palette = brand.LCZ_COLORS
    cells = []
    rows, cols = 10, 26
    for r in range(rows):
        for c in range(cols):
            nx = (c - 10.5) / 13.0
            ny = (r - 4.5) / 5.5
            d = (nx * nx * 0.8 + ny * ny * 1.15) ** 0.5
            h = ((r * 73856093) ^ (c * 19349663) ^ ((r + 3) * (c + 7) * 83492791)) % 1000 / 1000.0
            if c >= 19 and r >= 7 and (c + r) >= 28:
                idx = 16  # water
            elif c >= 20 and r <= 1:
                idx = 16
            elif d < 0.30 + (h - 0.5) * 0.10:
                idx = 0 if h > 0.55 else (1 if h > 0.28 else 4)
            elif d < 0.55 + (h - 0.5) * 0.20:
                idx = 4 if h < 0.30 else (5 if h < 0.55 else (1 if h < 0.72 else 8))
            elif d < 0.82 + (h - 0.5) * 0.30:
                idx = 9 if h < 0.22 else (13 if h < 0.50 else (12 if h < 0.76 else (11 if h < 0.92 else 14)))
            else:
                idx = 10 if h < 0.30 else (13 if h < 0.58 else (11 if h < 0.86 else (14 if h < 0.95 else 12)))
            if h > 0.975:
                idx = 12
            cells.append('<i style="background:%s"></i>' % palette[idx])
    mosaic = "".join(cells)
    rail = "".join('<i style="background:%s"></i>' % c for c in palette)

    # ---- sidebar ----
    side = []
    for part, ids in PAGE_PARTS:
        side.append('<div class="side-group"><div class="side-label">%s</div>' % esc(part))
        for cid in ids:
            if cid == "referencia":
                side.append('<a href="#referencia">%s</a>' % esc(NAV_LABEL[cid]))
                side.append('<div class="nav-sub">')
                seen = []
                for spec in specs.SPECS:
                    if spec["group"] not in seen:
                        seen.append(spec["group"])
                        gid, gname, _ = GROUP_INFO[spec["group"]]
                        side.append('<a href="#grp-%s">%s</a>' % (gid, esc(gname.split(" · ", 1)[1])))
                side.append('</div>')
            else:
                label = NAV_LABEL.get(cid) or next(t["nav"] for t in chapters.TRACKS if t["id"] == cid)
                side.append('<a href="#%s">%s</a>' % (cid, esc(label)))
        side.append('</div>')
    sidebar_html = "\n".join(side)

    # ---- printed table of contents ----
    toc = [
        '<section id="sumario" class="chapter toc-page" data-part="Sumário">',
        '<span class="eyebrow">Manual do LCZ4QGIS · versão %s</span><h2>Sumário</h2>' % VERSION,
    ]
    toc.append('<div class="toc-columns">')
    for part, ids in PAGE_PARTS:
        toc.append('<div class="toc-part">%s</div><ul class="toc-list">' % esc(part))
        for cid in ids:
            if cid == "referencia":
                toc.append('<li><a href="#referencia">Referência · As 41 ferramentas</a></li>')
                for group in [g for g in GROUP_INFO if any(s["group"] == g for s in specs.SPECS)]:
                    gid, gname, _ = GROUP_INFO[group]
                    toc.append('<li style="margin-left:14px"><a href="#grp-%s">%s</a></li>' % (gid, esc(gname)))
            elif cid in TITLES:
                toc.append('<li><a href="#%s">%s</a></li>' % (cid, esc(TITLES[cid][1])))
            else:
                track = next(t for t in chapters.TRACKS if t["id"] == cid)
                title = re.search(r"<h2>(.*?)</h2>", track["html"]).group(1)
                toc.append('<li><a href="#%s">%s</a></li>' % (cid, title))
        toc.append('</ul>')
    toc.append('</div></section>')
    toc_html = "\n".join(toc)

    return """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>Manual do LCZ4QGIS · versão {version}</title>
<meta name="description" content="Manual completo do LCZ4QGIS: instalação, fundamentos, oito trilhas de aprendizagem, referência das 41 ferramentas, solução de problemas e glossário.">
<link rel="icon" type="image/svg+xml" href="assets/lcz.svg">
<link rel="stylesheet" href="styles.css">
</head>
<body>
<a class="skip" href="#conteudo">Pular para o conteúdo</a>

<header class="topbar">
  <a class="brand" href="#capa" aria-label="Manual do LCZ4QGIS, início">
    <img src="assets/lcz.svg" alt="" width="28" height="28">
    <span><b>LCZ4QGIS</b><small>Manual · v{version}</small></span>
  </a>
  <nav class="topnav" aria-label="Navegação principal">
    <a href="#primeiros-passos">Primeiros passos</a>
    <a href="#trilha-mapa">Trilhas</a>
    <a href="#referencia">Ferramentas</a>
    <a href="#solucao">Ajuda</a>
    <span class="ver">v{version}</span>
    <a class="pdf-btn" href="LCZ4QGIS-Manual.pdf">PDF</a>
  </nav>
  <button class="menu-btn" type="button" data-menu aria-expanded="false" aria-controls="sidebar">Sumário</button>
</header>

<main>
  <section class="cover" id="capa">
    <div class="cover-inner">
      <div class="cover-copy">
        <span class="eyebrow">Guia completo · versão {version}</span>
        <h1>Manual do<br>LCZ4QGIS</h1>
        <p class="cover-sub">Local Climate Zones no QGIS: mapas, parâmetros urbanos, sensoriamento remoto, clima em grade, ilhas de calor, interpolação espacial e seca.</p>
        <div class="cover-actions">
          <a class="btn primary" href="#sobre">Ler o manual</a>
          <a class="btn" href="LCZ4QGIS-Manual.pdf">Abrir PDF</a>
          <a class="btn" href="#referencia">Ir às 41 ferramentas</a>
        </div>
        <dl class="cover-facts">
          <div><dt>41</dt><dd>algoritmos de Processamento</dd></div>
          <div><dt>8</dt><dd>trilhas passo a passo</dd></div>
          <div><dt>10</dt><dd>grupos de ferramentas</dd></div>
          <div><dt>17</dt><dd>classes LCZ</dd></div>
        </dl>
      </div>
      <div class="cover-art" aria-hidden="true">
        <div class="mosaic">{mosaic}</div>
        <div class="cover-caption"><span class="rail">{rail}</span><span>Paleta LCZ · classes 1 a 10 e A a G</span></div>
      </div>
    </div>
  </section>

  <div class="shell">
    <div class="sidebar-backdrop"></div>
    <aside class="sidebar" id="sidebar" aria-label="Sumário do manual">
{sidebar}
      <div class="side-foot">
        Manual do LCZ4QGIS v{version}.<br>
        <a href="https://github.com/ByMaxAnjos/LCZ4QGIS">Código-fonte</a> ·
        <a href="https://github.com/ByMaxAnjos/LCZ4py">LCZ4py</a> ·
        <a href="https://github.com/ByMaxAnjos/LCZ4r">LCZ4r</a>
      </div>
    </aside>

    <div class="content" id="conteudo">
{toc}
{chapters}
    </div>
  </div>
</main>

<footer class="site-footer">
  <div class="footer-inner">
    <span>Manual do LCZ4QGIS · versão {version} · desenvolvido por Max Anjos</span>
    <span class="footer-links">
      <a href="https://github.com/ByMaxAnjos/LCZ4QGIS">GitHub</a>
      <a href="https://github.com/ByMaxAnjos/LCZ4QGIS/issues">Issues</a>
      <a href="https://github.com/ByMaxAnjos/LCZ4py">LCZ4py</a>
      <a href="https://github.com/ByMaxAnjos/LCZ4r">LCZ4r</a>
      <a href="#capa">Voltar ao início</a>
    </span>
  </div>
</footer>

<button class="to-top" type="button" aria-label="Voltar ao topo">↑</button>
<script src="manual.js"></script>
</body>
</html>
""".format(version=VERSION, mosaic=mosaic, rail=rail, sidebar=sidebar_html, toc=toc_html,
           chapters="\n".join(parts_html))


def add_bookmarks(pdf_path):
    """Add a PDF outline (chapters + reference groups) using pypdf, if available."""
    try:
        from pypdf import PdfReader, PdfWriter
    except Exception:  # pypdf is optional; the PDF is still valid without bookmarks
        return
    reader = PdfReader(str(pdf_path))
    pages = []
    for page in reader.pages:
        text = " ".join((page.extract_text() or "").split())
        pages.append(fold(text))

    entries = []
    for _, ids in PAGE_PARTS:
        for cid in ids:
            if cid == "referencia":
                entries.append(("referencia", "Referência · As 41 ferramentas"))
            elif cid in TITLES:
                entries.append((cid, TITLES[cid][1]))
            else:
                track = next(t for t in chapters.TRACKS if t["id"] == cid)
                entries.append((cid, re.search(r"<h2>(.*?)</h2>", track["html"]).group(1)))

    writer = PdfWriter()
    writer.append(reader)
    start = 2  # skip cover and printed TOC
    found = {}
    cursor = start
    for cid, title in entries:
        needle = fold("As 41 ferramentas") if cid == "referencia" else fold(title)
        page_idx = cursor
        for i in range(cursor, len(pages)):
            if needle in pages[i]:
                page_idx = i
                break
        found[cid] = page_idx
        cursor = page_idx
    for cid, title in entries:
        parent = writer.add_outline_item(title, writer.pages[found[cid]])
        if cid == "referencia":
            gcursor = found[cid]
            for group in GROUP_INFO:
                if not any(s["group"] == group for s in specs.SPECS):
                    continue
                gid, gname, _ = GROUP_INFO[group]
                needle = fold(gname)
                gpage = gcursor
                for i in range(gcursor, len(pages)):
                    if needle in pages[i]:
                        gpage = i
                        break
                writer.add_outline_item(gname, writer.pages[gpage], parent=parent)
                gcursor = gpage
    tmp = pdf_path.with_suffix(".tmp.pdf")
    with open(tmp, "wb") as fh:
        writer.write(fh)
    tmp.replace(pdf_path)


def build_pdf(html_path, pdf_path):
    from playwright.sync_api import sync_playwright

    header = (
        '<table style="width:100%%;border-collapse:collapse;font-family:-apple-system,Helvetica,Arial,sans-serif;'
        'font-size:7px;color:#86868b;"><tr>'
        '<td style="text-align:left;padding:0 15mm;">Manual do LCZ4QGIS · versão %s</td>'
        '<td style="text-align:right;padding:0 15mm;">Local Climate Zones no QGIS</td>'
        '</tr></table>' % VERSION
    )
    footer = (
        '<table style="width:100%%;border-collapse:collapse;font-family:-apple-system,Helvetica,Arial,sans-serif;'
        'font-size:7px;color:#86868b;"><tr>'
        '<td style="text-align:left;padding:0 15mm;">github.com/ByMaxAnjos/LCZ4QGIS</td>'
        '<td style="text-align:right;padding:0 15mm;">página <span class="pageNumber"></span> de '
        '<span class="totalPages"></span></td></tr></table>'
    )
    with sync_playwright() as p:
        browser = p.chromium.launch(headless=True)
        page = browser.new_page(viewport={"width": 1280, "height": 900}, device_scale_factor=1)
        page.goto(html_path.resolve().as_uri(), wait_until="networkidle")
        page.emulate_media(media="print")
        page.pdf(
            path=str(pdf_path), format="A4", print_background=True,
            display_header_footer=True, header_template=header, footer_template=footer,
            margin={"top": "17mm", "right": "15mm", "bottom": "16mm", "left": "15mm"},
            prefer_css_page_size=False,
        )
        browser.close()
    add_bookmarks(pdf_path)


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--no-pdf", action="store_true", help="gera apenas o HTML")
    args = ap.parse_args()
    out_html = HERE / "index.html"
    out_html.write_text(build_html(), encoding="utf-8")
    print("HTML: %s (%.0f KB)" % (out_html, out_html.stat().st_size / 1024))
    if not args.no_pdf:
        out_pdf = HERE / "LCZ4QGIS-Manual.pdf"
        build_pdf(out_html, out_pdf)
        print("PDF:  %s (%.1f MB)" % (out_pdf, out_pdf.stat().st_size / 1048576))


if __name__ == "__main__":
    main()
