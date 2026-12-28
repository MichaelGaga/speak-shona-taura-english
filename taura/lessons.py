"""Turns course content into the cards the lesson player shows, quiz questions included."""
from __future__ import annotations

import random

from . import content, grammar

QUESTION_KINDS = ("pick", "talk", "turn", "build", "type")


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
    rule = grammar.rule_for(direction, lesson)
    if rule:
        cards = [rule_card(rule)] + cards + [dict(turn_card(t, rng), rule=rule["rule"]) for t in rule.get("turn", [])]
        cards += [dict(build_card(b, rng), timeline=rule.get("timeline")) for b in rule.get("build", [])]
    return cards


def rule_card(rule: dict) -> dict:
    return {"kind": "rule", "rule": rule["rule"], "when": rule["when"], "pairs": rule["pairs"],
            "note": rule.get("note", ""), "timeline": rule.get("timeline")}


def turn_card(t, rng: random.Random) -> dict:
    """Your turn: use the rule on a word you haven't met. The right option is listed first in the data."""
    parts, meaning, ask, options, why = t
    opts = list(options)
    rng.shuffle(opts)
    return {"kind": "turn", "parts": parts, "meaning": meaning, "ask": ask, "options": opts,
            "answer": opts.index(options[0]), "why": why, "key": None, "speak": options[0]}


def build_card(b, rng: random.Random) -> dict:
    """Build it: tap the pieces in order."""
    say, right, extra, text, why = b
    pieces = list(right) + list(extra)
    rng.shuffle(pieces)
    return {"kind": "build", "say": say, "pieces": pieces, "answer": list(right), "text": text, "why": why,
            "key": None}


# -- flashcards: the learner's own words --------------------------------------------------------
def flash_word(direction: str, c: dict) -> dict:
    """A flashcard as a word-bank entry: the word in the language being learnt, the meaning in the other."""
    d = content.DIRECTIONS[direction]
    return {"word": c[d["target"]], "meaning": c[d["ui"]], "tip": c.get("note", ""), "lesson": None,
            "skill": "flash", "mine": True, "id": c["id"]}


def full_bank(direction: str, progress) -> list[dict]:
    """The course's words plus the learner's own flashcards that they put in the Word bank."""
    bank = content.word_bank(direction)
    seen = {w["word"].lower().strip(" .?!") for w in bank}
    for c in progress.flash_cards():
        if not c.get("bank"):
            continue
        w = flash_word(direction, c)
        k = w["word"].lower().strip(" .?!")
        if k and k not in seen:
            seen.add(k)
            bank.append(w)
    bank.sort(key=lambda w: w["word"].lower())
    return bank


def flash_study_cards(direction: str, progress, limit: int = 20) -> list[dict]:
    return [{"kind": "flash", "id": c["id"], **{k: v for k, v in flash_word(direction, c).items() if k != "id"}}
            for c in progress.flash_due()[:limit]]


def flash_quiz_cards(direction: str, progress, rng: random.Random | None = None, limit: int = 10) -> list[dict]:
    """Mixed questions on the learner's own words: pick the meaning, listen and pick, or type the word."""
    rng = rng or random.Random()
    mine = [flash_word(direction, c) for c in progress.flash_cards()]
    rng.shuffle(mine)
    mine = mine[:limit]
    bank = content.word_bank(direction) + mine
    out = []
    kinds = [("what_means", "listen_pick", "type")[i % 3] for i in range(len(mine))]
    if len(mine) >= 2 and "type" not in kinds:
        kinds[-1] = "type"          # every quiz has you write at least one word
    for w, kind in zip(mine, kinds):
        if kind == "type":
            out.append({"kind": "type", "prompt": w["meaning"], "answer": w["word"], "speak": w["word"],
                        "key": None})
        else:
            c = pick_card(w, kind, bank, rng, near=mine)
            c["key"] = None
            out.append(c)
    return out


def nice_date(iso: str | None, s: dict) -> str:
    """Today, or the day with the month spelled out: 4-Jan-2027."""
    from datetime import datetime
    if not iso:
        return s["today_word"]
    d = datetime.fromisoformat(iso)
    if d.date() <= datetime.now().date():
        return s["today_word"]
    return f"{d.day}-{d.strftime('%b')}-{d.year}"


def same_answer(a: str, b: str) -> bool:
    """Typed answers: ignore case, extra spaces and end punctuation."""
    def norm(x):
        return " ".join(x.lower().replace("’", "'").strip(" .?!").split())
    return norm(a) == norm(b)


def practice_cards(direction: str, kind: str, progress, rng: random.Random | None = None) -> list[dict]:
    """kind is ear, mixed, saved or again. Returns up to 5 (ear, mixed) or 8 (saved, again) questions."""
    rng = rng or random.Random()
    bank = full_bank(direction, progress) if kind == "saved" else content.word_bank(direction)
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
