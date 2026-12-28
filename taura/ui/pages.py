"""The tabs: Today, one page per skill (Sounds, Words, Grammar, Speaking), the Word bank, and the first-launch picker."""
from __future__ import annotations

import datetime

from PySide6.QtCore import QRectF, QSize, Qt, Signal
from PySide6.QtGui import QAction, QColor, QLinearGradient, QPainter, QPainterPath
from PySide6.QtWidgets import (QFrame, QGridLayout, QHBoxLayout, QLabel, QLineEdit, QProgressBar, QPushButton,
                               QVBoxLayout, QWidget)

from .. import adaptive, content, lessons
from . import art, theme
from .widgets import ClickFrame, StepDot, WeekDots, button, card, icon_tile, label, page, rule


# ---------------------------------------------------------------------------------------------
class PickerPage(QWidget):
    """First screen: the bird asks which language you speak; two big flag tiles answer. Everything can be heard."""
    picked = Signal(str)

    def __init__(self, current: str | None = None, voice=None):
        super().__init__()
        self.voice = voice
        v = QVBoxLayout(self)
        v.setContentsMargins(40, 26, 40, 26)
        v.setSpacing(0)
        brand = QHBoxLayout()
        logo = QLabel()
        logo.setPixmap(art.logo_pixmap(36))
        brand.addWidget(logo)
        brand.addWidget(label("Taura", "brand"))
        brand.addStretch(1)
        v.addLayout(brand)
        v.addStretch(1)

        # the bird and its speech bubble
        top = QHBoxLayout()
        top.addStretch(1)
        bird = QLabel()
        bird.setPixmap(art.bird_pixmap(250))
        top.addWidget(bird, 0, Qt.AlignBottom)
        bubble = _Bubble()
        bl = QHBoxLayout(bubble)
        bl.setContentsMargins(56, 22, 22, 22)
        tv = QVBoxLayout()
        tv.setSpacing(6)
        q1 = label(content.PICK_ASK[0][1])
        q1.setStyleSheet(f"font-size: 26px; font-weight: 700; color: {theme.NAVY};")
        q2 = label(content.PICK_ASK[1][1])
        q2.setStyleSheet(f"font-size: 20px; color: {theme.MUTED};")
        tv.addWidget(q1)
        tv.addWidget(q2)
        bl.addLayout(tv, 1)
        hear = QPushButton()
        hear.setObjectName("roundSpeaker")
        hear.setIcon(art.icon("speaker", theme.BLUE_DARK, 26))
        hear.setIconSize(QSize(26, 26))
        hear.setCursor(Qt.PointingHandCursor)
        hear.setToolTip("Teerera · Listen")
        hear.clicked.connect(lambda: self.voice and self.voice.say_all(content.PICK_ASK))
        self.ask_btn = hear
        bl.addWidget(hear, 0, Qt.AlignVCenter)
        bubble.setFixedWidth(600)
        top.addWidget(bubble, 0, Qt.AlignVCenter)
        top.addStretch(1)
        v.addLayout(top)
        v.addSpacing(26)

        # the two answers
        row = QHBoxLayout()
        row.setSpacing(36)
        row.addStretch(1)
        self.cards = {}
        for d in ("sn2en", "en2sn"):
            info = content.DIRECTIONS[d]
            f = ClickFrame("pickCard")
            f.setFixedSize(450, 400)
            if d == (current or "sn2en"):
                f.setStyleSheet(f"QFrame#pickCard {{ border: 3px solid {theme.BLUE}; }}")
            lay = QVBoxLayout(f)
            lay.setContentsMargins(36, 30, 36, 30)
            lay.setSpacing(12)
            fl = QLabel()
            fl.setPixmap(art.flag_pixmap(info["ui"], 180, 120))
            lay.addWidget(fl, 0, Qt.AlignHCenter)
            name = label(info["from_name"])
            name.setStyleSheet(f"font-size: 38px; font-weight: 700; color: {theme.NAVY};")
            lay.addWidget(name, 0, Qt.AlignHCenter)
            pill = QFrame()
            pill.setObjectName("pill")
            pl = QHBoxLayout(pill)
            pl.setContentsMargins(14, 8, 18, 8)
            sm = QLabel()
            sm.setPixmap(art.flag_pixmap(info["target"], 34, 22))
            pl.addWidget(sm)
            learn = label(info["pick_sub"].split("  →")[0])
            learn.setStyleSheet(f"font-size: 15px; font-weight: 600; color: {theme.BLUE_DARK};")
            pl.addWidget(learn)
            lay.addWidget(pill, 0, Qt.AlignHCenter)
            lay.addStretch(1)
            br = QHBoxLayout()
            listen = button("Teerera" if d == "sn2en" else "Listen", icon="speaker",
                            cb=lambda _=False, d=d: self.voice and self.voice.say(content.PICK_SAY[d][1], content.PICK_SAY[d][0]))
            listen.setMinimumSize(150, 54)
            go = button(("Tanga" if d == "sn2en" else "Start") + "  →", "primary", cb=lambda _=False, d=d: self.picked.emit(d))
            go.setMinimumSize(200, 54)
            go.setStyleSheet("font-size: 18px;")
            br.addWidget(listen)
            br.addStretch(1)
            br.addWidget(go)
            lay.addLayout(br)
            f.clicked.connect(lambda d=d: self.picked.emit(d))
            self.cards[d] = f
            row.addWidget(f)
        row.addStretch(1)
        v.addLayout(row)
        v.addStretch(1)
        foot = label("Unogona kuchinja gare gare  ·  You can switch later", "small")
        foot.setAlignment(Qt.AlignCenter)
        v.addWidget(foot)

    def paintEvent(self, _e):
        p = QPainter(self)
        g = QLinearGradient(0, 0, 0, self.height())
        g.setColorAt(0, QColor("#d6e9fc"))
        g.setColorAt(0.55, QColor(theme.BG))
        g.setColorAt(1, QColor(theme.BG))
        p.fillRect(self.rect(), g)
        p.end()


