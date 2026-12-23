import random
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from taura import content, lessons  # noqa: E402
from taura.progress import Progress  # noqa: E402


def test_both_courses_have_six_units_worth_of_path():
    for d in content.COURSES:
        assert lessons.path_total(d) == 24


def test_every_lesson_builds_questions_with_one_right_answer():
    for d in content.COURSES:
        for _id, _u, _l, _unit, lesson in content.all_lessons(d):
            cards = lessons.lesson_cards(d, lesson, random.Random(1))
            picks = [c for c in cards if c["kind"] == "pick"]
            assert picks, f"{d} {lesson['title']} has no questions"
            for c in picks:
                assert len(set(o.lower() for o in c["options"])) == len(c["options"])
                assert 0 <= c["answer"] < len(c["options"])


def test_conversations_have_valid_answers():
    for d in content.COURSES:
        for talk in content.COURSES[d]["talks"]:
            for step in talk["steps"]:
                assert 0 <= step[4] < len(step[3])


def test_every_ui_word_exists_in_both_languages():
    assert set(content.STRINGS["en"]) == set(content.STRINGS["sn"])


def test_progress_is_kept_per_direction(tmp_path):
    p = Progress(tmp_path / "p.json")
    p.set_direction("sn2en")
    p.mark_done("u1l1", 3, 4)
    p.set_direction("en2sn")
    assert not p.is_done("u1l1")
    p2 = Progress(tmp_path / "p.json")
    assert "u1l1" in p2.side("sn2en")["done"]
    assert p2.streak() == 1


def test_practice_sets(tmp_path):
    p = Progress(tmp_path / "p.json")
    p.set_direction("en2sn")
    assert len(lessons.practice_cards("en2sn", "mixed", p, random.Random(2))) == 5
    assert lessons.practice_cards("en2sn", "saved", p) == []
    p.toggle_saved("amai")
    assert len(lessons.practice_cards("en2sn", "saved", p)) == 1
