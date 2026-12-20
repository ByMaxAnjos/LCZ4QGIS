"""Visual identity of LCZ4QGIS: the LCZ palette, Processing help and HTML reports.

The colours are the standard LCZ class colours (built types 1-10, natural
types A-G) used by LCZ4py itself.  Kept here so the icon, the settings page,
the algorithm help and the generated reports speak the same visual language.
"""
from __future__ import annotations

import base64
import html
import os

try:
    from . import specdocs
except ImportError:  # imported as a top-level module (docs builders, tests)
    import specdocs

# LCZ classes 1-10 (built) and A-G (natural), in classification order.
LCZ_COLORS = (
    "#910613", "#D9081C", "#FF0A22", "#C54F1E", "#FF6628",
    "#FF985E", "#FDED3F", "#BBBBBB", "#FFCBAB", "#565656",
    "#006A18", "#00A926", "#628432", "#B5DA7F", "#000000",
    "#FCF7B1", "#656BFA",
)
# Four anchors of the palette: compact high-rise, open mid-rise, scattered
# trees, water.  They are the only colours in the plugin mark and UI chrome.
SIGNATURE = (LCZ_COLORS[0], LCZ_COLORS[4], LCZ_COLORS[11], LCZ_COLORS[16])
ICON_PATH = os.path.join(os.path.dirname(__file__), "icons", "lcz.svg")

_FONT = '"Segoe UI", "Helvetica Neue", Helvetica, Arial, sans-serif'
_MONO = '"SFMono-Regular", Menlo, Consolas, "Liberation Mono", monospace'


def _swatch_rail():
    """The 17 LCZ colours as a compact legend that also renders in Qt rich text."""
    cells = "".join(
        '<td width="18" style="height:7px;background:%s;font-size:2px;line-height:2px">&nbsp;</td>' % c
        for c in LCZ_COLORS)
    return (
        '<table cellspacing="0" cellpadding="0" style="border-collapse:collapse;'
        'border:1px solid #DAD5C9"><tr>%s</tr></table>' % cells
    )


def _help_section(label):
    return ('<p style="margin:16px 0 4px 0;font-size:10px;font-weight:700;color:#790D1C;'
            'letter-spacing:1.1px">%s</p>' % label)


def _code(text):
    return ('<code style="font-family:%s;font-size:11px;color:#3C463F;background:#F1ECE2">%s</code>'
            % (_MONO, html.escape(text)))


def _key_text(row):
    key = row["key"]
    kw = row.get("kw")
    if kw and kw != key.lower():
        return _code(key) + ' &rarr; ' + _code(kw)
    return _code(key)


def _parameters_html(spec):
    """Every input widget generated from the spec, including advanced and composite ones."""
    parts = [_help_section("PARAMETERS")]
    for r in specdocs.param_rows(spec):
        meta = [specdocs.type_label(r, "en"), specdocs.requirement_text(r, "en")]
        if r.get("advanced"):
            meta.append("advanced")
        detail = specdocs.detail_text(r, "en")
        detail_html = ('<br><span style="color:#6B756E;font-size:11px">%s</span>' % html.escape(detail)) \
            if detail != "—" else ""
        parts.append(
            '<p style="margin:0 0 7px 0;font-size:12px;line-height:1.45;color:#3C463F">'
            '<b style="color:#1C2420">%s</b> &nbsp;%s &middot; %s%s</p>'
            % (html.escape(r["label"]), _key_text(r), html.escape(" · ".join(meta)), detail_html))
    return "".join(parts)


def _outputs_html(spec):
    """Every file/side output produced by the spec, plus the implicit HTML report."""
    rows = specdocs.output_rows(spec)
    parts = [_help_section("GENERATED OUTPUTS")]
    if not rows:
        parts.append('<p style="margin:0;font-size:12px;line-height:1.5;color:#3C463F">'
                     'No output files. The tool returns only a confirmation message.</p>')
        return "".join(parts)
    for r in rows:
        notes = [r["format"]]
        if r["optional"]:
            notes.append("optional")
        if r["implicit"]:
            notes.append("optional HTML report with embedded figures and tables")
        if r["colormap"]:
            notes.append("LCZ colour table included")
        if r["has_bands"]:
            notes.append("band names written in the GeoTIFF")
        parts.append(
            '<p style="margin:0 0 6px 0;font-size:12px;line-height:1.45;color:#3C463F">'
            '<b style="color:#1C2420">%s</b> &nbsp;%s &middot; %s</p>'
            % (html.escape(r["label"]), _code(r["key"]), html.escape(" · ".join(notes))))
    return "".join(parts)


