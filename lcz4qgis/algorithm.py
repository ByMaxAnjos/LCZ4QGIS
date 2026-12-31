"""One generic Processing algorithm, parameterised by an entry of specs.SPECS."""
from __future__ import annotations

import base64
import csv
import html
import json
import os
import re
import shutil
import tempfile

from qgis.core import (QgsApplication, QgsAuthMethodConfig, QgsBlockingProcess, QgsProcessingAlgorithm,
                       QgsProcessingException, QgsProcessingParameterAuthConfig, QgsProcessingParameterBoolean,
                       QgsProcessingParameterEnum, QgsProcessingParameterExtent, QgsProcessingParameterFeatureSource,
                       QgsProcessingParameterField, QgsProcessingParameterFileDestination,
                       QgsProcessingParameterNumber, QgsProcessingParameterRasterDestination,
                       QgsProcessingParameterRasterLayer, QgsProcessingParameterString,
                       QgsProcessingParameterVectorDestination)
from qgis.core import QgsCoordinateReferenceSystem
from qgis.PyQt.QtCore import QCoreApplication

from . import brand, compat, docs, env
from .specs import SPECS


def tr(text):
    return QCoreApplication.translate("LCZ4QGIS", text)


def _slug(text):
    return re.sub(r"[^a-z0-9]+", "_", text.lower()).strip("_")


def parse_ints(text):
    """'2020,2021, 2015-2017' -> [2015, 2016, 2017, 2020, 2021]"""
    out = set()
    for tok in re.split(r"[,\s;]+", (text or "").strip()):
        if not tok:
            continue
        m = re.fullmatch(r"(\d+)\s*-\s*(\d+)", tok)
        if m:
            out.update(range(int(m.group(1)), int(m.group(2)) + 1))
        else:
            out.add(int(tok))
    return sorted(out)


def parse_strs(text):
    return [t.strip() for t in re.split(r"[,;]", text or "") if t.strip()]


def is_set(parameters, key):
    """True when an optional parameter was actually given (None, '' and QGIS NULL count as unset)."""
    v = parameters.get(key)
    if v is None or v == "":
        return False
    return not (hasattr(v, "isNull") and v.isNull())


def lang_from_locale():
    code = (QgsApplication.locale() or "en")[:2].lower()
    return code if code in ("en", "pt", "es", "zh") else "en"


