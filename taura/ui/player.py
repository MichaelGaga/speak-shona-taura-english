"""The lesson player: one card at a time, with Back and Continue, used for lessons, practice and conversations."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import QHBoxLayout, QLabel, QProgressBar, QPushButton, QVBoxLayout, QWidget

from .. import content
from . import theme
from .widgets import button, card, label, page


class Player(QWidget):
    closed = Signal()
    finished = Signal(str, int, int)      # item id, right, total
    next_requested = Signal(str)          # item id

    def __init__(self, app):
        super().__init__()
        self.app = app
        self.cards, self.i, self.item_id = [], 0, ""
        self.answers: dict[int, int] = {}
        self.right = 0
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        self.col, self.v, sc = page(760)
        lay.addWidget(sc)

        head = QHBoxLayout()
        tv = QVBoxLayout()
        tv.setSpacing(4)
        self.kicker = label("", "kicker")
        self.title = label("", "h2")
        tv.addWidget(self.kicker)
        tv.addWidget(self.title)
        head.addLayout(tv, 1)
        self.close_btn = button("", cb=self._close)
        head.addWidget(self.close_btn, 0, Qt.AlignTop)
        self.v.addLayout(head)

        prow = QHBoxLayout()
        self.bar = QProgressBar()
        self.bar.setTextVisible(False)
        self.count = label("", "muted")
        prow.addWidget(self.bar, 1)
        prow.addWidget(self.count)
        self.v.addLayout(prow)

        self.frame, self.body = card()
        self.body.setContentsMargins(38, 30, 38, 30)
        self.body.setSpacing(14)
        self.v.addWidget(self.frame)
        self.v.addStretch(1)
        self.content = QWidget()
        self.content_lay = QVBoxLayout(self.content)
        self.content_lay.setContentsMargins(0, 0, 0, 0)
        self.content_lay.setSpacing(14)
        self.body.addWidget(self.content)

        nav = QHBoxLayout()
        self.back_btn = button("", "plain", cb=self.back)
        self.next_btn = button("", "primary", cb=self.forward)
        self.next_btn.setMinimumWidth(130)
        nav.addWidget(self.back_btn)
        nav.addStretch(1)
        nav.addWidget(self.next_btn)
        self.body.addLayout(nav)

    # -- starting -----------------------------------------------------------------------------
    def start(self, item_id: str, kicker: str, title: str, cards: list[dict], next_id: str | None = None):
        s = self.app.s
        self.item_id, self.cards, self.i, self.next_id = item_id, list(cards), 0, next_id
        self.answers, self.right, self.done_note = {}, 0, None
        self.kicker.setText(kicker.upper())
        self.title.setText(title)
        self.close_btn.setText(s["close"])
        self.back_btn.setText(s["back"])
        self.show_card()

    def _close(self):
        self.app.recorder.reset()
        self.closed.emit()

    # -- moving -------------------------------------------------------------------------------
    def back(self):
        if 0 < self.i <= len(self.cards):
            self.i -= 1
            self.show_card()

    def forward(self):
        if self.i >= len(self.cards):
            if self.next_id:
                self.next_requested.emit(self.next_id)
            else:
                self._close()
            return
        self.i += 1
        if self.i == len(self.cards):
            asked = sum(1 for c in self.cards if c["kind"] in ("pick", "talk"))
            self.finished.emit(self.item_id, self.right, asked)
        self.show_card()

    def _clear(self):
        self.app.recorder.reset()
        while self.content_lay.count():
            it = self.content_lay.takeAt(0)
            w = it.widget()
            if w:
                w.hide()
                w.deleteLater()
            elif it.layout():
                _drop_layout(it.layout())

    def show_card(self):
        self._clear()
        s = self.app.s
        n = len(self.cards)
        self.bar.setMaximum(max(1, n))
        self.bar.setValue(min(self.i, n))
        self.count.setText(f"{min(self.i + 1, n)} / {n}")
        self.back_btn.setEnabled(0 < self.i < n)
        self.back_btn.setVisible(self.i < n)
        self.next_btn.setText(s["continue"])
        self.next_btn.setEnabled(True)
        if self.i >= n:
            return self._done_card()
        c = self.cards[self.i]
        getattr(self, f"_card_{c['kind']}")(c)

    # -- the card kinds -----------------------------------------------------------------------
    def _add(self, w, align=None):
        if align is None:
            self.content_lay.addWidget(w)
        else:
            self.content_lay.addWidget(w, 0, align)
        return w

    def _target_lang(self) -> str:
        return content.DIRECTIONS[self.app.direction]["target"]

    def _play_row(self, text: str):
        s = self.app.s
        lang = self._target_lang()
        b = button(s["play"], icon="speaker", cb=lambda: self._speak(text))
        b.setMinimumWidth(170)
        self._add(b, Qt.AlignHCenter)
        note = label(s["rough_voice"] if lang == "sn" else s["real_voice"], "small")
        note.setAlignment(Qt.AlignCenter)
        self.voice_note = self._add(note)

    def _speak(self, text: str):
        if not self.app.voice.say(text, self._target_lang()):
            self.voice_note.setText("No computer voice on this PC")

    def _card_sound(self, c):
        s = self.app.s
        self._add(label(s["say_aloud"].upper(), "kicker"))
        big = label(c["big"], "big")
        big.setAlignment(Qt.AlignCenter)
        self._add(big)
        lb = label(c["label"], "meaning")
        lb.setAlignment(Qt.AlignCenter)
        self._add(lb)
        self._play_row(content.sound_text(self.app.direction, ("sound", c["big"], c["label"], c["tip"])))
        self._add(label(c["tip"], "tip", wrap=True))
        self._record_row()

    def _card_word(self, c):
        s = self.app.s
        top = QHBoxLayout()
        top.addWidget(label(s["new_word"].upper(), "kicker"))
        top.addStretch(1)
        saved = self.app.progress.is_saved(c["word"])
        sv = button(s["saved_word"] if saved else s["save"], icon="bookmark")
        sv.setObjectName("plain")

        def toggle():
            on = self.app.progress.toggle_saved(c["word"])
            sv.setText(s["saved_word"] if on else s["save"])
        sv.clicked.connect(toggle)
        top.addWidget(sv)
        self.content_lay.addLayout(top)
        w = label(c["word"], "bigword", wrap=True)
        w.setAlignment(Qt.AlignCenter)
        self._add(w)
        mrow = QHBoxLayout()
        mrow.addStretch(1)
        m = label(c["meaning"], "meaning", wrap=True)
        m.setAlignment(Qt.AlignCenter)
        mrow.addWidget(m)
        ui = content.DIRECTIONS[self.app.direction]["ui"]
        mp = button("", "plain", icon="speaker", color=theme.MUTED, cb=lambda: self.app.voice.say(c["meaning"], ui))
        mp.setToolTip(s["play"])
        mrow.addWidget(mp)
        mrow.addStretch(1)
        self.content_lay.addLayout(mrow)
        self._play_row(c["word"])
        self._add(label(c["tip"], "tip", wrap=True))
        self._record_row()

    def _card_pick(self, c):
        s = self.app.s
        q = {"what_means": s["what_means"], "how_say": s["how_say"], "listen_pick": s["listen_pick"]}[c["mode"]]
        self._add(label(q.upper(), "kicker"))
        if c.get("again"):
            self._add(label(s["repeat_note"], "muted"))
        if c["prompt"]:
            p = label(c["prompt"], "bigword", wrap=True)
            p.setAlignment(Qt.AlignCenter)
            self._add(p)
        if c.get("speak"):
            self._play_row(c["speak"])
        self._options(c)

    def _card_talk(self, c):
        s = self.app.s
        self._add(label(s["says"].format(who=c["who"]).upper(), "kicker"))
        if c.get("again"):
            self._add(label(s["repeat_note"], "muted"))
        self._add(label(c["line"], "bubble"), Qt.AlignLeft)
        lang = self._target_lang()
        b = button(c["line"] and ("▸ " + s["show_meaning"]), "plain")
        b.setStyleSheet(f"color: {theme.MUTED}; font-weight: 500; text-align: left;")
        meaning = label(c["meaning"], "muted")
        meaning.hide()

        def toggle():
            meaning.setVisible(not meaning.isVisible())
            b.setText(("▾ " if meaning.isVisible() else "▸ ") + s["show_meaning"])
        b.clicked.connect(toggle)
        row = QHBoxLayout()
        row.addWidget(b)
        speak = button(s["play"], "plain", icon="speaker", cb=lambda: self.app.voice.say(c["line"], lang))
        row.addWidget(speak)
        row.addStretch(1)
        self.content_lay.addLayout(row)
        self._add(meaning)
        self._add(label(c["prompt"], "h3", wrap=True))
        self._options(c)
        self._record_row()

    def _options(self, c):
        self.opt_btns = []
        for k, text in enumerate(c["options"]):
            b = QPushButton(text)
            b.setObjectName("option")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=k: self.choose(k))
            self._add(b)
            self.opt_btns.append(b)
        self.feedback = self._add(label("", wrap=True))
        self.feedback.hide()
        if self.i in self.answers:
            self._show_result(self.answers[self.i], record=False)
        else:
            self.next_btn.setEnabled(False)

    def choose(self, k: int):
        """Answer the current question with option k (also used by the self-test)."""
        if self.i in self.answers or self.i >= len(self.cards):
            return
        self.answers[self.i] = k
        self._show_result(k, record=True)
        c = self.cards[self.i]
        if k != c["answer"] and not c.get("check") and not c.get("again"):
            again = dict(c, again=True)     # adaptive: a missed question comes back at the end of the lesson
            self.cards.append(again)
            self.bar.setMaximum(len(self.cards))
            self.count.setText(f"{self.i + 1} / {len(self.cards)}")

    def _show_result(self, k: int, record: bool):
        c = self.cards[self.i]
        s = self.app.s
        ok = k == c["answer"]
        for j, b in enumerate(self.opt_btns):
            b.setEnabled(False)
            state = "right" if j == c["answer"] else ("wrong" if j == k else "")
            b.setProperty("state", state)
            b.style().unpolish(b)
            b.style().polish(b)
        fg, bg = (theme.GREEN, theme.GREEN_SOFT) if ok else (theme.RED, theme.RED_SOFT)
        self.feedback.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: 10px; padding: 12px 16px;"
                                    " font-weight: 600; font-size: 16px;")
        self.feedback.setText(s["right"] if ok else s["wrong"].format(a=c["options"][c["answer"]]))
        self.feedback.show()
        self.next_btn.setEnabled(True)
        if record:
            if ok:
                self.right += 1
            if c.get("key") and not c.get("sound"):
                if ok and self.item_id == "practice:again":
                    self.app.progress.clear_mistake(c["key"])
                elif not ok:
                    self.app.progress.add_mistake(c["key"])

    def _record_row(self):
        s = self.app.s
        rec = self.app.recorder
        row = QHBoxLayout()
        rb = button(s["record"], "plain", icon="mic")
        pb = button(s["play_mine"], "plain", icon="play")
        pb.setVisible(False)
        note = label(s["rec_note"], "small")
        row.addWidget(rb)
        row.addWidget(pb)
        row.addWidget(note)
        row.addStretch(1)
        self.content_lay.addLayout(row)

        def on_state(st):
            try:
                if st == "recording":
                    rb.setText(s["stop"])
                    rb.setIcon(_icon("stop"))
                elif st in ("ready", "playing"):
                    rb.setText(s["record"])
                    rb.setIcon(_icon("mic"))
                    pb.setVisible(True)
                elif st == "error":
                    rb.setText(s["record"])
                    rb.setIcon(_icon("mic"))
                    note.setText(s["no_mic"])
            except RuntimeError:
                pass  # this card is gone

        def press():
            if rec.is_recording():
                rec.stop()
            else:
                rec.start()
        rb.clicked.connect(press)
        pb.clicked.connect(rec.play)
        if getattr(self, "_rec_slot", None) is not None:
            try:
                rec.state_changed.disconnect(self._rec_slot)
            except (RuntimeError, TypeError):
                pass
        self._rec_slot = on_state
        rec.state_changed.connect(on_state)

    def _done_card(self):
        s = self.app.s
        asked = sum(1 for c in self.cards if c["kind"] in ("pick", "talk"))
        if self.item_id.startswith("practice"):
            title = s["set_done"]
        elif self.item_id.startswith("check:"):
            title = s["check_title"]
        elif self.item_id.startswith("speaking") and any(c["kind"] == "talk" for c in self.cards):
            title = s["talk_done"]
        else:
            title = s["lesson_done"]
        self.count.setText(f"{len(self.cards)} / {len(self.cards)}")
        icon = QLabel()
        icon.setPixmap(_icon("check").pixmap(64, 64))
        icon.setFixedSize(96, 96)
        icon.setAlignment(Qt.AlignCenter)
        icon.setStyleSheet(f"background: {theme.GREEN}; border-radius: 48px;")
        self._add(icon, Qt.AlignHCenter)
        t = label(title, "h1")
        t.setAlignment(Qt.AlignCenter)
        self._add(t)
        if asked:
            sub = label(s["lesson_done_sub"].format(r=self.right, t=asked), "muted")
            sub.setAlignment(Qt.AlignCenter)
            self._add(sub)
        if self.done_note:
            note = label(self.done_note, "h3", wrap=True)
            note.setAlignment(Qt.AlignCenter)
            self._add(note)
        self.next_btn.setText(s["next_up"] if self.next_id else s["back_to_path"])


def _icon(name: str):
    from . import art
    return art.icon(name, "white" if name == "check" else theme.BLUE_DARK, 18)


def _drop_layout(lay):
    while lay.count():
        it = lay.takeAt(0)
        if it.widget():
            it.widget().hide()
            it.widget().deleteLater()
        elif it.layout():
            _drop_layout(it.layout())
    lay.deleteLater()
