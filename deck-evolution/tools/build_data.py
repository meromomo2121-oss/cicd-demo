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


# ---- EASY (N rewards)
art("easy", "Blue-Eyes White Dragon", ["Blue-Eyes Alternative White Dragon", "Blue-Eyes Jet Dragon", "Azure-Eyes Silver Dragon"])
art("easy", "Dark Magician", ["Dark Magician Girl", "Magician of Black Chaos", "Dark Magician of Chaos"])
art("easy", "Red-Eyes Black Dragon", ["Red-Eyes Darkness Dragon", "Red-Eyes Flare Metal Dragon", "Red-Eyes Black Meteor Dragon"])
art("easy", "Dark Magician Girl", ["Apple Magician Girl", "Berry Magician Girl", "Chocolate Magician Girl"])
art("easy", "Cyber Dragon", ["Cyber Dragon Core", "Cyber Dragon Herz", "Cyber Dragon Zwei"])
art("easy", "Exodia the Forbidden One", ["Right Arm of the Forbidden One", "Left Arm of the Forbidden One", "Exodius the Ultimate Forbidden Lord"])
art("easy", "Stardust Dragon", ["Stardust Spark Dragon", "Shooting Star Dragon", "Majestic Star Dragon"])
art("easy", "Kuriboh", ["Winged Kuriboh", "Kuribandit", "Kuriphoton"])
art("easy", "Mirror Force", ["Drowning Mirror Force", "Storming Mirror Force", "Quaking Mirror Force"])
art("easy", "Summoned Skull", ["Archfiend of Gilfer", "Skull Archfiend of Lightning", "Archfiend Black Skull Dragon"])
art("easy", "Monster Reborn", ["Call of the Haunted", "Premature Burial", "Soul Charge"])
art("easy", "Dark Hole", ["Raigeki", "Lightning Storm", "Torrential Tribute"])
art("easy", "Elemental HERO Neos", ["Elemental HERO Honest Neos", "Elemental HERO Brave Neos", "Elemental HERO Stratos"])
art("easy", "Polymerization", ["Super Polymerization", "Fusion Gate", "Miracle Fusion"])
eff("easy", "Which Monarch can destroy up to two Spell/Trap cards when it is Tribute Summoned?",
    "أي Monarch يدمّر ما يصل إلى كرتي سحر/فخ عند استدعائه بالتضحية؟",
    "Mobius the Frost Monarch", ["Raiza the Storm Monarch", "Caius the Shadow Monarch", "Zaborg the Thunder Monarch"],
    ["Tribute Summoned", "Spell/Trap"], "Mobius targets and destroys up to 2 Spells/Traps when Tribute Summoned.",
    "Mobius يستهدف ويدمّر حتى كرتي سحر/فخ عند استدعائه بالتضحية.")
eff("easy", "Which Spell Card destroys all monsters on the field?", "أي كرت سحر يدمّر جميع الوحوش في الملعب؟",
    "Dark Hole", ["Raigeki", "Harpie's Feather Duster", "Lightning Storm"], ["Destroy all monsters on the field"],
    "Dark Hole destroys every monster on the field, both yours and your opponent's. Raigeki only hits your opponent's monsters.",
    "Dark Hole يدمّر كل الوحوش في الملعب لك وللخصم، أما Raigeki فيدمّر وحوش الخصم فقط.")
stat("easy", "Blue-Eyes White Dragon", "atk", [2500, 2800, 3500])
stat("easy", "Dark Magician", "atk", [2000, 2400, 3000])
mech("easy", "Which of these card types normally belongs in the Extra Deck?", "أي نوع من هذه الكروت يوضع عادةً في الـ Extra Deck؟",
     "Fusion Monster", ["Normal Spell", "Normal Trap", "Normal Monster"],
     "Fusion, Synchro, Xyz and Link Monsters start in the Extra Deck.", "وحوش Fusion و Synchro و Xyz و Link تبدأ في الـ Extra Deck.")
mech("easy", "What is the minimum size of a Master Duel Main Deck?", "ما أقل عدد مسموح للكروت في الـ Main Deck في Master Duel؟",
     "40", ["20", "30", "60"], "A Main Deck must contain 40 to 60 cards.", "الـ Main Deck يجب أن يحتوي من 40 إلى 60 كرت.")

