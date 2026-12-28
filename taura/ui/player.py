"""The lesson player: one card at a time, with Back and Continue, used for lessons, practice and conversations."""
from __future__ import annotations

from PySide6.QtCore import Qt, Signal
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton,
                               QVBoxLayout, QWidget)

from .. import content, grammar, lessons
from ..progress import Progress
from . import theme
from .widgets import button, card, label, page, parts_row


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
            asked = sum(1 for c in self.cards if c["kind"] in lessons.QUESTION_KINDS)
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
        if k != c["answer"]:
            self._ask_again(c)

    def _ask_again(self, c):
        """Adaptive: a missed question comes back once at the end of the lesson."""
        if c.get("check") or c.get("again"):
            return
        again = dict(c, again=True)
        if again["kind"] == "build":
            again["pieces"] = list(reversed(again["pieces"]))
        self.cards.append(again)
        self.bar.setMaximum(len(self.cards))
        self.count.setText(f"{self.i + 1} / {len(self.cards)}")

    def _feedback(self, ok: bool, text: str):
        fg, bg = (theme.GREEN, theme.GREEN_SOFT) if ok else (theme.RED, theme.RED_SOFT)
        fb = label(text, wrap=True)
        fb.setStyleSheet(f"background: {bg}; color: {fg}; border-radius: 10px; padding: 12px 16px;"
                         " font-weight: 600; font-size: 16px;")
        self._add(fb)
        self.feedback = fb
        return fb

    # -- grammar: the rule, your turn, build it ---------------------------------------------------
    def _card_rule(self, c):
        s = self.app.s
        self._add(label(s["rule_kicker"].upper(), "kicker"))
        self._add(label(c["rule"], "ruleText", wrap=True))
        when = QFrame()
        when.setObjectName("whenBox")
        wl = QHBoxLayout(when)
        wl.setContentsMargins(18, 14, 18, 14)
        wl.setSpacing(16)
        wk = label(s["use_when"].upper(), "whenKicker")
        wl.addWidget(wk, 0, Qt.AlignTop)
        wl.addWidget(label(c["when"], "whenText", wrap=True), 1)
        self._add(when)
        if c.get("timeline"):
            self._add(self._timeline(c["timeline"]))
        before, bm, after, am = c["pairs"][0]
        chars = len(grammar.joined(before)) + len(grammar.joined(after)) + 3 * (len(before) + len(after))
        px = 34 if chars <= 26 else (28 if chars <= 34 else 22)
        big = QHBoxLayout()
        big.setSpacing(14)
        big.addStretch(1)
        big.addLayout(_with_meaning(parts_row(before, "old", px), bm))
        arrow = label("→", "arrowBig")
        big.addWidget(arrow, 0, Qt.AlignTop)
        big.addLayout(_with_meaning(parts_row(after, "new", px), am))
        sp = button("", "plain", icon="speaker", cb=lambda: self.app.voice.say(grammar.joined(after),
                                                                              self._target_lang()))
        sp.setToolTip(s["play"])
        big.addWidget(sp, 0, Qt.AlignTop)
        big.addStretch(1)
        self.content_lay.addLayout(big)
        if len(c["pairs"]) > 1:
            self._add(label(s["same_pattern"].upper(), "kicker"))
            grid = QGridLayout()
            grid.setHorizontalSpacing(14)
            grid.setVerticalSpacing(8)
            for r, (b, bm_, a, am_) in enumerate(c["pairs"][1:]):
                grid.addLayout(parts_row(b, "old", 18), r, 0)
                grid.addWidget(label(bm_, "small"), r, 1)
                grid.addWidget(label("→", "arrow"), r, 2)
                grid.addLayout(parts_row(a, "new", 18), r, 3)
                grid.addWidget(label(am_, "small"), r, 4)
                pb = button("", "plain", icon="speaker",
                            cb=lambda _=False, t=grammar.joined(a): self.app.voice.say(t, self._target_lang()))
                grid.addWidget(pb, r, 5)
            grid.setColumnStretch(1, 1)
            grid.setColumnStretch(4, 1)
            self.content_lay.addLayout(grid)
        if c.get("note"):
            self._add(label(c["note"], "muted", wrap=True))

    def _timeline(self, steps) -> QWidget:
        s = self.app.s
        w = QWidget()
        h = QHBoxLayout(w)
        h.setContentsMargins(0, 0, 0, 0)
        h.setSpacing(10)
        for key, part, ex in steps:
            f = QFrame()
            f.setObjectName("tlBox")
            v = QVBoxLayout(f)
            v.setContentsMargins(14, 10, 14, 10)
            v.setSpacing(2)
            v.addWidget(label(s[key].upper(), "tlWhen"))
            v.addWidget(label(part, "tlPart"))
            v.addWidget(label(ex, "small"))
            h.addWidget(f, 1)
        return w

    def _card_turn(self, c):
        s = self.app.s
        self._add(label(s["your_turn"].upper(), "kicker"))
        if c.get("again"):
            self._add(label(s["repeat_note"], "muted"))
        top = QHBoxLayout()
        top.setSpacing(14)
        top.addLayout(parts_row(c["parts"], "old", 34 if len(grammar.joined(c["parts"])) < 16 else 24))
        top.addWidget(label("= " + c["meaning"], "meaning"))
        top.addStretch(1)
        self.content_lay.addLayout(top)
        self._add(label(c["ask"], "h2", wrap=True))
        if c.get("rule"):
            self._add(label(f"{s['rule_chip']}:  {c['rule']}", "ruleChip", wrap=True))
        self._options(c)

    def _card_build(self, c):
        s = self.app.s
        self._add(label(s["build_kicker"].upper(), "kicker"))
        if c.get("again"):
            self._add(label(s["repeat_note"], "muted"))
        self._add(label(s["say_this"].format(x=c["say"]), "h1", wrap=True))
        if c.get("timeline"):
            self._add(self._timeline(c["timeline"]))
        self._add(label(s["your_answer"].upper(), "kickerMuted"))
        box = QFrame()
        box.setObjectName("slotBox")
        self.slot_lay = QHBoxLayout(box)
        self.slot_lay.setContentsMargins(16, 10, 16, 10)
        self.slot_lay.setSpacing(8)
        box.setMinimumHeight(84)
        self._add(box)
        tools = QHBoxLayout()
        tools.addWidget(label(s["tap_pieces"].upper(), "kickerMuted"))
        tools.addStretch(1)
        self.undo_btn = button(s["undo"], "plain", cb=self.undo_piece)
        tools.addWidget(self.undo_btn)
        self.content_lay.addLayout(tools)
        row = QHBoxLayout()
        row.setSpacing(10)
        self.piece_btns = []
        for k, p in enumerate(c["pieces"]):
            b = QPushButton(p)
            b.setObjectName("piece")
            b.setCursor(Qt.PointingHandCursor)
            b.clicked.connect(lambda _=False, k=k: self.tap_piece(k))
            row.addWidget(b)
            self.piece_btns.append(b)
        row.addStretch(1)
        self.content_lay.addLayout(row)
        self.built = []
        prev = self.answers.get(self.i)
        if isinstance(prev, dict):
            self.built = list(prev["built"])
            self._paint_built(c)
            self._build_result(c, record=False)
        else:
            self._paint_built(c)
            self.next_btn.setEnabled(False)

    def _paint_built(self, c):
        while self.slot_lay.count():
            it = self.slot_lay.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        for k in self.built:
            self.slot_lay.addWidget(label(c["pieces"][k], "partBuilt"))
        res = self.answers.get(self.i)
        if isinstance(res, dict) and res.get("ok"):
            self.slot_lay.addWidget(label("= " + c["text"], "meaning"))
        self.slot_lay.addStretch(1)
        for k, b in enumerate(self.piece_btns):
            b.setEnabled(k not in self.built and self.i not in self.answers)
        self.undo_btn.setEnabled(bool(self.built) and self.i not in self.answers)

    def tap_piece(self, k: int):
        """Add piece k to the answer (also used by the self-test). Checks once enough pieces are in."""
        c = self.cards[self.i] if self.i < len(self.cards) else None
        if not c or c["kind"] != "build" or self.i in self.answers or k in self.built:
            return
        self.built.append(k)
        if len(self.built) == len(c["answer"]):
            ok = [c["pieces"][j] for j in self.built] == c["answer"]
            self.answers[self.i] = {"ok": ok, "built": list(self.built)}
            self._paint_built(c)
            self._build_result(c, record=True)
            if not ok:
                self._ask_again(c)
        else:
            self._paint_built(c)

    def undo_piece(self):
        c = self.cards[self.i]
        if self.built and self.i not in self.answers:
            self.built.pop()
            self._paint_built(c)

    def _build_result(self, c, record: bool):
        s = self.app.s
        ok = self.answers[self.i]["ok"]
        right = " + ".join(c["answer"])
        self._feedback(ok, s["right_why"].format(why=c["why"]) if ok
                       else s["wrong_why"].format(a=f"{c['text']} ({right})", why=""))
        self.next_btn.setEnabled(True)
        if record and ok:
            self.right += 1

    # -- flashcards: study and type -----------------------------------------------------------------
    def _card_flash(self, c):
        s = self.app.s
        self._add(label(s["what_mean"].upper(), "kicker"))
        w = label(c["word"], "bigword", wrap=True)
        w.setAlignment(Qt.AlignCenter)
        self._add(w)
        lb = button(s["play"], icon="speaker", cb=lambda: self._speak(c["word"]))
        lb.setMinimumWidth(170)
        self._add(lb, Qt.AlignHCenter)
        self.voice_note = label("", "small")
        self.voice_note.hide()
        self._add(self.voice_note)
        self.reveal_host = QWidget()
        rv = QVBoxLayout(self.reveal_host)
        rv.setContentsMargins(0, 8, 0, 0)
        rv.setSpacing(12)
        m = label(c["meaning"], "flashMeaning", wrap=True)
        m.setAlignment(Qt.AlignCenter)
        rv.addWidget(m)
        if c.get("tip"):
            rv.addWidget(label(s["your_note"].format(n=c["tip"]), "tip", wrap=True))
        hw = label(s["how_well"], "h3")
        hw.setAlignment(Qt.AlignCenter)
        rv.addWidget(hw)
        card_now = self.app.progress.flash(c["id"]) or {}
        grades = QHBoxLayout()
        grades.setSpacing(12)
        self.grade_btns = {}
        for g, name, obj in (("again", s["again"], "gradeAgain"), ("hard", s["hard"], None),
                             ("got", s["got_it"], "gradeGot")):
            col = QVBoxLayout()
            col.setSpacing(4)
            b = button(name, obj, cb=lambda _=False, g=g: self.grade(g))
            b.setMinimumHeight(56)
            col.addWidget(b)
            gap = Progress.next_gap(card_now, g)
            when = s["in_10"] if g == "again" else (s["in_tomorrow"] if gap.days == 1 else s["in_days"].format(n=gap.days))
            wl = label(when, "small")
            wl.setAlignment(Qt.AlignCenter)
            col.addWidget(wl)
            grades.addLayout(col, 1)
            self.grade_btns[g] = b
        rv.addLayout(grades)
        self._add(self.reveal_host)
        self.show_btn = button(s["show_answer"], "primary", cb=self.reveal)
        self.show_btn.setMinimumWidth(220)
        self._add(self.show_btn, Qt.AlignHCenter)
        done = self.i in self.answers
        self.reveal_host.setVisible(done)
        self.show_btn.setVisible(not done)
        if done:
            for g, b in self.grade_btns.items():
                b.setEnabled(False)
        self.next_btn.setEnabled(done)

    def reveal(self):
        self.reveal_host.show()
        self.show_btn.hide()

    def grade(self, g: str):
        """Again, hard or got for the current flashcard (also used by the self-test)."""
        c = self.cards[self.i] if self.i < len(self.cards) else None
        if not c or c["kind"] != "flash" or self.i in self.answers:
            return
        self.app.progress.grade_flash(c["id"], g)
        self.answers[self.i] = g
        self.forward()

    def _card_type(self, c):
        s = self.app.s
        self._add(label(s["type_it"].upper(), "kicker"))
        if c.get("again"):
            self._add(label(s["repeat_note"], "muted"))
        self._add(label(s["type_ask"], "h3"))
        m = label(c["prompt"], "flashMeaning", wrap=True)
        m.setAlignment(Qt.AlignCenter)
        self._add(m)
        row = QHBoxLayout()
        self.type_edit = QLineEdit()
        self.type_edit.setObjectName("typeBox")
        self.type_edit.returnPressed.connect(lambda: self.type_answer(self.type_edit.text()))
        row.addWidget(self.type_edit, 1)
        self.type_btn = button(s["check"], "primary", cb=lambda: self.type_answer(self.type_edit.text()))
        row.addWidget(self.type_btn)
        self.content_lay.addLayout(row)
        prev = self.answers.get(self.i)
        if isinstance(prev, dict):
            self.type_edit.setText(prev["typed"])
            self._type_result(c, prev["ok"])
        else:
            self.next_btn.setEnabled(False)
            self.type_edit.setFocus()

    def type_answer(self, text: str):
        c = self.cards[self.i] if self.i < len(self.cards) else None
        if not c or c["kind"] != "type" or self.i in self.answers or not text.strip():
            return
        ok = lessons.same_answer(text, c["answer"])
        self.answers[self.i] = {"ok": ok, "typed": text}
        if ok:
            self.right += 1
        else:
            self._ask_again(c)
        self._type_result(c, ok)

    def _type_result(self, c, ok: bool):
        s = self.app.s
        self.type_edit.setEnabled(False)
        self.type_btn.setEnabled(False)
        self._feedback(ok, s["right"] if ok else s["wrong"].format(a=c["answer"]))
        b = button(s["play"], "plain", icon="speaker", cb=lambda: self._speak(c["answer"]))
        self._add(b, Qt.AlignLeft)
        self.next_btn.setEnabled(True)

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
        if c.get("why"):
            self.feedback.setText(s["right_why"].format(why=c["why"]) if ok
                                  else s["wrong_why"].format(a=c["options"][c["answer"]], why=c["why"]))
        else:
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
        asked = sum(1 for c in self.cards if c["kind"] in lessons.QUESTION_KINDS)
        if self.item_id.startswith("flash"):
            title = s["flash_done"]
        elif self.item_id.startswith("practice"):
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


def _with_meaning(row, meaning: str):
    v = QVBoxLayout()
    v.setSpacing(6)
    v.addLayout(row)
    if meaning:
        v.addWidget(label(meaning, "muted"))
    return v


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
