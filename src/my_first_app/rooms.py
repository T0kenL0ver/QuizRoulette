"""Spiel-Räume in der Datenbank, damit zwei Spieler dieselben Fragen sehen.

Ein Duell endet, sobald
- jemand GOAL Fragen richtig hat ("ziel"),
- der Gegner K.O. ist, also keine Leben mehr hat ("ko"), oder
- der Gegner die Seite verlassen hat ("weg").
"""

import json
import random
import secrets
import threading
import time

MAX_PLAYERS = 2
GONE_AFTER_SECONDS = 20  # wer sich so lange nicht meldet, hat die Seite verlassen
COUNTDOWN_SECONDS = 5
LEVELS = [1, 1, 2, 2, 3]  # die ersten Fragen werden immer schwerer


def question_order(db, rng):
    """Alle Fragen gemischt. Vorne stehen Level 1 bis 3, danach geht es gemischt weiter.

    Beide Spieler bekommen dieselbe Reihenfolge.
    """
    rows = db.execute("SELECT answer, rarity, topic FROM questions ORDER BY answer").fetchall()
    rng.shuffle(rows)
    first = []
    for level in LEVELS:
        used = {r[2] for r in first}  # jede der ersten Fragen hat ein anderes Thema
        row = next(r for r in rows if r[1] == level and r[2] not in used)
        rows.remove(row)
        first.append(row)
    return [answer for answer, *_ in first + rows]


def create_room(db, seed=None, mode="multi"):
    """Neuer Raum. Mit seed (z. B. dem Datum) kommen immer dieselben Fragen."""
    rng = random.Random(seed) if seed else random.Random()
    code = secrets.token_hex(3).upper()
    db.execute("INSERT INTO rooms (code, answers, mode, created) VALUES (?, ?, ?, ?)",
               (code, ",".join(question_order(db, rng)), mode, time.time()))
    db.commit()
    return code


def room_exists(db, code):
    return db.execute("SELECT 1 FROM rooms WHERE code = ?", (code,)).fetchone() is not None


def room_mode(db, code):
    """"solo", "multi" (gegeneinander) oder "coop" (zusammen)."""
    row = db.execute("SELECT mode FROM rooms WHERE code = ?", (code,)).fetchone()
    return row[0] if row else "multi"


def looks(db, code):
    """{Spieler-Nummer: Figur} aller Spieler eines Raums."""
    return dict(db.execute("SELECT id, look FROM seats WHERE room = ?", (code,)))


# --- Koop: ein gemeinsamer Spielstand für beide ---

LOCK = threading.RLock()  # damit zwei gleichzeitige Klicks sich nicht überschreiben


def load_team(db, code):
    row = db.execute("SELECT state FROM coop WHERE code = ?", (code,)).fetchone()
    return json.loads(row[0]) if row else None


def save_team(db, code, state):
    db.execute("INSERT OR REPLACE INTO coop VALUES (?, ?)", (code, json.dumps(state)))
    db.commit()


def question_at(db, code, number):
    """Frage Nummer `number` eines Raums: (Antwort, Thema, Seltenheit, Text)."""
    answers = db.execute("SELECT answers FROM rooms WHERE code = ?", (code,)).fetchone()[0].split(",")
    answer = answers[number % len(answers)]
    return db.execute("SELECT answer, topic, rarity, question FROM questions WHERE answer = ?", (answer,)).fetchone()


def rematch_room(db, code):
    """Der Raum für die Revanche. Beide Spieler bekommen denselben neuen Raum."""
    query = "SELECT next_code FROM rematches WHERE code = ?"
    if db.execute(query, (code,)).fetchone() is None:
        db.execute("INSERT OR IGNORE INTO rematches VALUES (?, ?)", (code, create_room(db, mode=room_mode(db, code))))
        db.commit()
    return db.execute(query, (code,)).fetchone()[0]


def join_room(db, code, name, look="0,0,0,0"):
    """Spieler eintragen. Gibt die Spieler-Nummer zurück, oder None wenn kein Platz ist."""
    if len(players_in(db, code)) >= MAX_PLAYERS or start_time(db, code):
        return None
    cursor = db.execute("INSERT INTO seats (room, name, look, last_seen) VALUES (?, ?, ?, ?)",
                        (code, name, look, time.time()))
    db.commit()
    return cursor.lastrowid


