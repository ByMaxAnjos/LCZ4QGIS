"""Settings > Options > LCZ4QGIS page."""
from __future__ import annotations

from dataclasses import dataclass

from qgis.core import QgsApplication, QgsTask
from qgis.gui import QgsFileWidget, QgsOptionsPageWidget, QgsOptionsWidgetFactory
from qgis.PyQt.QtCore import QRectF, QSize, Qt
from qgis.PyQt.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen
from qgis.PyQt.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QLineEdit,
                                 QPushButton, QRadioButton, QSizePolicy, QVBoxLayout, QWidget)

from . import brand, env


def ICON():
    return QIcon(brand.ICON_PATH)


@dataclass(frozen=True)
class _Theme:
    paper: str
    card: str
    card_selected: str
    ink: str
    body: str
    muted: str
    faint: str
    line: str
    line_strong: str
    primary: str
    primary_hover: str
    primary_press: str
    primary_text: str
    focus: str
    ok: str
    ok_text: str
    error: str
    error_text: str
    warn: str
    neutral: str
    input_bg: str
    disabled_bg: str
    disabled_text: str


_LIGHT = _Theme(
    paper="#F6F3EC", card="#FFFFFF", card_selected="#FFFBF5",
    ink="#1C2420", body="#2D3731", muted="#657069", faint="#8A938C",
    line="#DDD7CB", line_strong="#C6BFB1",
    primary="#790D1C", primary_hover="#910613", primary_press="#5D0914",
    primary_text="#FFF8EC", focus="#FF985E",
    ok="#00A926", ok_text="#006B1C", error="#D9081C", error_text="#A30C16",
    warn="#FF6628", neutral="#B8B2A5", input_bg="#FFFFFF",
    disabled_bg="#E9E4D9", disabled_text="#8D958F",
)
_DARK = _Theme(
    paper="#181C1A", card="#222825", card_selected="#262E2A",
    ink="#EFF2ED", body="#DDE3DD", muted="#A4AEA6", faint="#7F8A82",
    line="#323A35", line_strong="#46524A",
    primary="#B51224", primary_hover="#D9081C", primary_press="#910613",
    primary_text="#FFF8EC", focus="#FF985E",
    ok="#00A926", ok_text="#6FD889", error="#FF6B75", error_text="#FF8A92",
    warn="#FF6628", neutral="#5A655E", input_bg="#1B211E",
    disabled_bg="#2A312D", disabled_text="#6F7A73",
)


def _theme_for(widget):
    """Pick light or dark chrome from the palette QGIS is currently using."""
    try:
        dark = widget.palette().color(widget.backgroundRole()).lightness() < 120
    except Exception:  # noqa: BLE001 - keep the page usable on unusual styles
        dark = False
    return _DARK if dark else _LIGHT


def _repolish(widget):
    widget.style().unpolish(widget)
    widget.style().polish(widget)
    widget.update()


