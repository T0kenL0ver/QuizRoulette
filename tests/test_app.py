import time
from datetime import date
from pathlib import Path

from streamlit.testing.v1 import AppTest

from my_first_app import avatar, database, lobby, records, rooms, worlds
from my_first_app.hangman import (
    GOAL, MAX_LIVES, answer_bonus, combo_multiplier, letter_points, normalize, show_word, speed_bonus,
)
from my_first_app.heart import PIXEL_ART, heart_html, pixel_groups
from my_first_app.pixels import ICONS, TOPIC_NAMES, race_html, timer_html, word_html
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
    assert len(QUESTIONS) >= 300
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
    assert "<b>" not in lobby.slots_html([("<b>x", True, False, "0,0,0,0")])
    assert "<b>" not in lobby.table_html("Duell", [("<b>x", 5)])
    assert "<b>" not in race_html([("<b>x", 1, 3, "<b>", True)], GOAL, MAX_LIVES)
    assert "<b>" not in lobby.hello_html("<b>x", "0,0,0,0")


def test_every_topic_has_icon_name_and_colour():
    for topic in {q[1] for q in QUESTIONS}:
        assert topic in ICONS and topic in TOPIC_NAMES
        assert lobby.ACCENTS[topic] in lobby.game_style_html(topic)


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


