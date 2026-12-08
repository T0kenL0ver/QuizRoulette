import time
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from my_first_app import database, lobby, profiles, rooms
from my_first_app.hangman import (
    GOAL, MAX_LIVES, answer_bonus, combo_multiplier, letter_points, normalize, show_word, speed_bonus,
)
from my_first_app.heart import PIXEL_ART, heart_html, pixel_groups
from my_first_app.pixels import ICONS, race_html, timer_html, word_html
from my_first_app.questions import QUESTIONS

MAIN = str(Path(__file__).parent.parent / "main.py")


# --- Regeln, Fragen und Bilder (ohne Streamlit) ---

def test_show_word():
    assert show_word("TITAN", ["T"]) == "T _ T _ _"


def test_rare_letters_and_rare_questions_give_more_points():
    assert letter_points("ZLOTY", "T", 0, 1) == 10
    assert letter_points("ZLOTY", "Z", 0, 1) == 40
    assert letter_points("ZLOTY", "Z", 0, 3) == 120
    assert answer_bonus("TITAN", [], 2) == 250
    assert combo_multiplier(0) == 1 and combo_multiplier(99) == 5
    assert speed_bonus(30, 3) > speed_bonus(10, 3) > speed_bonus(10, 1)


def test_normalize():
    assert normalize(" Złoty ") == "ZLOTY"


def test_questions_are_playable():
    answers = [answer for answer, *_ in QUESTIONS]
    assert len(QUESTIONS) >= 120
    assert len(answers) == len(set(answers))  # keine doppelten Antworten
    for answer, topic, rarity, question in QUESTIONS:
        assert answer.isalpha() and answer.isascii() and answer.isupper()
        assert topic in ICONS
        assert rarity in (1, 2, 3)
        assert answer not in normalize(question), answer  # die Frage verrät die Antwort nicht
    for level in (1, 2, 3):
        assert sum(q[2] == level for q in QUESTIONS) >= 20


def test_pixel_pictures_are_square():
    for rows in ICONS.values():
        assert len(rows) == 10 and all(len(row) == 10 for row in rows)
    assert "<span>5 s</span>" in timer_html(5, 45)


def test_heart():
    pixels = [p for group in pixel_groups(6) for p in group]
    assert len(set(pixels)) == sum(len(row) - row.count(".") for row in PIXEL_ART)
    assert 'class="px fall"' in heart_html(5, 6, 6)
    assert 'class="px heal"' in heart_html(6, 5, 6)


def test_every_letter_has_a_key():
    assert sorted("QWERTZUIOPASDFGHJKLYXCVBNM") == list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def test_word_tiles_hide_letters():
    assert 'aria-label="T _ T _ _"' in word_html("TITAN", ["T"])
    assert 'aria-label="T I T A N"' in word_html("TITAN", ["T"], reveal=True)


def test_player_names_cannot_inject_html():
    assert "<b>" not in lobby.slots_html([("<b>x", True, False, 1)])
    assert "<b>" not in race_html([("<b>x", 1, 3, "<b>", True)], GOAL, MAX_LIVES)
    assert "<b>" not in lobby.profile_html("<b>x", 1, "Anfänger", 0, 200, 60, 0, 0)


# --- Profile, Level und Erfolge ---

def test_levels_get_longer():
    assert profiles.level_info(0) == (1, 0, 200)
    assert profiles.level_info(200) == (2, 0, 300)
    assert profiles.level_info(550) == (3, 50, 400)
    assert profiles.rank_name(1) == "Anfänger" and profiles.rank_name(5) == "Profi"


