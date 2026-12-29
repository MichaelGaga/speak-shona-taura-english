"""Main window: top bar, Today, the four skill tabs, the Word bank, the lesson player and the pop-up guide."""
from __future__ import annotations

import random

from PySide6.QtCore import QEvent, QPoint, QRect, QSize, Qt
from PySide6.QtGui import QColor, QPainter, QPainterPath
from PySide6.QtWidgets import (QButtonGroup, QFrame, QHBoxLayout, QLabel, QMainWindow, QPushButton, QStackedWidget,
                               QVBoxLayout, QWidget)

from .. import __version__, adaptive, content, lessons
from ..progress import Progress
from ..speech import Recorder, Voice
from . import art, theme
from .update_bar import WORDS, UpdateBar
from .flash import FlashPage
from .pages import PickerPage, SkillPage, TodayPage, WordsPage
from .player import Player
from .widgets import button, label

TABS = ("today", "sounds", "vocab", "grammar", "speaking", "flash", "wordbank")
TAB_ICONS = {"today": "sun", "sounds": "sound", "vocab": "book", "grammar": "blocks", "speaking": "chat",
             "flash": "cards", "wordbank": "words"}


class MainWindow(QMainWindow):
    def __init__(self, progress: Progress | None = None):
        super().__init__()
        self.progress = progress or Progress()
        self.voice = Voice(self)
        self.recorder = Recorder(self)
        self.setWindowTitle("Taura")
        self.setWindowIcon(_app_icon())
        self.resize(1320, 900)
        self.setMinimumSize(1100, 720)
        whole = QWidget()
        col = QVBoxLayout(whole)
        col.setContentsMargins(0, 0, 0, 0)
        col.setSpacing(0)
        self.guide = None
        self.shell = None
        self.update_bar = UpdateBar(self, words=self.update_words)
        self.phone = None
        self.quitting = False
        self.start_phone_link()
        self.root = QStackedWidget()
        col.addWidget(self.update_bar)
        col.addWidget(self.root, 1)
        col.addWidget(self._footer())
        self.setCentralWidget(whole)
        self.setup_tray()
        if self.progress.direction in content.DIRECTIONS:
            self.build(self.progress.direction)
        else:
            self.show_picker()

    # -- updates ------------------------------------------------------------------------------
    def update_words(self) -> dict:
        """The update bar's words, in the language the menus are in."""
        d = self.progress.direction
        return content.UPDATE_SN if d in content.DIRECTIONS and content.DIRECTIONS[d]["ui"] == "sn" else WORDS

    def _footer(self) -> QWidget:
        bar = QFrame()
        bar.setObjectName("footer")
        h = QHBoxLayout(bar)
        h.setContentsMargins(40, 0, 32, 0)
        h.addWidget(label(f"Taura {__version__}", "small"))
        h.addStretch(1)
        self.phone_btn = button("", "plain", icon="phone", cb=self.show_phone_link)
        h.addWidget(self.phone_btn)
        h.addSpacing(18)
        self.update_btn = button("", "plain", cb=lambda: self.update_bar.check())
        h.addWidget(self.update_btn)
        self._name_update_btn()
        bar.setFixedHeight(40)
        return bar

    def _name_update_btn(self):
        self.update_btn.setText(self.update_words().get("check", "Check for updates"))
        d = self.progress.direction
        s = content.strings(d) if d in content.DIRECTIONS else content.STRINGS["en"]
        link = self.phone.url if self.phone and self.phone.running else ""
        self.phone_btn.setText(f"{s['phone_link']}: {link}" if link else s["phone_link"])

    # -- phone link ---------------------------------------------------------------------------
    def start_phone_link(self):
        from ..webserver import PhoneServer
        from .share import images_for_web
        try:
            self.phone = PhoneServer(self.progress, images_for_web())
            self.phone.start()
        except Exception as e:  # noqa: BLE001 - the app still works without it
            self.phone = None
            self._phone_error = str(e)

    def show_phone_link(self):
        from .share import PhoneDialog
        if not hasattr(self, "s"):
            self.s = content.STRINGS["en"]
        self.phone_dialog = PhoneDialog(self)
        self.phone_dialog.show()
        return self.phone_dialog

    # -- close to tray: the X hides Taura so the phone link keeps working ------------------------
    def tray_words(self) -> dict:
        d = self.progress.direction
        return content.strings(d) if d in content.DIRECTIONS else content.STRINGS["en"]

    def setup_tray(self):
        from PySide6.QtGui import QAction
        from PySide6.QtWidgets import QApplication, QMenu, QSystemTrayIcon
        self.tray = None
        if not QSystemTrayIcon.isSystemTrayAvailable():
            return
        s = self.tray_words()
        tray = QSystemTrayIcon(_app_icon(), self)
        tray.setToolTip("Taura")
        menu = QMenu(self)
        self.tray_open = QAction(s["tray_open"], menu, triggered=self.bring_back)
        self.tray_phone = QAction(s["phone_link"], menu, triggered=lambda: (self.bring_back(), self.show_phone_link()))
        self.tray_toggle = QAction(s["tray_close_to"], menu, checkable=True)
        self.tray_toggle.setChecked(self.close_to_tray)
        self.tray_toggle.toggled.connect(self.set_close_to_tray)
        self.tray_quit = QAction(s["tray_quit"], menu, triggered=self.really_quit)
        for a in (self.tray_open, self.tray_phone):
            menu.addAction(a)
        menu.addSeparator()
        menu.addAction(self.tray_toggle)
        menu.addSeparator()
        menu.addAction(self.tray_quit)
        tray.setContextMenu(menu)
        tray.activated.connect(lambda why: self.bring_back() if why in (QSystemTrayIcon.Trigger,
                                                                         QSystemTrayIcon.DoubleClick) else None)
        tray.show()
        self.tray = tray
        self.tray_menu = menu
        QApplication.instance().setQuitOnLastWindowClosed(False)

    def name_tray(self):
        if getattr(self, "tray", None):
            s = self.tray_words()
            self.tray_open.setText(s["tray_open"])
            self.tray_phone.setText(s["phone_link"])
            self.tray_toggle.setText(s["tray_close_to"])
            self.tray_quit.setText(s["tray_quit"])

    @property
    def close_to_tray(self) -> bool:
        return bool(self.progress.data.get("close_to_tray", True))

    def set_close_to_tray(self, on: bool):
        self.progress.data["close_to_tray"] = bool(on)
        self.progress.save()

    def bring_back(self):
        self.showNormal()
        self.raise_()
        self.activateWindow()

    def really_quit(self):
        from PySide6.QtWidgets import QApplication
        self.quitting = True
        if self.close():
            QApplication.instance().quit()
        else:
            self.quitting = False

    def closeEvent(self, e):
        if not self.quitting and getattr(self, "tray", None) and self.close_to_tray:
            e.ignore()
            self.hide()
            if not self.progress.data.get("tray_told"):
                from PySide6.QtWidgets import QSystemTrayIcon
                self.tray.showMessage("Taura", self.tray_words()["tray_note"], QSystemTrayIcon.Information, 6000)
                self.progress.data["tray_told"] = True
                self.progress.save()
            return
        if self.phone:
            self.phone.stop()
        if getattr(self, "tray", None):
            self.tray.hide()
        super().closeEvent(e)

    # -- direction ----------------------------------------------------------------------------
    @property
    def ui_lang(self) -> str:
        return content.DIRECTIONS[self.direction]["ui"]

    def show_picker(self):
        self.close_guide()
        pk = PickerPage(self.progress.direction, self.voice)
        pk.picked.connect(self.on_pick)
        self.root.addWidget(pk)
        self.root.setCurrentWidget(pk)
        self.picker = pk

    def on_pick(self, d: str):
        self.progress.set_direction(d)
        self.build(d)
        if not self.progress.guide_seen(d):
            self.start_guide()

    def build(self, d: str):
        self.direction = d
        self.s = content.strings(d)
        self._name_update_btn()
        self.name_tray()
        while self.root.count():
            w = self.root.widget(0)
            self.root.removeWidget(w)
            w.hide()
            w.deleteLater()
        self.shell = QWidget()
        v = QVBoxLayout(self.shell)
        v.setContentsMargins(0, 0, 0, 0)
        v.setSpacing(0)
        v.addWidget(self._topbar())
        self.pages = QStackedWidget()
        v.addWidget(self.pages, 1)
        self.player = Player(self)
        self.player.closed.connect(lambda: self.show_tab(self.tab))
        self.player.finished.connect(self.on_finished)
        self.player.next_requested.connect(lambda _id: self.start_next())
        self.pages.addWidget(self.player)
        self.tab_pages = {}
        self.root.addWidget(self.shell)
        self.root.setCurrentWidget(self.shell)
        self.show_tab("today")

    def _topbar(self) -> QWidget:
        s, info = self.s, content.DIRECTIONS[self.direction]
        bar = QFrame()
        bar.setObjectName("topbar")
        h = QHBoxLayout(bar)
        h.setContentsMargins(40, 0, 32, 0)
        logo = QLabel()
        logo.setPixmap(art.logo_pixmap(38))
        h.addWidget(logo)
        h.addWidget(label("Taura", "brand"))
        h.addSpacing(12)
        h.addStretch(1)
        self.tab_btns = {}
        grp = QButtonGroup(self)
        for t in TABS:
            b = QPushButton(" " + s["words" if t == "wordbank" else t])
            b.setObjectName("tab")
            b.setCheckable(True)
            b.setCursor(Qt.PointingHandCursor)
            b.setIcon(art.icon(TAB_ICONS[t], theme.MUTED, 20))
            b.setIconSize(QSize(20, 20))
            b.clicked.connect(lambda _=False, t=t: self.show_tab(t))
            grp.addButton(b)
            h.addWidget(b)
            self.tab_btns[t] = b
        h.addStretch(1)
        db = QPushButton(f" {info['from_name']} → {info['to_name']}")
        db.setObjectName("direction")
        db.setCursor(Qt.PointingHandCursor)
        db.setToolTip(s["switch"])
        db.setIcon(_pair_icon(info["ui"], info["target"]))
        db.setIconSize(QSize(64, 22))
        db.setMinimumWidth(db.sizeHint().width())
        db.clicked.connect(self.show_picker)
        self.direction_btn = db
        h.addWidget(db)
        hb = QPushButton()
        hb.setObjectName("direction")
        hb.setToolTip(s["guide"])
        hb.setIcon(art.icon("help", theme.MUTED, 22))
        hb.setIconSize(QSize(22, 22))
        hb.setCursor(Qt.PointingHandCursor)
        hb.clicked.connect(self.start_guide)
        self.help_btn = hb
        h.addWidget(hb)
        sep = QFrame()
        sep.setFixedSize(1, 28)
        sep.setStyleSheet(f"background: {theme.BORDER};")
        h.addWidget(sep)
        self.flame = QLabel()
        h.addSpacing(6)
        h.addWidget(self.flame)
        self.streak_lbl = label(str(self.progress.streak()))
        self.streak_lbl.setStyleSheet(f"font-weight: 700; font-size: 18px; color: {theme.NAVY};")
        self.streak_lbl.setToolTip(s["this_week"])
        h.addWidget(self.streak_lbl)
        self._paint_streak()
        bar.setFixedHeight(80)
        return bar

    def _paint_streak(self):
        n = self.progress.streak()
        self.streak_lbl.setText(str(n))
        self.flame.setPixmap(art.flame_pixmap(24, n > 0))

    # -- tabs ---------------------------------------------------------------------------------
    def show_tab(self, t: str):
        self.recorder.reset()
        self.tab = t
        for k, b in self.tab_btns.items():
            b.setChecked(k == t)
            b.setIcon(art.icon(TAB_ICONS[k], theme.BLUE if k == t else theme.MUTED, 20))
        old = self.tab_pages.pop(t, None)
        if old is not None:
            self.pages.removeWidget(old)
            old.hide()
            old.deleteLater()
        if t == "today":
            pg = TodayPage(self)
        elif t == "wordbank":
            pg = WordsPage(self)
        elif t == "flash":
            pg = FlashPage(self)
        else:
            pg = SkillPage(self, t)
        self.tab_pages[t] = pg
        self.pages.addWidget(pg)
        self.pages.setCurrentWidget(pg)
        self._paint_streak()

    # -- lessons ------------------------------------------------------------------------------
    def open_item(self, item_id: str):
        lid, skill, i, lesson = content.find_lesson(self.direction, item_id)
        total = len(content.SKILLS[self.direction][skill])
        kicker = f"{self.s[skill]}  ·  {self.s['level_of'].format(n=i + 1, t=total)}"
        cards = lessons.cards_for(self.direction, lesson, random.Random())
        self.player.start(item_id, kicker, lesson["title"], cards, "auto")
        self.pages.setCurrentWidget(self.player)

    def start_next(self):
        """The Start button on Today: whatever the next step is."""
        nu = adaptive.next_up(self.direction, self.progress)
        if nu["kind"] == "lesson":
            self.open_item(nu["lid"])
        elif nu["kind"] == "review":
            self.open_practice("again")
        else:
            self.open_practice("mixed")

    def open_practice(self, kind: str):
        cards = lessons.practice_cards(self.direction, kind, self.progress, random.Random())
        if not cards:
            return
        title = {"ear": self.s["ear"], "mixed": self.s["mixed"], "saved": self.s["saved"],
                 "again": self.s["review_title"]}[kind]
        self.player.start(f"practice:{kind}", self.s["today"], title, cards, "auto")
        self.pages.setCurrentWidget(self.player)

    def open_flash_study(self):
        cards = lessons.flash_study_cards(self.direction, self.progress)
        if not cards:
            return
        self.player.start("flash:study", self.s["flash"], self.s["study_title"].format(n=len(cards)), cards, None)
        self.pages.setCurrentWidget(self.player)

    def open_flash_quiz(self):
        cards = lessons.flash_quiz_cards(self.direction, self.progress, random.Random())
        if not cards:
            return
        self.player.start("flash:quiz", self.s["flash"], self.s["quiz_title"], cards, None)
        self.pages.setCurrentWidget(self.player)

    def open_check(self, skill: str):
        cards = lessons.check_cards(self.direction, skill, random.Random())
        self.player.start(f"check:{skill}", self.s[skill], self.s["check_title"], cards, None)
        self.pages.setCurrentWidget(self.player)

    def on_finished(self, item_id: str, right: int, total: int):
        if item_id.startswith("practice") or item_id.startswith("flash"):
            self.progress.practised_today()
        elif item_id.startswith("check:"):
            skipped = 0
            for idx, c in enumerate(self.player.cards):
                if c.get("check") and self.player.answers.get(idx) == c["answer"]:
                    if not self.progress.is_done(c["lid"]):
                        self.progress.mark_tested(c["lid"])
                        skipped += 1
                else:
                    break           # stop at the first miss: everything after it is still to learn
            self.progress.practised_today()
            self.player.done_note = self.s["check_done"].format(n=skipped)
        else:
            self.progress.mark_done(item_id, right, total)
        self._paint_streak()

    # -- guide --------------------------------------------------------------------------------
    def guide_target(self, key: str) -> QWidget:
        if key.startswith("tab_"):
            return self.tab_btns[key[4:]]
        return self.direction_btn

    def start_guide(self):
        if self.shell is None or self.root.currentWidget() is not self.shell:
            return
        self.close_guide()
        self.show_tab(self.tab if self.pages.currentWidget() is not self.player else "today")
        self.guide = GuideOverlay(self, content.GUIDE[self.ui_lang])
        self.guide.show()

    def close_guide(self):
        if self.guide is not None:
            self.guide.hide()
            self.guide.deleteLater()
            self.guide = None
            if getattr(self, "direction", None):
                self.progress.set_guide_seen(self.direction)


