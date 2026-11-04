#!/usr/bin/env python3
"""Build the verified game dataset for MASTER DUEL: DECK EVOLUTION.

Inputs (downloaded beforehand into RAW_DIR):
  md.json            YGOPRODeck v7 cardinfo.php?format=master duel&misc=yes
  mdm_sd.json        MasterDuelMeta /api/v1/sets?type=Structure Deck
  sd/<set_id>.json   MasterDuelMeta /api/v1/cards?obtain.source=<set_id>
  mdm_Forbidden.json, mdm_Limited_1.json, mdm_Limited_2.json
                     MasterDuelMeta /api/v1/cards?banStatus=...

Every card name used by a deck, question or reward pool is checked against the
Master Duel catalog. Master Duel rarity comes only from misc_info.md_rarity and
is cross-checked against MasterDuelMeta's rarity for deck cards. Stat questions
are checked against the catalog values and effect questions against card text.
The script fails loudly instead of shipping unverified data.

Usage: python3 build_data.py RAW_DIR OUT_JSON SNAPSHOT_DATE
"""
import json
import sys
from pathlib import Path

RAW = Path(sys.argv[1])
OUT = Path(sys.argv[2])
SNAPSHOT = sys.argv[3]

RARITY = {"Common": "N", "Rare": "R", "Super Rare": "SR", "Ultra Rare": "UR"}
catalog = {c["name"]: c for c in json.loads((RAW / "md.json").read_text())["data"]}
errors = []


def need(name):
    if name not in catalog:
        errors.append(f"card not in Master Duel catalog: {name}")
        return None
    c = catalog[name]
    if not RARITY.get((c.get("misc_info") or [{}])[0].get("md_rarity")):
        errors.append(f"card has no Master Duel rarity: {name}")
    return c


# ---------------------------------------------------------------- banlist
banlist = {}
for fname, status in (("mdm_Forbidden.json", "Forbidden"), ("mdm_Limited_1.json", "Limited"), ("mdm_Limited_2.json", "Semi-Limited")):
    for row in json.loads((RAW / fname).read_text()):
        banlist[row["name"]] = status

# ---------------------------------------------------------------- decks
DECK_META = [
    # key, set name, origin, glyph, color, archetype tags, support races, keywords, complexity, challenge strength
    ("monarch", "Emergence of the Monarchs", "solo", "♛", "#e0a24f", ["Monarch"], [], ["Tribute"], 2, 2,
     ("تضحية وتحكم", "Tribute • Control"),
     ("استدعاء وحوش Monarch بالتضحية لتفعيل تأثيرها فور ظهورها، مع كروت تساعد على الاستدعاء المزدوج والبحث.", "Tribute Summon Monarchs to trigger on-summon effects, backed by extra Normal Summons and searchers."),
     (["تأثيرات قوية عند الاستدعاء", "سهلة الفهم للمبتدئين"], ["Strong on-summon effects", "Easy to learn"]),
     (["بطيئة وتعتمد على التضحية", "لا يوجد Extra Deck"], ["Slow, Tribute-dependent", "No Extra Deck at all"]),
     (["دعم Monarch الحديث مثل Spell/Trap الخاصة بالتضحية", "وحوش مستوى 5+ تستفيد من التضحية"], ["Modern Monarch Spells/Traps", "Level 5+ Tribute monsters"])),
    ("gemknight", "Gem-Knights' Resolution", "solo", "◆", "#a58eff", ["Gem-Knight", "Gem-"], [], ["Fusion"], 3, 2,
     ("دمج وكومبو", "Fusion • Combo"),
     ("استخدم Gem-Knight Fusion لدمج الفرسان واستعادة الكرت من المقبرة لتكرار الدمج.", "Fuse Gem-Knights with Gem-Knight Fusion and recycle it from the GY to keep fusing."),
     (["Extra Deck من البداية", "تكرار الدمج"], ["Extra Deck from turn one", "Recursive Fusion engine"]),
     (["وحوش ضعيفة الإحصائيات", "تحتاج كروت معينة باليد"], ["Low-stat monsters", "Needs specific cards in hand"]),
     (["Gem-Knight Fusion monsters أقوى", "كروت بحث Gem-Knight"], ["Stronger Gem-Knight Fusions", "Gem-Knight searchers"])),
    ("shiranui", "Heir to the Shiranui-Style", "solo", "✦", "#ec697b", ["Shiranui"], ["Zombie"], ["Zombie", "Synchro"], 3, 3,
     ("سنكرو وزومبي", "Synchro • Zombies"),
     ("وحوش Zombie تُطرد من المقبرة لتفعيل تأثيرات، وتنتهي باستدعاء Synchro.", "Zombies that trigger when banished, building into Synchro Summons."),
     (["قيمة من المقبرة", "Synchro مرن"], ["Value from the GY", "Flexible Synchro plays"]),
     (["تحتاج فهمًا لترتيب التأثيرات", "Extra Deck صغير"], ["Effect order matters", "Small Extra Deck"]),
     (["Shiranui و Zombie Synchro", "دعم Zombie العام"], ["Shiranui and Zombie Synchros", "Generic Zombie support"])),
    ("gladiator", "Roar of the Gladiator Beasts", "solo", "⚔", "#d9783f", ["Gladiator Beast", "Gladiator"], [], ["Gladiator Beast"], 3, 2,
     ("قتال وتبديل", "Battle • Tag-out"),
     ("وحوش Gladiator Beast تعود إلى الـ Deck بعد القتال لتستدعي زميلًا جديدًا، والدمج من الملعب.", "Gladiator Beasts tag out after battle to summon a teammate and Contact Fuse from the field."),
     (["ضغط هجومي مستمر", "دمج بدون Polymerization"], ["Constant battle pressure", "Fusion without Polymerization"]),
     (["تعتمد على القتال", "معدات ضعيفة"], ["Relies on battling", "Weak equip cards"]),
     (["Gladiator Beast Fusion monsters", "كروت تبديل وحماية"], ["Gladiator Beast Fusions", "Tag-out and protection cards"])),
    ("digitalbug", "Growing Digital Bug", "solo", "⬡", "#4fc7d6", ["Digital Bug"], ["Insect"], ["Xyz", "Insect"], 2, 2,
     ("Xyz وحشرات", "Xyz • Insects"),
     ("حشرات من المستوى 3 و 5 تتحول إلى وحوش Xyz وتتبادل الأوضاع.", "Level 3 and 5 Insects that rank up into Digital Bug Xyz Monsters."),
     (["Xyz سهل", "دفاع بالوحوش المقلوبة"], ["Easy Xyz", "Flip-based defense"]),
     (["قوة هجوم منخفضة", "Spell/Trap ضعيفة"], ["Low attack power", "Weak Spells/Traps"]),
     (["Rank 3 و Rank 5 Xyz", "دعم Insect"], ["Rank 3 / Rank 5 Xyz", "Insect support"])),
    ("blueeyes", "Blue-Eyes Max", "shop", "❖", "#5aa9ff", ["Blue-Eyes", "with Eyes of Blue"], ["Dragon"], ["Dragon"], 3, 5,
     ("تنانين قوية", "Dragons • Power"),
     ("تنانين Blue-Eyes بقوة 3000 مع Ritual و Fusion و Synchro.", "3000-ATK Blue-Eyes dragons supported by Ritual, Fusion and Synchro."),
     (["أعلى قوة هجوم", "خيارات Extra Deck متنوعة"], ["Huge ATK", "Varied Extra Deck"]),
     (["أيدي ثقيلة أحيانًا", "Deck فيه كرت واحد من كل نوع"], ["Can draw heavy hands", "Mostly single copies"]),
     (["دعم Blue-Eyes و Dragon", "كروت استدعاء من الـ Deck"], ["Blue-Eyes and Dragon support", "Deck summoners"])),
    ("blackwing", "Blackwing's Pride", "shop", "➶", "#56607e", ["Blackwing"], ["Winged Beast"], ["Synchro", "Blackwing"], 4, 5,
     ("سنكرو سريع", "Synchro • Swarm"),
     ("وحوش Blackwing تستدعي نفسها بسرعة وتصنع Synchro قوية.", "Blackwings swarm the field and climb into Synchro bosses."),
     (["استدعاء خاص كثير", "Synchro قوي"], ["Lots of Special Summons", "Strong Synchros"]),
     (["Deck من نسخة واحدة", "يحتاج خبرة"], ["Singleton deck", "Needs experience"]),
     (["Blackwing Synchro", "كروت Tuner"], ["Blackwing Synchros", "Tuner support"])),
    ("swordsoul", "Sword of Souls", "shop", "⚚", "#4ec9a0", ["Swordsoul"], ["Wyrm"], ["Synchro", "Wyrm"], 4, 5,
     ("سنكرو حديث", "Synchro • Modern"),
     ("Swordsoul tokens و Wyrm Synchro مع Ecclesia.", "Swordsoul tokens and Wyrm Synchros with an Ecclesia engine."),
     (["قوية حديثًا", "تفاعل في دور الخصم"], ["Modern power level", "Interaction on opponent's turn"]),
     (["قيود على الـ Extra Deck", "Extra Deck صغير جدًا"], ["Extra Deck locks", "Tiny Extra Deck"]),
     (["Swordsoul Synchro", "Wyrm Tuners"], ["Swordsoul Synchros", "Wyrm Tuners"])),
    ("hero", "Heroes' Union", "shop", "✪", "#f06a4f", ["HERO", "Elemental HERO", "Destiny HERO", "Vision HERO", "Contact", "Neos"], ["Warrior"], ["Fusion", "HERO"], 4, 4,
     ("أبطال ودمج", "Fusion • Heroes"),
     ("Elemental و Destiny و Vision HERO مع Polymerization و Miracle Fusion.", "Elemental, Destiny and Vision HEROes fused with Polymerization and Miracle Fusion."),
     (["خيارات دمج كثيرة", "Extra Deck كامل"], ["Many Fusion options", "Full Extra Deck"]),
     (["خليط من أكثر من نوع HERO", "يحتاج ترتيبًا دقيقًا"], ["Mix of several HERO types", "Sequencing matters"]),
     (["HERO Fusion و Link", "كروت Polymerization"], ["HERO Fusions and Links", "Polymerization support"])),
]

