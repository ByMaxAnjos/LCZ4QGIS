from __future__ import annotations

import os

from qgis.core import QgsProcessingProvider
from qgis.PyQt.QtGui import QIcon

from .algorithm import LCZAlgorithm
from .specs import SPECS


class LCZProvider(QgsProcessingProvider):
    def id(self):
        return "lcz4qgis"

    def name(self):
        return "LCZ4QGIS"

    def longName(self):
        return "LCZ4QGIS - Local Climate Zones (LCZ4py)"

    def icon(self):
        return QIcon(os.path.join(os.path.dirname(__file__), "icons", "lcz.svg"))

    def loadAlgorithms(self):
        for spec in SPECS:
            self.addAlgorithm(LCZAlgorithm(spec))
