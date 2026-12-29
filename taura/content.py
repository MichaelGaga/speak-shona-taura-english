"""Everything Taura teaches, for both directions.

Two courses share one shape:
  sn2en  a Shona speaker learning English. Menus are in Shona.
  en2sn  an English speaker learning Shona. Menus are in English (the old Taura Zezuru course).

A lesson is a list of cards. Card kinds:
  ("sound", big, label, tip)        say-it-aloud card for a sound
  ("word",  word, meaning, tip)     teaches one word or phrase (word is in the language being learnt)
After the teaching cards the lesson player adds quiz cards on its own, built from the lesson's words.

Shona wording in this file is a first draft and wants a check by a Shona speaker.
"""
from __future__ import annotations

# ---------------------------------------------------------------------------------------------
# Menu and button words. "en" is shown to English speakers, "sn" to Shona speakers.
# ---------------------------------------------------------------------------------------------
STRINGS = {
    "en": {
        "today": "Today", "sounds": "Sounds", "vocab": "Words", "grammar": "Grammar", "speaking": "Speaking",
        "sounds_sub": "Phonics: how each letter and sound is said", "vocab_sub": "Everyday words, by topic",
        "grammar_sub": "Word types, word parts and tenses", "speaking_sub": "Useful phrases and real conversations",
        "next_up": "Next up", "why_start": "A good place to start", "why_new": "Next new lesson in {skill}",
        "why_behind": "{skill} is behind your other skills", "why_weak": "You missed {n} in {skill} last time",
        "why_review": "{n} words you missed are waiting", "review_title": "Review the words you missed",
        "all_done": "You've finished every lesson. Reviews keep it fresh.", "level_of": "Level {n} of {t}",
        "your_skills": "Your skills", "check_title": "Quick check",
        "check_sub": "Already know some of this? Answer a few questions and skip the lessons you know.",
        "check_btn": "Take the quick check", "check_done": "You skipped {n} lessons you already know.",
        "start": "Start", "open": "Open", "do_again": "Do again", "score": "{r} of {t} right",
        "streak_days": "{n} day streak", "repeat_note": "Let's try this one again.",
        "word_count": "{n} words", "talk_count": "{n} of {t} done",
        "learn": "Learn", "practice": "Practice", "words": "Word bank", "talk": "Conversations",
        "unit": "Unit", "lesson": "Lesson", "start_lesson": "Start lesson", "continue": "Continue",
        "back": "Back", "close": "Close", "min": "min", "learning_path": "Learning path",
        "lessons_done": "{done} of {total} lessons", "this_week": "This week", "days": "{n} of 7 days",
        "streak_hint": "Finish a lesson or practice set to start your streak.",
        "streak_on": "Keep it going. Practise once a day.",
        "word_of_day": "Word of the day", "say_aloud": "Say it aloud", "new_word": "New word",
        "play": "Play sound", "rough_voice": "Rough computer voice", "real_voice": "Computer voice",
        "record": "Record yourself", "stop": "Stop", "play_mine": "Play mine", "rec_note": "12 sec max · stays on this PC",
        "no_mic": "No microphone found", "what_means": "What does this mean?", "how_say": "How do you say this?",
        "listen_pick": "Listen. Which one did you hear?", "right": "That's right!", "wrong": "Not quite. The answer is {a}.",
        "lesson_done": "Lesson done", "lesson_done_sub": "You got {r} of {t} right.", "next_lesson": "Next lesson",
        "back_to_path": "Done", "practice_sub": "Pick a short exercise. Each finished set counts towards your streak.",
        "ear": "Ear training", "ear_sub": "Listen to five sounds and pick each one.", "ear_btn": "Start listening",
        "mixed": "Mixed review", "mixed_sub": "Test yourself on five words from the course.", "mixed_btn": "Start review",
        "saved": "Saved words", "saved_sub": "Bookmark words in the word bank to build your own set.",
        "saved_btn": "Practise saved words", "saved_none": "No saved words yet",
        "again": "Try again", "again_sub": "Questions you miss show up here for extra practice.",
        "again_btn": "Practise mistakes", "again_none": "No mistakes yet",
        "words_sub": "Look up words and phrases in Shona or English. Save any you want to practise.",
        "search": "Search words and phrases", "all_words": "All words", "saved_n": "Saved ({n})",
        "nothing_found": "Nothing matches that yet.",
        "talk_sub": "Play one side of a conversation. Try saying each reply aloud before you choose it.",
        "start_talk": "Start conversation", "says": "{who} says", "show_meaning": "Show English",
        "talk_done": "Conversation done", "set_done": "Practice done",
        "coming_from": "Coming from", "switch": "Switch direction", "guide": "Show guide",
        "locked_hint": "Finish the lesson before it to open this one. You can still open it now.",
        "save": "Save", "saved_word": "Saved",
    },
    "sn": {
        "today": "Nhasi", "sounds": "Manzwi", "vocab": "Mazwi", "grammar": "Girama", "speaking": "Kutaura",
        "sounds_sub": "Mataurirwo emavara nemanzwi", "vocab_sub": "Mazwi emazuva ese, nemisoro",
        "grammar_sub": "Mhando dzemazwi, zvikamu zvemazwi nenguva", "speaking_sub": "Mitsara inobatsira nehurukuro chaidzo",
        "next_up": "Chinotevera", "why_start": "Panzvimbo yakanaka yekutangira", "why_new": "Chidzidzo chitsva mu{skill}",
        "why_behind": "{skill} iri shure kwezvimwe", "why_weak": "Wakakanganisa {n} mu{skill} kekupedzisira",
        "why_review": "Mazwi {n} awakakanganisa akakumirira", "review_title": "Dzokorora mazwi awakakanganisa",
        "all_done": "Wapedza zvidzidzo zvese. Dzokorora kuti urangarire.", "level_of": "Danho {n} pa{t}",
        "your_skills": "Unyanzvi hwako", "check_title": "Kuedzwa kupfupi",
        "check_sub": "Unotoziva zvimwe? Pindura mibvunzo mishoma, usvetuke zvidzidzo zvaunoziva.",
        "check_btn": "Tanga kuedzwa", "check_done": "Wasvetuka zvidzidzo {n} zvaunotoziva.",
        "start": "Tanga", "open": "Vhura", "do_again": "Itazve", "score": "{r} pa{t} zvakarurama",
        "streak_days": "Mazuva {n} akatevedzana", "repeat_note": "Ngatiedzei izvi zvakare.",
        "word_count": "Mazwi {n}", "talk_count": "{n} pa{t} zvapera",
        "learn": "Dzidza", "practice": "Dzidzira", "words": "Duramazwi", "talk": "Hurukuro",
        "unit": "Chikamu", "lesson": "Chidzidzo", "start_lesson": "Tanga chidzidzo", "continue": "Enderera",
        "back": "Dzokera", "close": "Vhara", "min": "min", "learning_path": "Nzira yekudzidza",
        "lessons_done": "Zvidzidzo {done} pa{total}", "this_week": "Svondo rino", "days": "Mazuva {n} pa7",
        "streak_hint": "Pedza chidzidzo kana kudzidzira kuti utange.",
        "streak_on": "Enderera mberi. Dzidzira zuva rega rega.",
        "word_of_day": "Izwi ranhasi", "say_aloud": "Zvitaure zvinonzwika", "new_word": "Izwi idzva",
        "play": "Teerera", "rough_voice": "Inzwi recomputer", "real_voice": "Inzwi recomputer",
        "record": "Zvirekodhe", "stop": "Mira", "play_mine": "Teerera rangu", "rec_note": "12 sec · rinogara pacomputer iyi",
        "no_mic": "Hapana maikorofoni", "what_means": "Izwi iri rinorevei?", "how_say": "Unozvitaura sei muChiRungu?",
        "listen_pick": "Teerera. Wanzwa ripi?", "right": "Ndizvo!", "wrong": "Kwete. Mhinduro ndeyekuti {a}.",
        "lesson_done": "Wapedza chidzidzo", "lesson_done_sub": "Wawana {r} pa{t}.", "next_lesson": "Chidzidzo chinotevera",
        "back_to_path": "Zvaita", "practice_sub": "Sarudza chekudzidzira. Chimwe nechimwe chaunopedza chinoverengwa.",
        "ear": "Kudzidzisa nzeve", "ear_sub": "Teerera manzwi mashanu uye usarudze rimwe nerimwe.", "ear_btn": "Tanga kuteerera",
        "mixed": "Dzokorora", "mixed_sub": "Zviedze nemazwi mashanu ekosi.", "mixed_btn": "Tanga kudzokorora",
        "saved": "Mazwi akachengetwa", "saved_sub": "Chengeta mazwi muDuramazwi kuti uve neako.",
        "saved_btn": "Dzidzira mazwi ako", "saved_none": "Hapana mazwi akachengetwa",
        "again": "Edza zvakare", "again_sub": "Mibvunzo yaunokanganisa inouya pano.",
        "again_btn": "Dzidzira zvawakakanganisa", "again_none": "Hapana zvakakanganiswa",
        "words_sub": "Tsvaga mazwi nemitsara muchiShona kana muChiRungu. Chengeta aunoda kudzidzira.",
        "search": "Tsvaga mazwi nemitsara", "all_words": "Mazwi ese", "saved_n": "Akachengetwa ({n})",
        "nothing_found": "Hapana chakawanikwa.",
        "talk_sub": "Taura rutivi rumwe rwehurukuro. Edza kutaura mhinduro usati wasarudza.",
        "start_talk": "Tanga hurukuro", "says": "{who} anoti", "show_meaning": "Ratidza muchiShona",
        "talk_done": "Wapedza hurukuro", "set_done": "Wapedza kudzidzira",
        "coming_from": "Unobva ku", "switch": "Chinja", "guide": "Ratidza gwara",
        "locked_hint": "Pedza chidzidzo chiri pamberi pacho. Unogona kuchivhura zvakadaro.",
        "save": "Chengeta", "saved_word": "Rachengetwa",
    },
}

