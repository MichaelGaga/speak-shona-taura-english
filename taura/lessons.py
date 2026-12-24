"""Turns course content into the cards the lesson player shows, quiz questions included."""
from __future__ import annotations

import random

from . import content


def _words_of(lesson) -> list[dict]:
    return [{"word": c[1], "meaning": c[2], "tip": c[3]} for c in lesson["cards"] if c[0] == "word"]


def _options(right: str, pool: list[str], rng: random.Random, n: int = 3) -> tuple[list[str], int]:
    others = [p for p in dict.fromkeys(pool) if p.strip(" .?!").lower() != right.strip(" .?!").lower()]
    rng.shuffle(others)
    opts = others[: n - 1] + [right]
    rng.shuffle(opts)
    return opts, opts.index(right)


def pick_card(w: dict, mode: str, bank: list[dict], rng: random.Random, near: list[dict] | None = None) -> dict:
    """One multiple-choice question about word w. near words are preferred as wrong answers."""
    near = [x for x in (near or []) if x["word"] != w["word"]]
    rest = [x for x in bank if x["word"] != w["word"] and x not in near]
    rng.shuffle(rest)
    pool = near + rest
    if mode == "what_means":
        opts, ans = _options(w["meaning"], [x["meaning"] for x in pool], rng)
        return {"kind": "pick", "mode": mode, "prompt": w["word"], "speak": w["word"], "options": opts,
                "answer": ans, "key": w["word"]}
    if mode == "listen_pick":
        opts, ans = _options(w["word"], [x["word"] for x in pool], rng)
        return {"kind": "pick", "mode": mode, "prompt": "", "speak": w["word"], "options": opts,
                "answer": ans, "key": w["word"]}
    opts, ans = _options(w["word"], [x["word"] for x in pool], rng)
    return {"kind": "pick", "mode": "how_say", "prompt": w["meaning"], "speak": None, "options": opts,
            "answer": ans, "key": w["word"]}


def lesson_cards(direction: str, lesson: dict, rng: random.Random | None = None) -> list[dict]:
    rng = rng or random.Random()
    cards = []
    for c in lesson["cards"]:
        if c[0] == "sound":
            cards.append({"kind": "sound", "big": c[1], "label": c[2], "tip": c[3]})
        else:
            cards.append({"kind": "word", "word": c[1], "meaning": c[2], "tip": c[3]})
    words = _words_of(lesson)
    bank = content.word_bank(direction)
    sounds = [c for c in cards if c["kind"] == "sound"]
    labels = list(dict.fromkeys(s["label"] for s in sounds))
    if len(labels) >= 2:
        for s in sounds[:3]:
            opts, ans = _options(s["label"], labels, rng)
            cards.append({"kind": "pick", "mode": "listen_pick", "prompt": "", "speak": s["big"],
                          "options": opts, "answer": ans, "key": s["big"], "sound": True})
    modes = ["what_means", "how_say"]
    for i, w in enumerate(words):
        cards.append(pick_card(w, modes[i % 2], bank, rng, near=words))
    return cards


def practice_cards(direction: str, kind: str, progress, rng: random.Random | None = None) -> list[dict]:
    """kind is ear, mixed, saved or again. Returns up to 5 (ear, mixed) or 8 (saved, again) questions."""
    rng = rng or random.Random()
    bank = content.word_bank(direction)
    by_word = {w["word"]: w for w in bank}
    if kind == "saved":
        pool = [by_word[w] for w in progress.side()["saved"] if w in by_word]
    elif kind == "again":
        pool = [by_word[w] for w in progress.side()["mistakes"] if w in by_word]
    else:
        done = set(progress.side()["done"])
        pool = [w for w in bank if w["lesson"] in done] or bank[:20]
    pool = list(pool)
    rng.shuffle(pool)
    pool = pool[: (8 if kind in ("saved", "again") else 5)]
    if kind == "ear":
        return [pick_card(w, "listen_pick", bank, rng) for w in pool]
    modes = ["what_means", "how_say"]
    return [pick_card(w, modes[i % 2], bank, rng) for i, w in enumerate(pool)]


def talk_cards(talk: dict) -> list[dict]:
    return [{"kind": "talk", "who": talk["who"], "line": s[0], "meaning": s[1], "prompt": s[2],
             "options": list(s[3]), "answer": s[4], "key": None} for s in talk["steps"]]


def cards_for(direction: str, lesson: dict, rng: random.Random | None = None) -> list[dict]:
    """The cards for any lesson: a conversation, or teaching cards followed by questions."""
    if lesson.get("talk"):
        return talk_cards(lesson["talk"])
    return lesson_cards(direction, lesson, rng)


def check_cards(direction: str, skill: str, rng: random.Random | None = None) -> list[dict]:
    """Quick check: one question per lesson in the skill (up to 8), each tagged with its lesson id."""
    rng = rng or random.Random()
    bank = content.word_bank(direction)
    out = []
    for i, lesson in enumerate(content.SKILLS[direction][skill][:8]):
        lid = content.lesson_id(skill, i)
        if lesson.get("talk"):
            c = talk_cards(lesson["talk"])[0]
        else:
            words = _words_of(lesson)
            if words:
                c = pick_card(rng.choice(words), "what_means", bank, rng, near=words)
            else:
                qs = [x for x in lesson_cards(direction, lesson, rng) if x["kind"] == "pick"]
                if not qs:
                    continue
                c = qs[0]
        c["lid"] = lid
        c["check"] = True
        out.append(c)
    return out