def test_settle_goal_and_gone(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    code, ada, bo = started_room(db)
    assert rooms.settle(db, code, GOAL) is None
    rooms.save_progress(db, ada, 300, GOAL, 6, True)
    assert rooms.settle(db, code, GOAL) == (ada, "Ada", "ziel")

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
    app.button(key="done").click().run()  # Figur ist fertig
    if not room:
        app.button(key="go_quiz").click().run()  # in der Welt: Quiznight betreten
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
    app.button(key="done").click().run()
    app.button(key="go_quiz").click().run()
    assert app.button(key="solo") and app.button(key="multi")
    assert not app.expander  # keine Erfolge, keine Anleitung mehr


def test_letter_guess_and_quit(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    letter = answer_of(app)[0]
    app.button(key=f"letter_{letter}").click().run()
    assert app.session_state["pot"] > 0 or app.session_state["score"] > 0
    app.button(key="quit").click().run()
    assert app.button(key="solo")  # zurück im Menü, Name bleibt


def test_failed_question_gives_zero_points_and_game_goes_on(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    app.button(key=f"letter_{answer_of(app)[0]}").click().run()
    for _ in range(3):  # 3 x falsches Wort = Herz leer
        solve(app, "FALSCH")
    assert app.session_state["score"] == 0
    assert app.session_state["results"] == [False]
    app.button(key="next").click().run()
    assert app.session_state["lives"] == MAX_LIVES  # neue Frage, volles Herz


def test_time_runs_out(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    app.session_state["deadline"] = time.time() - 1
    app.run()
    assert not app.exception
    assert app.session_state["score"] == 0
    assert "Zeit abgelaufen: 0 Punkte" in app.error[0].value
    app.button(key="next").click().run()
    assert app.session_state["number"] == 1


def test_no_jokers(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    assert not [b for b in app.button if (b.key or "").startswith("joker")]


def test_solo_goal_gives_podium_and_replay(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    for number in range(GOAL):
        win_question(app, last=number == GOAL - 1)
    assert app.session_state["score"] > 0
    app.button(key="rematch").click().run()
    assert app.session_state["score"] == 0 and app.session_state["number"] == 0


def two_players(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = open_app("Ada")
    first.button(key="multi").click().run()
    second = open_app("Bo", room=first.session_state["room"])
    second.button(key="join").click().run()
    assert second.session_state["room"] == first.session_state["room"]
    return first, second


def begin_race(first, second):
    first.run()  # beide sind da: der Countdown beginnt
    assert not first.session_state["started"]
    db = database.connect()
    assert rooms.start_time(db, first.session_state["room"])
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


def test_failing_does_not_end_the_duel(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    begin_race(first, second)
    for _ in range(3):
        solve(second, "FALSCH")
    first.run()
    assert rooms.winner(database.connect(), first.session_state["room"]) is None
    second.button(key="next").click().run()  # Bo spielt einfach weiter
    assert second.session_state["number"] == 1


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


# --- Figur ---

def test_every_look_is_drawable():
    for part, (_, options) in avatar.PARTS.items():
        look = avatar.DEFAULT
        for _ in options:
            rows, colors = avatar.pixels(look)
            assert len(rows) == avatar.HEIGHT
            assert all(len(row) == avatar.WIDTH and all(c == "." or c in colors for c in row) for row in rows)
            assert len(avatar.frames(look)[0]) == 3
            look = avatar.change(look, part, 1)
        assert look == avatar.DEFAULT  # einmal rundherum
    assert avatar.option_name(avatar.change(avatar.DEFAULT, "hose", -1), "hose") == "Grau"
    assert avatar.indexes("1,0,2,3") == [1, 0, 2, 3, 0, 0, 0]  # alte Figuren gehen weiter


def test_designed_figure_is_saved_for_the_other_player(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = open_app("Ada")
    app.button(key="back").click().run()
    app.button(key="go_boutique").click().run()
    app.button(key="next_frisur").click().run()
    app.button(key="prev_shirt").click().run()
    app.button(key="done").click().run()
    app.button(key="go_quiz").click().run()
    app.button(key="multi").click().run()
    assert rooms.looks(database.connect(), app.session_state["room"])[app.session_state["player_id"]] == "1,0,7,0,0,0,0"


# --- Koop ---

def coop(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = open_app("Ada")
    first.button(key="coop").click().run()
    second = open_app("Bo", room=first.session_state["room"])
    second.button(key="join").click().run()
    assert second.session_state["mode"] == "coop"
    begin_race(first, second)
    return first, second


def test_coop_shares_letters_and_points(tmp_path, monkeypatch):
    first, second = coop(tmp_path, monkeypatch)
    assert answer_of(first) == answer_of(second)
    letter = answer_of(first)[0]
    first.button(key=f"letter_{letter}").click().run()
    second.run()
    assert letter in second.session_state["guessed"]
    assert second.session_state["pot"] == first.session_state["pot"]


def test_coop_team_wins_together(tmp_path, monkeypatch):
    first, second = coop(tmp_path, monkeypatch)
    for number in range(GOAL):
        player, partner = (first, second) if number % 2 == 0 else (second, first)
        player.run()
        win_question(player, last=number == GOAL - 1)
        partner.run()
    first.run()
    second.run()
    assert not first.exception and not second.exception
    assert first.session_state["score"] == second.session_state["score"] > 0
    assert first.button(key="rematch") and second.button(key="rematch")


def test_coop_old_click_does_not_hit_the_next_question(tmp_path, monkeypatch):
    first, second = coop(tmp_path, monkeypatch)
    solve(first, answer_of(first))
    second.run()
    first.button(key="next").click().run()
    second.button(key="next").click().run()  # Bo sieht noch die alte Seite
    assert second.session_state["number"] == 1


def test_coop_ends_when_partner_leaves(tmp_path, monkeypatch):
    first, second = coop(tmp_path, monkeypatch)
    second.button(key="quit").click().run()
    first.run()
    assert not first.exception
    assert first.button(key="rematch")


# --- Welt und Rekorde ---

def test_world_comes_after_the_figure(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(MAIN, default_timeout=20).run()
    app.text_input(key="nick_input").set_value("Ada")
    app.button[0].click().run()
    app.button(key="done").click().run()
    assert not app.exception
    assert app.button(key="go_quiz") and app.button(key="go_records")
    app.button(key="go_records").click().run()
    app.button(key="back").click().run()
    assert app.button(key="go_quiz")


def test_records_keep_the_best_score_per_name(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    for name, score in [("Ada", 100), ("Ada", 300), ("Bo", 200), ("Cy", 0)]:
        records.add(db, name, "solo", score)
    assert records.best(db, "solo") == [("Ada", 300), ("Bo", 200)]


def test_finished_quiz_is_recorded_once(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    for number in range(GOAL):
        win_question(app, last=number == GOAL - 1)
    app.run()
    db = database.connect()
    assert db.execute("SELECT count(*) FROM highscores").fetchone()[0] == 1


# --- Gemeinsame Welt ---

def test_two_visitors_per_world(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    code = worlds.new_world(db)
    assert len(code) == 4
    assert worlds.enter(db, code, "Ada", avatar.DEFAULT)
    assert worlds.enter(db, code, "Bo", avatar.DEFAULT)
    assert worlds.enter(db, code, "Cy", avatar.DEFAULT) is None


def test_empty_lobbies_are_deleted(tmp_path):
    db = database.connect(str(tmp_path / "app.db"))
    world_code, room = worlds.new_world(db), rooms.create_room(db)
    busy = rooms.create_room(db)
    visitor = worlds.enter(db, world_code, "Ada", avatar.DEFAULT)
    player = rooms.join_room(db, room, "Ada")
    rooms.join_room(db, busy, "Bo")
    old = time.time() - 300
    db.execute("UPDATE rooms SET created = ?", (old,))
    db.execute("UPDATE worlds SET created = ?", (old,))
    db.execute("UPDATE visitors SET last_seen = ? WHERE id = ?", (old, visitor))
    db.execute("UPDATE seats SET last_seen = ? WHERE id = ?", (old, player))
    db.commit()
    worlds.cleanup(db)
    assert not worlds.exists(db, world_code)
    assert not rooms.room_exists(db, room) and rooms.room_exists(db, busy)


def shared_world(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    ada = AppTest.from_file(MAIN, default_timeout=20).run()
    ada.text_input(key="nick_input").set_value("Ada")
    ada.button[0].click().run()
    ada.button(key="done").click().run()
    bo = AppTest.from_file(MAIN, default_timeout=20)
    bo.query_params["welt"] = ada.session_state["world"]
    bo.run()
    bo.text_input(key="nick_input").set_value("Bo")
    bo.button[0].click().run()
    bo.button(key="done").click().run()
    assert not ada.exception and not bo.exception
    assert bo.session_state["world"] == ada.session_state["world"]
    return ada, bo


def test_both_meet_in_the_world_and_in_quiznight(tmp_path, monkeypatch):
    ada, bo = shared_world(tmp_path, monkeypatch)
    db = database.connect()
    assert [v[1] for v in worlds.visitors(db, ada.session_state["world"])] == ["Ada", "Bo"]

    ada.button(key="go_quiz").click().run()
    ada.button(key="coop").click().run()
    assert worlds.waiting_quiz(db, ada.session_state["world"])[1:] == ("coop", 1)  # 1/2

    bo.button(key="go_quiz").click().run()  # Bo betritt Quiznight und ist direkt dabei
    assert bo.session_state["room"] == ada.session_state["room"]
    assert worlds.waiting_quiz(db, ada.session_state["world"]) is None
    begin_race(ada, bo)


def test_countdown_stops_when_someone_leaves(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    first.run()
    second.button(key="leave").click().run()
    first.run()
    assert rooms.start_time(database.connect(), first.session_state["room"]) is None
    assert not first.session_state["started"]


def test_join_world_with_a_code(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    db = database.connect()
    code = worlds.new_world(db)
    worlds.enter(db, code, "Mia", avatar.DEFAULT)
    app = AppTest.from_file(MAIN, default_timeout=20).run()
    app.text_input(key="nick_input").set_value("Ada")
    app.button[0].click().run()
    app.button(key="done").click().run()
    app.text_input(key="friend_code").set_value(code.lower())
    next(b for b in app.button if b.label == "In seine Welt").click().run()
    assert app.session_state["world"] == code
