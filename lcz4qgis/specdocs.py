"""Plain-language view of the parameters generated from a declarative spec.

The QGIS dialog expands composite spec kinds (``stations``, ``table``,
``city_or_roi``, ``raster_or_number``, ``numpair``) into several widgets.
This module mirrors that expansion as plain data so the in-plugin Help, the
Markdown guide and the standalone manual can list every input parameter and
every generated output without importing QGIS.
"""
from __future__ import annotations

FORMAT_LABELS = {"raster": "GeoTIFF", "vector": "GeoPackage", "figure": "PNG", "table": "CSV", "html": "HTML"}

TYPE_LABELS = {
    "en": {
        "raster": "Raster", "vector": "Vector layer", "table": "Table or layer",
        "stations": "Station layer or table", "field": "Field", "string": "Text",
        "intlist": "Integer list", "strlist": "Text list", "int": "Integer",
        "number": "Number", "bool": "Yes/No", "enum": "Choice", "multienum": "Multiple choice",
        "auth": "Authentication config", "extent": "Extent (lon/lat)", "numpair": "Number pair",
    },
    "pt": {
        "raster": "Raster", "vector": "Camada vetorial", "table": "Tabela ou camada",
        "stations": "Camada ou tabela de estações", "field": "Campo", "string": "Texto",
        "intlist": "Lista de inteiros", "strlist": "Lista de texto", "int": "Inteiro",
        "number": "Número", "bool": "Sim/Não", "enum": "Escolha", "multienum": "Escolha múltipla",
        "auth": "Configuração de autenticação", "extent": "Extensão (lon/lat)", "numpair": "Par de números",
    },
}

_WORDS = {
    "en": {"default": "default", "options": "options", "min": "min", "max": "max", "none": "(none)",
           "auto": "0 = automatic", "yes": "Yes", "no": "No", "one_of": "One of the two",
           "both_or_neither": "Both or neither", "advanced": "advanced", "optional": "optional",
           "required": "required"},
    "pt": {"default": "padrão", "options": "opções", "min": "mín.", "max": "máx.", "none": "(nenhum)",
           "auto": "0 = automático", "yes": "Sim", "no": "Não", "one_of": "Um dos dois",
           "both_or_neither": "Os dois ou nenhum", "advanced": "avançado", "optional": "opcional",
           "required": "obrigatório"},
}


def _base(p):
    return {
        "key": p["key"], "label": p["label"], "type": p["kind"], "kw": p.get("kw"),
        "optional": bool(p.get("optional")), "advanced": bool(p.get("adv", False)),
        "default": p.get("default"), "options": list(p.get("options") or ()),
        "min": p.get("min"), "max": p.get("max"), "zero_none": bool(p.get("zero_none")),
        "index1": bool(p.get("index1")), "note": None,
    }