# The update bar in Shona (a draft, like the rest of the Shona wording). English is in ui/update_bar.py.
UPDATE_SN = {
    "check": "Tsvaga Taura itsva",
    "looking": "Kutsvaga {app} itsva…",
    "ready": "{app} {new} yagadzirira. Iwe une {old}.",
    "newest": "Une {app} itsva kwazvo ({old}).",
    "offline": "Hatina kukwanisa kusvika paGitHub. Tarisa indaneti yako, woedza zvakare.",
    "busy": "Mirira kuti zviri kuitwa zvipere, wobva wadzvanya Vandudza izvozvi.",
    "downloading": "Kudhawunirodha {app} {new}…  {pct}%",
    "installing": "Kuisa {app} itsva. Ichavhurika zvakare munguva pfupi…",
    "failed": "Hazvina kupera. {why}",
    "now": "Vandudza izvozvi", "later": "Gare gare", "close": "Vhara", "again": "Edza zvakare",
}

DIRECTIONS = {
    "sn2en": {"ui": "sn", "target": "en", "from_name": "chiShona", "to_name": "English",
              "pick_title": "Ndinotaura chiShona", "pick_sub": "Ndoda kudzidza ChiRungu  →  learn English",
              "brand_sub": "ChiRungu kubva muchiShona"},
    "en2sn": {"ui": "en", "target": "sn", "from_name": "English", "to_name": "chiShona",
              "pick_title": "I speak English", "pick_sub": "I want to learn Shona  →  dzidza chiShona",
              "brand_sub": "Zezuru Shona for beginners"},
}

PICK_QUESTION = "Unotaura mutauro upi?  ·  Which language do you speak?"
# What the first screen says, and reads out (Listen buttons). Each is (language, text).
PICK_ASK = [("sn", "Mhoro! Unotaura mutauro upi?"), ("en", "Hi! Which language do you speak?")]
PICK_SAY = {"sn2en": ("sn", "Ndinotaura chiShona. Ndoda kudzidza ChiRungu."),
            "en2sn": ("en", "I speak English. I want to learn Shona.")}