def _stylesheet(t):
    return """
#lczPage { background: %(paper)s; }
#lczPage QLabel { background: transparent; }
QLabel#lczTitle { color: %(ink)s; font-size: 25px; font-weight: 700; }
QLabel#lczSubtitle { color: %(muted)s; font-size: 13px; }
QLabel#lede { color: %(body)s; font-size: 14px; }
QLabel#sectionLabel { color: %(muted)s; font-size: 10px; font-weight: 700; }
QLabel#fieldLabel { color: %(ink)s; font-size: 12px; font-weight: 700; }
QLabel#fieldHint, QLabel#microNote { color: %(muted)s; font-size: 12px; }
QLabel#uvNote { color: %(muted)s; font-size: 12px; }
QLabel#uvNote[state="warn"] { color: %(error_text)s; }

QFrame#modeCard {
    background: %(card)s;
    border: 1px solid %(line)s;
    border-radius: 9px;
}
QFrame#modeCard:hover { border-color: %(line_strong)s; }
QFrame#modeCard[selected="true"] {
    background: %(card_selected)s;
    border: 1px solid %(primary)s;
}
QRadioButton#modeTitle {
    color: %(ink)s;
    background: transparent;
    font-size: 14px;
    font-weight: 700;
    spacing: 9px;
}
QRadioButton#modeTitle::indicator { width: 14px; height: 14px; border-radius: 8px;
    border: 2px solid %(line_strong)s; background: %(card)s; }
QRadioButton#modeTitle::indicator:hover { border-color: %(primary)s; }
QRadioButton#modeTitle::indicator:checked { width: 6px; height: 6px; border-radius: 8px;
    border: 5px solid %(primary)s; background: %(card)s; }
QLabel#modeDesc { color: %(muted)s; font-size: 12px; }

QFrame#panel {
    background: %(card)s;
    border: 1px solid %(line)s;
    border-radius: 9px;
}
QLineEdit#sourceInput, QgsFileWidget#pyFile QLineEdit {
    background: %(input_bg)s;
    color: %(ink)s;
    border: 1px solid %(line_strong)s;
    border-radius: 6px;
    padding: 7px 9px;
    selection-background-color: %(primary)s;
    selection-color: %(primary_text)s;
}
QLineEdit#sourceInput:focus, QgsFileWidget#pyFile QLineEdit:focus { border: 1px solid %(primary)s; }
QLineEdit#sourceInput:disabled, QgsFileWidget#pyFile QLineEdit:disabled {
    background: %(disabled_bg)s; color: %(disabled_text)s;
}
QgsFileWidget#pyFile QToolButton {
    background: %(card)s;
    color: %(ink)s;
    border: 1px solid %(line_strong)s;
    border-radius: 6px;
    padding: 5px 10px;
    margin-left: 4px;
    min-width: 20px;
}
QgsFileWidget#pyFile QToolButton:hover { background: %(paper)s; border-color: %(primary)s; }

QPushButton#primaryButton {
    background: %(primary)s;
    color: %(primary_text)s;
    border: 1px solid %(primary_press)s;
    border-radius: 6px;
    padding: 8px 16px;
    font-size: 13px;
    font-weight: 700;
    min-height: 17px;
}
QPushButton#primaryButton:hover { background: %(primary_hover)s; }
QPushButton#primaryButton:pressed { background: %(primary_press)s; }
QPushButton#primaryButton:focus { border: 2px solid %(focus)s; padding: 7px 15px; }
QPushButton#primaryButton:disabled {
    background: %(disabled_bg)s; color: %(disabled_text)s; border-color: %(line)s;
}
QPushButton#ghostButton {
    background: transparent;
    color: %(ink)s;
    border: 1px solid %(line_strong)s;
    border-radius: 6px;
    padding: 7px 14px;
    font-size: 13px;
    font-weight: 700;
    min-height: 17px;
}
QPushButton#ghostButton:hover { background: %(paper)s; border-color: %(primary)s; color: %(primary)s; }
QPushButton#ghostButton:pressed { background: %(line)s; }
QPushButton#ghostButton:focus { border: 2px solid %(primary)s; padding: 6px 13px; }
QPushButton#ghostButton:disabled { color: %(disabled_text)s; border-color: %(line)s; }

QFrame#statusBar {
    background: %(card)s;
    border: 1px solid %(line)s;
    border-radius: 9px;
}
QLabel#statusDot { min-width: 10px; max-width: 10px; min-height: 10px; max-height: 10px;
    border-radius: 5px; background: %(neutral)s; }
QLabel#statusDot[state="busy"] { background: %(warn)s; }
QLabel#statusDot[state="ok"] { background: %(ok)s; }
QLabel#statusDot[state="error"] { background: %(error)s; }
QLabel#statusText { color: %(muted)s; font-size: 12px; }
QLabel#statusText[state="ok"] { color: %(ok_text)s; }
QLabel#statusText[state="busy"] { color: %(ink)s; }
QLabel#statusText[state="error"] { color: %(error_text)s; }
""" % t.__dict__


