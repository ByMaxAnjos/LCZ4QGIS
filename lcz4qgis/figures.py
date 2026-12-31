"""In-QGIS viewer for figures produced by LCZ4QGIS algorithms.

Algorithms run in a worker thread, so they only emit a signal (``notify``);
the dock widget lives in the GUI thread, loads the PNG and lets the user zoom,
pan, compare recent figures, or open the file/folder in the system viewer.
The module is optional: headless runs (``qgis_process``) never install it.
"""
from __future__ import annotations

import os

from qgis.core import QgsSettings
from qgis.PyQt.QtCore import QObject, QTimer, QUrl, Qt, pyqtSignal
from qgis.PyQt.QtGui import QColor, QDesktopServices, QImage, QPainter, QPixmap
from qgis.PyQt.QtWidgets import (QCheckBox, QComboBox, QDockWidget, QFrame, QGraphicsScene, QGraphicsView,
                                 QHBoxLayout, QLabel, QSizePolicy, QStackedWidget, QToolButton, QVBoxLayout,
                                 QWidget)

SETTINGS_KEY = "lcz4qgis/show_figures"
IMAGE_EXTS = (".png", ".jpg", ".jpeg", ".webp", ".bmp", ".gif")


def _enum(ns, group, name):
    """Qt5/Qt6 scoped enum accessor."""
    scoped = getattr(ns, group, None)
    return getattr(scoped, name) if scoped is not None else getattr(ns, name)


def _auto_enabled():
    value = QgsSettings().value(SETTINGS_KEY, "true")
    return str(value).lower() not in ("false", "0", "no", "")


