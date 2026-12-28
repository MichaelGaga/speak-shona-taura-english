"""Icons, the flags and the hero picture, all drawn here so no picture files are needed."""
from __future__ import annotations

from PySide6.QtCore import QByteArray, QPointF, QRectF, Qt
from PySide6.QtGui import QColor, QFont, QIcon, QPainter, QPainterPath, QPen, QPixmap
from PySide6.QtSvg import QSvgRenderer

# Line icons on a 24 x 24 grid (stroke 2, round ends), in the style of the prototype's icons.
ICONS = {
    "learn": "M3 5h6a3 3 0 0 1 3 3v12a2 2 0 0 0-2-2H3z M21 5h-6a3 3 0 0 0-3 3v12a2 2 0 0 1 2-2h7z",
    "practice": "M20 11a8 8 0 0 0-14.5-4.5L4 8 M4 4v4h4 M4 13a8 8 0 0 0 14.5 4.5L20 16 M20 20v-4h-4",
    "words": "M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z M9 7h6 M9 11h6",
    "talk": "M4 5h11v8H8l-4 3z M15 9h5v8l-3-2h-6v-2",
    "sound": "M4 10v4 M8 7v10 M12 4v16 M16 7v10 M20 10v4",
    "book": "M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2z M9 7h6 M9 11h6",
    "blocks": "M4 4h7v7H4z M13 4h7v7h-7z M4 13h7v7H4z M13 13h7v7h-7z",
    "clock": "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z M12 7v5l3 3",
    "chat": "M4 5h11v8H8l-4 3z M15 9h5v8l-3-2h-6v-2",
    "people": "M9 11a3.5 3.5 0 1 0 0-7a3.5 3.5 0 1 0 0 7z M3 20a6 6 0 0 1 12 0 M16 4a3.5 3.5 0 0 1 0 7 M18 14a6 6 0 0 1 3 6",
    "play": "M8 5l11 7-11 7z",
    "speaker": "M4 9h4l5-4v14l-5-4H4z M16 9a4 4 0 0 1 0 6 M19 6a8 8 0 0 1 0 12",
    "mic": "M12 3a3 3 0 0 1 3 3v6a3 3 0 0 1-6 0V6a3 3 0 0 1 3-3z M5 11a7 7 0 0 0 14 0 M12 18v3",
    "stop": "M7 7h10v10H7z",
    "bookmark": "M7 4h10v17l-5-4-5 4z",
    "cards": "M8 4h12v13H8z M4 8v12h12",
    "phone": "M8 2h8a2 2 0 0 1 2 2v16a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2V4a2 2 0 0 1 2-2z M11 18h2",
    "pencil": "M4 20h4L19 9l-4-4L4 16z M14 6l4 4",
    "check": "M5 12l5 5L20 7",
    "x": "M6 6l12 12 M18 6L6 18",
    "right": "M9 6l6 6-6 6",
    "down": "M6 9l6 6 6-6",
    "up": "M6 15l6-6 6 6",
    "search": "M11 4a7 7 0 1 0 0 14a7 7 0 1 0 0-14z M20 20l-4-4",
    "target": "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8z",
    "ear": "M7 9a5 5 0 0 1 10 0c0 3-3 4-3 7a3 3 0 0 1-5 2 M10 9a2 2 0 0 1 4 0",
    "sun": "M12 8a4 4 0 1 0 0 8a4 4 0 1 0 0-8z M12 2v2 M12 20v2 M4 12H2 M22 12h-2 M5 5l1.5 1.5 M17.5 17.5L19 19 M5 19l1.5-1.5 M17.5 6.5L19 5",
    "swap": "M7 7h13 M16 3l4 4-4 4 M17 17H4 M8 13l-4 4 4 4",
    "help": "M12 3a9 9 0 1 0 0 18a9 9 0 1 0 0-18z M9.5 9.5a2.5 2.5 0 1 1 3.5 2.3c-.6.3-1 .9-1 1.6v.6 M12 17.5v.01",
}


