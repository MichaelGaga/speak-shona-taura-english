# Taura

One app for learning English from Shona, or Shona from English. Pick where you're coming from when it opens;
the menus, buttons and guide are in the language you already speak.

- **Today**: one next step, picked for you (the skill that's behind, a lesson to redo, or words you missed).
- **Sounds, Words, Grammar, Speaking**: each skill has its own levels, plus a quick check to skip what you know.
- **Grammar rules**: each Grammar level starts with the rule and when to use it, then "Your turn" on new words and "Build it" from pieces.
- **Flashcards**: add your own words, study what's due (Again, Hard, Got it) and quiz yourself; they can go in the Word bank too.
- **Phone link**: while Taura is open, phones on the same Wi-Fi open it by scanning the QR code (Phone link, bottom of the window). Progress stays on the PC.
- **Word bank**: every word in the course, searchable in Shona or English, with bookmarks and saved-word practice.
- **Voices**: every word and line is read out by a natural British English voice or a Shona voice, made at build
  time by `tools/make_voices.py` (Piper for English; Meta's MMS model for Shona, CC BY-NC 4.0, not for selling).

Download `Taura-Setup.exe` from the Latest release. Progress is kept in `%APPDATA%\Taura`, separately for each direction.

Taura checks for a newer version when it opens, and installs it when you press **Update now**. **Check for updates**
is at the bottom of every screen. Progress is kept.

The Shona wording is a first draft and wants a check by a Shona speaker. The course content is in `taura/content.py`.
