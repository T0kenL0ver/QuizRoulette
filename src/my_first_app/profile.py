"""Der Spielstand: Level, Pips (die Spielwährung), Erfolge, Tagesmissionen und Freischaltungen.

Alles steckt in einem einfachen Wörterbuch. Es wird im Browser gespeichert (localStorage),
darum bleibt der Fortschritt erhalten, auch wenn der Online-Server neu startet.

So funktioniert es:
- record(profil, "quiz_solved") zählt ein Ereignis und gibt kurze Meldungen zurück
  ("LEVEL 3!", "Mission geschafft", ...). Erfolge und Missionen prüfen nur diese Zähler.
- give(profil, xp, pips) gibt Belohnungen.
- Alles Gekaufte ist nur Aussehen. Niemand kann sich Vorteile kaufen.
"""

import json
import random
from datetime import date, timedelta

LEVEL_START = 100  # XP für Level 2
LEVEL_STEP = 50  # jedes weitere Level braucht 50 XP mehr
LEVEL_UP_PIPS = 25

# Erfolge: (Kennung, Name, Beschreibung, Zähler, Ziel, Pips)
ACHIEVEMENTS = [
    ("erste_frage", "Erste Antwort", "Löse deine erste Quizfrage.", "quiz_solved", 1, 20),
    ("quizprofi", "Quizprofi", "Löse 50 Quizfragen.", "quiz_solved", 50, 150),
    ("sieger", "Ziel erreicht", "Schaffe eine ganze Quizrunde.", "quiz_won", 1, 50),
    ("quizkoenig", "Quizkönig", "Schaffe 10 Quizrunden.", "quiz_won", 10, 200),
    ("teamwork", "Teamwork", "Spiele eine Runde im Koop-Modus.", "coop", 1, 50),
    ("springer", "Erster Sprung", "Schaffe ein Level in Jump World.", "jump_cleared", 1, 30),
    ("jump_meister", "Sprungmeister", "Schaffe alle 6 Level in Jump World.", "jump_cleared", 6, 200),
    ("muenzen", "Münzsammler", "Sammle 150 Münzen in Jump World.", "jump_coins", 150, 100),
    ("kristalle", "Kristalljäger", "Finde alle 8 geheimen Kristalle.", "jump_gems", 8, 250),
    ("perfekt", "Ohne Kratzer", "Schaffe ein Level ohne Fehler.", "jump_perfect", 1, 60),
    ("kronen", "Kronenträger", "Hol dir alle 18 Kronen in Jump World.", "jump_crowns", 18, 400),
    ("ausbruch", "Ausgebrochen", "Entkomme aus dem Knast.", "story_endings", 1, 100),
    ("alle_enden", "Alle Wege führen raus", "Entdecke alle 5 Enden von Prison Break.", "story_endings", 5, 400),
    ("sternenstaub", "Sternenstaub", "Sammle alle Sterne eines Ortes.", "maps_complete", 1, 80),
    ("sternenhimmel", "Sternenhimmel", "Sammle alle Sterne in ganz Pippop.", "maps_complete", 3, 300),
    ("treue", "Treue Seele", "Spiele 7 Tage hintereinander.", "streak_best", 7, 300),
    ("modeikone", "Modeikone", "Kaufe 3 Teile in der Boutique.", "owned", 3, 100),
    ("legende", "Pippop-Legende", "Erreiche Level 10.", "level", 10, 500),
]

# Tagesmissionen: (Kennung, Text, Zähler, Ziel, XP, Pips)
QUESTS = [
    ("q_fragen", "Löse 5 Quizfragen", "quiz_solved", 5, 60, 30),
    ("q_runden", "Spiele 2 Quizrunden", "quiz_played", 2, 60, 30),
    ("q_sieg", "Schaffe eine Quizrunde", "quiz_won", 1, 90, 45),
    ("q_level", "Schaffe 2 Level in Jump World", "jump_level", 2, 80, 40),
    ("q_muenzen", "Sammle 40 Münzen in Jump World", "jump_coins", 40, 70, 35),
    ("q_perfekt", "Schaffe ein Jump-Level ohne Fehler", "jump_perfect", 1, 90, 45),
    ("q_story", "Erlebe 8 Szenen in Prison Break", "story_scene", 8, 70, 35),
    ("q_sterne", "Sammle 5 Sterne in der Welt", "stars", 5, 50, 25),
]
QUESTS_PER_DAY = 3
ALL_QUESTS_BONUS = 100  # Pips, wenn alle drei Missionen eines Tages geschafft sind

# Freischaltbares Aussehen: (Teil, Nummer) -> ("level", 3) / ("pips", 150) / ("erfolg", Kennung)
LOCKS = {
    ("frisur", 7): ("pips", 60),
    ("frisur", 8): ("level", 2),
    ("outfit", 9): ("level", 3),
    ("outfit", 10): ("pips", 150),
    ("outfit", 11): ("erfolg", "jump_meister"),
    ("outfit", 12): ("pips", 120),
    ("outfit", 13): ("level", 8),
    ("outfit", 14): ("pips", 300),
    ("outfit", 15): ("erfolg", "ausbruch"),
    ("outfit", 16): ("erfolg", "sternenstaub"),
    ("extra", 8): ("pips", 80),
    ("extra", 9): ("erfolg", "sternenhimmel"),
    ("extra", 10): ("pips", 200),
    ("extra", 11): ("level", 4),
}


def new():
    """Ein leerer Spielstand."""
    return {"name": "", "look": "0,0,0,0,0,0,0", "designed": False, "xp": 0, "pips": 0, "stats": {},
            "achievements": [], "owned": [], "jump": {}, "story": {}, "stars": {}, "quests": {}, "streak": {}}


