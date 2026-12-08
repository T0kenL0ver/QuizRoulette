"""Spieler-Profile: Erfahrung (XP), Level, Münzen, Siege und Erfolge.

Ein Profil gehört zu einem Spitznamen. Wer denselben Namen tippt, spielt mit
demselben Profil weiter.
"""

from datetime import date, timedelta

from my_first_app.hangman import GOAL

START_COINS = 60

# (Ab Level, Titel)
RANKS = [(1, "Anfänger"), (3, "Kenner"), (5, "Profi"), (8, "Meister"), (12, "Genie"), (16, "Legende")]

# (Kennung, Titel, Beschreibung)
ACHIEVEMENTS = [
    ("erster_sieg", "Erster Sieg", "Gewinne ein Duell."),
    ("ueberlebender", "Letzter Überlebender", "Gewinne, weil dein Gegner K.O. geht oder aufgibt."),
    ("makellos", "Makellos", f"Schaffe {GOAL} Begriffe ohne einen einzigen Fehler."),
    ("blitz", "Blitzmerker", "Löse einen Begriff in unter 10 Sekunden."),
    ("combo", "Kettenreaktion", "Triff 5 Buchstaben hintereinander."),
    ("seltenheit", "Schatzsucher", "Löse eine sehr seltene Frage."),
    ("herzrasen", "Herzrasen", "Gewinne, nachdem du nur noch 1 Leben hattest."),
    ("serie", "Hattrick", "Gewinne 3 Duelle hintereinander."),
    ("tagesserie", "Stammgast", "Spiele das Tagesquiz 3 Tage hintereinander."),
    ("level5", "Aufsteiger", "Erreiche Level 5."),
    ("reich", "Sparschwein", "Besitze 300 Münzen."),
    ("marathon", "Dauerbrenner", "Spiele 20 Runden."),
]

COLUMNS = ["name", "xp", "coins", "games", "wins", "win_streak", "best_combo", "daily_streak", "last_daily"]


def level_info(xp):
    """(Level, XP im aktuellen Level, XP bis zum nächsten Level). Jedes Level dauert etwas länger."""
    level, needed = 1, 200
    while xp >= needed:
        xp -= needed
        level += 1
        needed = 200 + 100 * (level - 1)
    return level, xp, needed


def rank_name(level):
    return [name for start, name in RANKS if level >= start][-1]


def load(db, name):
    """Das Profil als Wörterbuch. Neue Spieler bekommen Start-Münzen."""
    db.execute("INSERT OR IGNORE INTO profiles (name, coins) VALUES (?, ?)", (name, START_COINS))
    db.commit()
    row = db.execute(f"SELECT {', '.join(COLUMNS)} FROM profiles WHERE name = ?", (name,)).fetchone()
    return dict(zip(COLUMNS, row))


def add_coins(db, name, amount):
    db.execute("UPDATE profiles SET coins = coins + ? WHERE name = ?", (amount, name))
    db.commit()


def spend(db, name, amount):
    """Münzen ausgeben. False, wenn es nicht reicht."""
    cursor = db.execute("UPDATE profiles SET coins = coins - ? WHERE name = ? AND coins >= ?", (amount, name, amount))
    db.commit()
    return cursor.rowcount == 1


def unlocked(db, name):
    return {row[0] for row in db.execute("SELECT id FROM achievements WHERE name = ?", (name,))}


def unlock(db, name, achievement):
    """Erfolg freischalten. True nur beim ersten Mal."""
    cursor = db.execute("INSERT OR IGNORE INTO achievements VALUES (?, ?)", (name, achievement))
    db.commit()
    return cursor.rowcount == 1


def daily_score(db, name, day):
    row = db.execute("SELECT score FROM daily WHERE name = ? AND day = ?", (name, day)).fetchone()
    return row[0] if row else None


def record_game(db, name, summary, today=None):
    """Eine fertige Runde eintragen: XP, Münzen, Siege, Tagesquiz und Erfolge.

    summary enthält: mode, won, reason, solved, mistakes, best_combo, fastest,
    rare_solved, score, lowest_lives.
    """
    today = today or date.today()
    before = load(db, name)
    duel = summary["mode"] == "multi"
    won = summary["won"]

    xp = summary["score"] // 10 + 20 * summary["solved"] + (100 if won else 0)  # Level soll Zeit brauchen
    coins = 40 if won else 0
    wins = before["wins"] + (1 if duel and won else 0)
    win_streak = (before["win_streak"] + 1 if won else 0) if duel else before["win_streak"]

    daily_streak, last_daily, first_daily = before["daily_streak"], before["last_daily"], False
    if summary["mode"] == "daily":
        day = today.isoformat()
        cursor = db.execute("INSERT OR IGNORE INTO daily VALUES (?, ?, ?)", (name, day, summary["score"]))
        first_daily = cursor.rowcount == 1
        if first_daily:  # nur der erste Versuch am Tag zählt für die Serie
            yesterday = (today - timedelta(days=1)).isoformat()
            daily_streak = daily_streak + 1 if last_daily == yesterday else 1
            last_daily = day
            xp += 100

    db.execute(
        "UPDATE profiles SET xp = xp + ?, coins = coins + ?, games = games + 1, wins = ?, win_streak = ?,"
        " best_combo = max(best_combo, ?), daily_streak = ?, last_daily = ? WHERE name = ?",
        (xp, coins, wins, win_streak, summary["best_combo"], daily_streak, last_daily, name),
    )
    db.commit()
    after = load(db, name)
    level_after = level_info(after["xp"])[0]

    checks = {
        "erster_sieg": duel and won,
        "ueberlebender": won and summary["reason"] in ("ko", "weg"),
        "makellos": summary["solved"] >= GOAL and summary["mistakes"] == 0,
        "blitz": summary["fastest"] is not None and summary["fastest"] < 10,
        "combo": summary["best_combo"] >= 5,
        "seltenheit": summary["rare_solved"] >= 1,
        "herzrasen": won and summary["lowest_lives"] == 1,
        "serie": after["win_streak"] >= 3,
        "tagesserie": after["daily_streak"] >= 3,
        "level5": level_after >= 5,
        "reich": after["coins"] >= 300,
        "marathon": after["games"] >= 20,
    }
    new = [key for key, reached in checks.items() if reached and unlock(db, name, key)]
    return {
        "xp": xp,
        "coins": coins,
        "level_before": level_info(before["xp"])[0],
        "level_after": level_after,
        "new": new,
        "first_daily": first_daily,
        "profile": after,
    }