class _Bubble(QFrame):
    """White speech bubble with its tail pointing left, at the bird."""

    def paintEvent(self, _e):
        p = QPainter(self)
        p.setRenderHint(QPainter.Antialiasing)
        r = QRectF(self.rect()).adjusted(34, 2, -2, -2)
        path = QPainterPath()
        path.addRoundedRect(r, 26, 26)
        tail = QPainterPath()
        tail.moveTo(r.left() + 6, r.bottom() - 46)
        tail.lineTo(0, r.bottom() - 8)
        tail.lineTo(r.left() + 40, r.bottom() - 18)
        p.fillPath(path.united(tail), QColor("white"))
        p.end()


# ---------------------------------------------------------------------------------------------
class TodayPage(QWidget):
    """One next step, your four skills, and a review row when there are missed words. Nothing else."""

    def __init__(self, app):
        super().__init__()
        self.app = app
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page(1040)
        lay.addWidget(sc)
        s, d, prog = app.s, app.direction, app.progress
        v.setSpacing(16)

        top = QHBoxLayout()
        top.addWidget(label(s["today"], "h1"))
        top.addStretch(1)
        streak = prog.streak()
        fl = QLabel()
        fl.setPixmap(art.flame_pixmap(22, streak > 0))
        top.addWidget(fl)
        top.addWidget(label(s["streak_days"].format(n=streak), "muted"))
        top.addSpacing(10)
        top.addWidget(WeekDots(_week_names(prog.week(), app.ui_lang), small=True))
        v.addLayout(top)

        nu = adaptive.next_up(d, prog)
        self.next_up = nu
        hero = QWidget()
        hero.setObjectName("heroCard")
        hero.setStyleSheet(f"QWidget#heroCard {{ background: #e3eefd; border: 2px solid {theme.BLUE_LINE}; border-radius: 22px; }}")
        hero.setAttribute(Qt.WA_StyledBackground, True)
        hl = QHBoxLayout(hero)
        hl.setContentsMargins(36, 26, 18, 18)
        tv = QVBoxLayout()
        tv.setSpacing(8)
        skill_name = s[nu["skill"]] if nu["skill"] else ""
        if nu["kind"] == "lesson":
            _lid, _sk, i, lesson = content.find_lesson(d, nu["lid"])
            total = len(content.SKILLS[d][nu["skill"]])
            kick = f"{s['next_up']}  ·  {skill_name}  ·  {s['level_of'].format(n=i + 1, t=total)}"
            title, mins = lesson["title"], lesson["mins"]
        elif nu["kind"] == "review":
            kick, title, mins = s["next_up"], s["review_title"], 3
        else:
            kick, title, mins = s["next_up"], s["mixed"], 3
        tv.addWidget(label(kick.upper(), "kicker"))
        tv.addWidget(label(title, "hero", wrap=True))
        why = s[nu["why"]].format(skill=skill_name, n=nu["n"])
        tv.addWidget(label(why, "muted", wrap=True))
        tv.addSpacing(6)
        br = QHBoxLayout()
        go = button(s["start"], "primary", icon="play", color="white", cb=app.start_next)
        go.setMinimumWidth(200)
        go.setMinimumHeight(54)
        go.setStyleSheet("font-size: 18px;")
        self.start_btn = go
        br.addWidget(go)
        clock = QLabel()
        clock.setPixmap(art.icon_pixmap("clock", theme.MUTED, 18))
        br.addSpacing(12)
        br.addWidget(clock)
        br.addWidget(label(f"{mins} {s['min']}", "muted"))
        br.addStretch(1)
        tv.addLayout(br)
        tv.addStretch(1)
        hl.addLayout(tv, 5)
        pic = QLabel()
        pic.setPixmap(art.hero_pixmap(400, 178, "a e i o u" if d == "en2sn" else "a b c"))
        pic.setFixedSize(400, 178)
        hl.addWidget(pic, 0, Qt.AlignRight | Qt.AlignVCenter)
        v.addWidget(hero)

        misses = len(prog.side()["mistakes"])
        if misses and nu["kind"] != "review":
            rv, rl = card()
            row = QHBoxLayout()
            ic = QLabel()
            ic.setPixmap(art.icon_pixmap("target", "#c25a12", 26))
            row.addWidget(ic)
            row.addSpacing(6)
            row.addWidget(label(s["why_review"].format(n=misses), "h3"), 1)
            row.addWidget(button(s["start"], cb=lambda: app.open_practice("again")))
            rl.addLayout(row)
            v.addWidget(rv)

        v.addSpacing(4)
        v.addWidget(label(s["your_skills"], "h2"))
        g = QGridLayout()
        g.setSpacing(16)
        self.tiles = {}
        for k, skill in enumerate(content.SKILL_KEYS):
            done, total = adaptive.skill_progress(d, prog, skill)
            f = ClickFrame("card")
            fl_ = QVBoxLayout(f)
            fl_.setContentsMargins(20, 18, 20, 18)
            fl_.setSpacing(8)
            fl_.addWidget(icon_tile(content.SKILL_ICONS[skill], 46))
            fl_.addWidget(label(s[skill], "h3"))
            fl_.addWidget(label(s[skill + "_sub"], "small", wrap=True))
            fl_.addStretch(1)
            nxt = min(done + 1, total)
            fl_.addWidget(label(s["level_of"].format(n=nxt, t=total) if done < total else s["score"].format(r=done, t=total), "muted"))
            bar = QProgressBar()
            bar.setTextVisible(False)
            bar.setMaximum(total)
            bar.setValue(done)
            fl_.addWidget(bar)
            f.setMinimumHeight(220)
            f.clicked.connect(lambda skill=skill: app.show_tab(skill))
            self.tiles[skill] = f
            g.addWidget(f, 0, k)
        v.addLayout(g)
        v.addStretch(1)


