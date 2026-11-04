# MASTER DUEL: DECK EVOLUTION

*Start Weak. Answer Smart. Build Your Ultimate Deck.*

An unofficial, fan-made Yu-Gi-Oh! Master Duel companion game. It is not affiliated with Konami, and it never connects to Konami accounts.

## Play

Serve the folder with any static server and open `index.html`:

```bash
cd deck-evolution
python3 -m http.server 8000   # then open http://localhost:8000
```

Opening the file directly (`file://`) also works in most browsers.

## What's inside

- **Deck Evolution**: you start with a real Structure Deck (5 Solo Mode, 4 Shop). Correct answers give guaranteed rarities: Easy gives N, Medium R, Hard SR, Legendary UR. You pick 1 of 3 reward cards (deck-aware or pure random), then replace a card, add it, or keep it for later. The deck builder validates every change.
- **Classic Quiz**: every correct answer gives a guaranteed random UR. A miss opens the Fate Wheel (SR or R, configurable odds). The result is saved before the spin, so a refresh never rerolls it.
- **Local multiplayer** for 1–4 players with balanced difficulty per player, pass-the-device turn banners, tie-breakers, a podium, and per-player evolution timelines.
- **Quiz Master (TV) mode**: the host reveals options, locks the called answer, pauses the timer, and can void disputed questions. Includes a custom question editor with a review step.
- **Collection, deck builder, profile with XP and 18 achievements, local leaderboard**, Arabic (RTL, default) and English, original synthesized sound and music, reduced-motion support.

## Data provenance

`tools/build_data.py` builds `data/game-data.json` and fails if anything cannot be verified:

| Data | Source |
| --- | --- |
| Cards, Master Duel rarity (`misc_info.md_rarity`) | YGOPRODeck API v7, `format=master duel&misc=yes` |
| Structure Deck contents | MasterDuelMeta set data (rarities cross-checked against YGOPRODeck) |
| Forbidden & Limited List | MasterDuelMeta Master Duel banlist, snapshot date stored in the data |

- Every card name used in a question, deck or reward pool must exist in the Master Duel catalog.
- Stat answers are read from the data.
- Effect questions are matched against the card text.
- Card art is downloaded once by `tools/fetch_images.py` into `img/` instead of being hotlinked.

## Rebuild

```bash
# 1. download raw data into RAW_DIR (see the docstring in tools/build_data.py)
python3 tools/build_data.py RAW_DIR /tmp/data.json 2026-11-04
python3 tools/fetch_images.py /tmp/data.json img
python3 tools/build_page.py /tmp/data.json      # writes index.html and dist/artifact.html
```

Source files live in `src/`: `app.html` is the shell, plus `styles.css` and `app.js`.

## Limits

- Progress is saved in the browser's local storage.
- Multiplayer runs on one device (pass-and-play or TV). There is no online room server.
- Card names and artwork belong to their respective owners.