decks = {}
deck_cards = set()
sets = {s["name"]: s for s in json.loads((RAW / "mdm_sd.json").read_text())}
for meta in DECK_META:
    key, set_name, origin, glyph, color, arch, races, kws, cx, power, sub, play, strengths, weaknesses, paths = meta
    s = sets[set_name]
    rows = json.loads((RAW / "sd" / f"{s['_id']}.json").read_text())
    main, extra = [], []
    for r in rows:
        amount = sum(o.get("amount", 0) for o in r.get("obtain", []) if (o.get("source") or {}).get("_id") == s["_id"])
        c = need(r["name"])
        if not c or not amount:
            continue
        mdr = RARITY.get(c["misc_info"][0].get("md_rarity"))
        if r.get("rarity") and r["rarity"] != mdr:
            errors.append(f"rarity mismatch {r['name']}: MDM {r['rarity']} vs YGOPRODeck {mdr}")
        is_extra = c.get("frameType") in ("fusion", "synchro", "xyz", "link") or any(
            t in c["type"] for t in ("Fusion", "Synchro", "XYZ", "Link"))
        (extra if is_extra else main).append([r["name"], amount])
        deck_cards.add(r["name"])
    total_main, total_extra = sum(a for _, a in main), sum(a for _, a in extra)
    if not (40 <= total_main <= 60 and total_extra <= 15):
        errors.append(f"deck {set_name} has illegal size {total_main}/{total_extra}")
    order = lambda e: ({"Monster": 0, "Spell": 1, "Trap": 2}.get(next((k for k in ("Monster", "Spell", "Trap") if k in catalog[e[0]]["type"]), "Monster")), e[0])
    main.sort(key=order)
    extra.sort(key=order)
    decks[key] = {
        "key": key, "name": set_name, "origin": origin, "glyph": glyph, "color": color,
        "archetypes": arch, "races": races, "keywords": kws, "complexity": cx, "power": power,
        "sub": sub, "play": play, "strengths": strengths, "weaknesses": weaknesses, "paths": paths,
        "released": s["release"][:10], "source": "https://www.masterduelmeta.com" + s["linkedArticle"]["url"],
        "main": main, "extra": extra,
    }

# ---------------------------------------------------------------- questions
QUESTIONS = []


def art(diff, answer, wrong, zoom=1.0):
    QUESTIONS.append({"d": diff, "cat": "art", "answer": answer, "options": [answer] + wrong, "card": answer, "zoom": zoom})


def eff(diff, en, ar, answer, wrong, must, exp_en, exp_ar):
    QUESTIONS.append({"d": diff, "cat": "effect", "en": en, "ar": ar, "answer": answer, "options": [answer] + wrong,
                      "card": answer, "must": must, "exp_en": exp_en, "exp_ar": exp_ar})