# ---------------------------------------------------------------------------------------------
class SkillPage(QWidget):
    """One skill: its levels in order, the current one marked, plus the quick check to skip ahead."""

    def __init__(self, app, skill: str):
        super().__init__()
        self.app, self.skill = app, skill
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page(900)
        lay.addWidget(sc)
        s, d, prog = app.s, app.direction, app.progress
        head = QHBoxLayout()
        head.addWidget(icon_tile(content.SKILL_ICONS[skill], 60))
        head.addSpacing(8)
        hv = QVBoxLayout()
        hv.setSpacing(2)
        hv.addWidget(label(s[skill], "h1"))
        hv.addWidget(label(s[skill + "_sub"], "muted"))
        head.addLayout(hv, 1)
        done, total = adaptive.skill_progress(d, prog, skill)
        head.addWidget(label(s["score"].format(r=done, t=total).split(" ")[0] + f" / {total}", "h2"))
        v.addLayout(head)

        lessons = content.SKILLS[d][skill]
        current = next((i for i in range(len(lessons)) if not prog.is_done(content.lesson_id(skill, i))), None)
        if done == 0:
            ck, cl = card()
            row = QHBoxLayout()
            tv = QVBoxLayout()
            tv.addWidget(label(s["check_title"], "h3"))
            tv.addWidget(label(s["check_sub"], "muted", wrap=True))
            row.addLayout(tv, 1)
            self.check_btn = button(s["check_btn"], icon="target", cb=lambda: app.open_check(skill))
            row.addWidget(self.check_btn)
            cl.addLayout(row)
            v.addWidget(ck)

        f, fl = card()
        fl.setContentsMargins(12, 12, 12, 12)
        fl.setSpacing(4)
        self.rows = []
        for i, lesson in enumerate(lessons):
            lid = content.lesson_id(skill, i)
            is_done = prog.is_done(lid)
            state = "done" if is_done else ("current" if i == current else "todo")
            row = QFrame()
            row.setObjectName("levelRow")
            if state == "current":
                row.setStyleSheet(f"QFrame#levelRow {{ background: {theme.BLUE_SOFT}; border-radius: 14px; }}")
            rl = QHBoxLayout(row)
            rl.setContentsMargins(14, 10, 14, 10)
            rl.addWidget(StepDot(i + 1, state))
            rl.addSpacing(8)
            tv = QVBoxLayout()
            tv.setSpacing(0)
            tl = label(lesson["title"])
            tl.setStyleSheet(f"font-size: 17px; font-weight: {700 if state == 'current' else 500};"
                             f" color: {theme.BLUE_DARK if state == 'current' else (theme.NAVY if state == 'done' else theme.MUTED)};")
            tv.addWidget(tl)
            sub = s["level_of"].format(n=i + 1, t=len(lessons)) + f"  ·  {lesson['mins']} {s['min']}"
            sc_ = prog.score(lid)
            if sc_:
                sub += "  ·  " + s["score"].format(r=sc_[0], t=sc_[1])
            tv.addWidget(label(sub, "small"))
            rl.addLayout(tv, 1)
            if state == "current":
                b = button(s["start"], "primary", icon="play", color="white", cb=lambda _=False, l=lid: app.open_item(l))
            elif state == "done":
                b = button(s["do_again"], cb=lambda _=False, l=lid: app.open_item(l))
            else:
                b = button(s["open"], cb=lambda _=False, l=lid: app.open_item(l))
            b.setMinimumWidth(120)
            rl.addWidget(b)
            fl.addWidget(row)
            self.rows.append(row)
        v.addWidget(f)
        v.addStretch(1)


