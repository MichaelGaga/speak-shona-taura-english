"""Starts Taura. Taura.exe --selftest <folder> runs every screen and writes pictures and selftest.txt there."""
from __future__ import annotations

import os
import sys
import tempfile
import traceback
from pathlib import Path

from PySide6.QtCore import QTimer
from PySide6.QtGui import QFontDatabase
from PySide6.QtWidgets import QApplication

from . import __version__
from .paths import asset


def _setup(app: QApplication) -> None:
    for f in ("Inter-Regular.ttf", "Inter-SemiBold.ttf", "Inter-Bold.ttf"):
        QFontDatabase.addApplicationFont(str(asset("fonts", f)))
    from .ui.theme import STYLE
    app.setStyleSheet(STYLE)
    app.setApplicationName("Taura")
    app.setApplicationVersion(__version__)


def main(argv=None) -> int:
    argv = list(sys.argv if argv is None else argv)
    if "--selftest" in argv:
        out = Path(argv[argv.index("--selftest") + 1]) if len(argv) > argv.index("--selftest") + 1 else Path("selftest")
        return selftest(out)
    if sys.platform == "win32":
        try:
            import ctypes
            ctypes.windll.shell32.SetCurrentProcessExplicitAppUserModelID("MikesModdingWorkshop.Taura")
        except Exception:  # noqa: BLE001
            pass
    app = QApplication(argv)
    _setup(app)
    from .ui.main import MainWindow
    win = MainWindow()
    win.show()
    return app.exec()