def load(text):
    """Spielstand aus Text lesen. Kaputter oder leerer Text gibt einen neuen Spielstand."""
    profile = new()
    try:
        saved = json.loads(text or "{}")
    except ValueError:
        return profile
    if isinstance(saved, dict):
        profile.update({key: value for key, value in saved.items() if key in profile})
    return profile


def dump(profile):
    return json.dumps(profile, ensure_ascii=False, separators=(",", ":"))


def level_info(xp):
    """(Level, XP in diesem Level, XP bis zum nächsten Level)."""
    level, need = 1, LEVEL_START
    while xp >= need:
        xp -= need
        level += 1
        need = LEVEL_START + LEVEL_STEP * (level - 1)
    return level, xp, need


def level(profile):
    return level_info(profile["xp"])[0]


def give(profile, xp=0, pips=0):
    """Belohnung geben. Gibt Meldungen zurück (z. B. bei einem neuen Level)."""
    before = level(profile)
    profile["xp"] += xp
    profile["pips"] += pips
    messages = []
    for new_level in range(before + 1, level(profile) + 1):
        profile["pips"] += LEVEL_UP_PIPS
        messages.append(f"LEVEL {new_level}! +{LEVEL_UP_PIPS} Pips")
    if level(profile) > before:
        messages += reach(profile, "level", level(profile))
    return messages


def stat(profile, name):
    return profile["stats"].get(name, 0)


def record(profile, event, amount=1):
    """Ein Ereignis zählen (z. B. eine gelöste Frage). Gibt Meldungen zurück."""
    profile["stats"][event] = stat(profile, event) + amount
    return _check(profile)


def reach(profile, name, value):
    """Einen Zähler auf mindestens diesen Wert setzen (z. B. Anzahl geschaffter Level)."""
    if value > stat(profile, name):
        profile["stats"][name] = value
    return _check(profile)


def _check(profile):
    messages = []
    for key, name, _, counter, target, pips in ACHIEVEMENTS:
        if key not in profile["achievements"] and stat(profile, counter) >= target:
            profile["achievements"].append(key)
            messages.append(f"ERFOLG: {name}! +{pips} Pips")
            messages += give(profile, pips=pips)
    quests = profile["quests"]
    for key in quests.get("ids", []):
        if key in quests["done"]:
            continue
        _, text, counter, target, xp, pips = quest(key)
        if stat(profile, counter) - quests["start"].get(counter, 0) >= target:
            quests["done"].append(key)
            messages.append(f"MISSION: {text}! +{xp} XP, +{pips} Pips")
            messages += give(profile, xp, pips)
            if len(quests["done"]) == len(quests["ids"]):
                messages.append(f"ALLE MISSIONEN! +{ALL_QUESTS_BONUS} Pips")
                messages += give(profile, pips=ALL_QUESTS_BONUS)
    return messages


def quest(key):
    return next(entry for entry in QUESTS if entry[0] == key)


def quest_progress(profile, key):
    """(geschafft, Ziel) für eine Tagesmission."""
    _, _, counter, target, _, _ = quest(key)
    done = stat(profile, counter) - profile["quests"]["start"].get(counter, 0)
    return min(done, target), target


def new_day(profile, today=None):
    """Einmal pro Besuch aufrufen: neue Tagesmissionen und Belohnung für Tage hintereinander."""
    today = today or date.today()
    messages = []
    if profile["quests"].get("day") != today.isoformat():
        chosen = random.Random(today.toordinal()).sample(QUESTS, QUESTS_PER_DAY)
        profile["quests"] = {"day": today.isoformat(), "ids": [entry[0] for entry in chosen],
                             "start": dict(profile["stats"]), "done": []}
    streak = profile["streak"]
    if streak.get("last") != today.isoformat():
        yesterday = (today - timedelta(days=1)).isoformat()
        streak["count"] = streak.get("count", 0) + 1 if streak.get("last") == yesterday else 1
        streak["last"] = today.isoformat()
        bonus = 20 * min(streak["count"], 7)
        messages.append(f"TAG {streak['count']} HINTEREINANDER! +{bonus} Pips")
        messages += give(profile, xp=20, pips=bonus)
        messages += reach(profile, "streak_best", streak["count"])
    return messages


# --- Freischalten (nur Aussehen) ---

def lock(part, index):
    return LOCKS.get((part, index))


def unlocked(profile, part, index):
    need = lock(part, index)
    if not need or f"{part}:{index}" in profile["owned"]:
        return True
    kind, value = need
    if kind == "level":
        return level(profile) >= value
    if kind == "erfolg":
        return value in profile["achievements"]
    return False  # Pips: muss gekauft werden


def lock_text(part, index):
    """Was man tun muss, z. B. "Ab Level 3" oder "150 Pips"."""
    kind, value = lock(part, index)
    if kind == "level":
        return f"Ab Level {value}"
    if kind == "pips":
        return f"{value} Pips"
    name = next(entry[1] for entry in ACHIEVEMENTS if entry[0] == value)
    return f"Erfolg: {name}"


def buy(profile, part, index):
    """Mit Pips kaufen. Gibt Meldungen zurück (leer, wenn es nicht geklappt hat)."""
    need = lock(part, index)
    if not need or need[0] != "pips" or unlocked(profile, part, index) or profile["pips"] < need[1]:
        return []
    profile["pips"] -= need[1]
    profile["owned"].append(f"{part}:{index}")
    return ["Gekauft!"] + reach(profile, "owned", len(profile["owned"]))


def look_unlocked(profile, look, parts):
    """Ist jedes Teil dieser Figur freigeschaltet? parts: die Reihenfolge der Teile."""
    numbers = [int(number) for number in look.split(",")]
    return all(unlocked(profile, part, number) for part, number in zip(parts, numbers))
