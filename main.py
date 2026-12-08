import math
import random
import time

import streamlit as st

from my_first_app import lobby, rooms
from my_first_app.hangman import (
    ALPHABET,
    MAX_LIVES,
    GOAL,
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
)
from my_first_app.heart import heart_html
from my_first_app.pixels import icon_html, race_html, stats_html, timer_html, word_html

# Hier läuft das Spiel im Internet (wichtig für den Einladungs-Link)
PUBLIC_URL = "https://quizroulette-2nasv6q8yh5tubqrvfevu6.streamlit.app"
KEY_ROWS = ["QWERTZUIOP", "ASDFGHJKL", "YXCVBNM"]  # deutsche Tastatur

st.set_page_config(page_title="Herzschlag-Quiz", layout="centered")
db = rooms.connect()
s = st.session_state


# --- Was bei einem Klick passiert (Callbacks) ----------------------------------

def enter_room(code, name):
    """In einen Raum setzen und alles für eine neue Runde zurücksetzen."""
    player_id = rooms.join_room(db, code, name)
    if player_id is None:
        s.join_error = "Dieser Raum ist voll oder das Spiel läuft schon."
        return False
    s.pop("join_error", None)
    s.player_id = player_id
    s.player_name = name
    s.room = code
    s.number = 0  # die wievielte Frage
    s.score = 0
    s.streak = 0
    s.lives = MAX_LIVES
    s.prev_lives = MAX_LIVES
    s.results = []  # pro Frage: gelöst oder nicht
    s.started = False
    return True


def play_solo():
    s.is_solo = True
    enter_room(rooms.create_room(db), "Du")
    start_question()


def choose_multiplayer():
    s.mode = "multi"


def join():
    """Raum erstellen oder dem Raum aus dem Link beitreten."""
    name = s.name.strip()
    if not name:
        s.join_error = "Bitte gib einen Spitznamen ein."
        return
    code = st.query_params.get("raum", "")
    if code and not rooms.room_questions(db, code):
        st.query_params.clear()
        s.mode = "multi"
        s.join_error = "Diesen Raum gibt es nicht mehr. Erstelle einen neuen."
        return
    code = code or rooms.create_room(db)
    s.is_solo = False
    if enter_room(code, name):
        st.query_params["raum"] = code


def rematch():
    """Neue Runde mit derselben Person (oder alleine)."""
    if s.is_solo:
        play_solo()
        return
    code = rooms.rematch_room(db, s.room)
    rooms.leave_room(db, s.player_id)
    if enter_room(code, s.player_name):
        st.query_params["raum"] = code


def toggle_ready():
    rooms.set_ready(db, s.player_id, s.player_id not in rooms.ready_players(db))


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
    """Raum verlassen und zurück ins Menü. Der Rekord bleibt."""
    if "player_id" in s:
        rooms.leave_room(db, s.player_id)
    best = s.get("best", 0)
    s.clear()
    s.best = best
    st.query_params.clear()


def current():
    """Die aktuelle Frage: (Antwort, Thema, Seltenheit, Text)."""
    return rooms.room_questions(db, s.room)[s.number]


def question_over():
    return s.lives <= 0 or s.timed_out or is_won(current()[0], s.guessed)


def save():
    """Fortschritt speichern. Wer zuerst GOAL richtige hat, gewinnt."""
    if question_over() and len(s.results) == s.number:
        s.results.append(is_won(current()[0], s.guessed))
    solved = sum(s.results)
    if solved >= GOAL:
        rooms.claim_win(db, s.room, s.player_id, s.player_name)
    done = solved >= GOAL or s.lives <= 0
    if done and s.is_solo:
        s.best = max(s.get("best", 0), s.score)
    rooms.save_progress(db, s.player_id, s.score, solved, done)


def finish_move(prev_lives):
    """Nach jedem Zug: Gelöst? Dann ist das Herz wieder ganz voll."""
    s.prev_lives = prev_lives
    if s.lives > 0 and is_won(current()[0], s.guessed):
        s.lives = MAX_LIVES
    save()


def time_is_up():
    """True, wenn nichts mehr geht: jemand hat gewonnen oder die Zeit ist um."""
    if rooms.winner(db, s.room):
        return True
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
def race(winner_shown):
    """Wer ist wie weit? Meldet sich auch, sobald jemand gewonnen hat."""
    rooms.still_here(db, s.player_id)
    if rooms.winner(db, s.room) and not winner_shown:
        st.rerun()
    st.html(race_html(
        [
            (name, solved, "SIEG" if solved >= GOAL else "K.O." if done else f"{score} P")
            for _, name, score, solved, done in rooms.players_in(db, s.room)
        ],
        GOAL,
    ))


@st.fragment(run_every="1s")
def waiting_room():
    """Die Lobby: wer ist da, wer ist bereit, und der Countdown."""
    rooms.still_here(db, s.player_id)
    players = rooms.players_in(db, s.room)
    ready = rooms.ready_players(db)
    start_at = rooms.try_start(db, s.room)
    if start_at and time.time() >= start_at:
        start_question()
        st.rerun()
    st.html(lobby.slots_html([(p[1], p[0] in ready, p[0] == s.player_id) for p in players]))
    if start_at:
        st.html(lobby.banner_html(f"Start in {math.ceil(start_at - time.time())} ..."))
        return
    if len(players) < 2:
        st.caption("Warte auf die zweite Person ...")
    st.button(
        "Doch nicht bereit" if s.player_id in ready else "Ich bin bereit!",
        key="ready",
        on_click=toggle_ready,
        type="secondary" if s.player_id in ready else "primary",
        width="stretch",
    )