def selftest(out: Path) -> int:
    """Goes through both directions: picker, every tab, a whole lesson, a conversation, practice and the guide."""
    out.mkdir(parents=True, exist_ok=True)
    log = []
    os.environ["TAURA_DATA_DIR"] = tempfile.mkdtemp(prefix="taura-selftest-")
    app = QApplication(sys.argv[:1])
    _setup(app)
    from . import content, lessons
    from .progress import Progress
    from .ui.main import MainWindow

    result = {"code": 1}

    def shot(win, name):
        app.processEvents()
        win.grab().save(str(out / f"{name}.png"))
        log.append(f"picture {name}.png")

    def run():
        try:
            win = MainWindow(Progress())
            win.resize(1320, 900)
            win.show()
            app.processEvents()
            shot(win, "01-picker")
            n = 1
            from . import updater
            for d in ("en2sn", "sn2en"):    # the update bar, in both languages
                win.progress.set_direction(d)
                win.build(d)
                win.update_bar.on_checked(updater.Release("9.9.9", updater.DOWNLOADS + "latest/x.exe", 1), quiet=True)
                assert win.update_bar.isVisible() and "9.9.9" in win.update_bar.msg.text(), "update bar did not show"
                n += 1
                shot(win, f"{n:02d}-update-bar-{d}")
                win.update_bar.hide()
            win.show_picker()
            log.append("update bar shows for a newer version, in both languages")
            for d in ("sn2en", "en2sn"):
                tag = "shona-to-english" if d == "sn2en" else "english-to-shona"
                win.on_pick(d)
                app.processEvents()
                assert win.guide is not None, "guide did not open on first use"
                steps = len(content.GUIDE[win.ui_lang])
                for step in range(steps):
                    if step in (0, steps - 1):
                        n += 1
                        shot(win, f"{n:02d}-{tag}-guide-{step + 1}")
                    win.guide.go(1)
                win.close_guide()
                n += 1
                shot(win, f"{n:02d}-{tag}-today")
                today = win.tab_pages["today"]
                assert today.next_up["why"] == "why_start", "first next step is not the start"
                # Start on Today: a whole lesson, one wrong answer that must come back at the end
                win.start_next()
                first_id = win.player.item_id
                kinds_seen, wrong_done = set(), False
                start_len = len(win.player.cards)
                while win.player.i < len(win.player.cards):
                    c = win.player.cards[win.player.i]
                    if c["kind"] not in kinds_seen:
                        kinds_seen.add(c["kind"])
                        n += 1
                        shot(win, f"{n:02d}-{tag}-lesson-{c['kind']}")
                    if c["kind"] in ("pick", "talk"):
                        if not wrong_done and c["kind"] == "pick":
                            wrong_done = True
                            win.player.choose((c["answer"] + 1) % len(c["options"]))
                            n += 1
                            shot(win, f"{n:02d}-{tag}-lesson-wrong-answer")
                        else:
                            win.player.choose(c["answer"])
                            if c.get("again") and "again" not in kinds_seen:
                                kinds_seen.add("again")
                                n += 1
                                shot(win, f"{n:02d}-{tag}-lesson-asked-again")
                    win.player.forward()
                assert len(win.player.cards) == start_len + 1, "missed question did not come back"
                n += 1
                shot(win, f"{n:02d}-{tag}-lesson-done")
                assert win.progress.is_done(first_id), "lesson was not saved as done"
                log.append(f"{d}: first lesson finished, missed question asked again, saved")
                # every lesson in every skill opens
                for lid, _skill, _i, _lesson in content.all_lessons(d):
                    win.open_item(lid)
                    assert win.player.cards, f"{lid} has no cards"
                log.append(f"{d}: all {content.total_lessons(d)} lessons open")
                # Today now picks another skill
                win.show_tab("today")
                nu = win.tab_pages["today"].next_up
                assert nu["kind"] == "lesson" and nu["skill"] != "sounds", f"next step did not move on: {nu}"
                n += 1
                shot(win, f"{n:02d}-{tag}-today-after")
                log.append(f"{d}: Today moved on to {nu['skill']}")
                # each skill page, and the quick check on Grammar skipping what's known
                for skill in content.SKILL_KEYS:
                    win.show_tab(skill)
                    n += 1
                    shot(win, f"{n:02d}-{tag}-{skill}")
                win.show_tab("grammar")
                win.open_check("grammar")
                n += 1
                shot(win, f"{n:02d}-{tag}-quick-check")
                for k in range(len(win.player.cards)):
                    c = win.player.cards[win.player.i]
                    win.player.choose(c["answer"] if k < 3 else (c["answer"] + 1) % len(c["options"]))
                    win.player.forward()
                n += 1
                shot(win, f"{n:02d}-{tag}-quick-check-done")
                assert all(win.progress.is_done(content.lesson_id("grammar", i)) for i in range(3)), "check did not skip"
                assert not win.progress.is_done(content.lesson_id("grammar", 3)), "check skipped too far"
                log.append(f"{d}: quick check skipped the 3 known Grammar lessons and stopped at the first miss")
                # a grammar level: the rule, your turn on new words, build it (one wrong of each comes back)
                win.open_item("grammar7")
                kinds_seen, start_len = set(), len(win.player.cards)
                wrong = {"turn": False, "build": False}
                assert win.player.cards[0]["kind"] == "rule", "grammar level does not open with its rule"
                while win.player.i < len(win.player.cards):
                    c = win.player.cards[win.player.i]
                    if c["kind"] not in kinds_seen:
                        kinds_seen.add(c["kind"])
                        n += 1
                        shot(win, f"{n:02d}-{tag}-grammar-{c['kind']}")
                    if c["kind"] in ("pick", "turn"):
                        if c["kind"] == "turn" and not wrong["turn"]:
                            wrong["turn"] = True
                            win.player.choose((c["answer"] + 1) % len(c["options"]))
                            n += 1
                            shot(win, f"{n:02d}-{tag}-grammar-turn-wrong")
                        else:
                            win.player.choose(c["answer"])
                    elif c["kind"] == "build":
                        order = [c["pieces"].index(p) for p in c["answer"]]
                        if not wrong["build"]:
                            wrong["build"] = True
                            order = list(reversed(order))
                        else:
                            win.player.tap_piece(order[0])
                            win.player.undo_piece()
                        for k in order:
                            win.player.tap_piece(k)
                        n += 1
                        shot(win, f"{n:02d}-{tag}-grammar-build-{'right' if win.player.answers[win.player.i]['ok'] else 'wrong'}")
                    win.player.forward()
                assert {"rule", "turn", "build"} <= kinds_seen, f"grammar cards missing: {kinds_seen}"
                assert len(win.player.cards) == start_len + 2, "missed turn and build did not come back"
                assert win.progress.is_done("grammar7"), "grammar level not saved"
                log.append(f"{d}: grammar level opens with its rule; your turn and build it work, misses come back")
                for gi in range(len(content.SKILLS[d]["grammar"])):
                    cs = lessons.cards_for(d, content.SKILLS[d]["grammar"][gi])
                    assert cs[0]["kind"] == "rule" and any(x["kind"] == "build" for x in cs), f"grammar{gi + 1} lacks rule"
                # a conversation
                talk = next(lid for lid, sk, _i, ls in content.all_lessons(d) if ls.get("talk"))
                win.open_item(talk)
                n += 1
                shot(win, f"{n:02d}-{tag}-conversation")
                win.player._close()
                # word bank, saved words, review
                win.show_tab("wordbank")
                wp = win.tab_pages["wordbank"]
                bank = content.word_bank(d)
                n += 1
                shot(win, f"{n:02d}-{tag}-wordbank")
                wp.search.setText(bank[0]["meaning"][:4])
                assert wp.shown >= 1, "word bank search found nothing"
                win.progress.toggle_saved(bank[0]["word"])
                for kind in ("saved", "again", "mixed", "ear"):
                    win.open_practice(kind)
                    assert win.player.cards, f"practice {kind} gave no questions"
                log.append(f"{d}: word bank search, saved words and reviews work")
                # flashcards: add, fix, delete, study, quiz, and own words in the Word bank
                win.show_tab("flash")
                fp = win.tab_pages["flash"]
                before = len(win.progress.flash_cards())
                n += 1
                shot(win, f"{n:02d}-{tag}-flashcards-empty" if not before else f"{n:02d}-{tag}-flashcards")
                fp.submit()
                assert len(win.progress.flash_cards()) == before, "empty card was added"
                new = [("sadza", "thick maize porridge", "Eaten with relish, usavi", True),
                       ("usavi", "relish (meat or vegetables)", "", True),
                       ("mbuya", "grandmother", "", False), ("kudya", "to eat", "", True)]
                for sn, en, note, bk in new:
                    fp.fields["sn"].setText(f"{sn}{'' if d == 'sn2en' else ' '}")
                    fp.fields["en"].setText(en)
                    fp.fields["note"].setText(note)
                    fp.bank_box.setChecked(bk)
                    fp.submit()
                fp = win.tab_pages["flash"]
                assert len(win.progress.flash_cards()) == before + 4, "cards were not added"
                mine = win.progress.flash_cards()[-1]
                fp.edit(mine["id"])
                fp.fields["en"].setText("to eat (food)")
                fp.submit()
                assert win.progress.flash(mine["id"])["en"] == "to eat (food)", "edit did not save"
                fp.delete(mine["id"], ask=False)
                assert win.progress.flash(mine["id"]) is None, "delete did not work"
                fp.fields["sn"].setText("ma")
                n += 1
                shot(win, f"{n:02d}-{tag}-flashcards")
                fp.cancel_edit()
                due = len(win.progress.flash_due())
                win.open_flash_study()
                assert len(win.player.cards) == due, "study did not take the due cards"
                first = True
                while win.player.i < len(win.player.cards):
                    if first:
                        n += 1
                        shot(win, f"{n:02d}-{tag}-flash-study-front")
                        win.player.reveal()
                        n += 1
                        shot(win, f"{n:02d}-{tag}-flash-study-answer")
                    win.player.grade("again" if first else "got")
                    first = False
                n += 1
                shot(win, f"{n:02d}-{tag}-flash-study-done")
                assert len(win.progress.flash_due()) == 0, "graded cards are still due"
                st = [Progress.flash_status(c) for c in win.progress.flash_cards()]
                assert "learning" in st, f"no card is learning: {st}"
                win.open_flash_quiz()
                kinds_seen, missed = set(), False
                while win.player.i < len(win.player.cards):
                    c = win.player.cards[win.player.i]
                    if c["kind"] == "type":
                        if not missed:
                            missed = True
                            win.player.type_answer("zzz")
                            n += 1
                            shot(win, f"{n:02d}-{tag}-flash-quiz-type-wrong")
                        else:
                            win.player.type_answer(c["answer"].upper() + " ")
                            assert win.player.answers[win.player.i]["ok"], "typed answer not accepted"
                    else:
                        win.player.choose(c["answer"])
                    kinds_seen.add(c["kind"])
                    win.player.forward()
                assert "type" in kinds_seen and "pick" in kinds_seen, f"quiz kinds: {kinds_seen}"
                win.show_tab("wordbank")
                wp = win.tab_pages["wordbank"]
                wp.search.setText("relish")
                assert wp.shown >= 1, "own word is not in the Word bank"
                wp.search.setText("grandmother")
                own_hidden = all(not w.get("mine") or w["meaning"] != "grandmother"
                                 for w in lessons.full_bank(d, win.progress))
                assert own_hidden, "a card kept out of the Word bank shows there"
                wp.search.setText("relish")
                n += 1
                shot(win, f"{n:02d}-{tag}-wordbank-my-word")
                log.append(f"{d}: flashcards add, fix, delete, study (again/got) and quiz (pick and type) work;"
                           " own words show in the Word bank")
                # voices: every line in the course has a recording, when the recordings were built
                from .speech import recording, voices_dir
                if voices_dir().exists():
                    lines = content.voice_lines(d)
                    missing = [t for lang, t in lines if recording(lang, t) is None]
                    assert not missing, f"{len(missing)} lines have no recording, e.g. {missing[:3]}"
                    import array
                    import wave
                    bad = []
                    for lang, t in lines:      # each recording is a real sound: not silent, not cut off, not endless
                        with wave.open(str(recording(lang, t))) as wf:
                            secs = wf.getnframes() / wf.getframerate()
                            pcm = array.array("h", wf.readframes(wf.getnframes()))
                        if not (0.25 <= secs <= 12) or max((abs(x) for x in pcm), default=0) < 1500:
                            bad.append((lang, t, round(secs, 2)))
                    assert not bad, f"{len(bad)} recordings look wrong, e.g. {bad[:3]}"
                    log.append(f"{d}: all {len(lines)} lines have a voice recording that sounds")
                else:
                    log.append(f"{d}: no voice recordings in this build (Windows voice only)")
                win.show_tab("today")
                if d == "sn2en":
                    win.show_picker()
                    app.processEvents()
            # phone link: the server answers, the phone page loads, and a card added on the phone shows on the PC
            import json as _json
            import urllib.request
            assert win.phone and win.phone.running, f"phone link did not start: {win.phone and win.phone.error}"
            base = f"http://127.0.0.1:{win.phone.port}"

            def fetch(path, body=None):
                req = urllib.request.Request(base + path, data=None if body is None else _json.dumps(body).encode(),
                                             headers={"Content-Type": "application/json"})
                with urllib.request.urlopen(req, timeout=10) as r:
                    data = r.read()
                    return data if not r.headers.get("Content-Type", "").startswith("application/json") else _json.loads(data)
            assert b"app.js" in fetch("/") and b"function start" in fetch("/app.js"), "phone page did not load"
            assert fetch("/img/bird.svg").startswith(b"<svg") and fetch("/img/flag-sn.png")[:4] == b"\x89PNG"
            boot = fetch("/api/boot")
            assert set(boot["directions"]) == {"sn2en", "en2sn"} and "speaker" in boot["icons"]
            for d in ("sn2en", "en2sn"):
                st = fetch(f"/api/state?d={d}")
                assert st["next"]["title"] and len(st["skills"]) == 4
                assert fetch(f"/api/skill?d={d}&skill=grammar")["rows"]
                les = fetch(f"/api/lesson?d={d}&id=grammar2")
                assert les["cards"][0]["kind"] == "rule"
                assert fetch(f"/api/next?d={d}")["cards"] and fetch(f"/api/check?d={d}&skill=vocab")["cards"]
                assert fetch(f"/api/words?d={d}")["words"]
            before = len(win.progress.flash_cards())
            fetch("/api/flash/add", {"d": "en2sn", "sn": "chipunu", "en": "spoon", "note": "", "bank": True})
            assert len(win.progress.flash_cards()) == before + 1, "card added on the phone is not on the PC"
            fl = fetch("/api/flash?d=en2sn")
            assert any(c["word"] == "chipunu" for c in fl["cards"])
            study = fetch("/api/flash/study?d=en2sn")
            assert study["cards"], "nothing to study from the phone"
            fetch("/api/flash/grade", {"d": "en2sn", "id": study["cards"][0]["id"], "grade": "got"})
            before_done = win.progress.side("en2sn")["done"][:]
            fetch("/api/finish", {"d": "en2sn", "item_id": "speaking1", "right": 4, "total": 4})
            assert "speaking1" in win.progress.side("en2sn")["done"] or "speaking1" in before_done
            assert win.progress.direction == "en2sn", "phone changed the PC's direction"
            try:
                fetch("/../taura/app.py")
                raise AssertionError("phone link served a file outside the page folder")
            except urllib.error.HTTPError:
                pass
            dlg = win.show_phone_link()
            app.processEvents()
            n += 1
            dlg.grab().save(str(out / f"{n:02d}-phone-link.png"))
            log.append(f"picture {n:02d}-phone-link.png")
            dlg.accept()
            n += 1
            shot(win, f"{n:02d}-footer-phone-link")
            log.append(f"phone link works at {win.phone.url}: page, pictures, every tab's data, a card added and graded"
                       " from the phone shows on the PC, nothing outside the page folder")
            # close to tray: the X hides Taura and the phone link keeps going; Quit really closes
            if win.tray:
                win.close()
                app.processEvents()
                assert not win.isVisible() and win.phone.running, "close did not go to the tray"
                assert fetch("/api/boot")["version"], "phone link stopped when Taura went to the tray"
                win.bring_back()
                app.processEvents()
                assert win.isVisible(), "Open Taura did not bring the window back"
                win.set_close_to_tray(False)
                assert not win.close_to_tray
                win.set_close_to_tray(True)
                log.append("close to tray: the X hides Taura, the phone link keeps answering, Open Taura brings it back")
            else:
                log.append("close to tray: no system tray on this machine (skipped)")
            p2 = Progress()
            assert p2.side("sn2en")["done"] and p2.side("en2sn")["done"], "progress not kept per direction"
            log.append("progress kept separately for each direction")
            result["code"] = 0
            log.append("SELF-TEST PASSED")
        except Exception:  # noqa: BLE001
            log.append("SELF-TEST FAILED")
            log.append(traceback.format_exc())
        finally:
            (out / "selftest.txt").write_text("\n".join(log), encoding="utf-8")
            app.quit()

    QTimer.singleShot(200, run)
    app.exec()
    return result["code"]