def param_rows(spec):
    """One row per QGIS input widget generated for ``spec`` (in dialog order)."""
    rows = []
    for p in spec["params"]:
        k = p["kind"]
        if k == "city_or_roi":
            rows.append(dict(_base(p), label="City (name, resolved by OpenStreetMap)", type="string",
                             key=p["key"], kw="city", optional=True, note="one_of"))
            rows.append(dict(_base(p), key="ROI", kw="roi", label="...or area of interest (polygons)",
                             type="vector", optional=True, note="one_of"))
        elif k == "stations":
            rows.append(_base(p))
            rows.append(dict(_base(p), key=p["key"] + "_DATE", kw=None, label="Date/time field",
                             type="field", default=None, optional=False, advanced=False))
            rows.append(dict(_base(p), key=p["key"] + "_VALUE", kw=None, label=p["var_label"],
                             type="field", default=None, optional=False, advanced=False))
            rows.append(dict(_base(p), key=p["key"] + "_STATION", kw=None, label="Station id field",
                             type="field", default=None, optional=False, advanced=False))
            rows.append(dict(_base(p), key=p["key"] + "_LAT", kw=None,
                             label="Latitude field (if not point geometry)", type="field",
                             default=None, optional=True, advanced=True))
            rows.append(dict(_base(p), key=p["key"] + "_LON", kw=None,
                             label="Longitude field (if not point geometry)", type="field",
                             default=None, optional=True, advanced=True))
        elif k == "table":
            rows.append(_base(p))
            rows.append(dict(_base(p), key=p["key"] + "_DATE", kw=None, label="Date field",
                             type="field", default=None, optional=False, advanced=False))
            rows.append(dict(_base(p), key=p["key"] + "_GROUP", kw=None,
                             label="Group/location field (optional)", type="field",
                             default=None, optional=True, advanced=False))
        elif k == "raster_or_number":
            rows.append(dict(_base(p), key=p["key"], kw=None, label=p["label"] + " - raster",
                             type="raster", optional=True, note="one_of"))
            rows.append(dict(_base(p), key=p["key"] + "_VALUE", kw=p.get("kw"), label=p["label"] + " - constant value",
                             type="number", optional=True, default=None, options=[], note="one_of"))
        elif k == "numpair":
            row = _base(p)
            rows.append(dict(row, key=p["key"] + "_MIN", label=p["label"] + " - lower",
                             optional=True, default=None, note="both_or_neither"))
            rows.append(dict(row, key=p["key"] + "_MAX", label=p["label"] + " - upper",
                             optional=True, default=None, note="both_or_neither"))
        elif k == "auth":
            rows.append(dict(_base(p), optional=True))
        elif k == "extent":
            rows.append(dict(_base(p), optional=True))
        else:
            rows.append(_base(p))
    return rows


def output_rows(spec):
    """One row per generated output, plus the implicit optional HTML report."""
    rows = []
    for o in spec["outputs"]:
        rows.append({"key": o["key"], "label": o["label"], "type": o["kind"],
                     "format": FORMAT_LABELS.get(o["kind"], o["kind"]), "optional": bool(o.get("optional")),
                     "implicit": False, "has_bands": bool(o.get("bands_attr") or o.get("bands_kwarg")),
                     "colormap": bool(o.get("colormap"))})
    if any(o["kind"] in ("figure", "table") for o in spec["outputs"]):
        rows.append({"key": "REPORT", "label": "Report (HTML)", "type": "html", "format": "HTML",
                     "optional": True, "implicit": True, "has_bands": False, "colormap": False})
    return rows


def type_label(row, lang="en"):
    return TYPE_LABELS.get(lang, TYPE_LABELS["en"]).get(row["type"], row["type"])


def requirement_text(row, lang="en"):
    w = _WORDS.get(lang, _WORDS["en"])
    if row.get("note") == "one_of":
        return w["one_of"]
    if row.get("note") == "both_or_neither":
        return w["both_or_neither"]
    return w["no"] if row.get("optional") else w["yes"]


def _option(value, lang):
    if value == "":
        return _WORDS.get(lang, _WORDS["en"])["none"]
    return str(value)


def detail_text(row, lang="en"):
    """Human-readable default, allowed values and numeric bounds."""
    w = _WORDS.get(lang, _WORDS["en"])
    k, d, opts = row["type"], row.get("default"), row.get("options") or []
    parts = []
    if k in ("enum", "multienum"):
        if k == "enum" and d is not None and d != "":
            parts.append("%s: %s" % (w["default"], _option(d, lang)))
        elif k == "multienum" and d:
            parts.append("%s: %s" % (w["default"], ", ".join(_option(str(x), lang) for x in d)))
        if opts:
            shown = ", ".join(_option(o, lang) for o in opts)
            parts.append("%s (%d): %s" % (w["options"], len(opts), shown))
    elif k == "bool":
        parts.append("%s: %s" % (w["default"], w["yes"] if d else w["no"]))
    elif k in ("int", "number"):
        if d is not None:
            parts.append("%s: %s" % (w["default"], d))
        if row.get("min") is not None:
            parts.append("%s %s" % (w["min"], row["min"]))
        if row.get("max") is not None:
            parts.append("%s %s" % (w["max"], row["max"]))
        if row.get("zero_none") and d == 0:
            parts.append(w["auto"])
    elif k in ("string", "intlist", "strlist"):
        if d not in (None, ""):
            parts.append("%s: %s" % (w["default"], d))
    return "; ".join(parts) if parts else "—"
