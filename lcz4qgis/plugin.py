from __future__ import annotations

from qgis.core import QgsApplication
try:  # Qt6 moved QAction to QtGui
    from qgis.PyQt.QtGui import QAction
except ImportError:
    from qgis.PyQt.QtWidgets import QAction

from .provider import LCZProvider


class LCZPlugin:
    def __init__(self, iface):
        self.iface = iface
        self.provider = None
        self.options_factory = None
        self.action = None

    # QGIS calls this alone in headless runs (qgis_process) for hasProcessingProvider=yes
    def initProcessing(self):
        if self.provider is None:
            self.provider = LCZProvider()
            QgsApplication.processingRegistry().addProvider(self.provider)

    def initGui(self):
        from . import env
        from .options import LCZOptionsFactory, ICON
        self.initProcessing()
        self.options_factory = LCZOptionsFactory()
        self.iface.registerOptionsWidgetFactory(self.options_factory)
        self.action = QAction(ICON(), "LCZ4QGIS Settings…", self.iface.mainWindow())
        self.action.triggered.connect(
            lambda: self.iface.showOptionsDialog(self.iface.mainWindow(), currentPage="mOptionsPageLCZ4QGIS"))
        self.iface.addPluginToMenu("LCZ4QGIS", self.action)
        if not env.resolve_python():
            self.iface.messageBar().pushInfo(
                "LCZ4QGIS", "LCZ4py environment not configured. Open Plugins > LCZ4QGIS > LCZ4QGIS Settings… "
                            "(or Settings > Options > LCZ4QGIS).")

    def unload(self):
        if self.provider is not None:
            QgsApplication.processingRegistry().removeProvider(self.provider)
            self.provider = None
        if self.options_factory is not None:
            self.iface.unregisterOptionsWidgetFactory(self.options_factory)
            self.options_factory = None
        if self.action is not None:
            self.iface.removePluginMenu("LCZ4QGIS", self.action)
            self.action = None
