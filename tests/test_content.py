import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from taura import adaptive, content, lessons  # noqa: E402
from taura.progress import Progress  # noqa: E402


def test_every_skill_has_lessons_both_ways():
    for d in content.DIRECTIONS:
        for k in content.SKILL_KEYS:
            assert len(content.SKILLS[d][k]) >= 4, (d, k)


def test_every_lesson_builds_questions_with_one_right_answer():
    for d in content.DIRECTIONS:
        for _id, _skill, _i, lesson in content.all_lessons(d):
            cards = lessons.cards_for(d, lesson, random.Random(1))
            asks = [c for c in cards if c["kind"] in ("pick", "talk")]
            assert asks, f"{d} {lesson['title']} has no questions"
            for c in asks:
                assert len(set(o.lower() for o in c["options"])) == len(c["options"])
                assert 0 <= c["answer"] < len(c["options"])


def test_every_ui_word_exists_in_both_languages():
    assert set(content.STRINGS["en"]) == set(content.STRINGS["sn"])


def test_next_up_starts_with_sounds_then_moves_to_the_skill_behind(tmp_path):
    p = Progress(tmp_path / "p.json")
    p.set_direction("en2sn")
    nu = adaptive.next_up("en2sn", p)
    assert nu["lid"] == "sounds1" and nu["why"] == "why_start"
    p.mark_done("sounds1", 9, 10)
    nu = adaptive.next_up("en2sn", p)
    assert nu["skill"] != "sounds" and nu["kind"] == "lesson"


def test_next_up_redoes_a_bad_lesson_and_reviews_misses(tmp_path):
    p = Progress(tmp_path / "p.json")
    p.set_direction("sn2en")
    p.mark_done("vocab1", 2, 10)
    assert adaptive.next_up("sn2en", p)["lid"] == "vocab1"
    for w in ("mother", "father", "child"):
        p.add_mistake(w)
    assert adaptive.next_up("sn2en", p)["kind"] == "review"


def test_progress_is_kept_per_direction(tmp_path):
    p = Progress(tmp_path / "p.json")
    p.set_direction("sn2en")
    p.mark_done("sounds1", 3, 4)
    p.set_direction("en2sn")
    assert not p.is_done("sounds1")
    p2 = Progress(tmp_path / "p.json")
    assert "sounds1" in p2.side("sn2en")["done"]


def test_quick_check_has_one_question_per_lesson():
    for d in content.DIRECTIONS:
        for k in content.SKILL_KEYS:
            cards = lessons.check_cards(d, k, random.Random(3))
            assert cards and all(c.get("lid") for c in cards)


def test_voice_lines_cover_words_in_both_languages():
    lines = content.voice_lines("sn2en")
    assert ("en", "mother") in lines and ("sn", "amai") in lines


def test_every_grammar_level_has_a_rule_turn_and_build():
    import random
    from taura import grammar, lessons
    for d in content.DIRECTIONS:
        for lesson in content.SKILLS[d]["grammar"]:
            r = grammar.rule_for(d, lesson)
            assert r, f"{d} {lesson['title']} has no rule"
            assert r["rule"] and r["when"] and r["pairs"] and r["turn"] and r["build"]
            for parts, _m, ask, options, why in r["turn"]:
                assert len(set(options)) == len(options) == 3 and ask and why
            for say, right, extra, text, why in r["build"]:
                assert not set(right) & set(extra), f"{say}: an extra piece is also a right piece"
            cards = lessons.cards_for(d, lesson, random.Random(3))
            assert cards[0]["kind"] == "rule"
            for c in cards:
                if c["kind"] == "turn":
                    assert c["options"][c["answer"]] in [t[3][0] for t in r["turn"]]
                if c["kind"] == "build":
                    assert sorted(c["pieces"]) == sorted(c["answer"] + next(b[2] for b in r["build"] if b[0] == c["say"]))


def test_flashcards_schedule_and_word_bank(tmp_path):
    from datetime import datetime, timedelta
    from taura import lessons
    from taura.progress import Progress
    p = Progress(tmp_path / "p.json")
    p.set_direction("en2sn")
    a = p.add_flash("usavi", "relish", "with sadza")
    b = p.add_flash("mbuya", "grandmother", bank=False)
    assert [c["id"] for c in p.flash_due()] == [a["id"], b["id"]]
    now = datetime(2027, 1, 1, 9, 0)
    p.grade_flash(a["id"], "got", now)
    assert p.flash(a["id"])["due"].startswith("2027-01-05") and Progress.flash_status(p.flash(a["id"])) == "learning"
    p.grade_flash(a["id"], "got", now)
    assert Progress.flash_status(p.flash(a["id"])) == "known"
    p.grade_flash(b["id"], "again", now)
    assert p.flash(b["id"])["box"] == 0 and len(p.flash_due(now + timedelta(minutes=11))) == 1
    bank = lessons.full_bank("en2sn", p)
    assert any(w["word"] == "usavi" and w.get("mine") for w in bank)
    assert not any(w["word"] == "mbuya" and w.get("mine") for w in bank)
    sn2en = lessons.full_bank("sn2en", p)
    assert any(w["word"] == "relish" and w["meaning"] == "usavi" for w in sn2en)
    quiz = lessons.flash_quiz_cards("en2sn", p)
    assert any(c["kind"] == "type" for c in quiz) and lessons.same_answer(" USAVI. ", "usavi")
    p2 = Progress(tmp_path / "p.json")
    assert len(p2.flash_cards()) == 2


def test_phone_page_script_is_valid():
    import shutil
    import subprocess
    from pathlib import Path
    node = shutil.which("node")
    if not node:
        return
    js = Path(__file__).resolve().parent.parent / "assets" / "web" / "app.js"
    r = subprocess.run([node, "--check", str(js)], capture_output=True, text=True)
    assert r.returncode == 0, r.stderr


def test_phone_api_shares_progress(tmp_path):
    from taura.progress import Progress
    from taura.webserver import Api
    p = Progress(tmp_path / "p.json")
    p.set_direction("sn2en")
    api = Api(p)
    st = api.state({"d": "en2sn"})
    assert st["next"]["title"] and p.direction == "sn2en"
    api.finish({"d": "en2sn", "item_id": "sounds1", "right": 3, "total": 4})
    assert "sounds1" in p.side("en2sn")["done"] and "sounds1" not in p.side("sn2en")["done"]
    api.flash_add({"sn": "sadza", "en": "porridge"})
    assert api.flash({"d": "sn2en"})["cards"][0]["word"] == "porridge"