def icon_pixmap(name: str, color: str, size: int = 22, fill: bool = False) -> QPixmap:
    path = ICONS[name]
    fill_attr = f'fill="{color}"' if fill else 'fill="none"'
    svg = (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 24 24"><path d="{path}" {fill_attr} '
           f'stroke="{color}" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>')
    ratio = 2
    pm = QPixmap(size * ratio, size * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    QSvgRenderer(QByteArray(svg.encode())).render(p)
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


def icon(name: str, color: str, size: int = 22, fill: bool = False) -> QIcon:
    return QIcon(icon_pixmap(name, color, size, fill))


def flame_pixmap(size: int = 22, lit: bool = True) -> QPixmap:
    ratio = 2
    pm = QPixmap(size * ratio, size * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size * ratio / 24, size * ratio / 24)
    outer = QPainterPath()
    outer.moveTo(12, 2)
    outer.cubicTo(14, 7, 20, 9, 19, 15)
    outer.cubicTo(18.5, 19.5, 15, 22, 12, 22)
    outer.cubicTo(8, 22, 5, 19, 5, 15)
    outer.cubicTo(5, 11, 8, 10, 9, 7)
    outer.cubicTo(10.5, 9, 11, 10, 11.5, 11)
    outer.cubicTo(12.5, 8, 12.5, 5, 12, 2)
    p.fillPath(outer, QColor("#f5762a" if lit else "#c7cfdf"))
    inner = QPainterPath()
    inner.moveTo(12, 12)
    inner.cubicTo(14, 15, 16, 16, 15.5, 18.5)
    inner.cubicTo(15, 20.5, 13.5, 21, 12, 21)
    inner.cubicTo(10, 21, 8.5, 20, 8.5, 18)
    inner.cubicTo(8.5, 16, 11, 15, 12, 12)
    p.fillPath(inner, QColor("#fbc531" if lit else "#e3e8f2"))
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


def flag_pixmap(lang: str, w: int = 30, h: int = 20) -> QPixmap:
    """Small flag: Zimbabwe for Shona, the British flag (Union Flag) for English."""
    ratio = 2
    pm = QPixmap(w * ratio, h * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(ratio, ratio)
    clip = QPainterPath()
    clip.addRoundedRect(QRectF(0, 0, w, h), 3, 3)
    p.setClipPath(clip)
    if lang == "sn":
        stripes = ["#319208", "#ffd200", "#de2010", "#000000", "#de2010", "#ffd200", "#319208"]
        sh = h / 7
        for i, c in enumerate(stripes):
            p.fillRect(QRectF(0, i * sh, w, sh + 0.5), QColor(c))
        tri = QPainterPath()
        tri.moveTo(0, 0)
        tri.lineTo(w * 0.45, h / 2)
        tri.lineTo(0, h)
        tri.closeSubpath()
        p.fillPath(tri, QColor("white"))
        p.setPen(QPen(QColor("black"), 0.8))
        p.drawPath(tri)
        p.setPen(Qt.NoPen)
        p.setBrush(QColor("#de2010"))
        star = QPainterPath()
        cx, cy, r = w * 0.15, h / 2, h * 0.17
        import math
        for k in range(10):
            ang = -math.pi / 2 + k * math.pi / 5
            rr = r if k % 2 == 0 else r * 0.45
            pt = QPointF(cx + rr * math.cos(ang), cy + rr * math.sin(ang))
            star.moveTo(pt) if k == 0 else star.lineTo(pt)
        star.closeSubpath()
        p.drawPath(star)
    else:
        _union_flag(p, w, h)
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


def _union_flag(p: QPainter, w: float, h: float) -> None:
    """The Union Flag, drawn on its 60 x 30 grid and stretched to w x h."""
    p.save()
    p.scale(w / 60, h / 30)
    p.fillRect(QRectF(0, 0, 60, 30), QColor("#012169"))
    white, red = QColor("white"), QColor("#c8102e")
    p.setPen(QPen(white, 6))
    p.drawLine(QPointF(0, 0), QPointF(60, 30))
    p.drawLine(QPointF(60, 0), QPointF(0, 30))
    # thin red diagonals, offset the standard way (counter-clockwise)
    clip = QPainterPath()
    clip.addRect(QRectF(0, 0, 60, 30))
    p.setClipPath(clip)
    p.setPen(QPen(red, 2))
    p.drawLine(QPointF(0, -1), QPointF(30, 14))
    p.drawLine(QPointF(30, 16), QPointF(60, 31))
    p.drawLine(QPointF(60, -1), QPointF(31, 14.5))
    p.drawLine(QPointF(0, 31), QPointF(29, 15.5))
    p.setPen(Qt.NoPen)
    p.fillRect(QRectF(25, 0, 10, 30), white)
    p.fillRect(QRectF(0, 10, 60, 10), white)
    p.fillRect(QRectF(27, 0, 6, 30), red)
    p.fillRect(QRectF(0, 12, 60, 6), red)
    p.restore()


def logo_pixmap(size: int = 40) -> QPixmap:
    """Blue speech bubble with sound bars, like the prototype's logo."""
    ratio = 2
    pm = QPixmap(size * ratio, size * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.scale(size * ratio / 40, size * ratio / 40)
    bubble = QPainterPath()
    bubble.addEllipse(QRectF(2, 2, 34, 34))
    tail = QPainterPath()
    tail.moveTo(6, 26)
    tail.lineTo(3, 38)
    tail.lineTo(15, 33)
    p.fillPath(bubble.united(tail), QColor("#2352e8"))
    p.setPen(QPen(QColor("white"), 2.6, Qt.SolidLine, Qt.RoundCap))
    for x, hh in ((11, 5), (15.5, 10), (20, 14), (24.5, 10), (29, 5)):
        p.drawLine(QPointF(x, 19 - hh / 2), QPointF(x, 19 + hh / 2))
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


HERO_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 640 286">
<rect width="640" height="286" fill="#d6e9fc"/>
<circle cx="330" cy="150" r="62" fill="#fcd25a"/>
<path d="M210 70c8-14 30-14 36 0c14-2 20 10 12 18h-56c-8-6-4-18 8-18z" fill="#ffffff" opacity=".9"/>
<path d="M540 50c8-14 30-14 36 0c14-2 20 10 12 18h-56c-8-6-4-18 8-18z" fill="#ffffff" opacity=".9"/>
<path d="M120 90q8-6 16 0q8-6 16 0" fill="none" stroke="#3a5a86" stroke-width="3" stroke-linecap="round"/>
<path d="M0 200q120-60 260-20t250-10t130 10V286H0z" fill="#8cc56a"/>
<path d="M0 230q160-50 320-10t320-20V286H0z" fill="#5fa548"/>
<path d="M180 286q40-70 140-100q-60 40-70 100z" fill="#f0d184"/>
<rect x="250" y="168" width="42" height="26" fill="#d98c4a"/><path d="M244 170l27-24 27 24z" fill="#b86a32"/>
<rect x="300" y="174" width="30" height="20" fill="#d98c4a"/><path d="M295 176l20-18 20 18z" fill="#b86a32"/>
<rect x="132" y="150" width="6" height="58" fill="#6b4a2b"/><ellipse cx="135" cy="146" rx="44" ry="12" fill="#3f8a4a"/>
<rect x="568" y="120" width="7" height="90" fill="#6b4a2b"/><ellipse cx="571" cy="116" rx="52" ry="14" fill="#3f8a4a"/>
<path d="M420 286q10-60 70-70h70q40 10 50 70z" fill="#7e8aa3"/>
<path d="M440 236q30-24 80-20" fill="none" stroke="#97a3ba" stroke-width="6" stroke-linecap="round"/>
</svg>"""


BIRD_SVG = """<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 300 300">
<defs>
 <radialGradient id="body" cx="42%" cy="35%" r="70%"><stop offset="0" stop-color="#5b97ff"/><stop offset="0.6" stop-color="#2f6ff0"/><stop offset="1" stop-color="#1d4fc4"/></radialGradient>
 <radialGradient id="belly" cx="50%" cy="35%" r="70%"><stop offset="0" stop-color="#ffffff"/><stop offset="1" stop-color="#dbe9ff"/></radialGradient>
 <linearGradient id="wing" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#3d7cf5"/><stop offset="1" stop-color="#1a45b3"/></linearGradient>
 <radialGradient id="shadow" cx="50%" cy="50%" r="50%"><stop offset="0" stop-color="#0f1e3d" stop-opacity=".28"/><stop offset="1" stop-color="#0f1e3d" stop-opacity="0"/></radialGradient>
 <linearGradient id="beak" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="#ffc04d"/><stop offset="1" stop-color="#f08a1c"/></linearGradient>
</defs>
<ellipse cx="150" cy="276" rx="88" ry="14" fill="url(#shadow)"/>
<!-- crest -->
<path d="M132 62 C120 30 138 14 150 34 C156 10 182 14 172 50 C186 36 204 46 186 66 Z" fill="#2f6ff0"/>
<!-- tail -->
<path d="M222 196 C262 196 284 214 290 236 C262 236 238 228 214 216 Z" fill="url(#wing)"/>
<!-- body -->
<ellipse cx="150" cy="160" rx="96" ry="104" fill="url(#body)"/>
<ellipse cx="150" cy="188" rx="64" ry="70" fill="url(#belly)"/>
<!-- left wing tucked, right wing waving -->
<path d="M62 150 C40 170 42 212 70 228 C78 206 80 182 76 158 Z" fill="url(#wing)"/>
<g transform="translate(-22 6) rotate(-24 236 150)">
 <path d="M232 150 C270 128 300 132 304 150 C292 156 286 168 276 172 C270 182 256 186 238 180 Z" fill="url(#wing)"/>
 <path d="M268 146 l18 -4 M262 158 l20 0 M256 170 l16 2" stroke="#173f9e" stroke-width="3" stroke-linecap="round"/>
</g>
<!-- eyes -->
<ellipse cx="120" cy="118" rx="25" ry="28" fill="#ffffff"/>
<ellipse cx="180" cy="118" rx="25" ry="28" fill="#ffffff"/>
<ellipse cx="124" cy="123" rx="15" ry="18" fill="#14223f"/>
<ellipse cx="176" cy="123" rx="15" ry="18" fill="#14223f"/>
<circle cx="129" cy="115" r="6" fill="#ffffff"/><circle cx="181" cy="115" r="6" fill="#ffffff"/>
<circle cx="120" cy="131" r="2.5" fill="#ffffff" opacity=".8"/><circle cx="172" cy="131" r="2.5" fill="#ffffff" opacity=".8"/>
<!-- brows -->
<path d="M100 88 q20 -12 38 -2 M162 86 q18 -10 38 2" stroke="#173f9e" stroke-width="5" fill="none" stroke-linecap="round"/>
<!-- cheeks -->
<ellipse cx="96" cy="150" rx="13" ry="8" fill="#ff9db0" opacity=".75"/>
<ellipse cx="204" cy="150" rx="13" ry="8" fill="#ff9db0" opacity=".75"/>
<!-- beak, open in a smile -->
<path d="M134 142 Q150 134 166 142 Q158 156 150 158 Q142 156 134 142 Z" fill="url(#beak)"/>
<path d="M138 148 Q150 162 162 148 Q156 168 150 168 Q144 168 138 148 Z" fill="#e0701a"/>
<!-- scarf in Zimbabwe colours -->
<path d="M74 170 Q150 206 226 170 L230 192 Q150 232 70 192 Z" fill="#319208"/>
<path d="M72 178 Q150 216 228 178" stroke="#ffd200" stroke-width="6" fill="none"/>
<path d="M71 185 Q150 224 229 185" stroke="#de2010" stroke-width="4" fill="none"/>
<path d="M182 200 Q196 230 188 258 L208 252 Q212 226 200 196 Z" fill="#319208"/>
<path d="M190 206 Q200 230 196 252" stroke="#ffd200" stroke-width="4" fill="none"/>
<!-- feet -->
<path d="M126 262 v14 M114 278 h24 M174 262 v14 M162 278 h24" stroke="#f6a623" stroke-width="7" stroke-linecap="round"/>
</svg>"""


def bird_pixmap(size: int) -> QPixmap:
    """The Taura bird on its own, size x size."""
    ratio = 2
    pm = QPixmap(size * ratio, size * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    QSvgRenderer(QByteArray(BIRD_SVG.encode())).render(p, QRectF(0, 0, size * ratio, size * ratio))
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


def hero_pixmap(w: int, h: int, bubble: str) -> QPixmap:
    ratio = 2
    pm = QPixmap(w * ratio, h * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    QSvgRenderer(QByteArray(HERO_SVG.encode())).render(p, QRectF(0, 0, w * ratio, h * ratio))
    bs = h * ratio * 0.86
    QSvgRenderer(QByteArray(BIRD_SVG.encode())).render(p, QRectF(w * ratio * 0.64, h * ratio - bs - h * ratio * 0.02, bs, bs))
    p.scale(ratio, ratio)
    # speech bubble above the bird
    sx, sy = w / 640, h / 286
    bx, by, bw, bh = 300 * sx, 18 * sy, 150 * sx, 52 * sy
    path = QPainterPath()
    path.addRoundedRect(QRectF(bx, by, bw, bh), 12, 12)
    tail = QPainterPath()
    tail.moveTo(bx + bw * 0.72, by + bh - 2)
    tail.lineTo(bx + bw * 0.98, by + bh + 16 * sy)
    tail.lineTo(bx + bw * 0.86, by + bh - 2)
    p.fillPath(path.united(tail), QColor("white"))
    colors = ["#2352e8", "#e8522a", "#2a9d62", "#8b4ce0", "#e0a21a"]
    f = QFont("Inter")
    f.setBold(True)
    f.setPixelSize(max(12, int(26 * sy)))
    p.setFont(f)
    fm = p.fontMetrics()
    total = sum(fm.horizontalAdvance(ch) for ch in bubble)
    x = bx + (bw - total) / 2
    for i, ch in enumerate(bubble):
        p.setPen(QColor(colors[i % len(colors)]))
        p.drawText(QPointF(x, by + bh / 2 + fm.ascent() / 2 - 2), ch)
        x += fm.horizontalAdvance(ch)
    p.end()
    pm.setDevicePixelRatio(ratio)
    return pm


def app_icon_pixmap(size: int = 256) -> QPixmap:
    pm = QPixmap(size, size)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    rr = QPainterPath()
    rr.addRoundedRect(QRectF(0, 0, size, size), size * 0.22, size * 0.22)
    p.fillPath(rr, QColor("#2352e8"))
    s = size / 40
    p.scale(s, s)
    bubble = QPainterPath()
    bubble.addEllipse(QRectF(7, 6, 26, 26))
    tail = QPainterPath()
    tail.moveTo(10, 26)
    tail.lineTo(7, 35)
    tail.lineTo(17, 30)
    p.fillPath(bubble.united(tail), QColor("white"))
    p.setPen(QPen(QColor("#2352e8"), 2.4, Qt.SolidLine, Qt.RoundCap))
    for x, hh in ((13, 4), (16.5, 8), (20, 12), (23.5, 8), (27, 4)):
        p.drawLine(QPointF(x, 19 - hh / 2), QPointF(x, 19 + hh / 2))
    p.end()
    return pm
