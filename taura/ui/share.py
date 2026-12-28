"""The Phone link window: a QR code and the link that open Taura on a phone on the same Wi-Fi."""
from __future__ import annotations

from PySide6.QtCore import QBuffer, QIODevice, QRectF, Qt, QTimer
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPixmap
from PySide6.QtWidgets import QDialog, QHBoxLayout, QLabel, QVBoxLayout

from . import art, theme
from .widgets import button, label


def _png(pm: QPixmap) -> bytes:
    buf = QBuffer()
    buf.open(QIODevice.WriteOnly)
    pm.toImage().save(buf, "PNG")
    return bytes(buf.data())


def images_for_web() -> dict[str, bytes]:
    """Pictures for the phone page, drawn once here (they need the app's painter)."""
    imgs = {"bird.svg": art.BIRD_SVG.encode("utf-8"), "logo.png": _png(art.logo_pixmap(96)),
            "flame-on.png": _png(art.flame_pixmap(36, True)), "flame-off.png": _png(art.flame_pixmap(36, False))}
    for lang in ("sn", "en"):
        imgs[f"flag-{lang}.png"] = _png(art.flag_pixmap(lang, 120, 80))
    return imgs


def qr_pixmap(text: str, size: int = 280) -> QPixmap:
    import qrcode
    qr = qrcode.QRCode(border=2, error_correction=qrcode.constants.ERROR_CORRECT_M)
    qr.add_data(text)
    qr.make(fit=True)
    m = qr.get_matrix()
    n = len(m)
    pm = QPixmap(size, size)
    pm.fill(QColor("white"))
    p = QPainter(pm)
    cell = size / n
    p.setPen(Qt.NoPen)
    p.setBrush(QColor(theme.NAVY))
    for y, row in enumerate(m):
        for x, on in enumerate(row):
            if on:
                p.drawRect(QRectF(x * cell, y * cell, cell + 0.4, cell + 0.4))
    p.end()
    return pm


class PhoneDialog(QDialog):
    def __init__(self, win):
        super().__init__(win)
        s = win.s
        server = win.phone
        self.setWindowTitle(s["phone_title"])
        self.setStyleSheet(f"QDialog {{ background: {theme.CARD}; }}")
        self.setMinimumWidth(460)
        v = QVBoxLayout(self)
        v.setContentsMargins(32, 28, 32, 26)
        v.setSpacing(12)
        v.addWidget(label(s["phone_title"], "h2"))
        if server is None or not server.running:
            err = server.error if server else ""
            v.addWidget(label(s["phone_off"].format(e=err or "-"), "muted", wrap=True))
            self.url = ""
        else:
            self.url = server.url
            v.addWidget(label(s["phone_sub"], "muted", wrap=True))
            qr = QLabel()
            qr.setPixmap(qr_pixmap(self.url, 280))
            qr.setAlignment(Qt.AlignCenter)
            qr.setStyleSheet(f"border: 1px solid {theme.BORDER}; border-radius: 14px; padding: 12px; background: white;")
            v.addWidget(qr, 0, Qt.AlignHCenter)
            link = label(self.url, "wordtitle")
            link.setAlignment(Qt.AlignCenter)
            link.setTextInteractionFlags(Qt.TextSelectableByMouse)
            v.addWidget(link)
            self.link = link
            v.addWidget(label(s["phone_note"], "small", wrap=True))
        row = QHBoxLayout()
        row.addStretch(1)
        if self.url:
            self.copy_btn = button(s["copy_link"], icon="check", cb=self.copy)
            row.addWidget(self.copy_btn)
        row.addWidget(button(s["close"], "primary", cb=self.accept))
        v.addLayout(row)

    def copy(self):
        QGuiApplication.clipboard().setText(self.url)
        old = self.copy_btn.text()
        self.copy_btn.setText(self.parent().s["copied"])
        QTimer.singleShot(1500, lambda: self.copy_btn.setText(old))

