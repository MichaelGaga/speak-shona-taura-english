"""Small building blocks shared by the pages."""
from __future__ import annotations

from PySide6.QtCore import QSize, Qt, Signal
from PySide6.QtGui import QColor, QPainter, QPen
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QPushButton, QScrollArea, QSizePolicy,
                               QVBoxLayout, QWidget)

from . import art, theme


def label(text: str = "", name: str | None = None, wrap: bool = False) -> QLabel:
    lb = QLabel(text)
    if name:
        lb.setObjectName(name)
    if wrap:
        lb.setWordWrap(True)
    return lb


def button(text: str, name: str | None = None, icon: str | None = None, color: str = theme.BLUE_DARK,
           cb=None) -> QPushButton:
    b = QPushButton(text)
    if name:
        b.setObjectName(name)
    if icon:
        b.setIcon(art.icon(icon, color, 18))
        b.setIconSize(QSize(18, 18))
    b.setCursor(Qt.PointingHandCursor)
    if cb:
        b.clicked.connect(cb)
    return b


def card(name: str = "card") -> tuple[QFrame, QVBoxLayout]:
    f = QFrame()
    f.setObjectName(name)
    lay = QVBoxLayout(f)
    lay.setContentsMargins(24, 22, 24, 22)
    lay.setSpacing(10)
    return f, lay


PART_COLOURS = {"old": ("#fdeee2", "#c25a12"), "new": (theme.GREEN_SOFT, theme.GREEN), "stem": ("#eef1f6", theme.NAVY)}


def parts_row(parts, side: str = "new", px: int = 30) -> QHBoxLayout:
    """A word split into coloured chips. Parts starting with * are the ones that change (side: old or new)."""
    row = QHBoxLayout()
    row.setSpacing(6)
    row.setContentsMargins(0, 0, 0, 0)
    for p in parts:
        hot = p.startswith("*")
        text = p.lstrip("*").strip()
        if not text:
            continue
        bg, fg = PART_COLOURS[side if hot else "stem"]
        lb = QLabel(text)
        lb.setObjectName("part")
        lb.setSizePolicy(QSizePolicy.Fixed, QSizePolicy.Fixed)
        pad = max(6, px // 3)
        lb.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: {max(8, px // 3)}px; font-weight: 700;"
                         f" font-size: {px}px; padding: {pad // 2}px {pad + 4}px;")
        row.addWidget(lb)
    return row


def rule() -> QFrame:
    r = QFrame()
    r.setObjectName("rule")
    return r


def icon_tile(name: str, size: int = 52) -> QLabel:
    bg, fg = theme.TINTS.get(name, theme.TINTS["sound"])
    lb = QLabel()
    lb.setFixedSize(size, size)
    lb.setAlignment(Qt.AlignCenter)
    lb.setStyleSheet(f"background: {bg}; border-radius: 14px;")
    lb.setPixmap(art.icon_pixmap(name, fg, int(size * 0.5)))
    return lb


def scroll_page(inner: QWidget) -> QScrollArea:
    sc = QScrollArea()
    sc.setWidgetResizable(True)
    sc.setFrameShape(QFrame.NoFrame)
    sc.setWidget(inner)
    sc.setHorizontalScrollBarPolicy(Qt.ScrollBarAlwaysOff)
    return sc


def page(max_width: int = 1180) -> tuple[QWidget, QVBoxLayout, QScrollArea]:
    """A scrolling page with a centred column, like the prototype's layout."""
    outer = QWidget()
    outer.setObjectName("page")
    h = QHBoxLayout(outer)
    h.setContentsMargins(32, 28, 32, 36)
    col = QWidget()
    col.setMaximumWidth(max_width)
    col.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Preferred)
    v = QVBoxLayout(col)
    v.setContentsMargins(0, 0, 0, 0)
    v.setSpacing(18)
    h.addStretch(1)
    h.addWidget(col, 100)
    h.addStretch(1)
    return col, v, scroll_page(outer)


class StepDot(QWidget):
    """The round marker at the start of a lesson row: number, play (current) or tick (done)."""

    def __init__(self, n: int, state: str):
        super().__init__()
        self.n, self.state = n, state
        self.setFixedSize(30, 30)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = self.rect().adjusted(2, 2, -2, -2)
        if self.state == "done":
            p.setBrush(QColor(theme.GREEN))
            p.setPen(Qt.NoPen)
            p.drawEllipse(r)
            p.drawPixmap(r.adjusted(4, 4, -4, -4), art.icon_pixmap("check", "white", 18))
        elif self.state == "current":
            p.setBrush(QColor(theme.BLUE))
            p.setPen(Qt.NoPen)
            p.drawEllipse(r)
            p.drawPixmap(r.adjusted(6, 6, -4, -6), art.icon_pixmap("play", "white", 14, fill=True))
        else:
            p.setBrush(QColor("white"))
            p.setPen(QPen(QColor(theme.BORDER), 2))
            p.drawEllipse(r)
            p.setPen(QColor(theme.MUTED))
            p.drawText(r, Qt.AlignCenter, str(self.n))
        p.end()


class WeekDots(QWidget):
    def __init__(self, week, small: bool = False):
        super().__init__()
        g = QGridLayout(self)
        g.setContentsMargins(0, 0, 0, 0)
        g.setHorizontalSpacing(4 if small else 6)
        g.setVerticalSpacing(2)
        size = 24 if small else 36
        for i, (day, done, today) in enumerate(week):
            d = label(day, "small")
            d.setAlignment(Qt.AlignCenter)
            if today:
                d.setStyleSheet(f"color: {theme.BLUE}; font-weight: 700;")
            dot = QLabel()
            dot.setFixedSize(size, size)
            r = size // 2
            if done:
                dot.setStyleSheet(f"background: {theme.BLUE}; border-radius: {r}px;")
                dot.setPixmap(art.icon_pixmap("check", "white", int(size * 0.55)))
                dot.setAlignment(Qt.AlignCenter)
            elif today:
                dot.setStyleSheet(f"background: {theme.CARD}; border: 2px solid {theme.BLUE}; border-radius: {r}px;")
            else:
                dot.setStyleSheet(f"background: {theme.BORDER if small else theme.BG}; border-radius: {r}px;")
            if small:
                d.setStyleSheet(d.styleSheet() + "font-size: 11px;")
            g.addWidget(d, 0, i, Qt.AlignCenter)
            g.addWidget(dot, 1, i, Qt.AlignCenter)


class ClickFrame(QFrame):
    clicked = Signal()

    def __init__(self, name: str = "card"):
        super().__init__()
        self.setObjectName(name)
        self.setCursor(Qt.PointingHandCursor)
        self.setFocusPolicy(Qt.StrongFocus)

    def mouseReleaseEvent(self, e):
        if e.button() == Qt.LeftButton and self.rect().contains(e.position().toPoint()):
            self.clicked.emit()
        super().mouseReleaseEvent(e)

    def keyPressEvent(self, e):
        if e.key() in (Qt.Key_Return, Qt.Key_Enter, Qt.Key_Space):
            self.clicked.emit()
        else:
            super().keyPressEvent(e)
