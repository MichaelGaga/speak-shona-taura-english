"""Picks the learner's next step, so the Today screen only ever shows one thing to do.

Rules, in order:
  1. Three or more missed words waiting  ->  review them.
  2. The last lesson went badly (under 70%)  ->  do it again.
  3. Otherwise the skill that is furthest behind gets its next new lesson.
  4. Everything done  ->  review missed words, or a mixed review.
"""
from __future__ import annotations

from . import content

REVIEW_AT = 3
REDO_BELOW = 0.7


def skill_progress(direction: str, progress, skill: str) -> tuple[int, int]:
    lessons = content.SKILLS[direction][skill]
    done = sum(progress.is_done(content.lesson_id(skill, i)) for i in range(len(lessons)))
    return done, len(lessons)


def next_up(direction: str, progress) -> dict:
    """{"kind": "lesson" | "review" | "mixed", "lid", "skill", "why", "n"}"""
    side = progress.side()
    misses = len(side["mistakes"])
    if misses >= REVIEW_AT:
        return {"kind": "review", "lid": None, "skill": None, "why": "why_review", "n": misses}
    last = side.get("last")
    if last and not last.startswith(("practice", "check")):
        sc = side["scores"].get(last)
        if sc and sc[1] and sc[0] / sc[1] < REDO_BELOW:
            _lid, skill, _i, _lesson = content.find_lesson(direction, last)
            return {"kind": "lesson", "lid": last, "skill": skill, "why": "why_weak", "n": sc[1] - sc[0]}
    ratios = {}
    for skill in content.SKILL_KEYS:
        done, total = skill_progress(direction, progress, skill)
        if done < total:
            ratios[skill] = done / total
    if not ratios:
        if misses:
            return {"kind": "review", "lid": None, "skill": None, "why": "why_review", "n": misses}
        return {"kind": "mixed", "lid": None, "skill": None, "why": "all_done", "n": 0}
    if not side["done"]:
        skill, why = content.SKILL_KEYS[0], "why_start"
    else:
        last_skill = None
        if last and not last.startswith(("practice", "check")):
            last_skill = content.find_lesson(direction, last)[1]
        order = sorted(ratios, key=lambda k: (ratios[k], k == last_skill, content.SKILL_KEYS.index(k)))
        skill = order[0]
        best = max(skill_progress(direction, progress, k)[0] / skill_progress(direction, progress, k)[1]
                   for k in content.SKILL_KEYS)
        why = "why_behind" if best - ratios[skill] >= 0.25 else "why_new"
    lessons = content.SKILLS[direction][skill]
    i = next(i for i in range(len(lessons)) if not progress.is_done(content.lesson_id(skill, i)))
    return {"kind": "lesson", "lid": content.lesson_id(skill, i), "skill": skill, "why": why, "n": 0}