def _label(text, name, *, wrap=False, rich=False):
    lab = QLabel(text)
    lab.setObjectName(name)
    lab.setWordWrap(wrap)
    if rich:
        lab.setTextFormat(Qt.TextFormat.RichText if hasattr(Qt, "TextFormat") else Qt.RichText)
        lab.setTextInteractionFlags(Qt.TextInteractionFlag.TextBrowserInteraction
                                    if hasattr(Qt, "TextInteractionFlag") else Qt.TextBrowserInteraction)
        lab.setOpenExternalLinks(True)
    return lab


def _spaced_font(label, size, weight, spacing):
    font = QFont(label.font())
    font.setPixelSize(size)
    font.setWeight(weight)
    font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing if hasattr(QFont, "SpacingType")
                          else QFont.AbsoluteSpacing, spacing)
    label.setFont(font)


class _PaletteStrip(QWidget):
    """The 17 LCZ colours as a compact legend, painted natively."""

    def __init__(self, parent=None):
        super().__init__(parent)
        self._theme = _LIGHT
        self.setFixedSize(190, 40)
        self.setSizePolicy(QSizePolicy.Policy.Fixed if hasattr(QSizePolicy, "Policy") else QSizePolicy.Fixed,
                           QSizePolicy.Policy.Fixed if hasattr(QSizePolicy, "Policy") else QSizePolicy.Fixed)
        self.setToolTip("LCZ palette: built types 1–10 and natural types A–G")

    def set_theme(self, theme):
        self._theme = theme
        self.update()

    def paintEvent(self, event):  # noqa: N802 - Qt naming
        painter = QPainter(self)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing if hasattr(QPainter, "RenderHint")
                              else QPainter.Antialiasing)
        x, y, w, h, gap = 1.0, 1.0, float(self.width() - 2), 14.0, 1.5
        clip = QPainterPath()
        clip.addRoundedRect(QRectF(x, y, w, h), 3.5, 3.5)
        painter.save()
        painter.setClipPath(clip)
        painter.fillRect(QRectF(x, y, w, h), QColor(self._theme.line))
        n = len(brand.LCZ_COLORS)
        cell = (w - gap * (n - 1)) / n
        for i, colour in enumerate(brand.LCZ_COLORS):
            painter.fillRect(QRectF(x + i * (cell + gap), y, cell, h), QColor(colour))
        painter.restore()
        painter.setPen(QPen(QColor(self._theme.line_strong), 1.0))
        painter.setBrush(Qt.BrushStyle.NoBrush if hasattr(Qt, "BrushStyle") else Qt.NoBrush)
        painter.drawRoundedRect(QRectF(x + 0.5, y + 0.5, w - 1, h - 1), 3.0, 3.0)

        font = QFont(self.font())
        font.setPixelSize(9)
        font.setWeight(QFont.Weight.DemiBold if hasattr(QFont, "Weight") else QFont.DemiBold)
        font.setLetterSpacing(QFont.SpacingType.AbsoluteSpacing if hasattr(QFont, "SpacingType")
                              else QFont.AbsoluteSpacing, 0.9)
        painter.setFont(font)
        painter.setPen(QColor(self._theme.muted))
        painter.drawText(QRectF(0, 21, self.width(), 17),
                         Qt.AlignmentFlag.AlignLeft | Qt.AlignmentFlag.AlignVCenter
                         if hasattr(Qt, "AlignmentFlag") else Qt.AlignLeft | Qt.AlignVCenter,
                         "BUILT 1–10  ·  NATURAL A–G")
        painter.end()