# Pop-up guide, shown the first time and from the Show guide button.
GUIDE = {
    "en": [
        ("tab_today", "Start here every day", "Today shows one next step, picked for you. Press Start and go."),
        ("tab_sounds", "Four skills", "Sounds, Words, Grammar and Speaking each have their own levels. Open one any time."),
        ("tab_wordbank", "Word bank", "Every word you've met. Search in Shona or English and save the ones you want."),
        ("direction", "Switch any time", "Coming from Shona instead? Change direction here. Your progress is kept."),
    ],
    "sn": [
        ("tab_today", "Tanga pano zuva rega rega", "Nhasi inoratidza chinhu chimwe chinotevera, chakusarudzirwa. Dzvanya Tanga."),
        ("tab_sounds", "Unyanzvi huna", "Manzwi, Mazwi, Girama naKutaura zvine madanho azvo. Vhura chero chimwe."),
        ("tab_wordbank", "Duramazwi", "Mazwi ese awasangana nawo. Tsvaga muchiShona kana muChiRungu, uchengete aunoda."),
        ("direction", "Chinja chero nguva", "Unotaura ChiRungu here? Chinja pano. Zvawadzidza zvinochengetwa."),
    ],
}


def _lesson(title, cards, mins=4):
    return {"title": title, "mins": mins, "cards": cards}


def _words(*rows):
    return [("word", w, m, t) for (w, m, t) in rows]


# ---------------------------------------------------------------------------------------------
# Shona speaker learning English. Titles are Shona, the English word comes after.
# Tips are plain English with Shona comparisons for now; a Shona version is a later pass.
# ---------------------------------------------------------------------------------------------
SN2EN_UNITS = [
    {"title": "Manzwi echiRungu", "sub": "English sounds", "icon": "sound", "lessons": [
        _lesson("th: think, this", [
            ("sound", "th", "think, three", "Put your tongue between your teeth and blow. Shona has no th, so it is easy to say 'tink'. Keep the tongue out."),
            ("sound", "th", "this, mother", "Same tongue, but make it buzz. Say 'this', not 'dis'."),
        ] + _words(
            ("think", "kufunga", "Tongue between the teeth: th-ink."),
            ("three", "nhatu", "th then r: three. Not 'tree'."),
            ("this", "ichi", "The buzzing th: this."),
            ("mother", "amai", "mo-ther. The th buzzes."),
        )),
        _lesson("l ne r: light, rice", [
            ("sound", "l", "light, leg", "The tip of your tongue touches the top, just behind your teeth, and stays there."),
            ("sound", "r", "rice, road", "The tongue does not touch anything. Round your lips a little."),
        ] + _words(
            ("light", "chiedza", "Tongue up for l: light."),
            ("rice", "mupunga", "Tongue free for r: rice."),
            ("road", "mugwagwa", "r at the start: road."),
            ("leg", "gumbo", "l at the start: leg."),
        )),
        _lesson("i ne ee: ship, sheep", [
            ("sound", "i", "ship, sit", "A short sound, quicker than Shona i."),
            ("sound", "ee", "sheep, seat", "A long sound. Hold it: sheeep. Short or long changes the meaning."),
        ] + _words(
            ("ship", "ngarava", "Short i: ship."),
            ("sheep", "hwai", "Long ee: sheep."),
            ("sit", "gara pasi", "Short i: sit."),
            ("seat", "chigaro", "Long ee: seat."),
        )),
        _lesson("v ne w: very, water", [
            ("sound", "v", "very, van", "Top teeth rest on your bottom lip, then buzz."),
            ("sound", "w", "water, we", "Round your lips. No teeth."),
        ] + _words(
            ("very", "zvikuru", "Teeth on lip: very."),
            ("water", "mvura", "Round lips: water."),
            ("we", "isu", "Round lips: we."),
            ("van", "vhani", "Like vh in vhani."),
        )),
    ]},
    {"title": "Kupereta nekududza", "sub": "Spelling and sound", "icon": "book", "lessons": [
        _lesson("Mavara asingadudzwe: knife", _words(
            ("knife", "banga", "The k is silent: nife."),
            ("write", "nyora", "The w is silent: rite."),
            ("hour", "awa", "The h is silent: our. Shona awa comes from it."),
            ("lamb", "gwayana", "The b is silent: lam."),
        )),
        _lesson("Vara a: cat, cake, car", _words(
            ("cat", "katsi", "Short a: cat."),
            ("cake", "keke", "a sounds like ei: cake."),
            ("car", "motokari", "a sounds like aa: car."),
            ("ball", "bhora", "a sounds like aw: ball."),
        )),
        _lesson("-ed: walked, played", _words(
            ("walked", "ndakafamba", "-ed sounds like t: walkt."),
            ("played", "ndakatamba", "-ed sounds like d: playd."),
            ("wanted", "ndaida", "-ed sounds like id: want-id."),
            ("cooked", "ndakabika", "-ed sounds like t: cookt."),
        )),
        _lesson("Kusimbisa: baNAna", _words(
            ("banana", "bhanana", "Shona gives each part the same weight. English pushes one part: ba-NA-na."),
            ("computer", "komputa", "com-PU-ter."),
            ("hospital", "chipatara", "HOS-pi-tal."),
            ("tomorrow", "mangwana", "to-MOR-row."),
        )),
    ]},
    {"title": "Mhando dzemazwi", "sub": "Word types", "icon": "blocks", "lessons": [
        _lesson("Mazita: one and many", _words(
            ("child", "mwana", "One: child."),
            ("children", "vana", "Shona swaps mu- for va-. English changes the word: children."),
            ("book", "bhuku", "One: book."),
            ("books", "mabhuku", "Shona adds ma- at the front. English adds -s at the end."),
        )),
        _lesson("Zviito: I cook", _words(
            ("I cook", "ndinobika", "Shona puts it in one word. English splits it: I + cook."),
            ("you see", "unoona", "u- becomes you."),
            ("we speak", "tinotaura", "ti- becomes we."),
            ("they go", "vanoenda", "va- becomes they."),
        )),
        _lesson("Mazwi anotsanangura: a big house", _words(
            ("a big house", "imba hombe", "English puts the describing word first: big house."),
            ("a red car", "motokari tsvuku", "red comes before car."),
            ("good food", "chikafu chakanaka", "good comes before food."),
            ("a small child", "mwana mudiki", "small comes before child."),
        )),
        _lesson("a, the, he, she", _words(
            ("a dog", "imbwa", "Shona has no a or the. English puts one before most single things."),
            ("the dog", "imbwa iya", "the means one you both know about."),
            ("he", "iye (murume)", "Shona iye is for everyone. English uses he for a man or boy."),
            ("she", "iye (mukadzi)", "she is for a woman or girl."),
        )),
    ]},
    {"title": "Nguva", "sub": "Tenses", "icon": "clock", "lessons": [
        _lesson("Zvino: -no-", _words(
            ("I go", "ndinoenda", "-no- for things you always do: I go."),
            ("I am going", "ndiri kuenda", "ndiri ku- becomes I am ...ing."),
            ("she eats", "anodya", "With he or she, add -s: she eats."),
            ("it rains", "kunonaya", "it rains. English needs the it."),
        )),
        _lesson("Zvakapfuura: -ka-", _words(
            ("I went", "ndakaenda", "-ka- becomes the past. go changes shape: went."),
            ("I ate", "ndakadya", "eat changes to ate."),
            ("I saw", "ndakaona", "see changes to saw."),
            ("I spoke", "ndakataura", "speak changes to spoke."),
        )),
        _lesson("Zvichauya: -cha-", _words(
            ("I will go", "ndichaenda", "-cha- becomes will."),
            ("I will see you", "ndichakuona", "will see you. The you comes last in English."),
            ("we will eat", "tichadya", "we will eat."),
            ("it will rain", "kuchanaya", "it will rain."),
        )),
        _lesson("Mibvunzo uye kwete: do, don't", _words(
            ("Do you want water?", "Unoda mvura here?", "Shona adds here at the end. English starts with Do."),
            ("I don't know", "handizivi", "ha- becomes don't."),
            ("I don't want", "handidi", "don't want."),
            ("Where are you?", "Uri kupi?", "Where starts the question in English."),
        )),
    ]},
    {"title": "Mitsara inobatsira", "sub": "Useful phrases", "icon": "chat", "lessons": [
        _lesson("Kukwazisa: hello", _words(
            ("Good morning", "Mangwanani", "Say it before about midday."),
            ("How are you?", "Makadii?", "Fine for anyone, young or old."),
            ("I am fine, thank you", "Ndiripo, ndatenda", "The usual reply."),
            ("Goodbye", "Chisarai", "When you leave."),
        )),
        _lesson("Kukumbira: please", _words(
            ("Please", "Ndapota", "Put it at the end: Water, please."),
            ("Thank you", "Ndatenda", "Say it a lot in English."),
            ("Please say it again", "Dzokororaiwo", "Polite way to hear it again."),
            ("I don't understand", "Handisi kunzwisisa", "Use this if you are lost."),
        )),
        _lesson("Mari: how much?", _words(
            ("How much is this?", "Ichi imarii?", "Point and ask."),
            ("one dollar", "dhora rimwe", "dollar, not dhora."),
            ("two dollars", "madhora maviri", "Add -s for more than one dollar."),
            ("Can I have some bread?", "Ndipeiwo chingwa", "Polite way to ask in a shop."),
        )),
        _lesson("Nguva: today, tomorrow", _words(
            ("today", "nhasi", "to-DAY."),
            ("tomorrow", "mangwana", "to-MOR-row."),
            ("yesterday", "nezuro", "YES-ter-day."),
            ("evening", "manheru", "EVE-ning."),
        )),
    ]},
]

