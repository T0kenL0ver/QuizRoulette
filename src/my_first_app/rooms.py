"""Spiel-Räume in der Datenbank, damit zwei Spieler dieselben Fragen sehen."""

import random
import secrets
import sqlite3
import time

from my_first_app.hangman import QUESTIONS_PER_ROUND
from my_first_app.questions import QUESTIONS

MAX_PLAYERS = 2
# Wer sich so lange nicht meldet, hat die Seite verlassen
GONE_AFTER_SECONDS = 20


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
    db.executemany("INSERT OR IGNORE INTO questions VALUES (?, ?, ?, ?)", QUESTIONS)
    db.commit()
    return db


def create_room(db):
    """Neuer Raum mit 5 zufälligen Fragen. Gibt den Raum-Code zurück."""
    all_answers = [row[0] for row in db.execute("SELECT answer FROM questions")]
    code = secrets.token_hex(3).upper()
    db.execute("INSERT INTO rooms VALUES (?, ?)", (code, ",".join(random.sample(all_answers, QUESTIONS_PER_ROUND))))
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
    """Spieler eintragen. Gibt die Spieler-Nummer zurück, oder None wenn voll."""
    if len(players_in(db, code)) >= MAX_PLAYERS:
        return None
    cursor = db.execute("INSERT INTO seats (room, name, last_seen) VALUES (?, ?, ?)", (code, name, time.time()))
    db.commit()
    return cursor.lastrowid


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
    """Anwesende Spieler: (id, name, score, answered, done).

    Wer fertig gespielt hat, bleibt stehen, damit das Ergebnis sichtbar ist.
    """
    return db.execute(
        "SELECT id, name, score, answered, done FROM seats"
        " WHERE room = ? AND (done = 1 OR last_seen > ?) ORDER BY id",
        (code, time.time() - GONE_AFTER_SECONDS),
    ).fetchall()
