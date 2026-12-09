"""Die Bestenlisten von Quiznight und Jump World."""

from datetime import date

MODES = {"solo": "Einzelspieler", "multi": "Duell", "coop": "Koop"}


def add(db, name, mode, score):
    if score > 0:
        db.execute("INSERT INTO highscores (name, mode, score, day) VALUES (?, ?, ?, ?)", (name, mode, score, date.today().isoformat()))
        db.commit()


def best(db, mode, limit=5):
    """[(Name, Punkte), ...]: jeder Name nur mit seinem besten Ergebnis."""
    return db.execute(
        "SELECT name, max(score) AS top FROM highscores WHERE mode = ? GROUP BY name ORDER BY top DESC LIMIT ?",
        (mode, limit),
    ).fetchall()