SN2EN_TALKS = [
    {"title": "Kusangana nemuvakidzani", "sub": "Meeting a neighbour", "who": "Muvakidzani", "icon": "people", "steps": [
        ("Good morning.", "Mangwanani.", "Mukwazise zvine ruremekedzo.", ["Good morning.", "Goodbye.", "No, thank you."], 0),
        ("How are you?", "Makadii?", "Iti uripo, wotenda.", ["I am fine, thank you.", "I from Harare.", "What is this?"], 0),
        ("What is your name?", "Unonzi ani?", "Iti unonzi Tariro.", ["Your name is Tariro.", "My name is Tariro.", "I am name Tariro."], 1),
        ("Where are you from?", "Unobva kupi?", "Iti unobva kuHarare.", ["I going Harare.", "I from Harare.", "I am from Harare."], 2),
    ]},
    {"title": "Kushanyira shamwari", "sub": "Visiting a friend", "who": "Shamwari", "icon": "chat", "steps": [
        ("Hi! Come in.", "Mhoro! Pinda.", "Kwazisa shamwari yako.", ["Hi! How are you?", "Goodbye.", "Please say it again."], 0),
        ("Do you want some water?", "Unoda mvura here?", "Iti hongu, ndapota.", ["Yes, I want.", "Yes, please.", "I water."], 1),
        ("Here you are.", "Heino.", "Tenda shamwari yako.", ["You welcome.", "Please.", "Thank you."], 2),
    ]},
    {"title": "Kuchitoro", "sub": "At the shop", "who": "Mutengesi", "icon": "book", "steps": [
        ("Can I help you?", "Ndingakubatsirai here?", "Kumbira chingwa zvine ruremekedzo.", ["Give bread.", "Can I have some bread, please?", "I am bread."], 1),
        ("That's two dollars.", "Madhora maviri.", "Mupe mari.", ["Here you are.", "I don't know.", "How much is this?"], 0),
        ("Thank you. Have a nice day.", "Ndatenda. Zuva rakanaka.", "Mupindure.", ["Thank you, you too.", "Yes, please.", "I went yesterday."], 0),
    ]},
    {"title": "Kuronga", "sub": "Making plans", "who": "Shamwari", "icon": "clock", "steps": [
        ("Are you free tomorrow?", "Wakasununguka mangwana here?", "Iti hongu.", ["Yes, I free.", "Yes, I am.", "Tomorrow I went."], 1),
        ("Let's meet at the market at nine.", "Ngatisangane kumusika na9.", "Bvuma uye uti tichaonana.", ["OK, see you tomorrow.", "OK, I saw you yesterday.", "No, thank you."], 0),
    ]},
]