def invite_link():
    base = (st.context.url or PUBLIC_URL).split("?")[0].rstrip("/")
    if "localhost" in base or "127.0.0.1" in base:
        # Ein Raum auf deinem Computer ist von außen nicht erreichbar
        st.warning("Du spielst gerade auf deinem Computer. Für Freunde nimm die Online-Version.")
        st.link_button("Online spielen", PUBLIC_URL, width="stretch")
        return
    st.write("Schick diesen Link (Kasten antippen, dann aufs Kopieren-Symbol):")
    st.code(f"{base}/?raum={s.room}", language=None, wrap_lines=True)


# --- Die Seite ---------------------------------------------------------------

# Ist der Raum verschwunden (z. B. Neustart des Servers), zurück ins Menü
if "player_id" in s and not rooms.room_questions(db, s.room):
    leave()

if "player_id" not in s or not s.started:
    st.html(lobby.style_html())
    with st.container(key="lobby"):
        st.html(lobby.title_html())
        if "player_id" in s:
            st.html(lobby.banner_html(f"RAUM {s.room}", "#fff"))
            waiting_room()
            invite_link()
            st.button("Lobby verlassen", key="leave", on_click=leave, width="stretch")
        elif "raum" in st.query_params or s.get("mode") == "multi":
            with st.form("join", border=False):
                st.text_input("Dein Spitzname", key="name", max_chars=15)
                label = "Beitreten" if "raum" in st.query_params else "Raum erstellen"
                st.form_submit_button(label, on_click=join, type="primary", width="stretch")
            st.button("Zurück", key="back", on_click=leave, width="stretch")
        else:
            st.write(f"Wer zuerst {GOAL} Fragen richtig hat, gewinnt. {SECONDS_PER_QUESTION} Sekunden pro Frage.")
            st.button("Einzelspieler", key="solo", on_click=play_solo, type="primary", width="stretch")
            st.button("Mehrspieler (zu zweit)", key="multi", on_click=choose_multiplayer, width="stretch")
        if "join_error" in s:
            st.error(s.join_error)
    st.stop()

st.html(lobby.game_style_html())
word, topic, rarity, question = current()
solved = is_won(word, s.guessed)
won = rooms.winner(db, s.room)
over = question_over() or bool(won)
round_over = bool(won) or s.lives <= 0

race(bool(won))
st.html(heart_html(s.lives, s.prev_lives, MAX_LIVES, size=7))
st.html(stats_html([("Leben", f"{s.lives}/{MAX_LIVES}"), ("Combo", f"x{combo_multiplier(s.streak)}"), ("Punkte", s.score)]))

if won:
    if won[0] == s.player_id:
        st.html(lobby.banner_html("DU HAST GEWONNEN!", "#2ecc71"))
        st.balloons()
    else:
        st.html(lobby.banner_html(f"{won[1]} war schneller!", "#e74c3c"))
elif s.lives <= 0:
    st.html(lobby.banner_html("K.O.", "#e74c3c"))

with st.container(key="card"):
    st.html(
        f'<div style="display:flex;gap:12px;align-items:center">{icon_html(topic, size=5)}'
        f'<div><div style="font:12px monospace;opacity:.75">Frage {s.number + 1} · '
        f"{RARITY_NAMES[rarity]} · Punkte x{rarity}</div><b>{question}</b></div></div>"
    )
    st.html(word_html(word, s.guessed, reveal=over))
    if not over:
        timer()

if s.message:
    st.info(s.message)

if over:
    if solved:
        st.success(f"Richtig: {word}! Dein Herz ist wieder voll.")
    elif s.timed_out:
        st.error(f"Zeit abgelaufen. Die Antwort war {word}.")
    else:
        st.error(f"Die Antwort war {word}.")
    if round_over:
        if s.is_solo:
            st.write(f"Punkte: **{s.score}** · Rekord dieser Sitzung: **{s.best}**")
        st.button("Nochmal spielen" if s.is_solo else "Revanche", key="rematch",
                  on_click=rematch, type="primary", width="stretch")
        st.button("Hauptmenü", key="leave", on_click=leave, width="stretch")
    else:
        st.button("Nächste Frage", key="next", on_click=next_question, type="primary", width="stretch")
else:
    with st.container(key="keys", gap="xxsmall"):
        for row in KEY_ROWS:
            with st.container(horizontal=True, wrap=False, gap="xxsmall"):
                for letter in row:
                    st.button(
                        letter,
                        key=f"letter_{letter}",
                        on_click=guess,
                        args=(letter,),
                        disabled=letter in s.guessed,
                        width="stretch",
                    )
    with st.form("solve_form", clear_on_submit=True, border=False):
        st.text_input("Ganzes Wort raten", key="answer")
        st.form_submit_button(f"Lösen (falsch = −{WRONG_ANSWER_COST} Leben)", on_click=solve, width="stretch")
    st.button(f"Röntgen: 1 Buchstabe (−{XRAY_COST} Punkte)", key="xray", on_click=xray,
              disabled=s.score < XRAY_COST, width="stretch")

if not round_over:
    st.button("Runde abbrechen", key="quit", on_click=leave, type="tertiary")
