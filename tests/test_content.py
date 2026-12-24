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
