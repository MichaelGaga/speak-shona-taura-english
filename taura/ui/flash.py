"""The Flashcards tab: add your own words, study the ones that are due, and quiz yourself on them."""
from __future__ import annotations

from datetime import datetime

from PySide6.QtCore import Qt
from PySide6.QtGui import QAction
from PySide6.QtWidgets import QCheckBox, QFrame, QHBoxLayout, QLineEdit, QMessageBox, QPushButton, QVBoxLayout, QWidget

from .. import content, lessons
from ..progress import Progress
from . import art, theme
from .widgets import ClickFrame, button, card, icon_tile, label, page

STATUS_COLOURS = {"new": (theme.BLUE_SOFT, theme.BLUE), "learning": ("#fdeee2", "#c25a12"),
                  "known": (theme.GREEN_SOFT, theme.GREEN)}


def nice_date(iso: str | None, s: dict) -> str:
    """Today, or the day with the month spelled out: 4-Jan-2027."""
    if not iso:
        return s["today_word"]
    d = datetime.fromisoformat(iso)
    if d.date() <= datetime.now().date():
        return s["today_word"]
    return f"{d.day}-{d.strftime('%b')}-{d.year}"


class FlashPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        self.editing = None
        s = app.s
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page()
        lay.addWidget(sc)

        head = QHBoxLayout()
        head.addWidget(icon_tile("cards", 60))
        head.addSpacing(8)
        hv = QVBoxLayout()
        hv.setSpacing(2)
        hv.addWidget(label(s["flash"], "h1"))
        hv.addWidget(label(s["flash_sub"], "muted"))
        head.addLayout(hv, 1)
        v.addLayout(head)

        body = QHBoxLayout()
        body.setSpacing(20)
        body.addWidget(self._form(), 0, Qt.AlignTop)
        right = QVBoxLayout()
        right.setSpacing(16)
        stats = QHBoxLayout()
        stats.setSpacing(14)
        self.stat_lbls = {}
        for key in ("new", "learning", "known"):
            f, fl = card()
            fl.setContentsMargins(20, 14, 20, 14)
            fl.setSpacing(0)
            n = label("0", "stat")
            n.setStyleSheet(f"color: {STATUS_COLOURS[key][1]};")
            fl.addWidget(n)
            fl.addWidget(label(s["st_" + key], "muted"))
            stats.addWidget(f, 1)
            self.stat_lbls[key] = n
        right.addLayout(stats)
        acts = QHBoxLayout()
        acts.setSpacing(14)
        self.study_btn = button("", "primary", icon="play", color="white", cb=app.open_flash_study)
        self.quiz_btn = button(s["quiz"], icon="target", cb=app.open_flash_quiz)
        for b in (self.study_btn, self.quiz_btn):
            b.setMinimumHeight(56)
            acts.addWidget(b, 1)
        right.addLayout(acts)

        lf, ll = card()
        ll.setContentsMargins(22, 16, 22, 16)
        ll.setSpacing(0)
        top = QHBoxLayout()
        self.count_lbl = label("", "h3")
        top.addWidget(self.count_lbl, 1)
        self.search = QLineEdit()
        self.search.setPlaceholderText(s["search_cards"])
        self.search.addAction(QAction(art.icon("search", theme.MUTED, 18), "", self.search), QLineEdit.LeadingPosition)
        self.search.setStyleSheet("padding-left: 8px;")
        self.search.setFixedWidth(240)
        self.search.textChanged.connect(self.refresh)
        top.addWidget(self.search)
        ll.addLayout(top)
        ll.addSpacing(10)
        self.list_host = QWidget()
        self.list_lay = QVBoxLayout(self.list_host)
        self.list_lay.setContentsMargins(0, 0, 0, 0)
        self.list_lay.setSpacing(0)
        ll.addWidget(self.list_host)
        self.empty = label(s["no_cards"], "muted", wrap=True)
        ll.addWidget(self.empty)
        right.addWidget(lf)
        right.addStretch(1)
        body.addLayout(right, 1)
        v.addLayout(body)
        v.addStretch(1)
        self.refresh()

    # -- the add / edit form --------------------------------------------------------------------
    def _form(self) -> QWidget:
        s = self.app.s
        f, fl = card()
        f.setFixedWidth(420)
        fl.setContentsMargins(24, 20, 24, 22)
        fl.setSpacing(8)
        self.form_title = label(s["add_card"], "h3")
        fl.addWidget(self.form_title)
        self.fields = {}
        for key, name in (("sn", "field_sn"), ("en", "field_en"), ("note", "field_note")):
            fl.addSpacing(4)
            fl.addWidget(label(s[name], "small"))
            e = QLineEdit()
            e.setObjectName("field")
            e.returnPressed.connect(self.submit)
            fl.addWidget(e)
            self.fields[key] = e
        fl.addSpacing(6)
        self.bank_box = QCheckBox(s["also_bank"])
        self.bank_box.setChecked(True)
        fl.addWidget(self.bank_box)
        fl.addSpacing(6)
        self.add_btn = button(s["add_btn"], "primary", icon="check", color="white", cb=self.submit)
        self.add_btn.setMinimumHeight(50)
        fl.addWidget(self.add_btn)
        self.cancel_btn = button(s["cancel"], "plain", cb=self.cancel_edit)
        self.cancel_btn.hide()
        fl.addWidget(self.cancel_btn)
        self.form_msg = label("", "small", wrap=True)
        fl.addWidget(self.form_msg)
        fl.addWidget(label(s["flash_tip"], "small", wrap=True))
        return f

    def submit(self):
        s = self.app.s
        sn, en, note = (self.fields[k].text().strip() for k in ("sn", "en", "note"))
        if not sn or not en:
            self.form_msg.setStyleSheet(f"color: {theme.RED};")
            self.form_msg.setText(s["need_both"])
            return
        if self.editing:
            self.app.progress.edit_flash(self.editing, sn=sn, en=en, note=note, bank=self.bank_box.isChecked())
            msg = s["saved_changes"]
        else:
            self.app.progress.add_flash(sn, en, note, self.bank_box.isChecked())
            msg = s["added"].format(w=sn if content.DIRECTIONS[self.app.direction]["target"] == "sn" else en)
        self.cancel_edit()
        self.form_msg.setStyleSheet(f"color: {theme.GREEN};")
        self.form_msg.setText(msg)
        self.fields["sn"].setFocus()
        self.refresh()

    def edit(self, cid: str):
        c = self.app.progress.flash(cid)
        if not c:
            return
        s = self.app.s
        self.editing = cid
        for k in ("sn", "en", "note"):
            self.fields[k].setText(c.get(k, ""))
        self.bank_box.setChecked(bool(c.get("bank")))
        self.form_title.setText(s["save_changes"])
        self.add_btn.setText(s["save_changes"])
        self.cancel_btn.show()
        self.form_msg.setText("")
        self.fields["sn"].setFocus()

    def cancel_edit(self):
        s = self.app.s
        self.editing = None
        for e in self.fields.values():
            e.clear()
        self.bank_box.setChecked(True)
        self.form_title.setText(s["add_card"])
        self.add_btn.setText(s["add_btn"])
        self.cancel_btn.hide()
        self.form_msg.setText("")

    def delete(self, cid: str, ask: bool = True):
        c = self.app.progress.flash(cid)
        if not c:
            return
        s = self.app.s
        word = lessons.flash_word(self.app.direction, c)["word"]
        if ask and QMessageBox.question(self, "Taura", s["delete_q"].format(w=word)) != QMessageBox.Yes:
            return
        if self.editing == cid:
            self.cancel_edit()
        self.app.progress.delete_flash(cid)
        self.refresh()

    # -- the list ---------------------------------------------------------------------------------
    def refresh(self):
        s, prog, d = self.app.s, self.app.progress, self.app.direction
        cards = prog.flash_cards()
        counts = {"new": 0, "learning": 0, "known": 0}
        for c in cards:
            counts[Progress.flash_status(c)] += 1
        for k, lb in self.stat_lbls.items():
            lb.setText(str(counts[k]))
        due = len(prog.flash_due())
        self.study_btn.setText(s["study_n"].format(n=due) if due else s["study_none"])
        self.study_btn.setEnabled(due > 0)
        self.quiz_btn.setEnabled(bool(cards))
        self.quiz_btn.setToolTip("" if cards else s["quiz_need"])
        self.count_lbl.setText(s["my_cards"].format(n=len(cards)))
        while self.list_lay.count():
            it = self.list_lay.takeAt(0)
            if it.widget():
                it.widget().hide()
                it.widget().deleteLater()
        q = self.search.text().strip().lower()
        shown = 0
        for c in sorted(cards, key=lambda c: c.get("added", ""), reverse=True):
            if q and q not in (c["sn"] + " " + c["en"] + " " + c.get("note", "")).lower():
                continue
            self.list_lay.addWidget(self._row(c, d, s))
            shown += 1
        self.shown = shown
        self.empty.setVisible(shown == 0)

    def _row(self, c, d, s) -> QWidget:
        w = lessons.flash_word(d, c)
        row = ClickFrame("flashRow")
        row.setToolTip(s["save_changes"])
        row.clicked.connect(lambda cid=c["id"]: self.edit(cid))
        h = QHBoxLayout(row)
        h.setContentsMargins(6, 10, 0, 10)
        tv = QVBoxLayout()
        tv.setSpacing(0)
        tv.addWidget(label(w["word"], "wordtitle"))
        tv.addWidget(label(w["meaning"], "small"))
        h.addLayout(tv, 1)
        st = Progress.flash_status(c)
        bg, fg = STATUS_COLOURS[st]
        chip = label(s["st_" + st], "statusChip")
        chip.setStyleSheet(f"background: {bg}; color: {fg};")
        chip.setFixedHeight(26)
        h.addWidget(chip, 0, Qt.AlignVCenter)
        h.addSpacing(10)
        nd = label(s["next_on"].format(d=nice_date(c.get("due") if c.get("seen") else None, s)), "small")
        nd.setFixedWidth(160)
        h.addWidget(nd)
        play = QPushButton()
        play.setObjectName("plain")
        play.setIcon(art.icon("speaker", theme.BLUE, 18))
        play.setToolTip(s["play"])
        play.setCursor(Qt.PointingHandCursor)
        play.clicked.connect(lambda: self.app.voice.say(w["word"], content.DIRECTIONS[d]["target"]))
        h.addWidget(play)
        dl = QPushButton()
        dl.setObjectName("plain")
        dl.setIcon(art.icon("x", theme.MUTED, 18))
        dl.setToolTip(s["delete"])
        dl.setCursor(Qt.PointingHandCursor)
        dl.clicked.connect(lambda: self.delete(c["id"]))
        h.addWidget(dl)
        return row
