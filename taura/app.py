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
