import math
import random
import time

import streamlit as st

from my_first_app import rooms
from my_first_app.hangman import (
    ALPHABET,
    MAX_LIVES,
    QUESTIONS_PER_ROUND,
    RARITY_NAMES,
    SECONDS_PER_QUESTION,
    TIMEOUT_COST,
    WRONG_ANSWER_COST,
    XRAY_COST,
    answer_bonus,
    combo_multiplier,
    hidden_letters,
    is_won,
    letter_points,
    normalize,
    show_word,
    wrong_letters,
)
from my_first_app.heart import heart_html
from my_first_app.pixels import icon_html, timer_html

db = rooms.connect()
s = st.session_state


# --- Was bei einem Klick passiert (Callbacks) ----------------------------------

def join():
    """Raum erstellen oder dem Raum aus dem Link beitreten."""
    name = s.name.strip()
    if not name:
        return
    code = st.query_params.get("raum", "")
    if not rooms.room_questions(db, code):
        code = rooms.create_room(db)
    player_id = rooms.join_room(db, code, name)
    if player_id is None:
        s.join_error = "Dieser Raum ist schon voll (2 Spieler)."
        return
    st.query_params["raum"] = code
    s.player_id = player_id
    s.room = code
    s.number = 0  # welche Frage (0 bis 4)
    s.score = 0
    s.streak = 0
    s.lives = MAX_LIVES
    s.prev_lives = MAX_LIVES
    s.started = False


def start_question():
    """Buchstaben leeren und die Uhr starten."""
    s.started = True
    s.guessed = []
    s.prev_lives = s.lives
    s.message = ""
    s.timed_out = False
    s.deadline = time.time() + SECONDS_PER_QUESTION


def next_question():
    s.number += 1
    start_question()


def leave():
    """Zurück zum Start, für eine neue Runde."""
    s.clear()
    st.query_params.clear()


def current():
    """Die aktuelle Frage: (Antwort, Thema, Seltenheit, Text)."""
    return rooms.room_questions(db, s.room)[s.number]


def question_over():
    return s.lives <= 0 or s.timed_out or is_won(current()[0], s.guessed)


def save():
    over = question_over()
    last = s.number == QUESTIONS_PER_ROUND - 1
    done = s.lives <= 0 or (over and last)
    rooms.save_progress(db, s.player_id, s.score, s.number + int(over), done)


def finish_move(prev_lives):
    """Nach jedem Zug: Gelöst? Dann heilt das Herz um 1. Danach speichern."""
    s.prev_lives = prev_lives
    if s.lives > 0 and is_won(current()[0], s.guessed):
        s.lives = min(s.lives + 1, MAX_LIVES)
    save()


def time_is_up():
    """Ist die Zeit abgelaufen, kostet das Leben und die Frage ist vorbei."""
    if question_over() or time.time() < s.deadline:
        return False
    s.prev_lives = s.lives
    s.lives = max(0, s.lives - TIMEOUT_COST)
    s.streak = 0
    s.timed_out = True
    s.message = ""
    save()
    return True


def guess(letter):
    if time_is_up():
        return
    word, _, rarity, _ = current()
    prev = s.lives
    s.guessed.append(letter)
    s.message = ""
    if letter in word:
        s.score += letter_points(word, letter, s.streak, rarity)
        s.streak += 1
    else:
        s.lives -= 1
        s.streak = 0
    finish_move(prev)


def xray():
    """Röntgen: kostet Punkte, deckt einen zufälligen Buchstaben auf."""
    if time_is_up() or s.score < XRAY_COST:
        return
    s.score -= XRAY_COST
    s.guessed.append(random.choice(hidden_letters(current()[0], s.guessed)))
    finish_move(s.lives)


def solve():
    """Das ganze Wort raten."""
    answer = normalize(s.answer)
    if time_is_up() or not answer:
        return
    word, _, rarity, _ = current()
    prev = s.lives
    if answer == word:
        bonus = answer_bonus(word, s.guessed, rarity)
        s.score += bonus
        s.guessed.extend(hidden_letters(word, s.guessed))
        s.streak += 1
        s.message = f"Volltreffer! +{bonus} Bonus-Punkte."
    else:
        s.lives = max(0, s.lives - WRONG_ANSWER_COST)
        s.streak = 0
        s.message = f"{answer} ist falsch. Das kostet {WRONG_ANSWER_COST} Leben."
    finish_move(prev)


# --- Teile der Seite, die sich selbst auffrischen -------------------------------