# ---------------------------------------------------------------------------------------------
# English speaker learning Shona (the Taura Zezuru course).
# ---------------------------------------------------------------------------------------------
EN2SN_UNITS = [
    {"title": "Phonics & sounds", "sub": "Say each letter clearly", "icon": "sound", "lessons": [
        _lesson("The five vowels", [
            ("sound", "a", "Open “ah”", "Open your mouth wide. Try the first sound in amai (mother)."),
            ("sound", "e", "Like the e in “bed”", "Short and steady. Say e in ehe (yes)."),
            ("sound", "i", "Like the ee in “see”, but short", "Smile a little. Say i in iwe (you)."),
            ("sound", "o", "Like the o in “more”", "Round your lips. Say o in moto (fire)."),
            ("sound", "u", "Like the oo in “food”, but short", "Push your lips forward. Say u in mukaka (milk)."),
        ]),
        _lesson("Consonants & syllables", [
            ("sound", "ma", "m + a", "Close your lips for m, then open for a. Try ma, me, mi, mo, mu."),
        ] + _words(
            ("baba", "father", "ba · ba. Baba can also be a respectful way to address a man."),
            ("moto", "fire", "mo · to. Every syllable ends in a vowel."),
            ("mukaka", "milk", "mu · ka · ka. Repeat ka twice."),
        )),
        _lesson("Letter combinations", [
            ("sound", "sv", "Whistled s", "Purse your lips and whistle the s. svika (arrive)."),
            ("sound", "zv", "Whistled z", "Same as sv but with a buzz. zvakanaka (good)."),
        ] + _words(
            ("mvura", "water", "mvu · ra. Keep mv together at the start."),
            ("mangwanani", "morning", "ma · ngwa · na · ni. Keep ngw together."),
        )),
        _lesson("Rhythm & tone", _words(
            ("manheru", "evening", "ma · nhe · ru. Shona has high and low tones that spelling leaves out."),
            ("kutaura", "to speak", "ku · ta · u · ra. Give both a and u a beat."),
            ("amai", "mother", "a · ma · i. Give the last two vowels their own space."),
            ("nyama", "meat", "nya · ma. Start with a sound like ñ in Spanish."),
        )),
    ]},
    {"title": "Everyday words", "sub": "Family, food and places", "icon": "book", "lessons": [
        _lesson("Family & people", _words(
            ("amai", "mother", "Also a respectful way to address a woman."),
            ("baba", "father", "Also a respectful way to address a man."),
            ("mwana", "child", "Vana means children."),
            ("shamwari", "friend", "Shamwari yangu means my friend."),
        )),
        _lesson("Food & drink", _words(
            ("sadza", "thick porridge", "A staple made from maize meal."),
            ("chingwa", "bread", "chi · ngwa."),
            ("mukaka", "milk", "mu · ka · ka."),
            ("nyama", "meat", "nya · ma."),
        )),
        _lesson("Places", _words(
            ("kumba", "home, at home", "Ndiri kumba. I am at home."),
            ("chikoro", "school", "chi · ko · ro. ch as in “chair”."),
            ("chitoro", "shop", "Kuchitoro means at or to the shop."),
            ("musika", "market", "Kumusika means at or to the market."),
        )),
        _lesson("Time words", _words(
            ("nhasi", "today", "A Zezuru form. You may hear nyamashi in Ndau."),
            ("mangwana", "tomorrow", "Compare with mangwanani (morning)."),
            ("nezuro", "yesterday", "For the day before today."),
            ("mangwanani", "morning", "Also the morning greeting."),
        )),
    ]},
    {"title": "Building words", "sub": "Prefixes and word parts", "icon": "blocks", "lessons": [
        _lesson("One and many: mu- and va-", _words(
            ("munhu", "person", "mu- + -nhu."),
            ("vanhu", "people", "Change mu- to va- for more than one."),
            ("mwana", "child", "One child."),
            ("vana", "children", "va- again for many."),
        )),
        _lesson("More plurals: mi- and ma-", _words(
            ("muti", "tree", "mu- + -ti."),
            ("miti", "trees", "This group takes mi- for the plural."),
            ("bhuku", "book", "One book."),
            ("mabhuku", "books", "Add ma- for the plural."),
        )),
        _lesson("Verb parts", _words(
            ("kubika", "to cook", "ku- + -bik- + -a. The -a is the final vowel."),
            ("kuona", "to see", "ku- + -ona."),
            ("kutaura", "to speak", "Zezuru uses -taura."),
            ("kuenda", "to go", "ku- + -enda."),
        )),
        _lesson("Verb extensions", _words(
            ("kubikira", "to cook for", "Put -ir- before the final vowel to add who it's for."),
            ("kuda", "to love, to want", "The base verb."),
            ("kudiwa", "to be loved", "The passive of kuda."),
            ("kudanana", "to love one another", "-an- makes it go both ways."),
        )),
    ]},
    {"title": "Making sentences", "sub": "Who, when and what", "icon": "clock", "lessons": [
        _lesson("Who is speaking", _words(
            ("ndinotaura", "I speak", "ndi- marks the speaker."),
            ("unotaura", "you speak", "u- points to one familiar listener."),
            ("tinotaura", "we speak", "ti- includes the speaker in a group."),
            ("vanotaura", "they speak", "va- can mean several people."),
        )),
        _lesson("Matching the noun", _words(
            ("Mwana anoverenga.", "The child reads.", "Mwana goes with a- on the verb."),
            ("Vana vanoverenga.", "The children read.", "Vana goes with va-."),
            ("Muti unokura.", "The tree grows.", "Muti takes u- here."),
            ("Miti inokura.", "The trees grow.", "Miti takes i- here."),
        )),
        _lesson("Now, before and later", _words(
            ("ndinoenda", "I go", "-no- for a routine."),
            ("ndiri kuenda", "I am going", "For something happening now."),
            ("ndakaenda", "I went", "-ka- for the past."),
            ("ndichaenda", "I will go", "-cha- for the future."),
        )),
        _lesson("Yes and no", _words(
            ("hongu", "yes", "Ehe is another way to say yes."),
            ("kwete", "no", "Kwete, ndatenda. No, thank you."),
            ("handidi", "I do not want", "Compare ndinoda with handidi."),
            ("handizivi", "I do not know", "Compare ndinoziva (I know)."),
        )),
    ]},
    {"title": "Useful phrases", "sub": "Greetings and asking", "icon": "chat", "lessons": [
        _lesson("Greetings", _words(
            ("Mhoro", "Hello (one friend)", "An informal greeting."),
            ("Mhoroi", "Hello (polite or plural)", "Use this with an elder or a group."),
            ("Makadii?", "How are you? (polite)", "Use the respectful form with an elder."),
            ("Ndiripo.", "I am fine.", "Add makadiiwo? to ask back politely."),
        )),
        _lesson("Being polite", _words(
            ("Ndapota", "Please", "Use it to soften a request."),
            ("Ndatenda.", "Thank you.", "Use this to thank someone for helping."),
            ("Dzokororaiwo.", "Please repeat.", "Ask politely to hear it again."),
            ("Handisi kunzwisisa.", "I do not understand.", "Use this if you are lost."),
        )),
        _lesson("Asking questions", _words(
            ("Chii ichi?", "What is this?", "Use chii to ask about a thing."),
            ("Uyu ndiani?", "Who is this?", "Use ndiani to ask about a person."),
            ("Uri kupi?", "Where are you?", "Kupi asks about a place."),
            ("Unobva kupi?", "Where are you from?", "Kupi asks about a place."),
        )),
        _lesson("Shopping", _words(
            ("Ichi imarii?", "How much is this?", "Use ichi for a chi- word such as chingwa."),
            ("dhora rimwe", "one dollar", "Rimwe agrees with dhora."),
            ("madhora maviri", "two dollars", "Maviri agrees with madhora."),
            ("Ndipeiwo chingwa.", "Please give me bread.", "Use ndipeiwo to ask politely."),
        )),
    ]},
]