class LCZAlgorithm(QgsProcessingAlgorithm):
    def __init__(self, spec=None):
        super().__init__()
        self.spec = spec

    # -- identity ---------------------------------------------------------
    def createInstance(self):
        return LCZAlgorithm(self.spec)

    def name(self):
        return self.spec["func"]

    def displayName(self):
        return tr(self.spec["title"])

    def group(self):
        return tr(self.spec["group"])

    def groupId(self):
        return _slug(self.spec["group"])

    def tags(self):
        return ["lcz", "local climate zone", "urban", "climate", "LCZ4py", self.spec["func"]] + list(self.spec.get("tags", []))

    def shortHelpString(self):
        func = self.spec["func"]
        doc = docs.DOCS.get(func)
        titles = {s["func"]: s["title"] for s in SPECS}
        related = [tr(titles[r]) for r in (doc or {}).get("related", ()) if r in titles]
        return brand.help_html(
            tr(self.spec["title"]), tr(self.spec["group"]),
            (doc or {}).get("summary") or tr(self.spec["help"]), func,
            doc=doc, terms=docs.terms_for(func), links=docs.links_for(func),
            related=related, spec=self.spec)

    def helpUrl(self):
        return "https://github.com/ByMaxAnjos/LCZ4py"

    # -- parameters --------------------------------------------------------
    def _add(self, param, adv=False, optional=False):
        if adv:
            param.setFlags(param.flags() | compat.flag_advanced())
        self.addParameter(param)
        return param

    def initAlgorithm(self, config=None):
        for p in self.spec["params"]:
            self._init_param(p)
        for o in self.spec["outputs"]:
            self._init_output(o)
        if any(o["kind"] in ("figure", "table") for o in self.spec["outputs"]):
            self.addParameter(QgsProcessingParameterFileDestination("REPORT", tr("Report (HTML)"), "HTML files (*.html)",
                                                                    optional=True, createByDefault=True))

    def _init_param(self, p):
        k, key, label = p["kind"], p["key"], tr(p["label"])
        opt = bool(p.get("optional"))
        adv = p.get("adv", False)
        d = p.get("default")
        if k == "raster":
            self._add(QgsProcessingParameterRasterLayer(key, label, optional=opt), adv)
        elif k == "vector":
            self._add(QgsProcessingParameterFeatureSource(key, label, [compat.source_type("VectorAnyGeometry")],
                                                          optional=opt), adv)
        elif k == "table":
            self._add(QgsProcessingParameterFeatureSource(key, label, [compat.source_type("Vector")]))
            self._add(QgsProcessingParameterField(key + "_DATE", tr("Date field"), parentLayerParameterName=key,
                                                  type=compat.field_type("Any")))
            self._add(QgsProcessingParameterField(key + "_GROUP", tr("Group/location field (optional)"),
                                                  parentLayerParameterName=key, type=compat.field_type("Any"),
                                                  optional=True))
        elif k == "stations":
            self._add(QgsProcessingParameterFeatureSource(key, label, [compat.source_type("Vector")]))
            self._add(QgsProcessingParameterField(key + "_DATE", tr("Date/time field"), parentLayerParameterName=key,
                                                  type=compat.field_type("Any")))
            self._add(QgsProcessingParameterField(key + "_VALUE", tr(p["var_label"]), parentLayerParameterName=key,
                                                  type=compat.field_type("Any")))
            self._add(QgsProcessingParameterField(key + "_STATION", tr("Station id field"), parentLayerParameterName=key,
                                                  type=compat.field_type("Any")))
            self._add(QgsProcessingParameterField(key + "_LAT", tr("Latitude field (if not point geometry)"),
                                                  parentLayerParameterName=key, type=compat.field_type("Any"),
                                                  optional=True), True)
            self._add(QgsProcessingParameterField(key + "_LON", tr("Longitude field (if not point geometry)"),
                                                  parentLayerParameterName=key, type=compat.field_type("Any"),
                                                  optional=True), True)
        elif k == "city_or_roi":
            self._add(QgsProcessingParameterString(key, tr("City (name, resolved by OpenStreetMap)"), optional=True))
            self._add(QgsProcessingParameterFeatureSource("ROI", tr("...or area of interest (polygons)"),
                                                          [compat.source_type("VectorPolygon")], optional=True))
        elif k == "field":
            self._add(QgsProcessingParameterField(key, label, parentLayerParameterName=p["parent"],
                                                  type=compat.field_type("Any"), optional=opt), adv)
        elif k == "string":
            self._add(QgsProcessingParameterString(key, label, d, optional=opt), adv)
        elif k in ("intlist", "strlist"):
            self._add(QgsProcessingParameterString(key, label, d, optional=opt), adv)
        elif k in ("number", "int"):
            nt = compat.number_type("Integer" if k == "int" else "Double")
            bounds = {}
            if p.get("min") is not None:
                bounds["minValue"] = p["min"]
            if p.get("max") is not None:
                bounds["maxValue"] = p["max"]
            self._add(QgsProcessingParameterNumber(key, label, nt, d, optional=opt, **bounds), adv)
        elif k == "bool":
            self._add(QgsProcessingParameterBoolean(key, label, bool(d)), adv)
        elif k in ("enum", "multienum"):
            labels = [o or tr("(none)") for o in p["options"]]
            multi = k == "multienum"
            default = ([p["options"].index(x) for x in (d or [])] if multi else p["options"].index(d))
            self._add(QgsProcessingParameterEnum(key, label, labels, allowMultiple=multi, defaultValue=default,
                                                 optional=opt), adv)
        elif k == "extent":
            self._add(QgsProcessingParameterExtent(key, label, optional=True), adv)
        elif k == "numpair":  # two optional numbers -> a (low, high) tuple
            nt = compat.number_type("Double")
            self._add(QgsProcessingParameterNumber(key + "_MIN", label + " - " + tr("lower"), nt, optional=True), adv)
            self._add(QgsProcessingParameterNumber(key + "_MAX", label + " - " + tr("upper"), nt, optional=True), adv)
        elif k == "auth":
            self._add(QgsProcessingParameterAuthConfig(key, label, optional=True), adv)
        elif k == "raster_or_number":
            self._add(QgsProcessingParameterRasterLayer(key, label + " - " + tr("raster"), optional=True))
            self._add(QgsProcessingParameterNumber(key + "_VALUE", label + " - " + tr("constant value"),
                                                   compat.number_type("Double"), optional=True))
        else:
            raise ValueError("unknown parameter kind %r" % k)

    def _init_output(self, o):
        opt = bool(o.get("optional"))
        key, label, kind = o["key"], tr(o["label"]), o["kind"]
        on_by_default = (not opt) or bool(o.get("by_default"))  # optional outputs can still be pre-selected
        if kind == "raster":
            self.addParameter(QgsProcessingParameterRasterDestination(key, label, optional=opt, createByDefault=on_by_default))
        elif kind == "vector":
            self.addParameter(QgsProcessingParameterVectorDestination(key, label, optional=opt, createByDefault=on_by_default))
        else:
            filt = "PNG images (*.png)" if kind == "figure" else "CSV files (*.csv)"
            self.addParameter(QgsProcessingParameterFileDestination(key, label, filt, optional=opt,
                                                                    createByDefault=on_by_default))

    # -- validation ---------------------------------------------------------
    def checkParameterValues(self, parameters, context):
        for p in self.spec["params"]:
            if p["kind"] == "city_or_roi":
                has_city = bool(self.parameterAsString(parameters, p["key"], context).strip())
                has_roi = parameters.get("ROI") not in (None, "")
                if has_city == has_roi:
                    return False, tr("Provide either a city name or an area-of-interest layer (not both).")
            elif p["kind"] == "raster_or_number" and not p.get("optional"):
                has_r = parameters.get(p["key"]) not in (None, "")
                has_n = parameters.get(p["key"] + "_VALUE") not in (None, "")
                if not (has_r or has_n):
                    return False, "%s: %s" % (tr(p["label"]), tr("give a raster or a constant value."))
        labels = {p["key"]: p["label"] for p in self.spec["params"]}
        for rule in self.spec.get("requires", ()):  # e.g. a scatter chart needs two index names
            ctrl = next(q for q in self.spec["params"] if q["key"] == rule["when"])
            chosen = ctrl["options"][self.parameterAsEnum(parameters, rule["when"], context)]
            if chosen in rule["in"]:
                for need in rule["need"]:
                    if not is_set(parameters, need):
                        return False, tr("'%s' is required when '%s' is '%s'.") % (
                            tr(labels[need]), tr(labels[rule["when"]]), chosen)
        return super().checkParameterValues(parameters, context)

    # -- execution ----------------------------------------------------------
    def _export(self, parameters, key, context, feedback, workdir, name):
        import processing  # available once the Processing plugin is loaded
        dest = os.path.join(workdir, name + ".gpkg")
        processing.run("native:savefeatures", {"INPUT": parameters[key], "OUTPUT": dest, "LAYER_NAME": name,
                                               "DATASOURCE_OPTIONS": "", "LAYER_OPTIONS": "", "ACTION_ON_EXISTING_FILE": 0},
                       context=context, feedback=feedback, is_child_algorithm=True)
        return dest

    def _auth(self, parameters, key, context):
        cfg_id = self.parameterAsString(parameters, key, context)
        if not cfg_id:
            return {}
        cfg = QgsAuthMethodConfig()
        if not QgsApplication.authManager().loadAuthenticationConfig(cfg_id, cfg, True):
            raise QgsProcessingException(tr("Could not load the authentication configuration."))
        return {"username": cfg.config("username"), "password": cfg.config("password") or cfg.config("token")}

    def _build_job(self, parameters, context, feedback, workdir):
        kwargs = dict(self.spec.get("fixed", {}))
        inputs, secrets = {}, {}
        for p in self.spec["params"]:
            k, key, kw = p["kind"], p["key"], p["kw"]
            if k in ("raster", "raster_or_number"):
                layer = self.parameterAsRasterLayer(parameters, key, context)
                if layer is not None:
                    inputs[kw] = {"adapter": p.get("adapter", "array" if k == "raster_or_number" else "path"),
                                  "path": layer.source()}
                elif k == "raster_or_number":
                    n = parameters.get(key + "_VALUE")
                    if n not in (None, ""):
                        kwargs[kw] = self.parameterAsDouble(parameters, key + "_VALUE", context)
                elif not p.get("optional"):
                    raise QgsProcessingException(self.invalidRasterError(parameters, key))
            elif k == "vector":
                if parameters.get(key) not in (None, ""):
                    inputs[kw] = {"adapter": p.get("adapter", "path"),
                                  "path": self._export(parameters, key, context, feedback, workdir, kw)}
            elif k == "city_or_roi":
                city = self.parameterAsString(parameters, key, context).strip()
                if city:
                    kwargs["city"] = city
                else:
                    inputs["roi"] = {"adapter": "gdf", "path": self._export(parameters, "ROI", context, feedback,
                                                                             workdir, "roi")}
            elif k in ("stations", "table"):
                path = self._export(parameters, key, context, feedback, workdir, "data")
                f = {"date": self.parameterAsString(parameters, key + "_DATE", context)}
                if k == "stations":
                    kwargs["var"] = self.parameterAsString(parameters, key + "_VALUE", context)
                    kwargs["station_id"] = self.parameterAsString(parameters, key + "_STATION", context)
                    f["lat"] = self.parameterAsString(parameters, key + "_LAT", context)
                    f["lon"] = self.parameterAsString(parameters, key + "_LON", context)
                    inputs["data_frame"] = {"adapter": "stations", "path": path, "fields": f}
                else:
                    f["group"] = self.parameterAsString(parameters, key + "_GROUP", context)
                    inputs[kw] = {"adapter": "table", "path": path, "fields": f}
            elif k == "field":
                v = self.parameterAsString(parameters, key, context)
                if v:
                    kwargs[kw] = v
            elif k == "string":
                v = self.parameterAsString(parameters, key, context)
                v = v.strip()
                if p.get("index1") and v.isdigit():  # QGIS counts bands from 1, LCZ4py from 0
                    kwargs[kw] = int(v) - 1
                elif p.get("digits") and v.isdigit():  # LCZ4py takes a 1-based int here (or a band name)
                    kwargs[kw] = int(v)
                elif v or not p.get("optional"):
                    kwargs[kw] = v
            elif k == "intlist":
                v = parse_ints(self.parameterAsString(parameters, key, context))
                if v:
                    kwargs[kw] = v
            elif k == "strlist":
                v = parse_strs(self.parameterAsString(parameters, key, context))
                if v:
                    kwargs[kw] = v
            elif k == "number":
                if p.get("optional") and not is_set(parameters, key):
                    continue
                v = self.parameterAsDouble(parameters, key, context)
                if p.get("zero_null") and v == 0:  # 0 means "None" for LCZ4py (e.g. native resolution)
                    kwargs[kw] = None
                elif not (p.get("zero_none") and v == 0):
                    kwargs[kw] = v
            elif k == "int":
                if p.get("optional") and not is_set(parameters, key):
                    continue
                v = self.parameterAsInt(parameters, key, context)
                if p.get("zero_none") and v == 0:
                    continue
                kwargs[kw] = v - 1 if p.get("index1") else v
            elif k == "extent":
                if is_set(parameters, key):
                    r = self.parameterAsExtent(parameters, key, context, QgsCoordinateReferenceSystem("EPSG:4326"))
                    kwargs[kw] = [r.xMinimum(), r.yMinimum(), r.xMaximum(), r.yMaximum()]
            elif k == "numpair":
                if is_set(parameters, key + "_MIN") and is_set(parameters, key + "_MAX"):
                    kwargs[kw] = [self.parameterAsDouble(parameters, key + "_MIN", context),
                                  self.parameterAsDouble(parameters, key + "_MAX", context)]
            elif k == "bool":
                kwargs[kw] = self.parameterAsBool(parameters, key, context)
            elif k == "enum":
                v = p["options"][self.parameterAsEnum(parameters, key, context)]
                if "map" in p:  # display value -> LCZ4py value (None = leave at its default)
                    v = p["map"][v]
                    if v is not None:
                        kwargs[kw] = v
                elif v != "":
                    kwargs[kw] = v
            elif k == "multienum":
                v = [p["options"][i] for i in self.parameterAsEnums(parameters, key, context)]
                if v:
                    kwargs[kw] = v
            elif k == "auth":
                cred = self._auth(parameters, key, context)
                for kwarg, field in p["secrets"]:
                    secrets[kwarg] = cred.get(field, "")
        outputs, wanted = [], {}
        for o in self.spec["outputs"]:
            if (o.get("only_if") and not is_set(parameters, o["only_if"])) or \
                    (o.get("only_if_not") and is_set(parameters, o["only_if_not"])):
                continue  # this output does not apply to the chosen inputs (e.g. the raster stack when stations are given)
            if o["kind"] in ("raster", "vector"):
                dest = self.parameterAsOutputLayer(parameters, o["key"], context)
            else:
                dest = self.parameterAsFileOutput(parameters, o["key"], context)
            if dest:
                outputs.append(dict(o, path=dest))
                wanted[o["key"]] = dest
        return {"func": self.spec["func"], "kwargs": kwargs, "inputs": inputs, "secrets": secrets,
                "outputs": outputs, "workdir": os.path.join(workdir, "run"), "lang": lang_from_locale(),
                "georef_from": self.spec.get("georef_from", {})}, wanted

    def processAlgorithm(self, parameters, context, feedback):
        try:
            python = env.ensure_ready()
        except RuntimeError as exc:
            raise QgsProcessingException(str(exc))
        workdir = tempfile.mkdtemp(prefix="lcz4qgis_")
        state = {"buf": "", "pid": None, "result": None, "error": None, "trace": ""}
        try:
            job, wanted = self._build_job(parameters, context, feedback, workdir)
            if self.spec.get("need_any_output") and not wanted:  # fail now, not after minutes of downloading
                raise QgsProcessingException(tr("Choose at least one output to save (with stations: the CSV table; "
                                                "without stations: the raster stack)."))
            job_file = os.path.join(workdir, "job.json")
            fd = os.open(job_file, os.O_WRONLY | os.O_CREAT | os.O_EXCL, 0o600)  # may hold credentials
            with os.fdopen(fd, "w", encoding="utf-8") as fh:
                json.dump(job, fh)

            def on_line(line):
                try:
                    msg = json.loads(line)
                except ValueError:
                    feedback.pushConsoleInfo(line)
                    return
                if "pid" in msg:
                    state["pid"] = msg["pid"]
                if "progress" in msg:
                    feedback.setProgress(float(msg["progress"]))
                if "log" in msg:
                    feedback.pushInfo(msg["log"])
                if "warn" in msg:
                    feedback.pushWarning(msg["warn"])
                if "result" in msg:
                    state["result"] = msg["result"]
                if "error" in msg:
                    state["error"], state["trace"] = msg["error"], msg.get("trace", "")

            def on_out(data):
                state["buf"] += bytes(data).decode("utf-8", "replace")
                *lines, state["buf"] = state["buf"].split("\n")
                for ln in lines:
                    if ln.strip():
                        on_line(ln)

            def on_err(data):
                for ln in bytes(data).decode("utf-8", "replace").splitlines():
                    if ln.strip():
                        feedback.pushConsoleInfo(ln)

            cmd, args = env.clean_command(python, [env.RUNNER, job_file])
            proc = QgsBlockingProcess(cmd, args)
            proc.setStdOutHandler(on_out)
            proc.setStdErrHandler(on_err)
            feedback.pushInfo(tr("Running %s with %s") % (self.spec["func"], env.get("mode", "managed")))
            code = proc.run(feedback)
            if feedback.isCanceled() or code != 0:
                if state["pid"]:
                    env.kill_group(state["pid"])
            if feedback.isCanceled():
                return {}
            if state["error"] or code != 0 or state["result"] is None:
                if state["trace"]:
                    feedback.pushDebugInfo(state["trace"])
                raise QgsProcessingException(state["error"] or tr("LCZ4py process failed (exit code %s).") % code)
            produced = state["result"]["outputs"]
            for kk, vv in state["result"].get("stats", {}).items():
                feedback.pushInfo("%s: %s" % (kk, vv))
            results = {k: produced[k] for k in wanted if k in produced}
            required = {o["key"] for o in self.spec["outputs"] if not o.get("optional")}
            missing = sorted(k for k in wanted if k not in produced)
            for k in missing:
                feedback.pushWarning(tr("Output %s was not produced.") % k)
            if required & set(missing):  # a downstream model step would get a path that does not exist
                raise QgsProcessingException(
                    tr("LCZ4py finished but did not produce the required output(s): %s. See the log above.")
                    % ", ".join(sorted(required & set(missing))))
            report = self.parameterAsFileOutput(parameters, "REPORT", context) if "REPORT" in parameters or \
                self.parameterDefinition("REPORT") else ""
            if report and produced:
                self._write_report(report, produced)
                results["REPORT"] = report
            figure_outputs = []
            for o in self.spec["outputs"]:
                if o["kind"] == "figure":
                    path = results.get(o["key"]) or produced.get(o["key"])
                    if path and os.path.splitext(path)[1].lower() in (".png", ".jpg", ".jpeg", ".webp", ".bmp"):
                        figure_outputs.append({"path": path, "label": tr(o["label"])})
            if figure_outputs:
                try:
                    from . import figures
                    figures.notify({"tool": self.displayName(), "func": self.spec["func"],
                                    "figures": figure_outputs,
                                    "report": report if report and os.path.exists(report) else ""})
                except Exception as exc:  # the figure is already on disk; a viewer problem must not fail the run
                    feedback.pushInfo(tr("Figure viewer unavailable: %s") % exc)
            return results
        finally:
            shutil.rmtree(workdir, ignore_errors=True)

    def _write_report(self, path, produced):
        kinds = {o["key"]: o for o in self.spec["outputs"]}
        sections = []
        for key, p in produced.items():
            o = kinds.get(key)
            if not o:
                continue
            label = tr(o["label"])
            if o["kind"] == "figure" and p.lower().endswith(".png"):
                with open(p, "rb") as fh:
                    data = base64.b64encode(fh.read()).decode("ascii")
                sections.append({"kind": "figure", "label": label, "body": (
                    '<img alt="%s" src="data:image/png;base64,%s">' % (html.escape(label, quote=True), data))})
            elif o["kind"] == "table":
                with open(p, newline="", encoding="utf-8") as fh:
                    rows = list(csv.reader(fh))
                if not rows:
                    continue
                head, body = rows[0], rows[1:51]
                table = [
                    '<table class="data"><thead><tr>',
                    "".join("<th>%s</th>" % html.escape(c) for c in head),
                    "</tr></thead><tbody>",
                ]
                for row in body:
                    table.append("<tr>" + "".join("<td>%s</td>" % html.escape(c) for c in row) + "</tr>")
                table.append("</tbody></table>")
                note = ("Showing the first %d rows of %d. The complete table is in the CSV file."
                        % (len(body), len(rows) - 1)) if len(rows) > 51 else ""
                sections.append({"kind": "table", "label": label, "body": "".join(table), "note": note})
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(brand.report_html(self.displayName(), self.spec["func"], sections))