def _week_names(week, lang):
    sn = {"Mon": "Muv", "Tue": "Chip", "Wed": "Chit", "Thu": "China", "Fri": "Chish", "Sat": "Mug", "Sun": "Svo"}
    return [((sn[d] if lang == "sn" else d), done, today) for d, done, today in week]



# ---------------------------------------------------------------------------------------------
class WordsPage(QWidget):
    def __init__(self, app):
        super().__init__()
        self.app = app
        lay = QVBoxLayout(self)
        lay.setContentsMargins(0, 0, 0, 0)
        col, v, sc = page()
        lay.addWidget(sc)
        s = app.s
        v.addWidget(label(s["words"], "h1"))
        v.addWidget(label(s["words_sub"], "muted"))
        top = QHBoxLayout()
        self.search = QLineEdit()
        self.search.setPlaceholderText(s["search"])
        self.search.addAction(QAction(art.icon("search", theme.MUTED, 18), "", self.search), QLineEdit.LeadingPosition)
        self.search.setStyleSheet("padding-left: 8px;")
        self.search.textChanged.connect(self.refresh)
        top.addWidget(self.search, 1)
        self.all_btn = button(s["all_words"], "chip", cb=lambda: self.set_mode(False))
        self.saved_btn = button("", "chip", cb=lambda: self.set_mode(True))
        for b in (self.all_btn, self.saved_btn):
            b.setCheckable(True)
            top.addWidget(b)
        self.practise_btn = button(s["saved_btn"], "primary", icon="play", color="white",
                                   cb=lambda: app.open_practice("saved"))
        top.addWidget(self.practise_btn)
        v.addLayout(top)
        self.grid_host = QWidget()
        self.grid = QGridLayout(self.grid_host)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setSpacing(16)
        v.addWidget(self.grid_host)
        self.empty = label(s["nothing_found"], "muted")
        v.addWidget(self.empty)
        v.addStretch(1)
        self.saved_only = False
        self.bank = lessons.full_bank(app.direction, app.progress)
        self.cards = []
        for w in self.bank:
            self.cards.append((w, self._card(w)))
        self.set_mode(False)

    def _card(self, w):
        s, prog = self.app.s, self.app.progress
        f, fl = card()
        fl.setContentsMargins(22, 18, 18, 18)
        fl.setSpacing(6)
        top = QHBoxLayout()
        top.addWidget(label(w["word"], "wordtitle", wrap=True), 1)
        play = QPushButton()
        play.setObjectName("plain")
        play.setIcon(art.icon("speaker", theme.MUTED, 18))
        play.setToolTip(s["play"])
        play.setCursor(Qt.PointingHandCursor)
        play.clicked.connect(lambda: self.app.voice.say(w["word"], content.DIRECTIONS[self.app.direction]["target"]))
        top.addWidget(play)
        sv = QPushButton()
        sv.setObjectName("plain")
        sv.setCursor(Qt.PointingHandCursor)
        sv.setToolTip(s["save"])

        def paint():
            on = prog.is_saved(w["word"])
            sv.setIcon(art.icon("bookmark", theme.BLUE if on else theme.MUTED, 20, fill=on))

        def toggle():
            prog.toggle_saved(w["word"])
            paint()
            self._count()
            if self.saved_only:
                self.refresh()
        paint()
        sv.clicked.connect(toggle)
        top.addWidget(sv)
        fl.addLayout(top)
        fl.addWidget(label(w["meaning"], wrap=True))
        if w.get("mine"):
            tag = label(s["my_word"], "statusChip")
            tag.setStyleSheet("background: #fdeee2; color: #c25a12;")
            tag.setFixedHeight(24)
            fl.addWidget(tag, 0, Qt.AlignLeft)
        if w["tip"]:
            fl.addWidget(label(w["tip"], "small", wrap=True))
        fl.addStretch(1)
        return f

    def _count(self):
        n = len(self.app.progress.side()["saved"])
        self.saved_btn.setText(self.app.s["saved_n"].format(n=n))
        self.practise_btn.setEnabled(n > 0)

    def set_mode(self, saved_only: bool):
        self.saved_only = saved_only
        self.all_btn.setChecked(not saved_only)
        self.saved_btn.setChecked(saved_only)
        self._count()
        self.refresh()

    def refresh(self):
        q = self.search.text().strip().lower()
        for i in reversed(range(self.grid.count())):
            self.grid.itemAt(i).widget().setParent(None)
        n = 0
        for w, f in self.cards:
            if self.saved_only and not self.app.progress.is_saved(w["word"]):
                continue
            if q and q not in w["word"].lower() and q not in w["meaning"].lower():
                continue
            self.grid.addWidget(f, n // 3, n % 3)
            f.show()
            n += 1
        self.shown = n
        self.empty.setVisible(n == 0)