EN2SN_TALKS = [
    {"title": "Meeting a neighbour", "sub": "Greet an older neighbour and introduce yourself.", "who": "Neighbour", "icon": "people", "steps": [
        ("Mangwanani.", "Good morning.", "Greet her back respectfully.", ["Kwete, ndatenda.", "Mhoro, shamwari.", "Mangwanani, Amai."], 2),
        ("Makadii?", "How are you?", "Say you are fine.", ["Ndiripo.", "Handidi.", "Chii ichi?"], 0),
        ("Unonzi ani?", "What is your name?", "Say your name is Tariro.", ["Ndinobva kuHarare.", "Ndinonzi Tariro.", "Ndichakuona."], 1),
        ("Unobva kupi?", "Where are you from?", "Say you are from Harare.", ["Ndinobva kuHarare.", "Ndiri kumba.", "Hongu."], 0),
    ]},
    {"title": "Visiting a friend", "sub": "Catch up with a friend and ask for a drink.", "who": "Friend", "icon": "chat", "steps": [
        ("Mhoro!", "Hello!", "Greet your friend.", ["Mangwanani, Amai.", "Mhoro, shamwari.", "Ndapota."], 1),
        ("Wakadii?", "How are you?", "Say you are fine.", ["Handizivi.", "Kwete.", "Ndiripo."], 2),
        ("Unoda mvura here?", "Do you want water?", "Say yes, please.", ["Hongu, ndapota.", "Uri kupi?", "Ichi imarii?"], 0),
        ("Heino mvura.", "Here is the water.", "Thank your friend.", ["Dzokororaiwo.", "Ndatenda.", "Handidi."], 1),
    ]},
    {"title": "At the market", "sub": "Ask the price of bread and buy it.", "who": "Seller", "icon": "book", "steps": [
        ("Mhoroi! Munoda chii?", "Hello! What would you like?", "Ask for bread politely.", ["Ndipeiwo chingwa.", "Ndiri kuenda.", "Hongu."], 0),
        ("Heino chingwa.", "Here is the bread.", "Ask how much it is.", ["Uyu ndiani?", "Ichi imarii?", "Uri kupi?"], 1),
        ("Dhora rimwe.", "One dollar.", "Say thank you.", ["Handidi.", "Mangwana.", "Ndatenda."], 2),
    ]},
    {"title": "Making plans", "sub": "Meet a friend at the market tomorrow.", "who": "Friend", "icon": "clock", "steps": [
        ("Uri kupi?", "Where are you?", "Say you are at home.", ["Ndiri kumba.", "Ndakaenda.", "Kwete."], 0),
        ("Tichasangana kumusika mangwana here?", "Shall we meet at the market tomorrow?", "Say yes.", ["Handizivi.", "Hongu.", "Nezuro."], 1),
        ("Mangwanani here?", "In the morning?", "Say yes, see you then.", ["Ndakaenda nezuro.", "Chii ichi?", "Hongu, ndichakuona."], 2),
    ]},
]

