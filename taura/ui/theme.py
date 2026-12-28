"""Colours, fonts and the style sheet, matched to the Taura Zezuru web prototype."""
BLUE, BLUE_DARK, BLUE_SOFT, BLUE_LINE = "#2352e8", "#1a3fc0", "#eaf0fe", "#c9d7fb"
NAVY, TEXT, MUTED = "#0f1e3d", "#1d2740", "#5b6680"
BG, CARD, BORDER = "#f5f7fb", "#ffffff", "#e3e8f2"
GREEN, GREEN_SOFT, RED, RED_SOFT = "#13804f", "#e4f6ec", "#c0392b", "#fdecea"
TINTS = {"sound": ("#eaf0fe", "#2352e8"), "book": ("#efe9fd", "#6b46d9"), "blocks": ("#e4f6ef", "#13805c"),
         "clock": ("#fdeee2", "#c25a12"), "chat": ("#e4f6ef", "#13805c"), "people": ("#eaf0fe", "#2352e8"),
         "cards": ("#fdeee2", "#c25a12")}
FONT = '"Inter", "Segoe UI", sans-serif'

STYLE = f"""
* {{ font-family: {FONT}; color: {TEXT}; font-size: 15px; }}
QMainWindow, QWidget#page, QScrollArea, QScrollArea > QWidget > QWidget {{ background: {BG}; }}
QLabel {{ background: transparent; }}
QLabel#h1 {{ font-size: 34px; font-weight: 700; color: {NAVY}; }}
QLabel#hero {{ font-size: 44px; font-weight: 700; color: {NAVY}; }}
QLabel#h2 {{ font-size: 22px; font-weight: 700; color: {NAVY}; }}
QLabel#h3 {{ font-size: 18px; font-weight: 700; color: {NAVY}; }}
QLabel#kicker {{ font-size: 12px; font-weight: 700; color: {BLUE}; letter-spacing: 1px; }}
QLabel#muted {{ color: {MUTED}; }}
QLabel#small {{ color: {MUTED}; font-size: 13px; }}
QLabel#big {{ font-size: 72px; font-weight: 700; color: {BLUE}; }}
QLabel#bigword {{ font-size: 46px; font-weight: 700; color: {BLUE}; }}
QLabel#meaning {{ font-size: 22px; color: {NAVY}; }}
QLabel#tip {{ background: {BLUE_SOFT}; border-radius: 12px; padding: 14px 16px; color: {TEXT}; }}
QLabel#bubble {{ background: {BLUE_SOFT}; border-radius: 12px; padding: 10px 16px; color: {BLUE_DARK};
                font-size: 18px; font-weight: 600; }}
QLabel#good {{ background: {GREEN_SOFT}; color: {GREEN}; border-radius: 10px; padding: 10px 14px; font-weight: 600; }}
QLabel#bad {{ background: {RED_SOFT}; color: {RED}; border-radius: 10px; padding: 10px 14px; font-weight: 600; }}
QLabel#brand {{ font-size: 28px; font-weight: 700; color: {BLUE}; }}
QLabel#wordtitle {{ font-size: 18px; font-weight: 700; color: {BLUE}; }}

QFrame#topbar {{ background: {CARD}; border-bottom: 1px solid {BORDER}; }}
QFrame#footer {{ background: {CARD}; border-top: 1px solid {BORDER}; }}
QFrame#footer QPushButton#plain {{ min-height: 32px; font-size: 14px; }}
QFrame#updateBar {{ background: {BLUE_SOFT}; border-bottom: 1px solid {BLUE_LINE}; }}
QFrame#updateBar QLabel {{ color: {NAVY}; font-weight: 600; }}
QFrame#updateBar QPushButton {{ min-height: 38px; }}
QFrame#card {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 18px; }}
QFrame#heroCard {{ background: #dcebfd; border: 1px solid {BLUE_LINE}; border-radius: 22px; }}
QFrame#pickCard {{ background: {CARD}; border: 2px solid {BORDER}; border-radius: 20px; }}
QFrame#pickCard:hover {{ border-color: {BLUE}; }}
QFrame#rule {{ background: {BORDER}; min-height: 1px; max-height: 1px; border: 0; }}
QFrame#guide {{ background: {NAVY}; border-radius: 14px; }}
QFrame#guide QLabel {{ color: white; }}

QPushButton {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; padding: 0 18px;
              min-height: 44px; font-weight: 600; color: {BLUE_DARK}; }}
QPushButton:hover {{ border-color: {BLUE}; background: #fbfcff; }}
QPushButton:disabled {{ color: #a3acc2; border-color: {BORDER}; background: {CARD}; }}
QPushButton#primary {{ background: {BLUE}; color: white; border: 0; border-bottom: 3px solid {BLUE_DARK}; }}
QPushButton#primary:hover {{ background: #2e5df0; }}
QPushButton#primary:disabled {{ background: #9fb2e6; border-bottom-color: #8da2dc; color: white; }}
QPushButton#tab {{ background: transparent; border: 0; border-bottom: 3px solid transparent; border-radius: 0;
                  color: {MUTED}; font-size: 15px; font-weight: 500; padding: 0 5px; min-height: 76px; }}
QPushButton#tab:checked {{ color: {BLUE}; border-bottom-color: {BLUE}; }}
QPushButton#tab:hover {{ color: {BLUE}; background: transparent; }}
QPushButton#plain {{ background: transparent; border: 0; color: {BLUE_DARK}; padding: 0 6px; }}
QPushButton#plain:hover {{ text-decoration: underline; background: transparent; }}
QPushButton#lessonRow {{ text-align: left; background: transparent; border: 0; border-radius: 12px; padding: 0 14px;
                        min-height: 52px; color: {NAVY}; font-size: 16px; font-weight: 500; }}
QPushButton#lessonRow:hover {{ background: {BLUE_SOFT}; }}
QPushButton#lessonRow[current="true"] {{ background: {BLUE_SOFT}; color: {BLUE_DARK}; font-weight: 600; }}
QPushButton#unitHead {{ text-align: left; background: transparent; border: 0; border-radius: 0; padding: 0; min-height: 72px; }}
QPushButton#option {{ text-align: left; background: {CARD}; border: 1px solid {BORDER}; border-bottom: 3px solid {BORDER};
                     border-radius: 12px; padding: 0 18px; min-height: 54px; color: {NAVY}; font-size: 17px; font-weight: 600; }}
QPushButton#option:hover {{ border-color: {BLUE}; }}
QPushButton#option[state="right"] {{ background: {GREEN_SOFT}; border-color: {GREEN}; color: {GREEN}; }}
QPushButton#option[state="wrong"] {{ background: {RED_SOFT}; border-color: {RED}; color: {RED}; }}
QPushButton#chip {{ min-height: 40px; border-radius: 12px; }}
QPushButton#chip:checked {{ background: {BLUE}; color: white; border-color: {BLUE}; }}
QPushButton#direction {{ background: transparent; border: 1px solid transparent; border-radius: 12px; padding: 0 10px;
                        min-height: 44px; color: {NAVY}; font-weight: 700; }}
QPushButton#direction:hover {{ border-color: {BORDER}; background: {BG}; }}
QPushButton#roundSpeaker {{ background: {BLUE_SOFT}; border: 0; border-radius: 28px; padding: 0;
                            min-width: 56px; max-width: 56px; min-height: 56px; max-height: 56px; }}
QFrame#pill {{ background: {BLUE_SOFT}; border: 0; border-radius: 16px; }}
QPushButton#roundSpeaker:hover {{ background: {BLUE_LINE}; }}
QPushButton#guideBtn {{ background: white; color: {NAVY}; border: 0; min-height: 36px; border-radius: 10px; padding: 0 14px; }}
QPushButton#guideSkip {{ background: transparent; color: #c9d2e6; border: 0; min-height: 36px; padding: 0 10px; }}

QLabel#ruleText {{ font-size: 25px; font-weight: 700; color: {NAVY}; }}
QFrame#whenBox {{ background: {GREEN_SOFT}; border: 0; border-radius: 12px; }}
QLabel#whenKicker {{ color: {GREEN}; font-size: 12px; font-weight: 700; letter-spacing: 1px; padding-top: 3px; }}
QLabel#whenText {{ color: {NAVY}; font-size: 16px; font-weight: 500; }}
QLabel#arrowBig {{ color: {MUTED}; font-size: 32px; font-weight: 700; padding: 4px 6px; }}
QLabel#arrow {{ color: {MUTED}; font-size: 18px; font-weight: 700; }}
QLabel#kickerMuted {{ font-size: 12px; font-weight: 700; color: {MUTED}; letter-spacing: 1px; }}
QLabel#ruleChip {{ background: {BLUE_SOFT}; color: {BLUE_DARK}; border-radius: 10px; padding: 8px 14px;
                  font-size: 14px; font-weight: 600; }}
QFrame#tlBox {{ background: #f3f5fa; border: 0; border-radius: 12px; }}
QLabel#tlWhen {{ font-size: 11px; font-weight: 700; color: {MUTED}; letter-spacing: 1px; }}
QLabel#tlPart {{ font-size: 19px; font-weight: 700; color: {NAVY}; }}
QFrame#slotBox {{ background: #fbfcfe; border: 2px solid {BLUE_LINE}; border-radius: 14px; }}
QLabel#partBuilt {{ background: {BLUE_SOFT}; color: {BLUE_DARK}; border-radius: 10px; font-size: 26px; font-weight: 700;
                   padding: 6px 14px; }}
QPushButton#piece {{ background: {CARD}; border: 1px solid {BORDER}; border-bottom: 3px solid {BORDER}; border-radius: 10px;
                    min-height: 50px; padding: 0 18px; font-size: 20px; font-weight: 600; color: {NAVY}; }}
QPushButton#piece:hover {{ border-color: {BLUE}; }}
QPushButton#piece:disabled {{ background: #f3f5fa; color: #c2c8d6; border-color: {BORDER}; }}
QLabel#flashMeaning {{ font-size: 26px; font-weight: 600; color: {NAVY}; }}
QPushButton#gradeAgain {{ background: {RED_SOFT}; color: {RED}; border: 1px solid {RED}; }}
QPushButton#gradeGot {{ background: {GREEN}; color: white; border: 0; border-bottom: 3px solid #0d6a40; }}
QPushButton#gradeAgain:disabled, QPushButton#gradeGot:disabled {{ background: #eef1f6; color: #a3acc2; border: 0; }}
QLineEdit#typeBox, QLineEdit#field {{ padding: 0 14px; }}
QLabel#stat {{ font-size: 32px; font-weight: 700; }}
QLabel#statusChip {{ border-radius: 12px; padding: 3px 10px; font-size: 12px; font-weight: 700; }}
QFrame#flashRow {{ background: transparent; border: 0; border-top: 1px solid {BORDER}; border-radius: 0; }}
QFrame#flashRow:hover {{ background: {BLUE_SOFT}; }}
QCheckBox {{ font-size: 15px; font-weight: 500; spacing: 10px; }}
QCheckBox::indicator {{ width: 20px; height: 20px; }}
QLineEdit {{ background: {CARD}; border: 1px solid {BORDER}; border-radius: 12px; padding: 0 14px 0 40px;
            min-height: 46px; font-size: 16px; }}
QLineEdit:focus {{ border-color: {BLUE}; }}
QProgressBar {{ background: {BORDER}; border: 0; border-radius: 4px; max-height: 8px; min-height: 8px; }}
QProgressBar::chunk {{ background: {BLUE}; border-radius: 4px; }}
QScrollBar:vertical {{ background: transparent; width: 12px; margin: 2px; }}
QScrollBar::handle:vertical {{ background: #c7cfdf; border-radius: 4px; min-height: 40px; }}
QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{ height: 0; }}
QToolTip {{ background: {NAVY}; color: white; border: 0; padding: 6px 8px; }}
"""
