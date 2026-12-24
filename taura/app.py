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
    from .ui.pages import path_items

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
                for step in range(len(content.GUIDE[win.ui_lang])):
                    if step in (0, 4):
                        n += 1
                        shot(win, f"{n:02d}-{tag}-guide-{step + 1}")
                    win.guide.go(1)
                win.close_guide()
                n += 1
                shot(win, f"{n:02d}-{tag}-learn")
                # a whole lesson, answering every question right
                items = path_items(d)
                win.open_item(items[0]["id"])
                kinds_seen = set()
                while win.player.i < len(win.player.cards):
                    c = win.player.cards[win.player.i]
                    if c["kind"] not in kinds_seen:
                        kinds_seen.add(c["kind"])
                        n += 1
                        shot(win, f"{n:02d}-{tag}-lesson-{c['kind']}")
                    if c["kind"] in ("pick", "talk"):
                        wrong = (c["answer"] + 1) % len(c["options"])
                        if "wrong" not in kinds_seen and c["kind"] == "pick" and not c.get("sound"):
                            kinds_seen.add("wrong")
                            win.player.choose(wrong)
                            n += 1
                            shot(win, f"{n:02d}-{tag}-lesson-wrong-answer")
                        else:
                            win.player.choose(c["answer"])
                    win.player.forward()
                n += 1
                shot(win, f"{n:02d}-{tag}-lesson-done")
                assert win.progress.is_done(items[0]["id"]), "lesson was not saved as done"
                if "wrong" in kinds_seen:
                    assert win.progress.side()["mistakes"], "wrong answer was not kept for Try again"
                log.append(f"{d}: lesson '{items[0]['title']}' finished and saved")
                # every lesson and conversation opens
                for it in items:
                    win.open_item(it["id"])
                    assert win.player.cards, f"{it['id']} has no cards"
                log.append(f"{d}: all {len(items)} lessons and conversations open")
                # a conversation
                talk_id = lessons.talk_id(0)
                win.open_item(talk_id)
                n += 1
                shot(win, f"{n:02d}-{tag}-conversation")
                win.player.choose(win.player.cards[0]["answer"])
                n += 1
                shot(win, f"{n:02d}-{tag}-conversation-answered")
                win.player._close()
                for t in ("practice", "words", "talk"):
                    win.show_tab(t)
                    n += 1
                    shot(win, f"{n:02d}-{tag}-{t}")
                wp = win.tab_pages["words"]
                bank = content.word_bank(d)
                wp.search.setText(bank[0]["meaning"][:4])
                assert wp.shown >= 1, "word bank search found nothing"
                n += 1
                shot(win, f"{n:02d}-{tag}-words-search")
                win.progress.toggle_saved(bank[0]["word"])
                for kind in ("ear", "mixed", "saved", "again"):
                    win.show_tab("practice")
                    win.open_practice(kind)
                    assert win.player.cards, f"practice {kind} gave no questions"
                    if kind == "ear":
                        n += 1
                        shot(win, f"{n:02d}-{tag}-practice-ear")
                log.append(f"{d}: tabs, search, saved words and all four practice sets work")
                win.show_tab("learn")
                n += 1
                shot(win, f"{n:02d}-{tag}-learn-after")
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