SN2EN_VOCAB = [
    _lesson("Mhuri nevanhu: family", _words(
        ("mother", "amai", "MUH-ther. The th buzzes."),
        ("father", "baba", "FAH-ther."),
        ("child", "mwana", "One child, two children."),
        ("friend", "shamwari", "The i is silent: frend."),
        ("grandmother", "ambuya", "grand-MUH-ther, often just granny."),
    )),
    _lesson("Chikafu: food and drink", _words(
        ("bread", "chingwa", "The ea sounds like e in bed: bred."),
        ("milk", "mukaka", "One short sound: milk."),
        ("meat", "nyama", "The ea sounds like ee: meet."),
        ("water", "mvura", "Round your lips for w."),
        ("rice", "mupunga", "Tongue free for r: rice."),
    )),
    _lesson("Nzvimbo: places", _words(
        ("home", "kumba", "I am at home: ndiri kumba."),
        ("school", "chikoro", "The ch sounds like k: skool."),
        ("shop", "chitoro", "Short o: shop."),
        ("market", "musika", "MAR-ket."),
        ("church", "chechi", "ch at both ends: church."),
    )),
] + [SN2EN_UNITS[4]["lessons"][3]]          # today, tomorrow, yesterday, evening

SKILL_KEYS = ("sounds", "vocab", "grammar", "speaking")
SKILL_ICONS = {"sounds": "sound", "vocab": "book", "grammar": "blocks", "speaking": "chat"}


def _talk_lesson(t):
    return {"title": t["title"], "mins": 3, "talk": t, "cards": []}


SKILLS = {
    "sn2en": {
        "sounds": SN2EN_UNITS[0]["lessons"] + SN2EN_UNITS[1]["lessons"],
        "vocab": SN2EN_VOCAB,
        "grammar": SN2EN_UNITS[2]["lessons"] + SN2EN_UNITS[3]["lessons"],
        "speaking": SN2EN_UNITS[4]["lessons"][:3] + [_talk_lesson(t) for t in SN2EN_TALKS],
    },
    "en2sn": {
        "sounds": EN2SN_UNITS[0]["lessons"],
        "vocab": EN2SN_UNITS[1]["lessons"],
        "grammar": EN2SN_UNITS[2]["lessons"] + EN2SN_UNITS[3]["lessons"],
        "speaking": EN2SN_UNITS[4]["lessons"] + [_talk_lesson(t) for t in EN2SN_TALKS],
    },
}

COURSES = {
    "sn2en": {"talks": SN2EN_TALKS},
    "en2sn": {"talks": EN2SN_TALKS},
}


def strings(direction: str) -> dict:
    return STRINGS[DIRECTIONS[direction]["ui"]]


def lesson_id(skill: str, i: int) -> str:
    return f"{skill}{i + 1}"


def all_lessons(direction: str):
    """(lesson_id, skill, index, lesson) in order, skill by skill."""
    for skill in SKILL_KEYS:
        for i, lesson in enumerate(SKILLS[direction][skill]):
            yield lesson_id(skill, i), skill, i, lesson


def find_lesson(direction: str, lid: str):
    for x in all_lessons(direction):
        if x[0] == lid:
            return x
    raise KeyError(lid)


def word_bank(direction: str) -> list[dict]:
    """Every word and phrase taught in this direction, once each, sorted."""
    seen, out = set(), []
    for lid, skill, _i, lesson in all_lessons(direction):
        for card in lesson["cards"]:
            if card[0] != "word":
                continue
            _, word, meaning, tip = card
            key = word.lower().strip(" .?!")
            if key in seen:
                continue
            seen.add(key)
            out.append({"word": word, "meaning": meaning, "tip": tip, "lesson": lid, "skill": skill})
    out.sort(key=lambda w: w["word"].lower())
    return out


def total_lessons(direction: str) -> int:
    return sum(len(SKILLS[direction][k]) for k in SKILL_KEYS)


def voice_lines(direction: str) -> list[tuple[str, str]]:
    """(language, text) for everything Taura can read out in this direction."""
    tgt, ui = DIRECTIONS[direction]["target"], DIRECTIONS[direction]["ui"]
    out = []
    for _lid, _skill, _i, lesson in all_lessons(direction):
        for c in lesson["cards"]:
            if c[0] == "sound":
                out.append((tgt, sound_text(direction, c)))
            else:
                out += [(tgt, c[1]), (ui, c[2])]
        t = lesson.get("talk")
        if t:
            for line, meaning, _prompt, options, _a in t["steps"]:
                out += [(tgt, line), (ui, meaning)] + [(tgt, o) for o in options]
    from . import grammar
    for rule in grammar.RULES.get(direction, {}).values():
        out += [(tgt, grammar.joined(p[2])) for p in rule["pairs"]]
        out += [(tgt, t[3][0]) for t in rule.get("turn", [])]
        out += [(tgt, b[3]) for b in rule.get("build", [])]
    out += PICK_ASK + list(PICK_SAY.values())
    return list(dict.fromkeys(out))


def sound_text(direction: str, card) -> str:
    """What is read out for a sound card: the sound itself for Shona, an example word for English."""
    if DIRECTIONS[direction]["target"] == "sn":
        return card[1]
    return card[2].split(",")[0].strip()