def help_html(title, group, description, func, doc=None, terms=None, links=None,
              related=None, spec=None):
    """Rich, didactic HTML help shown in the Processing algorithm dialog.

    The function title is intentionally not repeated here: QGIS (and
    ``qgis_process help``) already prints the algorithm name above this text.
    ``doc`` is an entry of docs.DOCS; ``terms`` is a list of (term, definition)
    pairs and ``links`` a list of (label, url) pairs, already resolved. When
    ``spec`` is given, every input parameter and generated output is listed.
    """
    figure = bool(spec and any(o["kind"] == "figure" for o in spec["outputs"]))
    parts = [
        '<div style="font-family:%s;color:#1C2420;margin:0;padding:0">' % _FONT,
        _swatch_rail(),
        '<p style="margin:16px 0 8px 0;font-size:10px;font-weight:700;color:#6B756E;'
        'letter-spacing:1.2px">LCZ4QGIS &nbsp;/&nbsp; %s</p>' % html.escape(group),
        '<p style="margin:0 0 4px 0;font-size:14px;line-height:1.55;color:#1C2420">%s</p>' % html.escape(description),
    ]
    if doc:
        if doc.get("when"):
            parts.append(_help_section("WHEN TO USE IT"))
            parts.append('<p style="margin:0;font-size:13px;line-height:1.55;color:#2B342E">%s</p>'
                         % html.escape(doc["when"]))
        if spec is not None:
            parts.append(_parameters_html(spec))
            parts.append(_outputs_html(spec))
        if figure:
            parts.append(
                '<table cellspacing="0" cellpadding="0" style="width:100%;border-collapse:collapse;'
                'background:#EEF6F1;margin:12px 0 0 0"><tr><td style="padding:8px 11px;font-size:12px;'
                'line-height:1.5;color:#3C463F"><b style="color:#0B6B46">Publication quality:</b> in the '
                'advanced parameters, set <b>Figure style</b> (<code>nature</code> or <code>science</code>) '
                'for journal sizing and typography, and <b>Print resolution (DPI)</b> for the output resolution '
                '(default 300 DPI; range 72&ndash;1200; use 600 for high-detail line art or print).</td></tr></table>')
        if doc.get("example"):
            parts.append(_help_section("EXAMPLE &mdash; " + html.escape(doc.get("example_title", "WORKFLOW").upper())))
            parts.append('<ol style="margin:4px 0 0 20px;padding:0;font-size:12px;color:#2B342E">')
            for step in doc["example"]:
                parts.append('<li style="margin:0 0 6px 0;line-height:1.5">%s</li>' % html.escape(step))
            parts.append('</ol>')
        if doc.get("result"):
            parts.append(_help_section("WHAT YOU GET"))
            parts.append('<p style="margin:0;font-size:13px;line-height:1.55;color:#2B342E">%s</p>'
                         % html.escape(doc["result"]))
        if terms:
            parts.append(_help_section("KEY TERMS"))
            for term, definition in terms:
                body = definition
                for sep in (" — ", " - "):
                    if sep in body:
                        body = body.split(sep, 1)[1]
                        break
                parts.append(
                    '<p style="margin:0 0 6px 0;font-size:12px;line-height:1.5;color:#3C463F">'
                    '<b style="color:#1C2420">%s</b> &mdash; %s</p>' % (html.escape(term), html.escape(body)))
        if related:
            parts.append(_help_section("NEXT STEPS"))
            parts.append('<p style="margin:0;font-size:12px;line-height:1.5;color:#3C463F">%s</p>'
                         % html.escape(" › ".join(related)))
    else:
        parts.append('<table cellspacing="0" cellpadding="0" style="width:100%%;border-collapse:collapse;background:#F3F6F1">'
                     '<tr><td style="width:4px;background:#00A926"></td>'
                     '<td style="padding:10px 14px;font-size:12px;line-height:1.5;color:#3C463F">'
                     'Runs in its own LCZ4py environment, separate from QGIS\'s Python. '
                     'Set it up in <b>Settings &rsaquo; Options &rsaquo; LCZ4QGIS</b>.</td></tr></table>')
    if links:
        parts.append(_help_section("SOURCES &amp; TUTORIALS"))
        for label, url in links:
            parts.append(
                '<p style="margin:0 0 5px 0;font-size:12px;line-height:1.45">'
                '<span style="color:#790D1C">&bull;</span> '
                '<a href="%s" style="color:#0B6B2E;text-decoration:underline">%s</a></p>'
                % (html.escape(url, quote=True), html.escape(label)))
    parts.append(
        '<p style="margin:18px 0 0 0;padding-top:10px;border-top:1px solid #DAD5C9;'
        'font-size:11px;line-height:1.5;color:#6B756E">'
        'Runs in the external LCZ4py environment &middot; configure it in '
        '<b>Settings &rsaquo; Options &rsaquo; LCZ4QGIS</b> &middot; LCZ4py function '
        '<code style="font-family:%s;font-size:11px;color:#5A645D">%s()</code></p>' % (_MONO, html.escape(func)))
    parts.append('</div>')
    return "".join(parts)


