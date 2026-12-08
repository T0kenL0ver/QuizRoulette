import time
from pathlib import Path

from streamlit.testing.v1 import AppTest

from my_first_app import rooms
from my_first_app.hangman import answer_bonus, letter_points, normalize, show_word
from my_first_app.heart import PIXEL_ART, heart_html, pixel_groups
from my_first_app.pixels import ICONS, timer_html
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
    assert len(rooms.room_questions(db, code)) == 5
    assert rooms.join_room(db, code, "Ada")
    assert rooms.join_room(db, code, "Bo")
    assert rooms.join_room(db, code, "Cy") is None


# --- Die App selbst ---

def join(name, room=None):
    app = AppTest.from_file(MAIN, default_timeout=15)
    if room:
        app.query_params["raum"] = room
    app.run()
    app.text_input(key="name").set_value(name)
    app.button[0].click().run()
    return app


def start_game(tmp_path, monkeypatch):
    monkeypatch.chdir(tmp_path)
    app = join("Ada")
    app.button(key="start").click().run()
    assert not app.exception
    return app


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
    assert [m.label for m in second.metric] == ["Ada", "Bo (du)"]


def test_full_round_of_five_questions(tmp_path, monkeypatch):
    app = start_game(tmp_path, monkeypatch)
    for number in range(5):
        solve(app, answer_of(app))
        assert app.success
        if number < 4:
            app.button(key="next").click().run()

    assert not app.exception
    assert app.button(key="leave")
    player = rooms.players_in(rooms.connect(), app.session_state["room"])[0]
    assert player[3] == 5 and player[4] == 1  # 5 beantwortet, fertig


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