def stat(diff, card, field, wrong):
    labels = {"atk": ("original ATK", "نقاط الهجوم الأصلية"), "def": ("original DEF", "نقاط الدفاع الأصلية"),
              "level": ("Level", "المستوى (Level)"), "linkval": ("Link Rating", "تصنيف الـ Link")}
    c = need(card)
    value = str(c.get(field)) if c else "?"
    en_l, ar_l = labels[field]
    QUESTIONS.append({"d": diff, "cat": "stat", "field": field, "card": card, "answer": value, "options": [value] + [str(w) for w in wrong],
                      "en": f"What is the {en_l} of this card?", "ar": f"ما {ar_l} لهذا الكرت؟",
                      "exp_en": f"{card} has {en_l} {value}.", "exp_ar": f"{card}: {ar_l} = {value}."})


def mech(diff, en, ar, answer, wrong, exp_en, exp_ar, answer_ar=None, wrong_ar=None):
    QUESTIONS.append({"d": diff, "cat": "mech", "en": en, "ar": ar, "answer": answer, "options": [answer] + wrong,
                      "options_ar": ([answer_ar] + wrong_ar) if answer_ar else None, "exp_en": exp_en, "exp_ar": exp_ar})


# Difficulty philosophy: every tier is hard. Artwork is always zoomed in (more at
# higher tiers, Legendary is also shown in grayscale), wrong answers come from the
# same archetype, stat decoys sit close to the real value, and rules questions
# cover chains, Spell Speed and summoning edge cases.
import random
rng = random.Random(20261104)
ZOOM = {"easy": 1.6, "medium": 2.0, "hard": 2.3, "legendary": 2.6}

# ---- curated artwork questions (former Hard/Legendary set, re-tiered down)
for a, w in [
    ("Ash Blossom & Joyous Spring", ["Ghost Belle & Haunted Mansion", "Ghost Ogre & Snow Rabbit", "Ghost Mourner & Moonlit Chill"]),
    ("Effect Veiler", ["Droll & Lock Bird", "PSY-Framegear Gamma", "Ghost Ogre & Snow Rabbit"]),
    ("Sky Striker Ace - Raye", ["Sky Striker Ace - Roze", "Sky Striker Ace - Kagari", "Sky Striker Ace - Shizuku"]),
    ("Fallen of Albaz", ["Aluber the Jester of Despia", "Albion the Shrouded Dragon", "Guiding Quem, the Virtuous"]),
    ("I:P Masquerena", ["S:P Little Knight", "Knightmare Unicorn", "Underworld Goddess of the Closed World"]),
    ("Infinite Impermanence", ["Breakthrough Skill", "Dimensional Barrier", "Evenly Matched"]),
    ("Called by the Grave", ["Crossout Designator", "Forbidden Droplet", "Triple Tactics Talent"]),
    ("Black Rose Dragon", ["Ruddy Rose Dragon", "Black Rose Moonlight Dragon", "Black-Winged Dragon"]),
    ("Number 39: Utopia", ["Number C39: Utopia Ray", "Number 39: Utopia Beyond", "Number 39: Utopia Double"]),
    ("Galaxy-Eyes Photon Dragon", ["Galaxy-Eyes Afterglow Dragon", "Galaxy-Eyes Cipher Dragon", "Galaxy-Eyes Full Armor Photon Dragon"]),
    ("Blue-Eyes Alternative White Dragon", ["Blue-Eyes White Dragon", "Blue-Eyes Jet Dragon", "Blue-Eyes Abyss Dragon"]),
    ("Slifer the Sky Dragon", ["The Winged Dragon of Ra", "Obelisk the Tormentor", "The Wicked Eraser"]),
    ("Black-Winged Dragon", ["Black-Winged Assault Dragon", "Blackwing Armor Master", "Blackwing Armed Wing"]),
    ("Harpie's Feather Duster", ["Heavy Storm", "Mystical Space Typhoon", "Twister"]),
    ("Swords of Revealing Light", ["Swords of Concealing Light", "Ultimate Offering", "Magic Cylinder"]),
    ("Elemental HERO Flame Wingman", ["Elemental HERO Sunrise", "Elemental HERO Shining Neos Wingman", "Elemental HERO Flame Wingman - Infernal Rage"]),
    ("Gem-Knight Garnet", ["Gem-Knight Sapphire", "Gem-Knight Tourmaline", "Gem-Knight Alexandrite"]),
    ("Shiranui Spectralsword", ["Shiranui Samurai", "Shiranui Smith", "Shiranui Spiritmaster"]),
    ("Gladiator Beast Augustus", ["Gladiator Beast Lanista", "Gladiator Beast Samnite", "Gladiator Beast Spartacus"]),
    ("Thestalos the Firestorm Monarch", ["Granmarg the Rock Monarch", "Zaborg the Thunder Monarch", "Mobius the Frost Monarch"]),
]:
    art("easy", a, w, ZOOM["easy"])
for a, w in [
    ("Mirrorjade the Iceblade Dragon", ["Albion the Branded Dragon", "Lubellion the Searing Dragon", "Rindbrumm the Striking Dragon"]),
    ("Baronne de Fleur", ["Crystal Wing Synchro Dragon", "Clear Wing Synchro Dragon", "Stardust Charge Warrior"]),
    ("Accesscode Talker", ["Decode Talker", "Transcode Talker", "Firewall Dragon"]),
    ("Kashtira Fenrir", ["Kashtira Unicorn", "Kashtira Riseheart", "Kashtira Ogre"]),
    ("Tearlaments Kitkallos", ["Tearlaments Rulkallos", "Tearlaments Kaleido-Heart", "Tearlaments Scheiren"]),
    ("Lady Labrynth of the Silver Castle", ["Lovely Labrynth of the Silver Castle", "Arianna the Labrynth Servant", "Arias the Labrynth Butler"]),
    ("S:P Little Knight", ["I:P Masquerena", "S-Force Justify", "Knightmare Phoenix"]),
    ("Branded Fusion", ["Branded Opening", "Branded in Red", "Branded Lost"]),
    ("Diabellstar the Black Witch", ["Snake-Eye Ash", "Snake-Eyes Poplar", "Snake-Eye Oak"]),
    ("Swordsoul Grandmaster - Chixiao", ["Swordsoul Supreme Sovereign - Chengying", "Swordsoul Sinister Sovereign - Qixing Longyuan", "The Three Champions of Swordsoul"]),
    ("Shiranui Samuraisaga", ["Shiranui Shogunsaga", "Shiranui Sunsaga", "Shiranui Swordsaga"]),
    ("Digital Bug Rhinosebus", ["Digital Bug Scaradiator", "Digital Bug Corebage", "Digital Bug Centibit"]),
    ("Blackwing - Zephyros the Elite", ["Blackwing - Sudri the Phantom Glimmer", "Blackwing - Simoon the Poison Wind", "Blackwing - Kalut the Moon Shadow"]),
    ("Blue-Eyes Chaos MAX Dragon", ["Blue-Eyes Chaos Dragon", "Blue-Eyes Twin Burst Dragon", "Blue-Eyes Tyrant Dragon"]),
    ("Shiranui Solitaire", ["Shiranui Samurai", "Shiranui Spiritmaster", "Shiranui Squire"]),
    ("Caius the Shadow Monarch", ["Raiza the Storm Monarch", "Mobius the Frost Monarch", "Zaborg the Thunder Monarch"]),
    ("Swordsoul of Mo Ye", ["Swordsoul of Taia", "Swordsoul Strategist Longyuan", "Swordsoul Auspice Chunjun"]),
    ("Blackwing - Gale the Whirlwind", ["Blackwing - Bora the Spear", "Blackwing - Kalut the Moon Shadow", "Blackwing - Shura the Blue Flame"]),
    ("Digital Bug Corebage", ["Digital Bug Rhinosebus", "Digital Bug Scaradiator", "Digital Bug Cocoondenser"]),
    ("Gladiator Beast Andabata", ["Gladiator Beast Gaiodiaz", "Gladiator Beast Tamer Editor", "Gladiator Beast Heraklinos"]),
    ("Vision HERO Faris", ["Vision HERO Increase", "Vision HERO Vyon", "Vision HERO Trinity"]),
]:
    art("medium", a, w, ZOOM["medium"])