class _ModeCard(QFrame):
    """Selectable card wrapping a real radio button (keyboard accessible)."""

    def __init__(self, radio, description, parent=None):
        super().__init__(parent)
        self.setObjectName("modeCard")
        self.setProperty("selected", False)
        self.setCursor(Qt.CursorShape.PointingHandCursor if hasattr(Qt, "CursorShape")
                       else Qt.PointingHandCursor)
        self.setSizePolicy(QSizePolicy.Policy.Expanding if hasattr(QSizePolicy, "Policy") else QSizePolicy.Expanding,
                           QSizePolicy.Policy.Preferred if hasattr(QSizePolicy, "Policy") else QSizePolicy.Preferred)
        self.radio = radio
        lay = QVBoxLayout(self)
        lay.setContentsMargins(15, 13, 15, 14)
        lay.setSpacing(6)
        radio.setObjectName("modeTitle")
        radio.setCursor(self.cursor())
        desc = _label(description, "modeDesc", wrap=True)
        desc.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents if hasattr(Qt, "WidgetAttribute")
                          else Qt.WA_TransparentForMouseEvents, True)
        lay.addWidget(radio)
        lay.addWidget(desc)

    def mouseReleaseEvent(self, event):  # noqa: N802 - Qt naming
        left = Qt.MouseButton.LeftButton if hasattr(Qt, "MouseButton") else Qt.LeftButton
        if event.button() == left and self.rect().contains(event.pos()):
            self.radio.setChecked(True)
        super().mouseReleaseEvent(event)