class FigureView(QGraphicsView):
    """Zoomable, pannable image canvas with fit-to-window and 1:1 modes."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._scene = QGraphicsScene(self)
        self.setScene(self._scene)
        self._item = None
        self._fit_mode = True
        self.setFrameShape(_enum(QFrame, "Shape", "NoFrame"))
        self.setRenderHints(QPainter.RenderHint.Antialiasing | QPainter.RenderHint.SmoothPixmapTransform)
        self.setDragMode(_enum(QGraphicsView, "DragMode", "ScrollHandDrag"))
        self.setTransformationAnchor(_enum(QGraphicsView, "ViewportAnchor", "AnchorUnderMouse"))
        self.setResizeAnchor(_enum(QGraphicsView, "ViewportAnchor", "AnchorViewCenter"))
        self.setAlignment(_enum(Qt, "AlignmentFlag", "AlignCenter"))
        self.setBackgroundBrush(QColor("#ececef"))
        self.setMinimumSize(320, 260)

    def load_image(self, path):
        """Load *path* and return {'width', 'height', 'dpi'}; None if unreadable."""
        image = QImage(path)
        if image.isNull():
            self.clear_image()
            return None
        self._scene.clear()
        self._item = self._scene.addPixmap(QPixmap.fromImage(image))
        self._scene.setSceneRect(self._item.boundingRect())
        self._fit_mode = True
        self.fit()
        dpm = image.dotsPerMeterX()
        return {"width": image.width(), "height": image.height(),
                "dpi": int(round(dpm * 0.0254)) if dpm > 0 else 0}

    def clear_image(self):
        self._scene.clear()
        self._item = None

    def fit(self):
        self._fit_mode = True
        self._apply_fit()

    def _apply_fit(self):
        self.resetTransform()
        if self._item is None:
            return
        rect = self._item.boundingRect()
        if rect.isEmpty():
            return
        vw = max(40, self.viewport().width() - 24)
        vh = max(40, self.viewport().height() - 24)
        scale = min(vw / rect.width(), vh / rect.height(), 1.0)
        if scale > 0:
            self.scale(scale, scale)
        self.centerOn(self._item)

    def actual_size(self):
        self._fit_mode = False
        self.resetTransform()
        if self._item is not None:
            self.centerOn(self._item)

    def zoom(self, factor):
        if self._item is None:
            return
        target = self.transform().m11() * factor
        if target < 0.04 or target > 12.0:
            return
        self._fit_mode = False
        self.scale(factor, factor)

    def resizeEvent(self, event):  # noqa: N802 - Qt naming
        super().resizeEvent(event)
        if self._fit_mode:
            self._apply_fit()

    def wheelEvent(self, event):  # noqa: N802 - Qt naming
        if self._item is not None and (event.modifiers() & _enum(Qt, "KeyboardModifier", "ControlModifier")):
            self.zoom(1.15 if event.angleDelta().y() > 0 else 1 / 1.15)
            event.accept()
            return
        super().wheelEvent(event)

    def mouseDoubleClickEvent(self, event):  # noqa: N802 - Qt naming
        if self._item is None:
            return
        if self._fit_mode:
            self.actual_size()
        else:
            self.fit()
        event.accept()


class FigureViewerDock(QDockWidget):
    """Dock that keeps a short history of generated figures and displays one at a time."""

    def __init__(self, parent=None):
        super().__init__("LCZ4QGIS figures", parent)
        self.setObjectName("LCZ4QGISFigureViewer")
        self.setAllowedAreas(_enum(Qt, "DockWidgetArea", "LeftDockWidgetArea")
                             | _enum(Qt, "DockWidgetArea", "RightDockWidgetArea"))
        self._meta = {}

        body = QWidget(self)
        layout = QVBoxLayout(body)
        layout.setContentsMargins(9, 9, 9, 9)
        layout.setSpacing(6)

        fixed = _enum(QSizePolicy, "Policy", "Fixed")
        self.combo = QComboBox()
        self.combo.setSizeAdjustPolicy(_enum(QComboBox, "SizeAdjustPolicy", "AdjustToMinimumContentsLengthWithIcon"))
        self.combo.setMinimumContentsLength(16)
        self.combo.setSizePolicy(_enum(QSizePolicy, "Policy", "Ignored"), fixed)
        self.combo.setMinimumWidth(200)
        self.combo.setToolTip("Figures generated in this QGIS session")
        self.combo.currentIndexChanged.connect(self._display_current)
        layout.addWidget(self.combo)

        tools = QHBoxLayout()
        tools.setSpacing(4)
        self.btn_fit = self._button("Fit", "Fit the figure to the window (double-click the image to toggle)")
        self.btn_out = self._button("−", "Zoom out (Ctrl + mouse wheel)")
        self.btn_in = self._button("+", "Zoom in (Ctrl + mouse wheel)")
        self.btn_one = self._button("1:1", "Show actual pixels")
        self.btn_file = self._button("Open file", "Open the PNG in the system image viewer")
        self.btn_folder = self._button("Open folder", "Open the folder that contains the figure")
        self.btn_fit.clicked.connect(self._fit)
        self.btn_out.clicked.connect(lambda: self.view.zoom(1 / 1.25))
        self.btn_in.clicked.connect(lambda: self.view.zoom(1.25))
        self.btn_one.clicked.connect(self._actual)
        self.btn_file.clicked.connect(self._open_file)
        self.btn_folder.clicked.connect(self._open_folder)
        for btn in (self.btn_fit, self.btn_out, self.btn_in, self.btn_one, self.btn_file, self.btn_folder):
            tools.addWidget(btn)
        tools.addStretch(1)
        layout.addLayout(tools)

        meta_row = QHBoxLayout()
        meta_row.setSpacing(8)
        self.info = QLabel("")
        self.info.setObjectName("lczFigInfo")
        self.info.setSizePolicy(_enum(QSizePolicy, "Policy", "Ignored"), fixed)
        self.info.setMinimumWidth(80)
        self.info.setTextInteractionFlags(_enum(Qt, "TextInteractionFlag", "TextSelectableByMouse"))
        meta_row.addWidget(self.info, 1)
        self.auto_check = QCheckBox("Open after run")
        self.auto_check.setChecked(_auto_enabled())
        self.auto_check.setToolTip("Show this viewer automatically when an LCZ4QGIS tool creates a figure")
        self.auto_check.toggled.connect(self._save_auto)
        meta_row.addWidget(self.auto_check, 0)
        layout.addLayout(meta_row)

        self.stack = QStackedWidget()
        self.placeholder = QLabel("Run a figure tool, for example Plot LCZ map or Surface UHI (LST-based), "
                                  "to see its PNG here.")
        self.placeholder.setObjectName("lczFigPlaceholder")
        self.placeholder.setWordWrap(True)
        self.placeholder.setAlignment(_enum(Qt, "AlignmentFlag", "AlignCenter"))
        self.placeholder.setSizePolicy(_enum(QSizePolicy, "Policy", "Ignored"), _enum(QSizePolicy, "Policy", "Preferred"))
        self.placeholder.setMinimumWidth(0)
        self.placeholder.setMinimumHeight(90)
        self.view = FigureView()
        self.stack.addWidget(self.placeholder)
        self.stack.addWidget(self.view)
        layout.addWidget(self.stack, 1)
        self.setWidget(body)

        self.setMinimumWidth(380)
        self.setStyleSheet(
            "QDockWidget::title { padding: 6px 8px; font-weight: 600; }"
            "QToolButton#lczFigBtn { padding: 4px 7px; border: 1px solid palette(mid); border-radius: 5px;"
            " background: palette(button); color: palette(button-text); }"
            "QToolButton#lczFigBtn:hover { border-color: palette(highlight); }"
            "QLabel#lczFigInfo { color: palette(window-text); font-size: 11px; }"
            "QLabel#lczFigPlaceholder { color: palette(window-text); font-size: 13px; padding: 24px; }")

    def _button(self, text, tip):
        btn = QToolButton()
        btn.setText(text)
        btn.setObjectName("lczFigBtn")
        btn.setToolButtonStyle(_enum(Qt, "ToolButtonStyle", "ToolButtonTextOnly"))
        btn.setToolTip(tip)
        btn.setAutoRaise(False)
        return btn

    # -- history ----------------------------------------------------------
    def handle_payload(self, payload):
        """Called in the GUI thread after an algorithm created figure output(s)."""
        if not isinstance(payload, dict):
            return
        valid = [f for f in payload.get("figures", ())
                 if isinstance(f, dict) and f.get("path") and os.path.exists(f["path"])]
        if not valid:
            return
        if not self.auto_check.isChecked() and not self.isVisible():
            return
        tool = payload.get("tool") or ""
        report = payload.get("report") if payload.get("report") and os.path.exists(payload.get("report")) else ""
        target = None
        self.combo.blockSignals(True)
        for fig in valid:
            path = os.path.abspath(fig["path"])
            self._meta[path] = {"tool": tool, "label": fig.get("label") or "", "report": report}
            text = "%s — %s" % (tool, os.path.basename(path)) if tool else os.path.basename(path)
            idx = self.combo.findData(path)
            if idx < 0:
                self.combo.addItem(text, path)
                idx = self.combo.count() - 1
            else:
                self.combo.setItemText(idx, text)
            target = idx
        while self.combo.count() > 30:  # keep the history light
            path = self.combo.itemData(0)
            self._meta.pop(path, None)
            self.combo.removeItem(0)
            target = max(0, target - 1)
        if target is not None:
            self.combo.setCurrentIndex(target)
        self.combo.blockSignals(False)
        self._display_current()
        if not self.isVisible():
            self.show()
            self.raise_()
            QTimer.singleShot(0, self._after_show)

    def _after_show(self):
        if self.combo.currentData():
            self.view.fit()
        if self.width() < 420:
            self.resize(470, max(self.height(), 560))

    # -- display ----------------------------------------------------------
    def _display_current(self, *_):
        path = self.combo.currentData()
        if not path or not os.path.exists(path):
            self.stack.setCurrentWidget(self.placeholder)
            self.info.setText("")
            return
        meta = self.view.load_image(path)
        if meta is None:
            self.stack.setCurrentWidget(self.placeholder)
            self.placeholder.setText("This figure could not be displayed:\n%s" % path)
            self.info.setText(os.path.basename(path))
            return
        self.stack.setCurrentWidget(self.view)
        bits = ["%d × %d px" % (meta["width"], meta["height"])]
        if meta["dpi"]:
            bits.append("%d DPI" % meta["dpi"])
        info = self._meta.get(path, {})
        if info.get("report"):
            bits.append("HTML report saved")
        self.info.setText("  ·  ".join(bits))
        self.info.setToolTip(path)
        if self._fit_mode_visible():
            QTimer.singleShot(0, self.view.fit)

    def _fit_mode_visible(self):
        return self.isVisible()

    def _fit(self):
        self.view.fit()

    def _actual(self):
        self.view.actual_size()

    def _open_file(self):
        path = self.combo.currentData()
        if path and os.path.exists(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(path))

    def _open_folder(self):
        path = self.combo.currentData()
        if path and os.path.exists(path):
            QDesktopServices.openUrl(QUrl.fromLocalFile(os.path.dirname(path)))

    def _save_auto(self, checked):
        QgsSettings().setValue(SETTINGS_KEY, "true" if checked else "false")


class _Bridge(QObject):
    ready = pyqtSignal(object)


_STATE = {"dock": None, "bridge": None}


def install(iface, icon=None):
    """Create the viewer dock and connect the cross-thread bridge. Returns its toggle QAction."""
    uninstall(iface)
    dock = FigureViewerDock(iface.mainWindow())
    bridge = _Bridge()
    bridge.ready.connect(dock.handle_payload, _enum(Qt, "ConnectionType", "QueuedConnection"))
    area = _enum(Qt, "DockWidgetArea", "RightDockWidgetArea")
    if hasattr(iface, "addDockWidget"):
        iface.addDockWidget(area, dock)
    else:
        iface.mainWindow().addDockWidget(area, dock)
    dock.hide()
    _STATE["dock"] = dock
    _STATE["bridge"] = bridge
    action = dock.toggleViewAction()
    action.setText("LCZ4QGIS figure viewer")
    if icon is not None:
        action.setIcon(icon)
    return action


def uninstall(iface=None):
    """Detach the bridge and remove the dock (called on plugin unload)."""
    dock, bridge = _STATE.get("dock"), _STATE.get("bridge")
    _STATE["dock"] = None
    _STATE["bridge"] = None
    if bridge is not None:
        try:
            bridge.ready.disconnect()
        except (RuntimeError, TypeError):
            pass
    if dock is not None:
        try:
            if iface is not None and hasattr(iface, "removeDockWidget"):
                iface.removeDockWidget(dock)
            elif dock.parent() is not None:
                dock.parent().removeDockWidget(dock)
        except RuntimeError:
            pass
        dock.close()
        dock.deleteLater()


def notify(payload):
    """Thread-safe entry point used by the Processing algorithm after a figure is saved."""
    bridge = _STATE.get("bridge")
    if bridge is None:
        return
    try:
        bridge.ready.emit(payload)
    except RuntimeError:  # dock already destroyed during unload
        pass