# ---- MEDIUM (R rewards)
art("medium", "Black Rose Dragon", ["Ruddy Rose Dragon", "Black Rose Moonlight Dragon", "Black-Winged Dragon"])
art("medium", "Number 39: Utopia", ["Number C39: Utopia Ray", "Number 39: Utopia Beyond", "Number 39: Utopia Double"])
art("medium", "Blue-Eyes Alternative White Dragon", ["Blue-Eyes White Dragon", "Blue-Eyes Jet Dragon", "Blue-Eyes Abyss Dragon"])
art("medium", "Galaxy-Eyes Photon Dragon", ["Galaxy-Eyes Afterglow Dragon", "Galaxy-Eyes Cipher Dragon", "Galaxy-Eyes Full Armor Photon Dragon"])
art("medium", "Slifer the Sky Dragon", ["The Winged Dragon of Ra", "Obelisk the Tormentor", "The Wicked Eraser"])
art("medium", "Obelisk the Tormentor", ["Slifer the Sky Dragon", "The Winged Dragon of Ra", "The Wicked Dreadroot"])
art("medium", "Black-Winged Dragon", ["Black-Winged Assault Dragon", "Blackwing Armor Master", "Blackwing Armed Wing"])
art("medium", "Gem-Knight Garnet", ["Gem-Knight Sapphire", "Gem-Knight Tourmaline", "Gem-Knight Alexandrite"])
art("medium", "Shiranui Spectralsword", ["Shiranui Samurai", "Shiranui Smith", "Shiranui Spiritmaster"])
art("medium", "Harpie's Feather Duster", ["Heavy Storm", "Mystical Space Typhoon", "Twister"])
art("medium", "Gladiator Beast Augustus", ["Gladiator Beast Lanista", "Gladiator Beast Samnite", "Gladiator Beast Spartacus"])
art("medium", "Thestalos the Firestorm Monarch", ["Granmarg the Rock Monarch", "Zaborg the Thunder Monarch", "Mobius the Frost Monarch"])
art("medium", "Swords of Revealing Light", ["Swords of Concealing Light", "Ultimate Offering", "Magic Cylinder"])
art("medium", "Elemental HERO Flame Wingman", ["Elemental HERO Sunrise", "Elemental HERO Shining Neos Wingman", "Elemental HERO Flame Wingman - Infernal Rage"])
eff("medium", "Which Monarch returns a card on the field to the top of the Deck when Tribute Summoned?",
    "أي Monarch يعيد كرتًا من الملعب إلى أعلى الـ Deck عند استدعائه بالتضحية؟",
    "Raiza the Storm Monarch", ["Mobius the Frost Monarch", "Caius the Shadow Monarch", "Granmarg the Rock Monarch"],
    ["top of the Deck"], "Raiza places 1 targeted card on the field on top of the Deck.", "Raiza يضع كرتًا مستهدفًا من الملعب فوق الـ Deck.")
eff("medium", "Which Spell Card targets 1 monster in either player's GY and Special Summons it?",
    "أي كرت سحر يستهدف وحشًا في مقبرة أي لاعب ويستدعيه استدعاءً خاصًا؟",
    "Monster Reborn", ["Call of the Haunted", "Premature Burial", "Soul Charge"], ["either GY"],
    "Monster Reborn revives a monster from either GY. Call of the Haunted is a Trap, and Premature Burial costs 800 LP and only targets your own GY.",
    "Monster Reborn يُحيي وحشًا من أي مقبرة. Call of the Haunted كرت فخ، و Premature Burial يكلّف 800 نقطة حياة ومن مقبرتك فقط.")
stat("medium", "Blue-Eyes White Dragon", "def", [3000, 2000, 2800])
stat("medium", "Stardust Dragon", "level", [7, 6, 9])
mech("medium", "What is the Level-like number on Xyz Monsters called?", "ما اسم الرقم الذي يُستخدم بدل المستوى في وحوش Xyz؟",
     "Rank", ["Level", "Link Rating", "Pendulum Scale"], "Xyz Monsters have Ranks instead of Levels.", "وحوش Xyz لها Rank بدل Level.")
mech("medium", "How many copies of the same card can a deck normally contain?", "كم نسخة من نفس الكرت يمكن أن تحتويها التشكيلة عادةً؟",
     "3", ["1", "2", "4"], "Up to 3 copies, unless the Forbidden & Limited List restricts the card.",
     "حتى 3 نسخ، إلا إذا قيّدت قائمة Forbidden & Limited الكرت.")