def test_profile_coins_and_achievements(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    assert profiles.load(db, "Ada")["coins"] == profiles.START_COINS
    assert profiles.load(db, "ada")["coins"] == profiles.START_COINS  # Groß/klein egal
    assert profiles.spend(db, "Ada", 50)
    assert not profiles.spend(db, "Ada", 50)  # nur noch 10 übrig
    assert profiles.unlock(db, "Ada", "blitz")
    assert not profiles.unlock(db, "Ada", "blitz")  # nur einmal


def summary(**changes):
    base = {"mode": "multi", "won": True, "reason": "ziel", "solved": 5, "mistakes": 0, "best_combo": 5,
            "fastest": 5.0, "rare_solved": 1, "score": 400, "lowest_lives": 6}
    return base | changes


def test_record_game_gives_xp_coins_and_achievements(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    result = profiles.record_game(db, "Ada", summary())
    assert result["xp"] == 400 // 10 + 20 * 5 + 100
    assert result["profile"]["wins"] == 1 and result["profile"]["games"] == 1
    assert {"erster_sieg", "makellos", "blitz", "combo", "seltenheit"} <= set(result["new"])
    again = profiles.record_game(db, "Ada", summary())
    assert "erster_sieg" not in again["new"]  # Erfolge gibt es nur einmal


def test_daily_streak(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    for day in (1, 2, 3):
        result = profiles.record_game(db, "Ada", summary(mode="daily", won=False), today=date(2026, 1, day))
        assert result["first_daily"]
    assert result["profile"]["daily_streak"] == 3 and "tagesserie" in result["new"]
    second_try = profiles.record_game(db, "Ada", summary(mode="daily", won=False), today=date(2026, 1, 3))
    assert not second_try["first_daily"]
    assert profiles.daily_score(db, "Ada", "2026-01-03") == 400  # der erste Versuch zählt


# --- Räume ---

def test_questions_get_harder_and_third_player_is_rejected(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    code = rooms.create_room(db)
    assert [rooms.question_at(db, code, n)[2] for n in range(5)] == rooms.LEVELS
    assert rooms.join_room(db, code, "Ada")
    assert rooms.join_room(db, code, "Bo")
    assert rooms.join_room(db, code, "Cy") is None


def test_same_day_same_questions(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    first = rooms.create_room(db, seed="2026-12-08")
    second = rooms.create_room(db, seed="2026-12-08")
    assert [rooms.question_at(db, first, n) for n in range(10)] == [rooms.question_at(db, second, n) for n in range(10)]


def test_closed_page_leaves_the_lobby(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    code = rooms.create_room(db)
    ada = rooms.join_room(db, code, "Ada")
    rooms.join_room(db, code, "Bo")
    db.execute("UPDATE seats SET last_seen = ? WHERE id = ?", (time.time() - 60, ada))
    db.commit()
    assert [p[1] for p in rooms.players_in(db, code)] == ["Bo"]
    assert rooms.join_room(db, code, "Cy")  # der Platz ist wieder frei


def started_room(db):
    code = rooms.create_room(db)
    ada = rooms.join_room(db, code, "Ada")
    bo = rooms.join_room(db, code, "Bo")
    rooms.set_ready(db, ada, True)
    assert rooms.try_start(db, code) is None  # Bo ist noch nicht bereit
    rooms.set_ready(db, bo, True)
    assert rooms.try_start(db, code) is not None
    return code, ada, bo


def test_settle_goal_ko_and_gone(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    code, ada, bo = started_room(db)
    assert rooms.settle(db, code, GOAL) is None
    rooms.save_progress(db, ada, 300, GOAL, 6, True)
    assert rooms.settle(db, code, GOAL) == (ada, "Ada", "ziel")

    code, ada, bo = started_room(db)
    rooms.save_progress(db, bo, 50, 1, 0, True)  # Bo ist K.O.
    assert rooms.settle(db, code, GOAL) == (ada, "Ada", "ko")

    code, ada, bo = started_room(db)
    rooms.leave_room(db, bo)  # Bo verlässt das Spiel
    assert rooms.settle(db, code, GOAL) == (ada, "Ada", "weg")


def test_rematch_puts_both_in_the_same_new_room(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    old = rooms.create_room(db)
    new = rooms.rematch_room(db, old)
    assert new != old and rooms.rematch_room(db, old) == new


# --- Die App selbst ---

def open_app(name, room=None):
    app = AppTest.from_file(MAIN, default_timeout=20)
    if room:
        app.query_params["raum"] = room
    app.run()
    app.text_input(key="nick_input").set_value(name)
    app.button[0].click().run()  # "Weiter"
    assert not app.exception
    return app


def solo(tmp_path, monkeypatch, mode="solo"):
    monkeypatch.chdir(tmp_path)  # eigene leere app.db
    app = open_app("Ada")
    app.button(key=mode).click().run()
    assert not app.exception
    return app


def answer_of(app):
    db = database.connect()
    return rooms.question_at(db, app.session_state["room"], app.session_state["number"])[0]


def solve(app, text):
    app.text_input(key="answer").set_value(text)
    next(b for b in app.button if b.label.startswith("Lösen")).click().run()
    assert not app.exception


def win_question(app, last=False):
    solve(app, answer_of(app))
    if not last:
        app.button(key="next").click().run()


def test_name_is_needed_first(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(MAIN, default_timeout=20).run()
    assert not app.exception
    app.button[0].click().run()  # ohne Namen
    assert "Spitznamen" in app.error[0].value
    app.text_input(key="nick_input").set_value("Ada")
    app.button[0].click().run()
    assert app.button(key="solo") and app.button(key="daily")


def test_letter_guess_and_quit(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    letter = answer_of(app)[0]
    app.button(key=f"letter_{letter}").click().run()
    assert app.session_state["score"] > 0
    app.button(key="quit").click().run()
    assert app.button(key="solo")  # zurück im Menü, Name bleibt


def test_wrong_answer_then_heart_is_full_again(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    solve(app, "FALSCH")
    assert app.session_state["lives"] == MAX_LIVES - 2
    solve(app, answer_of(app))
    assert app.session_state["lives"] == MAX_LIVES
    assert app.session_state["coins_earned"] > 0


def test_time_runs_out(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    app.session_state["deadline"] = time.time() - 1
    app.run()
    assert not app.exception
    assert app.session_state["lives"] == MAX_LIVES - 2
    assert "Zeit abgelaufen" in app.error[0].value


def test_jokers(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    db = database.connect()
    app.button(key="joker_xray").click().run()
    assert len(app.session_state["guessed"]) == 1
    assert profiles.load(db, "Ada")["coins"] == profiles.START_COINS - 30

    app.button(key="joker_shield").click().run()
    assert app.session_state["shield"]
    wrong = next(c for c in "QXJYVZKW" if c not in answer_of(app))
    app.button(key=f"letter_{wrong}").click().run()
    assert app.session_state["lives"] == MAX_LIVES  # Schild hat den Fehler abgefangen
    assert not app.session_state["shield"]
    assert app.button(key="joker_time").disabled  # nur noch 5 Münzen


def test_solo_goal_gives_podium_and_rewards(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    for number in range(GOAL):
        win_question(app, last=number == GOAL - 1)
    assert not app.exception
    assert app.button(key="rematch")
    profile = profiles.load(database.connect(), "Ada")
    assert profile["games"] == 1 and profile["xp"] > 0

    app.button(key="rematch").click().run()
    assert app.session_state["score"] == 0 and app.session_state["lives"] == MAX_LIVES


def test_solo_knock_out(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    for _ in range(3):  # 3 x falsch = 0 Leben
        solve(app, "FALSCH")
    assert app.session_state["results"] == [False]
    assert app.button(key="rematch")


def test_daily_quiz(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch, mode="daily")
    assert app.session_state["mode"] == "daily"
    for _ in range(3):
        solve(app, "FALSCH")
    assert profiles.daily_score(database.connect(), "Ada", date.today().isoformat()) is not None


def two_players(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = open_app("Ada")
    first.button(key="multi").click().run()
    second = open_app("Bo", room=first.session_state["room"])
    second.button(key="join").click().run()
    assert second.session_state["room"] == first.session_state["room"]
    return first, second


def begin_race(first, second):
    first.run()
    first.button(key="ready").click().run()
    assert not first.session_state["started"]
    second.button(key="ready").click().run()
    db = database.connect()
    db.execute("UPDATE starts SET start_at = ?", (time.time() - 1,))  # Countdown vorspulen
    db.commit()
    first.run()
    second.run()
    assert first.session_state["started"] and second.session_state["started"]


def test_first_with_five_right_wins(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    begin_race(first, second)
    for number in range(GOAL):
        win_question(first, last=number == GOAL - 1)
    second.run()
    assert not first.exception and not second.exception
    assert rooms.winner(database.connect(), first.session_state["room"])[1] == "Ada"
    assert first.button(key="rematch") and second.button(key="rematch")
    assert profiles.load(database.connect(), "Ada")["wins"] == 1


def test_opponent_knocked_out_ends_the_game(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    begin_race(first, second)
    for _ in range(3):
        solve(second, "FALSCH")
    first.run()
    assert rooms.winner(database.connect(), first.session_state["room"])[1:] == ("Ada", "ko")
    assert first.button(key="rematch")  # Ada sieht sofort das Podest


def test_opponent_leaving_ends_the_game(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    begin_race(first, second)
    second.button(key="quit").click().run()
    first.run()
    assert rooms.winner(database.connect(), first.session_state["room"])[1:] == ("Ada", "weg")
    assert first.button(key="rematch")


def test_leave_lobby(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    room = first.session_state["room"]
    second.button(key="leave").click().run()
    assert not second.exception
    assert [p[1] for p in rooms.players_in(database.connect(), room)] == ["Ada"]
    assert second.button(key="solo")


def test_unknown_room_shows_a_message(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = open_app("Ada", room="GIBTSNICHT")
    app.button(key="join").click().run()
    assert not app.exception
    assert "gibt es nicht mehr" in app.error[0].value
