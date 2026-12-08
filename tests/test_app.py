import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

from my_first_app import lobby, rooms
from my_first_app.hangman import answer_bonus, letter_points, normalize, show_word
from my_first_app.heart import PIXEL_ART, heart_html, pixel_groups
from my_first_app.pixels import ICONS, timer_html, word_html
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


def test_normalize():
    assert normalize(" Złoty ") == "ZLOTY"


def test_questions_are_playable():
    for answer, topic, rarity, question in QUESTIONS:
        assert answer.isalpha() and answer.isascii() and answer.isupper()
        assert topic in ICONS
        assert rarity in (1, 2, 3)


def test_pixel_pictures_are_square():
    for rows in ICONS.values():
        assert len(rows) == 10 and all(len(row) == 10 for row in rows)
    assert "ZEIT: 5 s" in timer_html(5, 45)


def test_heart():
    pixels = [p for group in pixel_groups(6) for p in group]
    assert len(set(pixels)) == sum(len(row) - row.count(".") for row in PIXEL_ART)
    assert 'class="px fall"' in heart_html(5, 6, 6)
    assert 'class="px heal"' in heart_html(6, 5, 6)


# --- Räume ---

def test_two_players_share_questions_and_third_is_rejected(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)  # eigene leere app.db
    db = rooms.connect()
    code = rooms.create_room(db)
    questions = rooms.room_questions(db, code)
    assert [q[2] for q in questions[:5]] == [1, 1, 2, 2, 3]  # wird schwerer
    assert len(questions) == len(QUESTIONS)
    assert rooms.join_room(db, code, "Ada")
    assert rooms.join_room(db, code, "Bo")
    assert rooms.join_room(db, code, "Cy") is None


# --- Die App selbst ---

def join(name, room=None):
    app = AppTest.from_file(MAIN, default_timeout=15)
    if room:
        app.query_params["raum"] = room
    app.run()
    if not room:
        app.button(key="multi").click().run()
    app.text_input(key="name").set_value(name)
    app.button[0].click().run()
    return app


def start_game(tmp_path, monkeypatch):
    return solo(tmp_path, monkeypatch)


def two_players(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = join("Ada")
    second = join("Bo", room=first.session_state["room"])
    return first, second


def begin_race(first, second):
    first.run()
    first.button(key="ready").click().run()
    second.button(key="ready").click().run()
    db = rooms.connect()
    db.execute("UPDATE starts SET start_at = ?", (time.time() - 1,))  # Countdown vorspulen
    db.commit()
    first.run()
    second.run()


def test_race_starts_only_when_both_are_ready(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    room = first.session_state["room"]
    first.run()
    first.button(key="ready").click().run()
    assert rooms.start_time(rooms.connect(), room) is None
    assert not first.session_state["started"]

    second.run()
    second.button(key="ready").click().run()
    assert rooms.start_time(rooms.connect(), room) is not None


def test_first_with_five_right_wins(tmp_path, monkeypatch):
    first, second = two_players(tmp_path, monkeypatch)
    begin_race(first, second)
    assert first.session_state["started"] and second.session_state["started"]

    for number in range(5):
        solve(first, answer_of(first))
        if number < 4:
            first.button(key="next").click().run()
    second.run()

    assert not first.exception and not second.exception
    assert rooms.winner(rooms.connect(), first.session_state["room"])[1] == "Ada"
    assert first.button(key="rematch") and second.button(key="rematch")


def answer_of(app):
    db = rooms.connect()
    return rooms.room_questions(db, app.session_state["room"])[app.session_state["number"]][0]


def solve(app, text):
    app.text_input(key="answer").set_value(text)
    next(b for b in app.button if b.label.startswith("Lösen")).click().run()


def test_second_player_joins_by_link(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    first = join("Ada")
    second = join("Bo", room=first.session_state["room"])

    assert second.session_state["room"] == first.session_state["room"]
    names = [p[1] for p in rooms.players_in(rooms.connect(), first.session_state["room"])]
    assert names == ["Ada", "Bo"]


def test_closed_page_leaves_the_lobby(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    db = rooms.connect()
    code = rooms.create_room(db)
    ada = rooms.join_room(db, code, "Ada")
    rooms.join_room(db, code, "Bo")

    # Ada schließt die Seite: seit einer Minute kein Lebenszeichen
    db.execute("UPDATE seats SET last_seen = ? WHERE id = ?", (time.time() - 60, ada))
    db.commit()

    assert [p[1] for p in rooms.players_in(db, code)] == ["Bo"]
    assert rooms.join_room(db, code, "Cy")  # der Platz ist wieder frei


def test_leave_button(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = join("Ada")
    room = app.session_state["room"]
    app.button(key="leave").click().run()

    assert not app.exception
    assert rooms.players_in(rooms.connect(), room) == []
    assert app.button(key="solo")  # zurück im Menü


def test_player_names_cannot_inject_html():
    assert "<b>" not in lobby.slots_html([("<b>x", True, False)])


def test_heart_is_full_again_after_a_right_answer(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    solve(app, "FALSCH")
    assert app.session_state["lives"] == 4

    solve(app, answer_of(app))
    assert app.session_state["lives"] == 6


def test_wrong_answer_costs_two_lives(tmp_path, monkeypatch):
    app = start_game(tmp_path, monkeypatch)
    solve(app, "FALSCH")
    assert app.session_state["lives"] == 4


def test_time_runs_out(tmp_path, monkeypatch):
    app = start_game(tmp_path, monkeypatch)
    app.session_state["deadline"] = time.time() - 1
    app.run()

    assert not app.exception
    assert app.session_state["lives"] == 4
    assert "Zeit abgelaufen" in app.error[0].value


def solo(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = AppTest.from_file(MAIN, default_timeout=15).run()
    app.button(key="solo").click().run()
    assert not app.exception
    return app


def test_solo_starts_at_once_and_can_be_replayed(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    for _ in range(3):  # 3 x falsch = 0 Leben
        solve(app, "FALSCH")

    assert app.session_state["results"] == [False]
    app.button(key="rematch").click().run()
    assert not app.exception
    assert app.session_state["lives"] == 6 and app.session_state["score"] == 0


def test_letter_key_and_quit(tmp_path, monkeypatch):
    app = solo(tmp_path, monkeypatch)
    letter = answer_of(app)[0]
    app.button(key=f"letter_{letter}").click().run()
    assert app.session_state["score"] > 0

    app.button(key="quit").click().run()
    assert app.button(key="solo")


def test_rematch_puts_both_in_the_same_new_room(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    db = rooms.connect()
    old = rooms.create_room(db)
    new = rooms.rematch_room(db, old)
    assert new != old and rooms.rematch_room(db, old) == new


def test_unknown_room_shows_a_message(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = join("Ada", room="GIBTSNICHT")
    assert not app.exception
    assert "gibt es nicht mehr" in app.error[0].value


def test_every_letter_has_a_key():
    assert sorted("QWERTZUIOPASDFGHJKLYXCVBNM") == list("ABCDEFGHIJKLMNOPQRSTUVWXYZ")


def test_word_tiles_hide_letters():
    assert 'aria-label="T _ T _ _"' in word_html("TITAN", ["T"])
    assert 'aria-label="T I T A N"' in word_html("TITAN", ["T"], reveal=True)