# ---- generated artwork questions: answer and decoys from the same archetype and card group
taken = {q["answer"] for q in QUESTIONS}


def group(c):
    if "Spell" in c["type"]:
        return "spell"
    if "Trap" in c["type"]:
        return "trap"
    return "extra" if c.get("frameType", "").split("_")[0] in ("fusion", "synchro", "xyz", "link") else "main"


def auto_art(diff, archetypes, mode, limit):
    made = 0
    for arch in archetypes:
        if made >= limit:
            break
        cards = [c for c in catalog.values() if c.get("archetype") == arch and c.get("frameType") not in ("token", "skill")
                 and RARITY.get((c.get("misc_info") or [{}])[0].get("md_rarity"))]
        groups = {}
        for c in cards:
            groups.setdefault(group(c), []).append(c)
        views = lambda c: c["misc_info"][0].get("views") or 0
        cand = sorted((c for g in groups.values() if len(g) >= 4 for c in g if c["name"] not in taken), key=views, reverse=True)
        if not cand:
            continue
        cut = max(1, len(cand) // 3)
        subset = cand[:cut] if mode == "popular" else cand[len(cand) // 2:] or cand
        ans = rng.choice(subset)
        g = [c for c in groups[group(ans)] if c["name"] != ans["name"]]
        g.sort(key=lambda c: abs(views(c) - views(ans)))
        wrong = [c["name"] for c in rng.sample(g[:6], 3)]
        art(diff, ans["name"], wrong, ZOOM[diff])
        taken.add(ans["name"])
        made += 1


HARD_ARCH = ["Sky Striker", "Tearlaments", "Kashtira", "Labrynth", "Spright", "Snake-Eye", "Tri-Brigade", "Dragonmaid", "Eldlich",
             "Drytron", "Floowandereeze", "Purrely", "Rescue-ACE", "Fire King", "Centur-Ion", "Mikanko", "Runick", "Exosister",
             "Salamangreat", "Virtual World", "Dogmatika", "Despia", "Branded", "Ryzeal", "Mitsurugi", "Maliss", "Fiendsmith", "Yubel",
             "Voiceless Voice", "Visas"]
LEG_ARCH = ["Shaddoll", "Nekroz", "Burning Abyss", "Lightsworn", "Six Samurai", "Fire Fist", "Zoodiac", "Invoked", "Orcust",
            "The Phantom Knights", "Altergeist", "Thunder Dragon", "Madolche", "Ritual Beast", "Crystron", "Gouki", "Mathmech",
            "Dinomorphia", "Ghoti", "Marincess", "Prank-Kids", "Infernoble Knight", "Live☆Twin", "Evil★Twin", "Memento",
            "Vanquish Soul", "Azamina", "White Forest", "K9", "Yummy", "Sky Striker", "Tearlaments", "Kashtira", "Labrynth"]
auto_art("hard", HARD_ARCH, "popular", 22)
auto_art("legendary", LEG_ARCH, "obscure", 22)


# ---- stat questions: decoys sit close to the real value
def auto_stat(diff, card, field):
    c = need(card)
    if not c or c.get(field) is None:
        errors.append(f"stat field {field} missing for {card}")
        return
    v = int(c[field])
    if field == "level":
        cand = [x for x in (v - 2, v - 1, v + 1, v + 2) if 1 <= x <= 12]
    else:
        step = {"easy": 300, "medium": 200, "hard": 100, "legendary": 100}[diff]
        cand = [x for x in (v - 3 * step, v - 2 * step, v - step, v + step, v + 2 * step, v + 3 * step) if x >= 0]
        cand.sort(key=lambda x: abs(x - v))
        cand = cand[:4]
    stat(diff, card, field, rng.sample(cand, 3))


for d, rows in {
    "easy": [("Black Rose Dragon", "atk"), ("Stardust Dragon", "def"), ("Number 39: Utopia", "atk"), ("Galaxy-Eyes Photon Dragon", "level")],
    "medium": [("Caius the Shadow Monarch", "def"), ("Swordsoul of Mo Ye", "atk"), ("Gem-Knight Garnet", "atk"), ("Blackwing - Gale the Whirlwind", "atk")],
    "hard": [("Ash Blossom & Joyous Spring", "def"), ("Fallen of Albaz", "atk"), ("I:P Masquerena", "atk"), ("Effect Veiler", "def")],
    "legendary": [("Mirrorjade the Iceblade Dragon", "atk"), ("Baronne de Fleur", "def"), ("Kashtira Fenrir", "atk"), ("Tearlaments Kitkallos", "def")],
}.items():
    for card, field in rows:
        auto_stat(d, card, field)

# ---- effect questions (every "must" phrase is checked against the real card text)
E = eff
E("easy", "Which Spell Card destroys all monsters on the field?", "أي كرت سحر يدمّر جميع الوحوش في الملعب؟",
  "Dark Hole", ["Raigeki", "Harpie's Feather Duster", "Lightning Storm"], ["Destroy all monsters on the field"],
  "Dark Hole destroys every monster on the field, yours included. Raigeki only hits your opponent's monsters.",
  "Dark Hole يدمّر كل الوحوش في الملعب لك وللخصم، أما Raigeki فيدمّر وحوش الخصم فقط.")
E("easy", "Which card banishes 10 cards from the top of your Deck face-down as a cost to draw 2?", "أي كرت يطرد 10 كروت مقلوبة من أعلى الـ Deck كتكلفة لسحب كرتين؟",
  "Pot of Desires", ["Pot of Prosperity", "Pot of Extravagance", "Pot of Duality"], ["Banish 10 cards from the top of your Deck"],
  "Pot of Desires banishes the top 10 cards face-down, then draws 2.", "Pot of Desires يطرد أعلى 10 كروت مقلوبة ثم يسحب كرتين.")
E("easy", "Which Quick-Play Spell banishes a monster from your opponent's GY and stops cards with that name for the next turn?", "أي كرت سحر سريع يطرد وحشًا من مقبرة الخصم ويوقف الكروت التي تحمل نفس الاسم للدور التالي؟",
  "Called by the Grave", ["Crossout Designator", "Cosmic Cyclone", "Book of Moon"], ["Target 1 monster in your opponent's GY; banish it"],
  "Called by the Grave banishes a GY monster and negates same-name effects until the end of the next turn.",
  "Called by the Grave يطرد وحشًا من المقبرة ويبطل تأثيرات الكروت بنفس الاسم حتى نهاية الدور التالي.")
E("easy", "Which Monarch can destroy up to two Spell/Trap cards when it is Tribute Summoned?", "أي Monarch يدمّر حتى كرتي سحر/فخ عند استدعائه بالتضحية؟",
  "Mobius the Frost Monarch", ["Raiza the Storm Monarch", "Caius the Shadow Monarch", "Zaborg the Thunder Monarch"],
  ["Tribute Summoned", "Spell/Trap"], "Mobius destroys up to 2 Spells/Traps when Tribute Summoned.", "Mobius يدمّر حتى كرتي سحر/فخ عند استدعائه بالتضحية.")
E("medium", "Which Monarch returns a card on the field to the top of the Deck when Tribute Summoned?", "أي Monarch يعيد كرتًا من الملعب إلى أعلى الـ Deck عند استدعائه بالتضحية؟",
  "Raiza the Storm Monarch", ["Mobius the Frost Monarch", "Caius the Shadow Monarch", "Granmarg the Rock Monarch"],
  ["top of the Deck"], "Raiza places 1 targeted card on the field on top of the Deck.", "Raiza يضع كرتًا مستهدفًا من الملعب فوق الـ Deck.")
E("medium", "Which Trap negates a monster's effects and, if it was Set before activation, also negates spells and traps in its column?", "أي فخ يبطل تأثيرات وحش، وإذا كان مخفيًا قبل التفعيل يبطل أيضًا الكروت في نفس العمود؟",
  "Infinite Impermanence", ["Breakthrough Skill", "Effect Veiler", "Dimensional Barrier"], ["Spell/Trap effects in this column are negated"],
  "Infinite Impermanence, if Set before activation, also negates other Spell/Trap effects in that column for the turn.",
  "Infinite Impermanence إذا كان مخفيًا قبل التفعيل يبطل كذلك تأثيرات كروت السحر/الفخ في نفس العمود.")
E("medium", "Which Counter Trap costs exactly 1500 LP to negate a summon or a monster effect?", "أي فخ مضاد يكلّف 1500 نقطة حياة لإبطال استدعاء أو تأثير وحش؟",
  "Solemn Strike", ["Solemn Judgment", "Solemn Warning", "Black Horn of Heaven"], ["1500 LP"],
  "Solemn Strike pays 1500 LP. Solemn Judgment costs half your LP, and Solemn Warning costs 2000.",
  "Solemn Strike يكلّف 1500. Solemn Judgment يكلّف نصف نقاط حياتك، و Solemn Warning يكلّف 2000.")
E("medium", "Which Fusion Spell discards 1 card as a cost and cannot be responded to?", "أي كرت سحر Fusion يتخلص من كرت كتكلفة ولا يمكن الرد عليه؟",
  "Super Polymerization", ["Polymerization", "Instant Fusion", "Fusion Gate"], ["in response to this card's activation"],
  "Neither player can activate cards or effects in response to Super Polymerization.", "لا يمكن لأي لاعب الرد على تفعيل Super Polymerization.")
E("hard", "Which Shiranui monster can Tribute 1 Zombie monster to Special Summon a Zombie Tuner with 0 DEF from the Deck?", "أي وحش Shiranui يضحّي بوحش Zombie ليستدعي من الـ Deck وحش Zombie Tuner دفاعه 0؟",
  "Shiranui Solitaire", ["Shiranui Spiritmaster", "Shiranui Samurai", "Shiranui Spectralsword"], ["0 DEF", "Zombie Tuner"],
  "Shiranui Solitaire Tributes a Zombie to summon a 0-DEF Zombie Tuner from the Deck.", "Shiranui Solitaire يضحّي بوحش Zombie ويستدعي Zombie Tuner دفاعه 0 من الـ Deck.")
E("hard", "Which monster can be discarded to negate an effect that adds a card from the Deck to the hand?", "أي وحش يمكن التخلص منه من اليد لإبطال تأثير يضيف كرتًا من الـ Deck إلى اليد؟",
  "Ash Blossom & Joyous Spring", ["Ghost Belle & Haunted Mansion", "Effect Veiler", "Droll & Lock Bird"], ["Add a card from the Deck to the hand"],
  "Ash Blossom negates searches, Deck summons and Deck-to-GY effects.", "Ash Blossom يبطل البحث والاستدعاء من الـ Deck وإرسال الكروت من الـ Deck للمقبرة.")
E("hard", "Which Normal Spell can only be activated if your opponent activated a monster effect during your Main Phase this turn?", "أي كرت سحر عادي لا يُفعّل إلا إذا فعّل الخصم تأثير وحش خلال الـ Main Phase الخاصة بك في هذا الدور؟",
  "Triple Tactics Talent", ["Triple Tactics Thrust", "Pot of Prosperity", "Forbidden Droplet"], ["activated a monster effect during your Main Phase"],
  "Triple Tactics Talent needs an opponent's monster effect during your Main Phase, then draws 2, steals a monster, or checks their hand.",
  "Triple Tactics Talent يحتاج أن يفعّل الخصم تأثير وحش في الـ Main Phase الخاصة بك.")
E("hard", "Which Spell makes you declare a card name and banish one copy of it from your Main Deck?", "أي كرت سحر يجعلك تعلن اسم كرت وتطرد نسخة منه من الـ Main Deck؟",
  "Crossout Designator", ["Called by the Grave", "Forbidden Droplet", "Prohibition"], ["Declare 1 card name"],
  "Crossout Designator banishes a declared card from your Main Deck and negates same-name effects for the turn.",
  "Crossout Designator يطرد الكرت المعلن من الـ Main Deck ويبطل تأثيرات الكروت بنفس الاسم لهذا الدور.")
E("legendary", "Which Link Monster can gain ATK equal to a targeted Link Monster's Link Rating x 1000?", "أي وحش Link يكتسب هجومًا يساوي Link Rating لوحش Link مستهدف × 1000؟",
  "Accesscode Talker", ["Decode Talker", "Borreload Dragon", "Knightmare Unicorn"], ["Link Rating x 1000"],
  "Accesscode Talker targets a Link Monster used as its material and gains ATK equal to its Link Rating x 1000.",
  "Accesscode Talker يستهدف وحش Link استُخدم كمادة له ويكتسب هجومًا يساوي Link Rating × 1000.")
E("legendary", "Which Link-2 monster can Link Summon during your opponent's Main Phase using materials including itself?", "أي وحش Link-2 يستطيع استدعاء Link في الـ Main Phase الخاصة بالخصم باستخدام نفسه كمادة؟",
  "I:P Masquerena", ["S:P Little Knight", "Knightmare Phoenix", "Salamangreat Almiraj"], ["opponent's Main Phase", "including this card"],
  "I:P Masquerena can Link Summon on the opponent's Main Phase using itself as material.", "I:P Masquerena تستطيع استدعاء Link في الـ Main Phase الخاصة بالخصم باستخدام نفسها كمادة.")
E("legendary", "Which Xyz Monster gives your WATER monsters 500 ATK while it has an originally WATER material attached?", "أي وحش Xyz يعطي وحوش WATER لديك 500 هجوم ما دام لديه مادة كانت WATER في الأصل؟",
  "Abyss Dweller", ["Number 101: Silent Honor ARK", "Number 41: Bagooska the Terribly Tired Tapir", "Divine Arsenal AA-ZEUS - Sky Thunder"], ["originally WATER"],
  "Abyss Dweller boosts WATER monsters by 500 ATK while it has an originally WATER material.", "Abyss Dweller يرفع هجوم وحوش WATER بمقدار 500 ما دام لديه مادة كانت WATER في الأصل.")
E("legendary", "Which Link-2 gains its banish effect only if it was Link Summoned using a Fusion, Synchro, Xyz, or Link Monster?", "أي وحش Link-2 يحصل على تأثير الطرد فقط إذا استُدعي باستخدام وحش Fusion أو Synchro أو Xyz أو Link؟",
  "S:P Little Knight", ["I:P Masquerena", "Knightmare Phoenix", "Underworld Goddess of the Closed World"], ["Fusion, Synchro, Xyz, or Link Monster"],
  "S:P Little Knight needs a Fusion, Synchro, Xyz or Link material to use its banish effect.", "S:P Little Knight يحتاج مادة Fusion أو Synchro أو Xyz أو Link لتفعيل تأثير الطرد.")

# ---- rules and mechanics
M = mech
M("easy", "How many Life Points does each player start with in Master Duel?", "كم نقطة حياة يبدأ بها كل لاعب في Master Duel؟", "8000", ["4000", "6000", "10000"],
  "Each player starts with 8000 LP.", "كل لاعب يبدأ بـ 8000 نقطة حياة.")
M("easy", "Which phase comes between the Draw Phase and Main Phase 1?", "أي مرحلة تأتي بين الـ Draw Phase و Main Phase 1؟", "Standby Phase", ["End Phase", "Battle Phase", "Damage Step"],
  "Turn order: Draw Phase, Standby Phase, Main Phase 1, Battle Phase, Main Phase 2, End Phase.", "الترتيب: Draw ثم Standby ثم Main 1 ثم Battle ثم Main 2 ثم End.")
M("easy", "A Level 3 Tuner and a Level 4 non-Tuner are used for a Synchro Summon. What Level is the Synchro Monster?", "Tuner مستوى 3 مع وحش غير Tuner مستوى 4 لاستدعاء Synchro. ما مستوى وحش الـ Synchro؟",
  "7", ["6", "8", "4"], "Synchro Levels add up: 3 + 4 = 7.", "المستويات تُجمع: 3 + 4 = 7.")
M("medium", "How many cards can a player hold at the end of their turn before discarding?", "كم كرت يمكن للاعب أن يحتفظ به في يده في نهاية دوره قبل أن يتخلص من الزائد؟", "6", ["5", "7", "8"],
  "In the End Phase you discard down to 6 cards.", "في الـ End Phase تتخلص من الكروت حتى يتبقى 6.")
M("medium", "What can the player going first do on their first turn?", "ماذا يستطيع اللاعب الذي يبدأ أولًا أن يفعل في دوره الأول؟", "Normal Summon a monster",
  ["Draw a card in the Draw Phase", "Conduct a Battle Phase", "Attack directly"],
  "The first player skips the draw and cannot enter the Battle Phase on turn 1.", "اللاعب الأول لا يسحب ولا يدخل الـ Battle Phase في الدور الأول.")
M("medium", "A Quick-Play Spell was Set this turn. When can you activate it?", "كرت سحر سريع تم إخفاؤه هذا الدور. متى يمكن تفعيله؟", "From the next turn onward",
  ["Immediately", "Only in the Battle Phase", "Only from the hand"],
  "A Set Quick-Play Spell cannot be activated the turn it was Set.", "كرت السحر السريع المخفي لا يُفعّل في نفس الدور الذي أُخفي فيه.")
M("hard", "In a chain, which Chain Link resolves first?", "في السلسلة (Chain)، أي حلقة تُحل أولًا؟", "The last one added",
  ["The first one activated", "The turn player's", "The one with the highest Spell Speed"],
  "Chains resolve backwards: the last Chain Link resolves first.", "السلسلة تُحل بالعكس: آخر حلقة تُحل أولًا.")
M("hard", "What is the Spell Speed of a Counter Trap?", "ما الـ Spell Speed لكرت فخ مضاد (Counter Trap)؟", "3", ["1", "2", "4"],
  "Counter Traps are Spell Speed 3, the highest. Only another Spell Speed 3 card can respond to them.",
  "الفخاخ المضادة Spell Speed 3 وهي الأعلى، ولا يرد عليها إلا كرت Spell Speed 3.")
M("hard", "A Pendulum Monster on the field would be sent to the GY. Where does it go instead?", "وحش Pendulum في الملعب سيُرسل إلى المقبرة. أين يذهب بدلًا من ذلك؟", "Face-up to the Extra Deck",
  ["Banished face-down", "Bottom of the Deck", "Back to the hand"],
  "Pendulum Monsters on the field go face-up to the Extra Deck instead of the GY.", "وحوش Pendulum في الملعب تذهب مكشوفة إلى الـ Extra Deck بدل المقبرة.")
M("legendary", "A Link-3 monster is Link Summoned using a Link-2 monster. What is the minimum number of other monsters needed?", "وحش Link-3 يُستدعى باستخدام وحش Link-2. كم وحشًا آخر تحتاج على الأقل؟",
  "1", ["2", "3", "0"], "A Link Monster used as material can count as its Link Rating, so Link-2 + 1 monster = 3.",
  "وحش الـ Link المستخدم كمادة يمكن احتسابه بقيمة Link Rating، لذلك Link-2 + وحش واحد = 3.")
M("legendary", "Tokens cannot be used as material for which kind of summon?", "الـ Tokens لا يمكن استخدامها كمادة لأي نوع من الاستدعاء؟", "Xyz Summon",
  ["Synchro Summon", "Link Summon", "Tribute Summon"],
  "Tokens cannot become Xyz Material. They can be used for Synchro, Link and Tribute Summons.",
  "الـ Tokens لا تصبح مادة Xyz، لكن يمكن استخدامها في Synchro و Link والتضحية.")
M("legendary", "Which summon can use a Link Monster as material?", "أي استدعاء يمكنه استخدام وحش Link كمادة؟", "Link Summon",
  ["Synchro Summon", "Xyz Summon", "Ritual Summon"],
  "Link Monsters have no Level, so they cannot be used for Synchro, Xyz or Ritual Summons.", "وحوش Link ليس لها مستوى، فلا تُستخدم في Synchro أو Xyz أو Ritual.")

# verify questions
question_cards = set()
for i, q in enumerate(QUESTIONS):
    q["id"] = f"Q{i + 1:02d}"
    if len(set(q["options"])) != 4:
        errors.append(f"{q['id']} options are not 4 distinct values: {q['options']}")
    if q["cat"] in ("art", "effect"):
        for name in q["options"]:
            need(name)
        question_cards.add(q["answer"])
        if q["cat"] == "effect":
            desc = catalog.get(q["answer"], {}).get("desc", "")
            for m in q.pop("must"):
                if m.lower().replace(" x ", " × ") not in desc.lower().replace(" x ", " × ") and m.lower() not in desc.lower():
                    errors.append(f"{q['id']} effect text check failed for {q['answer']}: '{m}' not in card text")
        if q["cat"] == "art":
            q["exp_en"] = f"This artwork belongs to {q['answer']}."
            q["exp_ar"] = f"هذه الصورة لكرت {q['answer']}."
    if q["cat"] == "stat":
        c = need(q["card"])
        question_cards.add(q["card"])
        if c and str(c.get(q["field"])) != q["answer"]:
            errors.append(f"{q['id']} stat mismatch")
counts = {}
for q in QUESTIONS:
    counts[(q["d"], q["cat"])] = counts.get((q["d"], q["cat"]), 0) + 1
for d in ("easy", "medium", "hard", "legendary"):
    want = {"art": 18, "effect": 3, "stat": 3, "mech": 3}  # minimums so Hard+Legendary-only runs (14/2/2/2 per tier) still vary
    for cat, n in want.items():
        if counts.get((d, cat), 0) < n:
            errors.append(f"bank {d}/{cat} has {counts.get((d, cat))}, expected at least {n}")

# ---------------------------------------------------------------- reward pools
STAPLES = [
    "Ash Blossom & Joyous Spring", "Effect Veiler", "Infinite Impermanence", "Called by the Grave", "Crossout Designator",
    "Triple Tactics Talent", "Pot of Prosperity", "Pot of Desires", "Forbidden Droplet", "Ghost Belle & Haunted Mansion",
    "Ghost Ogre & Snow Rabbit", "Nibiru, the Primal Being", "Dark Ruler No More", "Harpie's Feather Duster", "Lightning Storm",
    "Cosmic Cyclone", "Mystical Space Typhoon", "Monster Reborn", "Dark Hole", "Raigeki", "Torrential Tribute", "Solemn Judgment",
    "Solemn Strike", "Mirror Force", "Bottomless Trap Hole", "Compulsory Evacuation Device", "Book of Moon", "Forbidden Chalice",
    "Super Polymerization", "Polymerization", "Instant Fusion", "Reinforcement of the Army", "Upstart Goblin", "Card Destruction",
    "Swords of Revealing Light", "Magic Cylinder", "Sakuretsu Armor", "Twin Twisters", "Heavy Storm", "Foolish Burial",
    "Accesscode Talker", "Knightmare Phoenix", "Knightmare Unicorn", "I:P Masquerena", "S:P Little Knight", "Decode Talker",
    "Underworld Goddess of the Closed World", "Baronne de Fleur", "Crystal Wing Synchro Dragon", "Black Rose Dragon",
    "Stardust Dragon", "Number 39: Utopia", "Abyss Dweller", "Divine Arsenal AA-ZEUS - Sky Thunder", "Borreload Dragon",
    "Linkuriboh", "Salamangreat Almiraj", "Predaplant Verte Anaconda", "Elder Entity N'tss", "Mudragon of the Swamp",
    "Gem-Knight Master Diamond", "Gem-Knight Lady Lapis Lazuli", "Gem-Knight Seraphinite", "Gem-Knight Prismaura", "Gem-Knight Citrine",
    "Gem-Knight Pearl", "Gem-Knight Lazuli", "Gem-Knight Crystal", "Gem-Knight Phantom Quartz",
    "Shiranui Sunsaga", "Shiranui Swordsaga", "Shiranui Squire", "Shiranui Sunsaga", "Zombie World", "Book of Life", "Glow-Up Bulb",
    "Uni-Zombie", "Mezuki", "Doomking Balerdroch", "Gozuki",
    "Gladiator Beast Heraklinos", "Gladiator Beast Gyzarus", "Gladiator Beast Bestiari", "Gladiator Beast Darius", "Gladiator Beast Equeste",
    "Gladiator Beast Laquari", "Gladiator Beast Secutor", "Gladiator Beast War Chariot", "Gladiator Proving Ground", "Gladiator Beast Dimacari",
    "Ehther the Heavenly Monarch", "Erebus the Underworld Monarch", "The Monarchs Stormforth", "Pantheism of the Monarchs",
    "Domain of the True Monarchs", "Tenacity of the Monarchs", "Edea the Heavenly Squire", "Eidos the Underworld Squire",
    "Mithra the Thunder Vassal", "Kuraz the Light Monarch", "Erebus the Underworld Monarch",
    "Number 101: Silent Honor ARK", "Number 41: Bagooska the Terribly Tired Tapir",
    "Gem-Knight Fusion", "Gem-Knight Aquamarine",
    "Blue-Eyes White Dragon", "Blue-Eyes Alternative White Dragon", "Blue-Eyes Jet Dragon", "Blue-Eyes Abyss Dragon", "Sage with Eyes of Blue",
    "Bingo Machine, Go!!!", "Blue-Eyes Spirit Dragon", "Blue-Eyes Ultimate Dragon", "Neo Blue-Eyes Ultimate Dragon",
    "Blackwing - Simoon the Poison Wind", "Blackwing Full Armor Master", "Blackwing - Silverwind the Ascendant", "Blackwing - Bora the Spear",
    "Swordsoul of Taia", "Swordsoul Strategist Longyuan", "Swordsoul Supreme Sovereign - Chengying", "Swordsoul Sinister Sovereign - Qixing Longyuan",
    "The Three Champions of Swordsoul", "Swordsoul Emergence", "Incredible Ecclesia, the Virtuous",
    "Elemental HERO Stratos", "Elemental HERO Shadow Mist", "Elemental HERO Liquid Soldier", "Destiny HERO - Malicious",
    "Elemental HERO Honest Neos", "Destiny HERO - Destroyer Phoenix Enforcer", "Elemental HERO Sunrise", "Vision HERO Vyon", "Mask Change",
    "Fusion Destiny", "Elemental HERO Brave Neos",
    "Dark Magician", "Dark Magician Girl", "Red-Eyes Black Dragon", "Cyber Dragon", "Galaxy-Eyes Photon Dragon", "Summoned Skull", "Kuriboh",
    "Elemental HERO Neos", "Exodia the Forbidden One", "Black-Winged Dragon", "Slifer the Sky Dragon", "Obelisk the Tormentor",
    "Sky Striker Ace - Raye", "Fallen of Albaz", "Mirrorjade the Iceblade Dragon", "Kashtira Fenrir", "Tearlaments Kitkallos",
    "Lady Labrynth of the Silver Castle", "Branded Fusion", "Diabellstar the Black Witch", "Swordsoul Grandmaster - Chixiao",
    "Shiranui Samuraisaga", "Digital Bug Rhinosebus", "Blackwing - Zephyros the Elite", "Blue-Eyes Chaos MAX Dragon",
    "Shiranui Solitaire", "Caius the Shadow Monarch", "Swordsoul of Mo Ye", "Blackwing - Gale the Whirlwind", "Digital Bug Corebage",
    "Gladiator Beast Andabata", "Vision HERO Faris", "Black Rose Dragon", "Gem-Knight Garnet", "Shiranui Spectralsword",
    "Gladiator Beast Augustus", "Thestalos the Firestorm Monarch", "Elemental HERO Flame Wingman", "Mobius the Frost Monarch",
    "Raiza the Storm Monarch", "Polymerization",
]
pool = []
seen = set()
for name in STAPLES:
    if name in seen:
        continue
    seen.add(name)
    if name not in catalog:
        print("skip (not in Master Duel catalog):", name, file=sys.stderr)
        continue
    pool.append(name)

# Archetype support: the most viewed Master Duel cards of each deck's own archetype,
# so deck-aware rewards have real upgrade options at every rarity.
for meta in DECK_META:
    arch = set(meta[5])
    extra_support = sorted(
        (c for c in catalog.values()
         if c.get("archetype") in arch and c["name"] not in seen and c["name"] not in deck_cards
         and RARITY.get((c.get("misc_info") or [{}])[0].get("md_rarity")) and c["name"] not in banlist),
        key=lambda c: -(c["misc_info"][0].get("views") or 0))[:10]
    for c in extra_support:
        seen.add(c["name"])
        pool.append(c["name"])

used = sorted(deck_cards | question_cards | set(pool))
# names that only appear as wrong options: name only (no image needed)
option_names = sorted({o for q in QUESTIONS if q["cat"] in ("art", "effect") for o in q["options"]} - set(used))

if errors:
    print("\n".join(errors), file=sys.stderr)
    sys.exit(1)


def slim(name, full=True):
    c = catalog[name]
    r = {"id": c["id"], "n": name, "t": c["type"], "f": c.get("frameType", ""), "r": RARITY[c["misc_info"][0]["md_rarity"]],
         "a": c.get("archetype", ""), "rc": c.get("race", "")}
    for src, dst in (("attribute", "at"), ("level", "lv"), ("linkval", "lk"), ("atk", "atk"), ("def", "def"), ("scale", "sc")):
        if c.get(src) is not None:
            r[dst] = c[src]
    if name in banlist:
        r["ban"] = banlist[name]
    if full:
        r["d"] = c.get("desc", "")
        r["img"] = 1
    return r


cards = [slim(n) for n in used] + [slim(n, full=False) for n in option_names]
rar = {}
for n in pool:
    rar[RARITY[catalog[n]["misc_info"][0]["md_rarity"]]] = rar.get(RARITY[catalog[n]["misc_info"][0]["md_rarity"]], 0) + 1
data = {
    "meta": {"snapshot": SNAPSHOT, "cardSource": "YGOPRODeck API v7 (format=master duel, misc_info.md_rarity)",
             "deckSource": "MasterDuelMeta Structure Deck contents", "banlistSource": "MasterDuelMeta Master Duel Forbidden & Limited List",
             "catalogSize": len(catalog), "banlistSize": len(banlist)},
    "cards": cards, "decks": decks, "questions": QUESTIONS, "pool": pool,
    "banlist": banlist,
}
OUT.write_text(json.dumps(data, ensure_ascii=False, separators=(",", ":")))
if len(used) > 505:
    print(f"too many images for one artifact version: {len(used)}", file=sys.stderr)
    sys.exit(1)
print("bank:", {f"{d}/{c}": n for (d, c), n in sorted(counts.items())})
print(f"ok: {len(cards)} cards ({len(used)} with art), {len(decks)} decks, {len(QUESTIONS)} questions, pool {len(pool)} {rar}, banlist {len(banlist)}")