class LCZOptionsWidget(QgsOptionsPageWidget):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setObjectName("lczPage")
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground if hasattr(Qt, "WidgetAttribute")
                          else Qt.WA_StyledBackground, True)
        self._theme = _theme_for(self)
        self.setStyleSheet(_stylesheet(self._theme))

        root = QVBoxLayout(self)
        root.setContentsMargins(26, 22, 26, 22)
        root.setSpacing(0)

        # -- masthead -------------------------------------------------------
        header = QHBoxLayout()
        header.setSpacing(14)
        mark = QLabel()
        mark.setObjectName("lczMark")
        mark.setFixedSize(58, 58)
        mark_pixmap = ICON().pixmap(QSize(116, 116))  # 2x so the mark stays sharp on HiDPI screens
        mark_pixmap.setDevicePixelRatio(2.0)
        mark.setPixmap(mark_pixmap)
        titles = QVBoxLayout()
        titles.setSpacing(2)
        titles.addStretch(1)
        titles.addWidget(_label("LCZ4QGIS", "lczTitle"))
        titles.addWidget(_label("Local Climate Zones for QGIS · powered by LCZ4py", "lczSubtitle"))
        titles.addStretch(1)
        self._strip = _PaletteStrip()
        self._strip.set_theme(self._theme)
        header.addWidget(mark)
        header.addLayout(titles)
        header.addStretch(1)
        header.addWidget(self._strip, 0, Qt.AlignmentFlag.AlignVCenter if hasattr(Qt, "AlignmentFlag")
                         else Qt.AlignVCenter)
        root.addLayout(header)
        root.addSpacing(16)

        lede = _label(
            "LCZ4QGIS runs LCZ4py in its own Python (3.10+), separate from QGIS's interpreter. "
            "Choose how the plugin should find that environment.", "lede", wrap=True)
        root.addWidget(lede)
        root.addSpacing(20)

        # -- environment mode cards ----------------------------------------
        section = _label("ENVIRONMENT", "sectionLabel")
        _spaced_font(section, 10, QFont.Weight.Bold if hasattr(QFont, "Weight") else QFont.Bold, 1.3)
        root.addWidget(section)
        root.addSpacing(8)

        self.rb_managed = QRadioButton("Managed environment")
        self.rb_custom = QRadioButton("Existing Python")
        self._group = QButtonGroup(self)
        self._group.addButton(self.rb_managed)
        self._group.addButton(self.rb_custom)
        self._card_managed = _ModeCard(
            self.rb_managed,
            "Private Python 3.12 environment created inside your QGIS profile with uv. Recommended.")
        self._card_custom = _ModeCard(
            self.rb_custom,
            "An interpreter you already use (conda, venv, system) that has LCZ4py installed.")
        cards = QHBoxLayout()
        cards.setSpacing(12)
        cards.addWidget(self._card_managed, 1)
        cards.addWidget(self._card_custom, 1)
        root.addLayout(cards)
        root.addSpacing(10)

        # -- managed environment panel -------------------------------------
        self.managed_panel = QFrame()
        self.managed_panel.setObjectName("panel")
        m = QVBoxLayout(self.managed_panel)
        m.setContentsMargins(17, 15, 17, 16)
        m.setSpacing(9)
        m_head = QHBoxLayout()
        m_head.setSpacing(8)
        m_head.addWidget(_label("Package source", "fieldLabel"))
        m_head.addWidget(_label("pip requirement, git URL, or local folder", "fieldHint"), 1)
        m.addLayout(m_head)
        self.source = QLineEdit(str(env.get("source", env.DEFAULT_SOURCE)))
        self.source.setObjectName("sourceInput")
        self.source.setPlaceholderText("LCZ4py>=0.2  ·  git+https://…  ·  /path/to/LCZ4py")
        self.source.setToolTip("pip requirement: LCZ4py>=0.2, git+https://..., or a local folder.")
        self.source.setClearButtonEnabled(True)
        self.source.setCursorPosition(0)
        m.addWidget(self.source)
        m_actions = QHBoxLayout()
        m_actions.setSpacing(12)
        self.btn_install = QPushButton("Install / update LCZ4py")
        self.btn_install.setObjectName("primaryButton")
        self.btn_install.clicked.connect(self._install)
        m_actions.addWidget(self.btn_install, 0)
        uv = env.find_uv()
        self.uv_note = _label("", "uvNote", wrap=True)
        if uv:
            self.uv_note.setText("Creates a private Python 3.12 environment in your QGIS profile.")
            self.uv_note.setToolTip("uv found at %s" % uv)
        else:
            self.uv_note.setProperty("state", "warn")
            self.uv_note.setText(
                'uv was not found on PATH. <a href="https://docs.astral.sh/uv/" style="color:%s">Install uv</a> '
                'or use an existing Python.' % self._theme.primary)
            self.uv_note.setTextFormat(Qt.TextFormat.RichText if hasattr(Qt, "TextFormat") else Qt.RichText)
            self.uv_note.setTextInteractionFlags(
                Qt.TextInteractionFlag.TextBrowserInteraction if hasattr(Qt, "TextInteractionFlag")
                else Qt.TextBrowserInteraction)
            self.uv_note.setOpenExternalLinks(True)
        m_actions.addWidget(self.uv_note, 1)
        m.addLayout(m_actions)
        root.addWidget(self.managed_panel)
        root.addSpacing(10)

        # -- existing python panel -----------------------------------------
        self.custom_panel = QFrame()
        self.custom_panel.setObjectName("panel")
        c = QVBoxLayout(self.custom_panel)
        c.setContentsMargins(17, 15, 17, 16)
        c.setSpacing(9)
        c_head = QHBoxLayout()
        c_head.setSpacing(8)
        c_head.addWidget(_label("Python executable", "fieldLabel"))
        c_head.addWidget(_label("must be able to import LCZ4py", "fieldHint"), 1)
        c.addLayout(c_head)
        self.pyfile = QgsFileWidget()
        self.pyfile.setObjectName("pyFile")
        self.pyfile.setFilePath(str(env.get("python", "")))
        for edit in self.pyfile.findChildren(QLineEdit):
            edit.setCursorPosition(0)
        self.pyfile.setToolTip("Interpreter that can import LCZ4py (conda, venv, system Python 3.10+).")
        c.addWidget(self.pyfile)
        c.addWidget(_label("Point to the interpreter itself, for example envs/lcz4py/bin/python.", "microNote", wrap=True))
        root.addWidget(self.custom_panel)
        root.addSpacing(10)

        # -- status bar -----------------------------------------------------
        status_bar = QFrame()
        status_bar.setObjectName("statusBar")
        s = QHBoxLayout(status_bar)
        s.setContentsMargins(14, 11, 12, 11)
        s.setSpacing(10)
        self.statusDot = QLabel()
        self.statusDot.setObjectName("statusDot")
        self.statusDot.setFixedSize(10, 10)
        self.status = _label("", "statusText", wrap=True)
        self.btn_check = QPushButton("Check environment")
        self.btn_check.setObjectName("ghostButton")
        self.btn_check.clicked.connect(self._check)
        s.addWidget(self.statusDot, 0, Qt.AlignmentFlag.AlignVCenter if hasattr(Qt, "AlignmentFlag")
                    else Qt.AlignVCenter)
        s.addWidget(self.status, 1)
        s.addWidget(self.btn_check, 0)
        root.addWidget(status_bar)
        root.addStretch(1)

        (self.rb_custom if env.get("mode", "managed") == "custom" else self.rb_managed).setChecked(True)
        self.rb_managed.toggled.connect(self._sync_mode)
        self._sync_mode()

        # Keyboard order: mode -> primary field/action -> status action.
        self.setTabOrder(self.rb_managed, self.rb_custom)
        self.setTabOrder(self.rb_custom, self.source)
        self.setTabOrder(self.source, self.btn_install)
        self.setTabOrder(self.btn_install, self.pyfile)
        self.setTabOrder(self.pyfile, self.btn_check)

    # -- state --------------------------------------------------------------
    def _sync_mode(self, *_):
        custom = self.rb_custom.isChecked()
        for card, selected in ((self._card_managed, not custom), (self._card_custom, custom)):
            card.setProperty("selected", selected)
            _repolish(card)
        self.managed_panel.setVisible(not custom)
        self.custom_panel.setVisible(custom)
        self._set_status("idle", "Not checked yet — run a check to confirm LCZ4py can be imported.")

    def _set_status(self, state, text):
        self.status.setText(text)
        for widget in (self.status, self.statusDot):
            widget.setProperty("state", state)
            _repolish(widget)

    # -- actions ------------------------------------------------------------
    def _save(self):
        env.put("mode", "custom" if self.rb_custom.isChecked() else "managed")
        env.put("python", self.pyfile.filePath())
        env.put("source", self.source.text().strip() or env.DEFAULT_SOURCE)
        env.invalidate()

    def apply(self):
        self._save()

    def _install(self):
        self._save()
        self._set_status("busy", "Installing LCZ4py… progress is shown in the task manager; details in Log Messages › LCZ4QGIS.")
        self.btn_install.setEnabled(False)

        def done(ok, err):
            self.btn_install.setEnabled(True)
            if ok:
                self.rb_managed.setChecked(True)
                self._check()
            else:
                self._set_status("error", "Installation failed — " + (err or "see Log Messages › LCZ4QGIS."))

        self._install_task = env.InstallTask(self.source.text(), done)  # keep a reference: tasks die with their owner
        QgsApplication.taskManager().addTask(self._install_task)

    def _check(self):
        self._save()
        py = env.resolve_python()
        if not py:
            self._set_status("error", "Not ready — no Python configured. Install the managed environment or choose an existing interpreter.")
            return
        self.btn_check.setEnabled(False)
        self._set_status("busy", "Checking the selected Python…")
        task = QgsTask.fromFunction("Check LCZ4py", lambda t: env.check(py), on_finished=self._checked)
        self._task = task  # keep a reference
        QgsApplication.taskManager().addTask(task)

    def _checked(self, exception, value=None):
        self.btn_check.setEnabled(True)
        ok, msg = value if value else (False, str(exception))
        if ok:
            self._set_status("ok", "Ready — " + msg.replace(" / ", " · "))
        else:
            self._set_status("error", "Not ready — " + (msg or "LCZ4py could not be imported."))


class LCZOptionsFactory(QgsOptionsWidgetFactory):
    def __init__(self):
        super().__init__("LCZ4QGIS", ICON())

    def createWidget(self, parent):
        return LCZOptionsWidget(parent)
