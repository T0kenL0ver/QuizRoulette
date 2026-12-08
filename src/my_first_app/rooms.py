"""Spiel-Räume in der Datenbank, damit zwei Spieler dieselben Fragen sehen."""

import random
import secrets
import sqlite3
import time

from my_first_app.questions import QUESTIONS

MAX_PLAYERS = 2
# Wer sich so lange nicht meldet, hat die Seite verlassen
GONE_AFTER_SECONDS = 20
COUNTDOWN_SECONDS = 3
LEVELS = [1, 1, 2, 2, 3]  # die ersten Fragen werden immer schwerer


def connect():
    """Datenbank öffnen und beim ersten Mal Tabellen und Fragen anlegen."""
    # check_same_thread=False: Streamlit nutzt für Klicks einen anderen Thread
    db = sqlite3.connect("app.db", check_same_thread=False)
    db.execute("CREATE TABLE IF NOT EXISTS questions (answer TEXT PRIMARY KEY, topic TEXT, rarity INTEGER, question TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS rooms (code TEXT PRIMARY KEY, answers TEXT)")
    db.execute(
        "CREATE TABLE IF NOT EXISTS seats (id INTEGER PRIMARY KEY, room TEXT, name TEXT,"
        " score INTEGER DEFAULT 0, answered INTEGER DEFAULT 0, done INTEGER DEFAULT 0, last_seen REAL)"
    )
    db.execute("CREATE TABLE IF NOT EXISTS rematches (code TEXT PRIMARY KEY, next_code TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS ready (player_id INTEGER PRIMARY KEY)")
    db.execute("CREATE TABLE IF NOT EXISTS starts (code TEXT PRIMARY KEY, start_at REAL)")
    db.execute("CREATE TABLE IF NOT EXISTS winners (code TEXT PRIMARY KEY, player_id INTEGER, name TEXT)")
    db.executemany("INSERT OR IGNORE INTO questions VALUES (?, ?, ?, ?)", QUESTIONS)
    db.commit()
    return db


def question_order(db):
    """Alle Fragen gemischt. Vorne stehen Level 1 bis 5 (immer schwerer).

    Beide Spieler bekommen dieselbe Reihenfolge. Wer eine Frage verpasst,
    macht einfach mit der nächsten weiter.
    """
    rows = db.execute("SELECT answer, rarity FROM questions").fetchall()
    random.shuffle(rows)
    first = []
    for level in LEVELS:
        row = next(r for r in rows if r[1] == level)
        rows.remove(row)
        first.append(row)
    return [answer for answer, _ in first + rows]


def create_room(db):
    """Neuer Raum. Gibt den Raum-Code zurück."""
    code = secrets.token_hex(3).upper()
    db.execute("INSERT INTO rooms VALUES (?, ?)", (code, ",".join(question_order(db))))
    db.commit()
    return code


def rematch_room(db, code):
    """Der Raum für die Revanche. Beide Spieler bekommen denselben neuen Raum."""
    query = "SELECT next_code FROM rematches WHERE code = ?"
    if db.execute(query, (code,)).fetchone() is None:
        db.execute("INSERT OR IGNORE INTO rematches VALUES (?, ?)", (code, create_room(db)))
        db.commit()
    return db.execute(query, (code,)).fetchone()[0]


def room_questions(db, code):
    """Die Fragen eines Raums als Liste. Leer, wenn es den Raum nicht gibt."""
    row = db.execute("SELECT answers FROM rooms WHERE code = ?", (code,)).fetchone()
    if row is None:
        return []
    return [
        db.execute("SELECT answer, topic, rarity, question FROM questions WHERE answer = ?", (answer,)).fetchone()
        for answer in row[0].split(",")
    ]


def join_room(db, code, name):
    """Spieler eintragen. Gibt die Spieler-Nummer zurück, oder None wenn kein Platz ist."""
    if len(players_in(db, code)) >= MAX_PLAYERS or start_time(db, code):
        return None
    cursor = db.execute("INSERT INTO seats (room, name, last_seen) VALUES (?, ?, ?)", (code, name, time.time()))
    db.execute("DELETE FROM ready WHERE player_id = ?", (cursor.lastrowid,))
    db.commit()
    return cursor.lastrowid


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
    if len(players) == MAX_PLAYERS and all(p[0] in ready_players(db) for p in players):
        db.execute("INSERT OR IGNORE INTO starts VALUES (?, ?)", (code, time.time() + COUNTDOWN_SECONDS))
        db.commit()
    return start_time(db, code)


def claim_win(db, code, player_id, name):
    """Nur der erste Eintrag zählt: so gibt es genau einen Sieger."""
    db.execute("INSERT OR IGNORE INTO winners VALUES (?, ?, ?)", (code, player_id, name))
    db.commit()


def winner(db, code):
    """(player_id, name) des Siegers, oder None."""
    return db.execute("SELECT player_id, name FROM winners WHERE code = ?", (code,)).fetchone()


def still_here(db, player_id):
    """Lebenszeichen: die offene Seite meldet sich alle 2 Sekunden."""
    db.execute("UPDATE seats SET last_seen = ? WHERE id = ?", (time.time(), player_id))
    db.commit()


def leave_room(db, player_id):
    db.execute("DELETE FROM seats WHERE id = ?", (player_id,))
    db.commit()


def save_progress(db, player_id, score, answered, done):
    db.execute(
        "UPDATE seats SET score = ?, answered = ?, done = ? WHERE id = ?",
        (score, answered, int(done), player_id),
    )
    db.commit()


def players_in(db, code):
    """Anwesende Spieler: (id, name, score, solved, done).

    Wer fertig gespielt hat, bleibt stehen, damit das Ergebnis sichtbar ist.
    """
    return db.execute(
        "SELECT id, name, score, answered, done FROM seats"
        " WHERE room = ? AND (done = 1 OR last_seen > ?) ORDER BY id",
        (code, time.time() - GONE_AFTER_SECONDS),
    ).fetchall()