# ---- HARD (SR rewards)
art("hard", "Ash Blossom & Joyous Spring", ["Ghost Belle & Haunted Mansion", "Ghost Ogre & Snow Rabbit", "Ghost Mourner & Moonlit Chill"], 1.35)
art("hard", "Effect Veiler", ["Droll & Lock Bird", "PSY-Framegear Gamma", "Ghost Ogre & Snow Rabbit"], 1.35)
art("hard", "Sky Striker Ace - Raye", ["Sky Striker Ace - Roze", "Sky Striker Ace - Kagari", "Sky Striker Ace - Shizuku"], 1.35)
art("hard", "Fallen of Albaz", ["Aluber the Jester of Despia", "Albion the Shrouded Dragon", "Guiding Quem, the Virtuous"], 1.35)
art("hard", "I:P Masquerena", ["S:P Little Knight", "Knightmare Unicorn", "Underworld Goddess of the Closed World"], 1.35)
art("hard", "Shiranui Solitaire", ["Shiranui Samurai", "Shiranui Spiritmaster", "Shiranui Squire"], 1.35)
art("hard", "Caius the Shadow Monarch", ["Raiza the Storm Monarch", "Mobius the Frost Monarch", "Zaborg the Thunder Monarch"], 1.35)
art("hard", "Infinite Impermanence", ["Breakthrough Skill", "Dimensional Barrier", "Evenly Matched"], 1.35)
art("hard", "Called by the Grave", ["Crossout Designator", "Forbidden Droplet", "Triple Tactics Talent"], 1.35)
art("hard", "Swordsoul of Mo Ye", ["Swordsoul of Taia", "Swordsoul Strategist Longyuan", "Swordsoul Auspice Chunjun"], 1.35)
art("hard", "Blackwing - Gale the Whirlwind", ["Blackwing - Bora the Spear", "Blackwing - Kalut the Moon Shadow", "Blackwing - Shura the Blue Flame"], 1.35)
art("hard", "Digital Bug Corebage", ["Digital Bug Rhinosebus", "Digital Bug Scaradiator", "Digital Bug Cocoondenser"], 1.35)
art("hard", "Gladiator Beast Andabata", ["Gladiator Beast Gaiodiaz", "Gladiator Beast Tamer Editor", "Gladiator Beast Heraklinos"], 1.35)
art("hard", "Vision HERO Faris", ["Vision HERO Increase", "Vision HERO Vyon", "Vision HERO Trinity"], 1.35)
eff("hard", "Which Shiranui monster can Tribute 1 Zombie monster to Special Summon a Zombie Tuner with 0 DEF from the Deck?",
    "أي وحش Shiranui يضحّي بوحش Zombie ليستدعي من الـ Deck وحش Zombie Tuner دفاعه 0؟",
    "Shiranui Solitaire", ["Shiranui Spiritmaster", "Shiranui Samurai", "Shiranui Spectralsword"], ["0 DEF", "Zombie Tuner"],
    "Shiranui Solitaire Tributes a Zombie to summon a 0-DEF Zombie Tuner from the Deck.",
    "Shiranui Solitaire يضحّي بوحش Zombie ويستدعي Zombie Tuner دفاعه 0 من الـ Deck.")
eff("hard", "Which monster can be discarded to negate an effect that adds a card from the Deck to the hand?",
    "أي وحش يمكن التخلص منه من اليد لإبطال تأثير يضيف كرتًا من الـ Deck إلى اليد؟",
    "Ash Blossom & Joyous Spring", ["Ghost Belle & Haunted Mansion", "Effect Veiler", "Droll & Lock Bird"], ["Add a card from the Deck to the hand"],
    "Ash Blossom negates searches, Deck summons and Deck-to-GY effects.", "Ash Blossom يبطل البحث والاستدعاء من الـ Deck وإرسال الكروت من الـ Deck للمقبرة.")
stat("hard", "Caius the Shadow Monarch", "atk", [2200, 2600, 2800])
stat("hard", "Ash Blossom & Joyous Spring", "level", [1, 2, 4])
mech("hard", "Which summon normally requires a Tuner and one or more non-Tuner monsters?", "أي استدعاء يحتاج عادةً Tuner ووحشًا أو أكثر من غير الـ Tuner؟",
     "Synchro Summon", ["Xyz Summon", "Link Summon", "Ritual Summon"],
     "A Synchro Summon combines a Tuner with non-Tuners whose Levels add up to the Synchro's Level.",
     "استدعاء Synchro يجمع Tuner مع وحوش غير Tuner مجموع مستوياتها يساوي مستوى وحش الـ Synchro.")
mech("hard", "Which summon uses monsters with the same Level as its materials?", "أي استدعاء يستخدم وحوشًا لها نفس المستوى كمواد؟",
     "Xyz Summon", ["Synchro Summon", "Fusion Summon", "Link Summon"],
     "Xyz Monsters are summoned by overlaying monsters of the same Level.", "وحوش Xyz تُستدعى بتكديس وحوش لها نفس المستوى.")

