"""External Python environment: location, health check, managed-venv installer."""
from __future__ import annotations

import os
import shutil
import signal
import subprocess
import time
from typing import List, Optional, Tuple

from qgis.core import QgsApplication, QgsMessageLog, QgsSettings, QgsTask, Qgis

TAG = "LCZ4QGIS"
S = "lcz4qgis/"
DEFAULT_SOURCE = "LCZ4py>=0.2"
IS_WIN = os.name == "nt"
RUNNER = os.path.join(os.path.dirname(__file__), "runner.py")
_UNSET = ["PYTHONHOME", "PYTHONPATH", "GDAL_DATA", "GDAL_DRIVER_PATH", "PROJ_LIB", "PROJ_DATA",
          "LD_LIBRARY_PATH", "DYLD_LIBRARY_PATH", "DYLD_FALLBACK_LIBRARY_PATH", "DYLD_FRAMEWORK_PATH"]


def log(msg, level=Qgis.MessageLevel.Info):
    QgsMessageLog.logMessage(str(msg), TAG, level)


# -- settings ---------------------------------------------------------------
def get(key, default=""):
    return QgsSettings().value(S + key, default)


def put(key, value):
    QgsSettings().setValue(S + key, value)


def venv_dir() -> str:
    return os.path.join(QgsApplication.qgisSettingsDirPath(), "lcz4qgis", "venv")


def venv_python(venv: Optional[str] = None) -> str:
    venv = venv or venv_dir()
    return os.path.join(venv, "Scripts", "python.exe") if IS_WIN else os.path.join(venv, "bin", "python")


def resolve_python() -> str:
    """Interpreter chosen in the options ('' when nothing is configured)."""
    if get("mode", "managed") == "custom":
        return str(get("python", ""))
    p = venv_python()
    return p if os.path.exists(p) else ""


def find_uv() -> Optional[str]:
    home = os.path.expanduser("~")
    for cand in (shutil.which("uv"), "/opt/homebrew/bin/uv", "/usr/local/bin/uv",
                 os.path.join(home, ".local", "bin", "uv"), os.path.join(home, ".cargo", "bin", "uv")):
        if cand and os.path.exists(cand):
            return cand
    return None


# -- launching ---------------------------------------------------------------
def clean_command(python: str, args: List[str]) -> Tuple[str, List[str]]:
    """Command that starts ``python`` without QGIS's interpreter/GDAL/PROJ variables."""
    if IS_WIN:
        return python, ["-I"] + args
    env_args = []
    for v in _UNSET:
        env_args += ["-u", v]
    env_args += ["MPLBACKEND=Agg", "PYTHONUNBUFFERED=1", python, "-I"]
    return "/usr/bin/env", env_args + args


def kill_group(pid: int):
    """Kill the runner and every child it spawned (dask, multiprocessing)."""
    try:
        if IS_WIN:
            taskkill = os.path.join(os.environ.get("SystemRoot", r"C:\Windows"), "System32", "taskkill.exe")
            subprocess.run([taskkill, "/F", "/T", "/PID", str(pid)], capture_output=True)
        else:
            os.killpg(pid, signal.SIGTERM)
            time.sleep(0.5)
            os.killpg(pid, signal.SIGKILL)
    except (ProcessLookupError, PermissionError, OSError):
        pass


def check(python: str, timeout: int = 120) -> Tuple[bool, str]:
    """(ok, 'Python x.y / LCZ4py z' or error text)."""
    if not python or not os.path.exists(python):
        return False, "No Python configured."
    cmd, args = clean_command(python, ["-c", "import sys,LCZ4py;print(sys.version.split()[0], LCZ4py.__version__)"])
    try:
        p = subprocess.run([cmd] + args, capture_output=True, text=True, timeout=timeout)
    except Exception as exc:  # noqa: BLE001
        return False, str(exc)
    if p.returncode == 0:
        py, ver = p.stdout.split()[:2]
        return True, "Python %s / LCZ4py %s" % (py, ver)
    return False, (p.stderr.strip().splitlines() or ["import failed"])[-1]


_OK_CACHE = {}  # python path -> message, per QGIS session


def ensure_ready() -> str:
    python = resolve_python()
    if not python:
        raise RuntimeError("LCZ4py environment not configured. Open Settings > Options > LCZ4QGIS "
                           "and install LCZ4py (or choose an existing Python).")
    if python not in _OK_CACHE:
        ok, msg = check(python)
        if not ok:
            raise RuntimeError("LCZ4py is not usable with %s: %s\nFix it in Settings > Options > LCZ4QGIS." % (python, msg))
        _OK_CACHE[python] = msg
    return python


def invalidate():
    _OK_CACHE.clear()


# -- managed venv installer ---------------------------------------------------
class InstallTask(QgsTask):
    """uv venv --python 3.12 + uv pip install <source>, off the GUI thread."""

    def __init__(self, source: str, on_done=None):
        super().__init__("Installing LCZ4py", QgsTask.Flag.CanCancel)
        self.source, self.on_done, self.error, self.proc = source, on_done, "", None

    def _run(self, cmd):
        log("$ " + " ".join(cmd))
        self.proc = subprocess.Popen(cmd, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
        for line in self.proc.stdout:
            log(line.rstrip())
            if self.isCanceled():
                self.proc.kill()
                return False
        return self.proc.wait() == 0

    def run(self):
        uv = find_uv()
        if not uv:
            self.error = ("'uv' not found. Install it (https://docs.astral.sh/uv/) or choose an existing Python "
                          "in the options.")
            return False
        venv = venv_dir()
        os.makedirs(os.path.dirname(venv), exist_ok=True)
        self.setProgress(10)
        if not self._run([uv, "venv", "--python", "3.12", "--clear", venv]):
            self.error = "Could not create the virtual environment (see Log Messages > LCZ4QGIS)."
            return False
        self.setProgress(30)
        src = self.source.strip() or DEFAULT_SOURCE
        if not self._run([uv, "pip", "install", "--python", venv_python(venv), src]):
            self.error = "pip install failed for %r (see Log Messages > LCZ4QGIS)." % src
            return False
        ok, msg = check(venv_python(venv))
        if not ok:
            self.error = msg
        return ok

    def finished(self, ok):
        invalidate()
        if self.on_done:
            self.on_done(ok, self.error)