def still_here(db, player_id):
    """Lebenszeichen: die offene Seite meldet sich regelmäßig."""
    db.execute("UPDATE seats SET last_seen = ? WHERE id = ?", (time.time(), player_id))
    db.commit()


def leave_room(db, player_id):
    db.execute("DELETE FROM seats WHERE id = ?", (player_id,))
    db.execute("DELETE FROM ready WHERE player_id = ?", (player_id,))
    db.commit()


def save_progress(db, player_id, score, solved, lives, done):
    db.execute(
        "UPDATE seats SET score = ?, answered = ?, lives = ?, done = ?, last_seen = ? WHERE id = ?",
        (score, solved, lives, int(done), time.time(), player_id),
    )
    db.commit()


def players_in(db, code):
    """Anwesende Spieler: (id, name, score, solved, done, lives).

    Wer fertig ist, bleibt stehen, damit das Ergebnis sichtbar bleibt.
    """
    return db.execute(
        "SELECT id, name, score, answered, done, lives FROM seats"
        " WHERE room = ? AND (done = 1 OR last_seen > ?) ORDER BY id",
        (code, time.time() - GONE_AFTER_SECONDS),
    ).fetchall()


def all_seats(db, code):
    """Alle Spieler eines Raums, auch wer schon weg ist: (id, name, score, solved)."""
    return db.execute("SELECT id, name, score, answered FROM seats WHERE room = ? ORDER BY id", (code,)).fetchall()


# --- Bereit und Start ---

def set_ready(db, player_id, is_ready):
    if is_ready:
        db.execute("INSERT OR IGNORE INTO ready VALUES (?)", (player_id,))
    else:
        db.execute("DELETE FROM ready WHERE player_id = ?", (player_id,))
    db.commit()


def ready_players(db):
    return {row[0] for row in db.execute("SELECT player_id FROM ready")}


def start_time(db, code):
    """Wann das Rennen losgeht, oder None."""
    row = db.execute("SELECT start_at FROM starts WHERE code = ?", (code,)).fetchone()
    return row[0] if row else None


def try_start(db, code):
    """Sind beide da und bereit, beginnt der Countdown."""
    players = players_in(db, code)
    ready = ready_players(db)
    if len(players) == MAX_PLAYERS and all(p[0] in ready for p in players):
        db.execute(
            "INSERT OR IGNORE INTO starts (code, start_at, players) VALUES (?, ?, ?)",
            (code, time.time() + COUNTDOWN_SECONDS, len(players)),
        )
        db.commit()
    return start_time(db, code)


def cancel_start(db, code):
    """Geht jemand während des Countdowns, wird er abgebrochen."""
    db.execute("DELETE FROM starts WHERE code = ?", (code,))
    db.commit()


# --- Sieger ---

def claim_win(db, code, player_id, name, reason):
    """Nur der erste Eintrag zählt: so gibt es genau einen Sieger."""
    db.execute("INSERT OR IGNORE INTO winners (code, player_id, name, reason) VALUES (?, ?, ?, ?)",
               (code, player_id, name, reason))
    db.commit()


def winner(db, code):
    """(player_id, name, Grund) des Siegers, oder None."""
    return db.execute("SELECT player_id, name, reason FROM winners WHERE code = ?", (code,)).fetchone()


def settle(db, code, goal):
    """Prüft, ob das Duell vorbei ist, und trägt dann den Sieger ein.

    Gewonnen hat, wer zuerst `goal` richtige hat. Geht jemand, gewinnt die andere Person.
    """
    if winner(db, code) or start_time(db, code) is None:
        return winner(db, code)
    players = players_in(db, code)
    for player_id, name, _, solved, _, _ in players:
        if solved >= goal:
            claim_win(db, code, player_id, name, "ziel")
            return winner(db, code)
    if len(players) == 1:
        claim_win(db, code, players[0][0], players[0][1], "weg")
    return winner(db, code)
