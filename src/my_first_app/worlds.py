"""Gemeinsame Welten: wer ist wo, welches Quiz wartet, und das Aufräumen."""

import secrets
import time

from my_first_app import rooms

MAX_VISITORS = 2
LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"  # ohne 0/O und 1/I/L, damit man sich nicht vertippt
EMPTY_AFTER_SECONDS = 60  # so lange ohne Lebenszeichen = leer, wird gelöscht


def new_world(db, code=None):
    code = code or "".join(secrets.choice(LETTERS) for _ in range(4))
    db.execute("INSERT OR IGNORE INTO worlds (code, room, created) VALUES (?, '', ?)", (code, time.time()))
    db.commit()
    return code


def exists(db, code):
    return db.execute("SELECT 1 FROM worlds WHERE code = ?", (code,)).fetchone() is not None


def visitors(db, code):
    """Wer gerade da ist: [(id, name, figur, x, y, blickrichtung, gebäude, karte), ...]"""
    return db.execute(
        "SELECT id, name, look, x, y, face, place, map FROM visitors WHERE world = ? AND last_seen > ? ORDER BY id",
        (code, time.time() - rooms.GONE_AFTER_SECONDS),
    ).fetchall()


def enter(db, code, name, look):
    """Die Welt betreten. Gibt die Besucher-Nummer zurück, oder None wenn sie voll ist."""
    if len(visitors(db, code)) >= MAX_VISITORS:
        return None
    cursor = db.execute("INSERT INTO visitors (world, name, look, last_seen) VALUES (?, ?, ?, ?)",
                        (code, name, look, time.time()))
    db.commit()
    return cursor.lastrowid


def alive(db, visitor, name, look, place):
    """Lebenszeichen. False, wenn man inzwischen gelöscht wurde (z. B. Handy lange gesperrt)."""
    cursor = db.execute("UPDATE visitors SET name = ?, look = ?, place = ?, last_seen = ? WHERE id = ?",
                        (name, look, place or "", time.time(), visitor))
    db.commit()
    return cursor.rowcount == 1


def move(db, visitor, x, y, face, map_id="altstadt"):
    db.execute("UPDATE visitors SET x = ?, y = ?, face = ?, map = ? WHERE id = ?", (x, y, face, map_id, visitor))
    db.commit()


def leave(db, visitor):
    db.execute("DELETE FROM visitors WHERE id = ?", (visitor,))
    db.commit()


def set_quiz(db, code, room):
    """Merkt sich, welcher Quiz-Raum zu dieser Welt gehört."""
    db.execute("UPDATE worlds SET room = ? WHERE code = ?", (room, code))
    db.commit()


def waiting_quiz(db, code):
    """(Raum, Modus, Anzahl), wenn jemand aus dieser Welt auf Mitspieler wartet, sonst None."""
    row = db.execute("SELECT room FROM worlds WHERE code = ?", (code,)).fetchone()
    if not row or not row[0] or not rooms.room_exists(db, row[0]) or rooms.start_time(db, row[0]):
        return None
    count = len(rooms.players_in(db, row[0]))
    return (row[0], rooms.room_mode(db, row[0]), count) if count == 1 else None


def cleanup(db):
    """Löscht Welten und Quiz-Räume, in denen niemand mehr ist."""
    limit = time.time() - EMPTY_AFTER_SECONDS
    db.execute("DELETE FROM visitors WHERE last_seen < ?", (limit,))
    db.execute("DELETE FROM worlds WHERE created < ? AND code NOT IN (SELECT world FROM visitors)", (limit,))
    empty = [row[0] for row in db.execute(
        "SELECT code FROM rooms WHERE coalesce(created, 0) < ?"
        " AND code NOT IN (SELECT room FROM seats WHERE last_seen > ?)", (limit, limit))]
    for code in empty:
        db.execute("DELETE FROM ready WHERE player_id IN (SELECT id FROM seats WHERE room = ?)", (code,))
        db.execute("DELETE FROM seats WHERE room = ?", (code,))
        for table in ("rooms", "starts", "winners", "coop", "rematches"):
            db.execute(f"DELETE FROM {table} WHERE code = ?", (code,))
    db.commit()