class GuideOverlay(QWidget):
    """Dims the window, rings one control and explains it in a bubble. Back, Next and Skip."""

    def __init__(self, win: MainWindow, steps):
        super().__init__(win)
        self.win, self.steps, self.i = win, steps, 0
        self.setAttribute(Qt.WA_NoSystemBackground)
        self.bubble = QFrame(self)
        self.bubble.setObjectName("guide")
        self.bubble.setFixedWidth(400)
        bl = QVBoxLayout(self.bubble)
        bl.setContentsMargins(20, 18, 20, 16)
        bl.setSpacing(8)
        self.step_lbl = label("", "small")
        self.step_lbl.setStyleSheet("color: #aab6d3;")
        self.title = label("", "h3")
        self.title.setStyleSheet("color: white;")
        self.text = label("", wrap=True)
        self.text.setStyleSheet("color: #e6ebf7;")
        bl.addWidget(self.step_lbl)
        bl.addWidget(self.title)
        bl.addWidget(self.text)
        row = QHBoxLayout()
        lang = win.ui_lang
        self.skip = button("Svetuka" if lang == "sn" else "Skip", "guideSkip", cb=win.close_guide)
        self.back = button(win.s["back"], "guideSkip", cb=lambda: self.go(-1))
        self.next = button("", "guideBtn", cb=lambda: self.go(1))
        self.done_text = "Ndanzwisisa" if lang == "sn" else "Got it"
        row.addWidget(self.skip)
        row.addStretch(1)
        row.addWidget(self.back)
        row.addWidget(self.next)
        bl.addLayout(row)
        win.installEventFilter(self)
        win.root.installEventFilter(self)    # the update bar pushes the page down when it shows
        self.setGeometry(win.rect())
        self.raise_()
        self.go(0)

    def eventFilter(self, obj, ev):
        if obj in (self.win, self.win.root) and ev.type() == QEvent.Resize:
            self.setGeometry(self.win.rect())
            self.place()
        return False

    def go(self, step: int):
        self.i = max(0, min(len(self.steps) - 1, self.i + step))
        key, title, text = self.steps[self.i]
        self.step_lbl.setText(f"{self.i + 1} / {len(self.steps)}")
        self.title.setText(title)
        self.text.setText(text)
        self.back.setVisible(self.i > 0)
        last = self.i == len(self.steps) - 1
        self.next.setText(self.done_text if last else self.win.s["continue"])
        try:
            self.next.clicked.disconnect()
        except (RuntimeError, TypeError):
            pass
        self.next.clicked.connect(self.win.close_guide if last else (lambda: self.go(1)))
        self.bubble.adjustSize()
        self.place()
        self.update()

    def target_rect(self) -> QRect:
        w = self.win.guide_target(self.steps[self.i][0])
        tl = w.mapTo(self.win, QPoint(0, 0))
        return QRect(tl, w.size()).adjusted(-6, 6, 6, -6)

    def place(self):
        r = self.target_rect()
        x = min(max(16, r.center().x() - self.bubble.width() // 2), self.width() - self.bubble.width() - 16)
        self.bubble.move(x, r.bottom() + 18)

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        full = QPainterPath()
        full.addRect(self.rect())
        hole = QPainterPath()
        r = self.target_rect()
        hole.addRoundedRect(r, 12, 12)
        p.fillPath(full.subtracted(hole), QColor(15, 30, 61, 120))
        p.setPen(QColor(theme.BLUE))
        p.setBrush(Qt.NoBrush)
        pen = p.pen()
        pen.setWidth(3)
        p.setPen(pen)
        p.drawRoundedRect(r, 12, 12)
        # little arrow from bubble to target
        b = self.bubble.geometry()
        cx = min(max(b.left() + 24, r.center().x()), b.right() - 24)
        tri = QPainterPath()
        tri.moveTo(cx - 10, b.top())
        tri.lineTo(cx, b.top() - 10)
        tri.lineTo(cx + 10, b.top())
        p.fillPath(tri, QColor(theme.NAVY))
        p.end()


def _pair_icon(a: str, b: str):
    from PySide6.QtGui import QIcon, QPixmap
    ratio = 2
    pm = QPixmap(64 * ratio, 22 * ratio)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.drawPixmap(QRect(0, 4 * ratio, 28 * ratio, 18 * ratio), art.flag_pixmap(a, 28, 18))
    p.drawPixmap(QRect(36 * ratio, 4 * ratio, 28 * ratio, 18 * ratio), art.flag_pixmap(b, 28, 18))
    p.end()
    pm.setDevicePixelRatio(ratio)
    return QIcon(pm)


def _app_icon():
    from PySide6.QtGui import QIcon
    return QIcon(art.app_icon_pixmap(256))