_REPORT_CSS = """
:root {
  --paper:#F5F2EB; --card:#FFFFFF; --ink:#1C2420; --body:#2F3832; --muted:#6B756E;
  --line:#DCD6C9; --line-soft:#EAE5DA; --maroon:#910613; --orange:#FF6628;
  --green:#00A926; --blue:#656BFA; --mono:%(mono)s;
}
* { box-sizing:border-box; }
html { background:var(--paper); }
body {
  margin:0; color:var(--body);
  font-family:%(font)s; font-size:15px; line-height:1.55;
  -webkit-font-smoothing:antialiased;
}
.rail { display:flex; height:7px; width:100%%; }
.rail i { flex:1; display:block; }
.page { max-width:940px; margin:0 auto; padding:40px 32px 56px; }
header { display:flex; align-items:flex-start; gap:18px; padding-bottom:24px; border-bottom:1px solid var(--line); }
.mark { width:52px; height:52px; flex:none; margin-top:3px; }
.kicker {
  margin:0 0 8px; font-size:10.5px; font-weight:700; letter-spacing:.14em;
  text-transform:uppercase; color:var(--muted);
}
h1 { margin:0; font-size:30px; line-height:1.15; letter-spacing:-.015em; color:var(--ink); font-weight:700; }
.meta { margin:10px 0 0; font-size:12.5px; color:var(--muted); }
.meta code, .foot code {
  font-family:var(--mono); font-size:12px; color:var(--ink);
  background:#F1ECE2; border:1px solid var(--line-soft); border-radius:4px; padding:1px 6px;
}
section { margin-top:34px; }
.section-head { display:flex; align-items:baseline; gap:12px; margin:0 0 12px; }
.fig-no {
  font-size:10.5px; font-weight:700; letter-spacing:.12em; text-transform:uppercase;
  color:var(--maroon); white-space:nowrap;
}
h2 { margin:0; font-size:18px; font-weight:650; color:var(--ink); letter-spacing:-.005em; }
figure { margin:0; background:var(--card); border:1px solid var(--line); border-radius:10px; padding:18px; }
figure img { display:block; max-width:100%%; height:auto; margin:0 auto; }
.table-wrap { background:var(--card); border:1px solid var(--line); border-radius:10px; overflow-x:auto; }
table.data { width:100%%; border-collapse:collapse; font-size:13px; font-variant-numeric:tabular-nums; }
table.data th {
  text-align:left; font-size:10.5px; letter-spacing:.07em; text-transform:uppercase;
  color:var(--muted); font-weight:700; background:#FAF8F3; padding:10px 14px;
  border-bottom:1px solid var(--line); white-space:nowrap;
}
table.data td { padding:9px 14px; border-bottom:1px solid var(--line-soft); vertical-align:top; }
table.data tr:last-child td { border-bottom:0; }
table.data tbody tr:nth-child(even) td { background:#FCFBF8; }
.note { margin:10px 2px 0; font-size:12px; color:var(--muted); }
footer {
  margin-top:46px; padding-top:16px; border-top:1px solid var(--line);
  display:flex; justify-content:space-between; gap:16px; flex-wrap:wrap;
  font-size:11.5px; color:var(--muted);
}
.foot-mark { display:inline-flex; align-items:center; gap:7px; }
.foot-mark i { width:8px; height:8px; border-radius:2px; background:var(--green); display:inline-block; }
@media print {
  html, body { background:#FFFFFF; }
  .page { max-width:none; padding:16px 8px; }
  figure, .table-wrap { break-inside:avoid; }
  .rail { -webkit-print-color-adjust:exact; print-color-adjust:exact; }
}
"""


def report_html(title, func, sections):
    """Full HTML document for an algorithm's report.

    ``sections`` is a list of dicts with ``kind`` ('figure' or 'table'),
    ``label``, ``body`` (HTML), and optionally ``note``.
    """
    rail = "".join('<i style="background:%s"></i>' % c for c in LCZ_COLORS)
    with open(ICON_PATH, "rb") as fh:
        mark = base64.b64encode(fh.read()).decode("ascii")
    counts = {"figure": 0, "table": 0}
    parts = []
    for section in sections:
        kind = section["kind"]
        counts[kind] = counts.get(kind, 0) + 1
        number = "%s %02d" % ("Figure" if kind == "figure" else "Table", counts[kind])
        if kind == "figure":
            body = '<figure>%s</figure>' % section["body"]
        else:
            body = '<div class="table-wrap">%s</div>' % section["body"]
        note = '<p class="note">%s</p>' % section["note"] if section.get("note") else ""
        parts.append(
            '<section><div class="section-head"><span class="fig-no">%s</span>'
            '<h2>%s</h2></div>%s%s</section>'
            % (number, html.escape(section["label"]), body, note))
    return (
        '<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1">'
        '<title>%s</title><style>%s</style></head><body>'
        '<div class="rail">%s</div><main class="page">'
        '<header><img class="mark" alt="" src="data:image/svg+xml;base64,%s">'
        '<div><p class="kicker">LCZ4QGIS report</p><h1>%s</h1>'
        '<p class="meta">Powered by LCZ4py &nbsp;&middot;&nbsp; <code>%s()</code></p></div></header>'
        '%s'
        '<footer><span class="foot-mark"><i></i>LCZ4QGIS &middot; Local Climate Zones for QGIS</span>'
        '<span>Figures and tables are produced by LCZ4py.</span></footer>'
        '</main></body></html>'
    ) % (html.escape(title), _REPORT_CSS % {"font": _FONT, "mono": _MONO}, rail, mark,
         html.escape(title), html.escape(func), "".join(parts))
