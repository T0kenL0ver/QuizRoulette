"""Spiel-Räume in der Datenbank, damit zwei Spieler dieselben Fragen sehen."""

import random
import secrets
import sqlite3

from my_first_app.hangman import QUESTIONS_PER_ROUND
from my_first_app.questions import QUESTIONS

MAX_PLAYERS = 2


def connect():
    """Datenbank öffnen und beim ersten Mal Tabellen und Fragen anlegen."""
    # check_same_thread=False: Streamlit nutzt für Klicks einen anderen Thread
    db = sqlite3.connect("app.db", check_same_thread=False)
    db.execute("CREATE TABLE IF NOT EXISTS questions (answer TEXT PRIMARY KEY, topic TEXT, rarity INTEGER, question TEXT)")
    db.execute("CREATE TABLE IF NOT EXISTS rooms (code TEXT PRIMARY KEY, answers TEXT)")
    db.execute(
        "CREATE TABLE IF NOT EXISTS players (id INTEGER PRIMARY KEY, room TEXT, name TEXT,"
        " score INTEGER DEFAULT 0, answered INTEGER DEFAULT 0, done INTEGER DEFAULT 0)"
    )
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
    count = db.execute("SELECT COUNT(*) FROM players WHERE room = ?", (code,)).fetchone()[0]
    if count >= MAX_PLAYERS:
        return None
    cursor = db.execute("INSERT INTO players (room, name) VALUES (?, ?)", (code, name))
    db.commit()
    return cursor.lastrowid


def save_progress(db, player_id, score, answered, done):
    db.execute(
        "UPDATE players SET score = ?, answered = ?, done = ? WHERE id = ?",
        (score, answered, int(done), player_id),
    )
    db.commit()


def players_in(db, code):
    """Alle Spieler eines Raums: (id, name, score, answered, done)."""
    return db.execute(
        "SELECT id, name, score, answered, done FROM players WHERE room = ? ORDER BY id", (code,)
    ).fetchall()