# ---- LEGENDARY (UR rewards)
art("legendary", "Mirrorjade the Iceblade Dragon", ["Albion the Branded Dragon", "Lubellion the Searing Dragon", "Rindbrumm the Striking Dragon"], 2.1)
art("legendary", "Baronne de Fleur", ["Crystal Wing Synchro Dragon", "Clear Wing Synchro Dragon", "Stardust Charge Warrior"], 2.1)
art("legendary", "Accesscode Talker", ["Decode Talker", "Transcode Talker", "Firewall Dragon"], 2.1)
art("legendary", "Kashtira Fenrir", ["Kashtira Unicorn", "Kashtira Riseheart", "Kashtira Ogre"], 2.1)
art("legendary", "Tearlaments Kitkallos", ["Tearlaments Rulkallos", "Tearlaments Kaleido-Heart", "Tearlaments Scheiren"], 2.1)
art("legendary", "Lady Labrynth of the Silver Castle", ["Lovely Labrynth of the Silver Castle", "Arianna the Labrynth Servant", "Arias the Labrynth Butler"], 2.1)
art("legendary", "S:P Little Knight", ["I:P Masquerena", "S-Force Justify", "Knightmare Phoenix"], 2.1)
art("legendary", "Branded Fusion", ["Branded Opening", "Branded in Red", "Branded Lost"], 2.1)
art("legendary", "Diabellstar the Black Witch", ["Snake-Eye Ash", "Snake-Eyes Poplar", "Snake-Eye Oak"], 2.1)
art("legendary", "Swordsoul Grandmaster - Chixiao", ["Swordsoul Supreme Sovereign - Chengying", "Swordsoul Sinister Sovereign - Qixing Longyuan", "The Three Champions of Swordsoul"], 2.1)
art("legendary", "Shiranui Samuraisaga", ["Shiranui Shogunsaga", "Shiranui Sunsaga", "Shiranui Swordsaga"], 2.1)
art("legendary", "Digital Bug Rhinosebus", ["Digital Bug Scaradiator", "Digital Bug Corebage", "Digital Bug Centibit"], 2.1)
art("legendary", "Blackwing - Zephyros the Elite", ["Blackwing - Sudri the Phantom Glimmer", "Blackwing - Simoon the Poison Wind", "Blackwing - Kalut the Moon Shadow"], 2.1)
art("legendary", "Blue-Eyes Chaos MAX Dragon", ["Blue-Eyes Chaos Dragon", "Blue-Eyes Twin Burst Dragon", "Blue-Eyes Tyrant Dragon"], 2.1)
eff("legendary", "Which Link Monster can gain ATK equal to a targeted Link Monster's Link Rating x 1000?",
    "أي وحش Link يكتسب هجومًا يساوي Link Rating لوحش Link مستهدف × 1000؟",
    "Accesscode Talker", ["Decode Talker", "Borreload Dragon", "Knightmare Unicorn"], ["Link Rating x 1000"],
    "Accesscode Talker targets a Link Monster used as its material and gains ATK equal to its Link Rating x 1000.",
    "Accesscode Talker يستهدف وحش Link استُخدم كمادة له ويكتسب هجومًا يساوي Link Rating × 1000.")
eff("legendary", "Which Link-2 monster can Link Summon during your opponent's Main Phase using materials including itself?",
    "أي وحش Link-2 يستطيع أن يقوم باستدعاء Link في الـ Main Phase الخاصة بالخصم باستخدام نفسه كمادة؟",
    "I:P Masquerena", ["S:P Little Knight", "Knightmare Phoenix", "Salamangreat Almiraj"], ["opponent's Main Phase", "including this card"],
    "I:P Masquerena can Link Summon on the opponent's Main Phase using itself as material.",
    "I:P Masquerena تستطيع استدعاء Link في الـ Main Phase الخاصة بالخصم باستخدام نفسها كمادة.")
stat("legendary", "Accesscode Talker", "atk", [3000, 2500, 2800])
stat("legendary", "Shiranui Solitaire", "atk", [1500, 1800, 800])
mech("legendary", "A Link-3 monster is Link Summoned using a Link-2 monster. What is the minimum number of other monsters needed?",
     "وحش Link-3 يُستدعى باستخدام وحش Link-2. كم وحشًا آخر تحتاج على الأقل؟",
     "1", ["2", "3", "0"], "A Link Monster used as material can count as its Link Rating, so Link-2 + 1 monster = 3.",
     "وحش الـ Link المستخدم كمادة يمكن احتسابه بقيمة Link Rating، لذلك Link-2 + وحش واحد = 3.")
mech("legendary", "Which Extra Deck monster type uses Link Arrows and has no DEF value?", "أي نوع من وحوش الـ Extra Deck يستخدم Link Arrows ولا يملك DEF؟",
     "Link Monster", ["Xyz Monster", "Fusion Monster", "Synchro Monster"],
     "Link Monsters have Link Arrows and a Link Rating, and no DEF.", "وحوش Link لها Link Arrows و Link Rating ولا تملك DEF.")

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
    want = {"art": 14, "effect": 2, "stat": 2, "mech": 2}
    for cat, n in want.items():
        if counts.get((d, cat)) != n:
            errors.append(f"bank {d}/{cat} has {counts.get((d, cat))}, expected {n}")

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
print(f"ok: {len(cards)} cards ({len(used)} with art), {len(decks)} decks, {len(QUESTIONS)} questions, pool {len(pool)} {rar}, banlist {len(banlist)}")
