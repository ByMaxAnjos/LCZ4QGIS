"""Qt5/Qt6 and QGIS 3.34-4.x enum shims (new scoped enums first, legacy as fallback)."""
from __future__ import annotations

from qgis.core import (Qgis, QgsProcessing, QgsProcessingParameterDefinition,
                       QgsProcessingParameterField, QgsProcessingParameterNumber)


def flag_advanced():
    try:
        return Qgis.ProcessingParameterFlag.Advanced
    except AttributeError:
        return QgsProcessingParameterDefinition.Flag.FlagAdvanced


def number_type(name):  # "Double" | "Integer"
    try:
        return getattr(Qgis.ProcessingNumberParameterType, name)
    except AttributeError:
        return getattr(QgsProcessingParameterNumber, name)


def field_type(name):  # "Any" | "Numeric" | "String" | "DateTime"
    try:
        return getattr(Qgis.ProcessingFieldParameterDataType, name)
    except AttributeError:
        return getattr(QgsProcessingParameterField, name)


def source_type(name):  # "VectorAnyGeometry" | "VectorPolygon" | "Vector"
    try:
        return getattr(Qgis.ProcessingSourceType, name)
    except AttributeError:
        return getattr(QgsProcessing, "Type" + name)