# -- 0.3: rule-first grammar and flashcards --------------------------------------------------------
STRINGS["en"].update({
    "rule_kicker": "The rule", "use_when": "Use it when", "same_pattern": "Same pattern", "rule_chip": "Rule",
    "your_turn": "Your turn  ·  a new word", "build_kicker": "Build it", "say_this": "Say:  {x}",
    "your_answer": "Your answer", "tap_pieces": "Tap the pieces", "undo": "Undo", "clear": "Clear",
    "right_why": "Right. {why}", "wrong_why": "The answer is {a}. {why}",
    "yesterday": "Yesterday", "every_day": "Every day", "right_now": "Right now", "tomorrow": "Tomorrow",
    "flash": "Flashcards", "flash_sub": "Your own words. Add them, then get tested until they stick.",
    "add_card": "Add a card", "field_sn": "Shona", "field_en": "English", "field_note": "Note (optional)",
    "also_bank": "Also put it in my Word bank", "add_btn": "Add card", "save_changes": "Save changes",
    "cancel": "Cancel", "flash_tip": "Tip: add a word the moment you hear it. Tap a card in the list to fix it.",
    "need_both": "Type both the Shona and the English.", "added": "Added {w}.", "saved_changes": "Saved.",
    "st_new": "New", "st_learning": "Learning", "st_known": "Known",
    "study_n": "Study {n} due today", "study_none": "Nothing due today", "quiz": "Quiz me",
    "my_cards": "My cards ({n})", "next_on": "Next: {d}", "today_word": "Today",
    "no_cards": "No cards yet. Add your first word on the left.", "delete": "Delete",
    "delete_q": "Delete {w}? This can't be undone.",
    "what_mean": "What does it mean?", "show_answer": "Show answer", "your_note": "Your note: {n}",
    "how_well": "How well did you know it?", "again": "Again", "hard": "Hard", "got_it": "Got it",
    "in_10": "In 10 minutes", "in_tomorrow": "Tomorrow", "in_days": "In {n} days",
    "type_it": "Type it", "type_ask": "How do you write this?", "check": "Check",
    "study_title": "{n} cards due today", "quiz_title": "Quiz on my words", "flash_done": "Cards done",
    "quiz_need": "Add at least one card to take a quiz.", "my_word": "My word", "search_cards": "Search my cards",
    "phone_link": "Phone link", "phone_title": "Open Taura on your phone",
    "phone_sub": "Scan the code with your phone's camera, or type the link. Your phone needs to be on the same Wi-Fi as this PC.",
    "phone_note": "Taura needs to stay open on this PC. Your progress is kept here, so the phone and the PC share it.",
    "copy_link": "Copy link", "copied": "Copied",
    "tray_open": "Open Taura", "tray_close_to": "Close to tray", "tray_quit": "Quit Taura",
    "tray_note": "Taura is still running here, so the phone link keeps working. Right-click this icon to quit.", "phone_off": "The phone link couldn't start on this PC ({e}).",
})
STRINGS["sn"].update({
    "rule_kicker": "Mutemo", "use_when": "Shandisa kana", "same_pattern": "Zvakafanana", "rule_chip": "Mutemo",
    "your_turn": "Wava iwe  ·  izwi idzva", "build_kicker": "Vaka", "say_this": "Taura:  {x}",
    "your_answer": "Mhinduro yako", "tap_pieces": "Bata zvikamu", "undo": "Dzosera", "clear": "Bvisa zvese",
    "right_why": "Ndizvo. {why}", "wrong_why": "Mhinduro ndeyekuti {a}. {why}",
    "yesterday": "Nezuro", "every_day": "Mazuva ese", "right_now": "Izvozvi", "tomorrow": "Mangwana",
    "flash": "Makadhi", "flash_sub": "Mazwi ako. Awedzere, ubvunzwe kusvikira wava kuaziva.",
    "add_card": "Wedzera kadhi", "field_sn": "ChiShona", "field_en": "ChiRungu", "field_note": "Chinyorwa (kana uchida)",
    "also_bank": "Riisewo muDuramazwi rangu", "add_btn": "Wedzera", "save_changes": "Chengeta",
    "cancel": "Rega", "flash_tip": "Zano: wedzera izwi paunongorinzwa. Bata kadhi pazasi kuti urigadzirise.",
    "need_both": "Nyora zvese chiShona nechiRungu.", "added": "Rawedzerwa: {w}.", "saved_changes": "Zvachengetwa.",
    "st_new": "Matsva", "st_learning": "Ndichidzidza", "st_known": "Ndinoziva",
    "study_n": "Dzidza {n} anhasi", "study_none": "Hapana anhasi", "quiz": "Ndibvunze",
    "my_cards": "Makadhi angu ({n})", "next_on": "Rinotevera: {d}", "today_word": "Nhasi",
    "no_cards": "Hapana makadhi. Wedzera izwi rako rekutanga kuruboshwe.", "delete": "Bvisa",
    "delete_q": "Bvisa {w}? Hazvidzoserwi.",
    "what_mean": "Rinorevei?", "show_answer": "Ratidza mhinduro", "your_note": "Chinyorwa chako: {n}",
    "how_well": "Wanga uchiriziva zvakadii?", "again": "Zvakare", "hard": "Zvakaoma", "got_it": "Ndaziva",
    "in_10": "Mumaminitsi 10", "in_tomorrow": "Mangwana", "in_days": "Mumazuva {n}",
    "type_it": "Nyora", "type_ask": "Rinonyorwa sei?", "check": "Tarisa",
    "study_title": "Makadhi {n} anhasi", "quiz_title": "Bvunzo pamazwi angu", "flash_done": "Wapedza makadhi",
    "quiz_need": "Wedzera kadhi rimwe chete kuti ubvunzwe.", "my_word": "Izwi rangu", "search_cards": "Tsvaga makadhi angu",
    "phone_link": "Link yefoni", "phone_title": "Vhura Taura parunhare rwako",
    "phone_sub": "Tarisa kodhi iyi nekamera yerunhare, kana nyora link. Runhare runofanira kunge rwuri paWi-Fi imwe chete nekombiyuta iyi.",
    "phone_note": "Taura inofanira kugara yakavhurwa pakombiyuta iyi. Zvawadzidza zvinochengetwa pano, saka runhare nekombiyuta zvinogovana.",
    "copy_link": "Kopa link", "copied": "Yakopwa",
    "tray_open": "Vhura Taura", "tray_close_to": "Ivhare iende patray", "tray_quit": "Buda muTaura",
    "tray_note": "Taura ichiri kushanda pano, saka link yefoni ichiri kushanda. Dzvanya kurudyi pachiratidzo ichi kuti ubude.", "phone_off": "Link yefoni haina kutanga pakombiyuta iyi ({e}).",
})
GUIDE["en"].insert(2, ("tab_flash", "Flashcards", "Add your own words, then study and quiz yourself on them."))
GUIDE["sn"].insert(2, ("tab_flash", "Makadhi", "Wedzera mazwi ako, wozodzidza nekubvunzwa pamusoro pawo."))

