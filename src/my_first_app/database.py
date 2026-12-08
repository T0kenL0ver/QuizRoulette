"""Die Datenbank: eine SQLite-Datei app.db mit allen Tabellen."""

import os
import sqlite3

from my_first_app.questions import QUESTIONS

TABLES = [
    "CREATE TABLE IF NOT EXISTS questions (answer TEXT PRIMARY KEY, topic TEXT, rarity INTEGER, question TEXT)",
    "CREATE TABLE IF NOT EXISTS rooms (code TEXT PRIMARY KEY, answers TEXT)",
    "CREATE TABLE IF NOT EXISTS seats (id INTEGER PRIMARY KEY, room TEXT, name TEXT, score INTEGER DEFAULT 0,"
    " answered INTEGER DEFAULT 0, done INTEGER DEFAULT 0, last_seen REAL)",
    "CREATE TABLE IF NOT EXISTS rematches (code TEXT PRIMARY KEY, next_code TEXT)",
    "CREATE TABLE IF NOT EXISTS ready (player_id INTEGER PRIMARY KEY)",
    "CREATE TABLE IF NOT EXISTS starts (code TEXT PRIMARY KEY, start_at REAL)",
    "CREATE TABLE IF NOT EXISTS winners (code TEXT PRIMARY KEY, player_id INTEGER, name TEXT)",
    "CREATE TABLE IF NOT EXISTS profiles (name TEXT PRIMARY KEY COLLATE NOCASE, xp INTEGER DEFAULT 0,"
    " coins INTEGER DEFAULT 0, games INTEGER DEFAULT 0, wins INTEGER DEFAULT 0, win_streak INTEGER DEFAULT 0,"
    " best_combo INTEGER DEFAULT 0, daily_streak INTEGER DEFAULT 0, last_daily TEXT DEFAULT '')",
    "CREATE TABLE IF NOT EXISTS achievements (name TEXT COLLATE NOCASE, id TEXT, PRIMARY KEY (name, id))",
    "CREATE TABLE IF NOT EXISTS daily (name TEXT COLLATE NOCASE, day TEXT, score INTEGER, PRIMARY KEY (name, day))",
]

# Spalten, die später dazugekommen sind (ältere app.db-Dateien bekommen sie nachträglich)
NEW_COLUMNS = [
    ("starts", "players", "INTEGER DEFAULT 2"),
    ("winners", "reason", "TEXT DEFAULT 'ziel'"),
    ("seats", "lives", "INTEGER DEFAULT 6"),
]

_prepared = set()  # Dateien, die in diesem Programmlauf schon eingerichtet wurden


def connect(path="app.db"):
    """Datenbank öffnen. Beim ersten Mal Tabellen und Fragen anlegen."""
    # check_same_thread=False: Streamlit nutzt für Klicks einen anderen Thread
    # timeout=10: kurz warten, falls die andere Person gerade schreibt
    db = sqlite3.connect(path, check_same_thread=False, timeout=10)
    key = os.path.abspath(path)
    if key not in _prepared:
        for table in TABLES:
            db.execute(table)
        for table, column, kind in NEW_COLUMNS:
            columns = [row[1] for row in db.execute(f"PRAGMA table_info({table})")]
            if column not in columns:
                db.execute(f"ALTER TABLE {table} ADD COLUMN {column} {kind}")
        db.executemany("INSERT OR REPLACE INTO questions VALUES (?, ?, ?, ?)", QUESTIONS)
        db.commit()
        _prepared.add(key)
    return db