@st.fragment(run_every="1s")
def timer():
    if time_is_up():
        st.rerun()  # ganze Seite neu zeichnen
    seconds_left = max(0, math.ceil(s.deadline - time.time()))
    st.html(timer_html(seconds_left, SECONDS_PER_QUESTION))


@st.fragment(run_every="2s")
def scoreboard():
    """Punktestand beider Spieler, alle 2 Sekunden neu aus der Datenbank."""
    players = rooms.players_in(db, s.room)
    for column, (player_id, name, score, answered, done) in zip(st.columns(2), players):
        label = f"{name} (du)" if player_id == s.player_id else name
        status = "fertig" if done else f"{answered} von {QUESTIONS_PER_ROUND} beantwortet"
        column.metric(label, score)
        column.caption(status)
    if len(players) == 2 and all(p[4] for p in players):
        first, second = sorted(players, key=lambda p: p[2], reverse=True)
        if first[2] == second[2]:
            st.info("Unentschieden!")
        else:
            st.success(f"{first[1]} gewinnt mit {first[2]} Punkten!")


def invite_link():
    base = (st.context.url or "http://localhost:8501").split("?")[0]
    st.write("Link für deine Mitspielerin oder deinen Mitspieler:")
    st.code(f"{base}?raum={s.room}", language=None)
    if "localhost" in base:
        st.caption("Achtung: Ein localhost-Link funktioniert nur auf diesem Computer.")


# --- Die Seite ---------------------------------------------------------------

st.title("Herzschlag-Quiz")

if "player_id" not in s:
    st.write(f"{QUESTIONS_PER_ROUND} Fragen, {SECONDS_PER_QUESTION} Sekunden pro Frage, ein Herz.")
    with st.form("join"):
        st.text_input("Dein Spitzname", key="name", max_chars=15)
        label = "Beitreten" if "raum" in st.query_params else "Raum erstellen"
        st.form_submit_button(label, on_click=join, type="primary")
    if "join_error" in s:
        st.error(s.join_error)
    st.stop()

if not s.started:
    invite_link()
    scoreboard()
    st.button("Los geht's", key="start", on_click=start_question, type="primary")
    st.stop()

word, topic, rarity, question = current()
solved = is_won(word, s.guessed)
over = question_over()
round_over = s.lives <= 0 or (over and s.number == QUESTIONS_PER_ROUND - 1)

left, right = st.columns(2, vertical_alignment="center")
with left:
    st.html(heart_html(s.lives, s.prev_lives, MAX_LIVES))
with right:
    with st.container(border=True):
        st.caption(f"Frage {s.number + 1} von {QUESTIONS_PER_ROUND}, {RARITY_NAMES[rarity]} (Punkte x{rarity})")
        st.html(icon_html(topic))
        st.markdown(f"**{question}**")
    col1, col2 = st.columns(2)
    col1.metric("Punkte", s.score)
    col2.metric("Combo", f"x{combo_multiplier(s.streak)}")

if not over:
    timer()

st.code(show_word(word, s.guessed), language=None)
wrong = wrong_letters(word, s.guessed)
st.write(f"Leben: {s.lives} von {MAX_LIVES}. Falsche Buchstaben: {', '.join(wrong) or 'keine'}")
if s.message:
    st.info(s.message)

if over:
    if solved:
        st.success(f"Richtig: {word}!")
    elif s.timed_out:
        st.error(f"Zeit abgelaufen. Die Antwort war {word}.")
    else:
        st.error(f"Das Herz ist zerfallen. Die Antwort war {word}.")
    if round_over:
        st.subheader("Runde beendet")
        invite_link()
        st.button("Neue Runde", key="leave", on_click=leave)
    else:
        st.button("Nächste Frage", key="next", on_click=next_question, type="primary")
else:
    columns = st.columns(9)
    for i, letter in enumerate(ALPHABET):
        columns[i % 9].button(
            letter,
            key=f"letter_{letter}",
            on_click=guess,
            args=(letter,),
            disabled=letter in s.guessed,
            width="stretch",
        )
    tool_left, tool_right = st.columns(2)
    tool_left.button(
        f"Röntgen (−{XRAY_COST} Punkte)",
        key="xray",
        on_click=xray,
        disabled=s.score < XRAY_COST,
        width="stretch",
    )
    with tool_right.form("solve_form", clear_on_submit=True, border=False):
        st.text_input("Ganzes Wort raten", key="answer")
        st.form_submit_button(f"Lösen (falsch = −{WRONG_ANSWER_COST} Leben)", on_click=solve, width="stretch")

st.divider()
scoreboard()
