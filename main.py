"""Pippop: das Hauptprogramm. Starten mit: uv run streamlit run main.py

Ablauf: Spitzname → Figur → begehbare Welt → Gebäude (z. B. Quiznight) → zurück in die Welt.
"""

import functools
import math
import time
from html import escape

import streamlit as st

from my_first_app import avatar, components, database, lobby, records, rooms, world, worlds
from my_first_app.hangman import (
    GOAL,
    MAX_LIVES,
    RARITY_NAMES,
    SECONDS_PER_QUESTION,
    WRONG_ANSWER_COST,
    answer_bonus,
    combo_multiplier,
    hidden_letters,
    is_won,
    letter_points,
    normalize,
    speed_bonus,
)
from my_first_app.heart import heart_html
from my_first_app.pixels import TOPIC_NAMES, icon_html, race_html, stats_html, timer_html, word_html

# Hier läuft das Spiel im Internet (wichtig für den Einladungs-Link)
PUBLIC_URL = "https://quizroulette-2nasv6q8yh5tubqrvfevu6.streamlit.app"
KEY_ROWS = ["QWERTZUIOP", "ASDFGHJKL", "YXCVBNM"]  # deutsche Tastatur
# Diese Werte teilen sich im Koop beide Spieler
SHARED = ["number", "guessed", "lives", "prev_lives", "pot", "score", "results", "streak", "best_streak",
          "deadline", "question_started", "failed", "timed_out", "message", "fastest"]

st.set_page_config(page_title="Pippop", layout="centered")
db = database.connect()
s = st.session_state


# =============================================================================
# Was bei einem Klick passiert (Callbacks). Sie laufen, BEVOR die Seite neu
# gezeichnet wird.
# =============================================================================

def pull_team():
    """Koop: den gemeinsamen Spielstand holen. False, wenn es noch keinen gibt."""
    state = rooms.load_team(db, s.room)
    if state:
        s.update(state)
    return bool(state)


def shared(action):
    """Im Koop: Stand holen, Zug ausführen, Stand speichern. Sonst nur der Zug."""
    @functools.wraps(action)
    def wrapper(*args):
        if s.get("mode") != "coop":
            return action(*args)
        with rooms.LOCK:
            pull_team()
            result = action(*args)
            rooms.save_team(db, s.room, {key: s[key] for key in SHARED})
        return result
    return wrapper


def begin_team():
    """Koop-Start: wer zuerst da ist, legt die erste Frage an."""
    with rooms.LOCK:
        if pull_team():
            s.started = True
        else:
            start_question()
            rooms.save_team(db, s.room, {key: s[key] for key in SHARED})


def stale():
    """Koop: Hat der Teampartner inzwischen schon zur nächsten Frage geschaltet?"""
    return s.mode == "coop" and s.number != s.get("shown")


def snapshot():
    return [s.number, s.guessed, s.lives, s.failed, s.message]


def change_look(part, step):
    s.look = avatar.change(s.look, part, step)


def finish_design():
    s.designed = True


def open_designer():
    s.designed = False


def my_look_and_name():
    return s.nick, s.look


def ensure_world():
    """Jeder steht in einer Welt: die aus dem Link, die bisherige oder eine neue."""
    name, look = my_look_and_name()
    if "visitor" in s and worlds.alive(db, s.visitor, name, look, s.get("place")):
        return
    code = s.get("world") or st.query_params.get("welt", "").strip().upper()
    if code and not worlds.exists(db, code):
        if "world" not in s:
            s.error = f"Die Welt {code} gibt es nicht mehr. Du bist in einer neuen."
            code = ""
        else:
            worlds.new_world(db, code)  # eigene Welt war kurz leer: wieder anlegen
    visitor = worlds.enter(db, code, name, look) if code else None
    if visitor is None:
        if code:
            s.error = f"Die Welt {code} ist voll. Du bist in einer neuen."
        code = worlds.new_world(db)
        visitor = worlds.enter(db, code, name, look)
    s.world, s.visitor = code, visitor


def join_world():
    """Mit dem Code eines Freundes in dessen Welt wechseln."""
    code = s.friend_code.strip().upper()
    if code == s.world:
        return
    if not worlds.exists(db, code):
        s.error = f"Keine Welt mit dem Code {code} gefunden."
        return
    visitor = worlds.enter(db, code, s.nick, s.look)
    if visitor is None:
        s.error = f"Die Welt {code} ist schon voll."
        return
    worlds.leave(db, s.visitor)
    s.world, s.visitor = code, visitor
    s.pop("error", None)


def invite_url():
    base = (st.context.url or PUBLIC_URL).split("?")[0].rstrip("/")
    return f"{base}/?welt={s.world}"


def enter_building(place):
    """Gebäude betreten. Wartet bei Quiznight schon jemand, ist man direkt dabei."""
    go(place)
    waiting = worlds.waiting_quiz(db, s.world) if place == "quiz" else None
    if waiting:
        enter_room(waiting[0], waiting[1])


def join_waiting():
    waiting = worlds.waiting_quiz(db, s.world)
    if waiting:
        enter_room(waiting[0], waiting[1])


def moved():
    where = world.position()
    if where:
        worlds.move(db, s.visitor, *where)


def go(place):
    """In ein Gebäude gehen. None = zurück in die Welt."""
    s.place = place
    s.pop("error", None)


def world_entered():
    target = world.entered()
    if target == "boutique":
        open_designer()
    elif target == "rename":
        change_nick()
    elif target:
        enter_building(target)


def set_nick():
    name = s.nick_input.strip()
    if not name:
        s.error = "Bitte gib einen Spitznamen ein."
        return
    s.nick = name
    s.pop("error", None)


def change_nick():
    leave()
    s.pop("nick", None)


def enter_room(code, mode):
    """In einen Raum setzen und alles für eine neue Runde zurücksetzen."""
    player_id = rooms.join_room(db, code, s.nick, s.look)
    if player_id is None:
        s.error = "Dieser Raum ist voll oder das Spiel läuft schon."
        return False
    s.pop("error", None)
    if mode != "solo":
        rooms.set_ready(db, player_id, True)  # wer eintritt, ist bereit
        if "world" in s:
            worlds.set_quiz(db, s.world, code)
    s.update(
        player_id=player_id, room=code, mode=mode, number=0, score=0, streak=0, best_streak=0,
        lives=MAX_LIVES, prev_lives=MAX_LIVES, results=[], fastest=None, started=False,
        toasts=[], message="", recorded=False, place="quiz",
    )
    return True


def play_solo():
    if enter_room(rooms.create_room(db, mode="solo"), "solo"):
        start_question()


def create_duel(mode="multi"):
    with rooms.LOCK:  # klicken beide gleichzeitig, landen sie trotzdem im selben Raum
        waiting = worlds.waiting_quiz(db, s.world)
        code = waiting[0] if waiting and waiting[1] == mode else rooms.create_room(db, mode=mode)
        enter_room(code, mode)


def join_duel():
    code = st.query_params.get("raum", "")
    s.place = "quiz"  # wer eingeladen ist, steht danach bei Quiznight
    if not rooms.room_exists(db, code):
        st.query_params.clear()
        s.error = "Diesen Raum gibt es nicht mehr. Erstelle einfach ein neues Duell."
        return
    enter_room(code, rooms.room_mode(db, code))


def ignore_invite():
    st.query_params.clear()


def rematch():
    """Neue Runde: im Duell mit derselben Person, sonst alleine."""
    mode = s.mode
    rooms.leave_room(db, s.player_id)
    if mode != "solo":
        enter_room(rooms.rematch_room(db, s.room), mode)
    else:
        play_solo()


def leave():
    """Raum verlassen und zurück ins Menü. Der Spitzname bleibt."""
    if "player_id" in s:
        rooms.leave_room(db, s.player_id)
    keep = {key: s[key] for key in ("nick", "look", "designed", "place", "world", "visitor") if key in s}
    s.clear()
    s.update(keep)
    st.query_params.clear()


def start_question():
    """Neue Frage: volles Herz, leerer Punkte-Topf, die Uhr startet."""
    s.started = True
    s.guessed = []
    s.lives = s.prev_lives = MAX_LIVES
    s.pot = 0  # Punkte dieser Frage, gibt es nur, wenn sie gelöst wird
    s.message = ""
    s.failed = False
    s.timed_out = False
    s.question_started = time.time()
    s.deadline = time.time() + SECONDS_PER_QUESTION


@shared
def next_question():
    if stale() or round_over() or not question_over():
        return
    s.number += 1
    start_question()


# --- Spiel-Zustand -----------------------------------------------------------

def current():
    """Die aktuelle Frage: (Antwort, Thema, Seltenheit, Text)."""
    return rooms.question_at(db, s.room, s.number)


def solved_count():
    return sum(s.results)


def question_over():
    return s.failed or is_won(current()[0], s.guessed)


def round_over():
    """Im Duell: sobald es einen Sieger gibt. Sonst: Ziel erreicht oder (Koop) jemand ist weg."""
    if s.mode == "coop" and len(rooms.players_in(db, s.room)) < 2:
        return True
    if s.mode == "multi" and rooms.winner(db, s.room):
        return True
    return solved_count() >= GOAL


def save():
    """Fortschritt speichern und im Duell prüfen, ob es vorbei ist."""
    if question_over() and len(s.results) == s.number:
        s.results.append(is_won(current()[0], s.guessed))
    rooms.save_progress(db, s.player_id, s.score, solved_count(), s.lives, solved_count() >= GOAL)
    if s.mode == "multi":
        rooms.settle(db, s.room, GOAL)


def finish_move(prev_lives):
    """Nach jedem Zug: gelöst (Punkte gutschreiben) oder Herz leer (0 Punkte)?"""
    s.prev_lives = prev_lives
    word, _, rarity, _ = current()
    if s.lives <= 0:
        s.failed = True
        s.streak = 0
    elif is_won(word, s.guessed):
        bonus = speed_bonus(s.deadline - time.time(), rarity)
        s.score += s.pot + bonus
        s.toasts.append(f"+{s.pot + bonus} Punkte")
        s.lives = MAX_LIVES
        took = time.time() - s.question_started
        s.fastest = took if s.fastest is None else min(s.fastest, took)
    save()


def time_is_up():
    """True, wenn nichts mehr geht: Runde vorbei oder die Zeit ist abgelaufen."""
    if round_over():
        return True
    if question_over() or time.time() < s.deadline:
        return False
    s.streak = 0
    s.failed = s.timed_out = True
    s.message = ""
    save()
    return True


def hit(points):
    s.pot += points
    s.streak += 1
    s.best_streak = max(s.best_streak, s.streak)


check_clock = shared(time_is_up)


@shared
def guess(letter):
    """Einen Buchstaben raten."""
    if stale() or time_is_up() or question_over() or letter in s.guessed:
        return
    word, _, rarity, _ = current()
    prev = s.lives
    s.guessed.append(letter)
    s.message = ""
    if letter in word:
        hit(letter_points(word, letter, s.streak, rarity))
    else:
        s.lives -= 1
        s.streak = 0
    if s.mode == "coop":
        s.message = f"{s.nick} rät {letter}: {'Treffer!' if letter in word else 'daneben.'}"
    finish_move(prev)


@shared
def solve():
    """Das ganze Wort raten."""
    answer = normalize(s.answer)
    if not answer or stale() or time_is_up() or question_over():
        return
    word, _, rarity, _ = current()
    prev = s.lives
    if answer == word:
        bonus = answer_bonus(word, s.guessed, rarity)
        s.guessed.extend(hidden_letters(word, s.guessed))
        hit(bonus)
        s.message = f"Volltreffer von {s.nick}!"
    else:
        s.lives = max(0, s.lives - WRONG_ANSWER_COST)
        s.streak = 0
        s.message = f"{answer} ist falsch."
    finish_move(prev)


def key_pressed():
    """Echte Tastatur: Buchstabe raten, Enter = nächste Frage."""
    key = components.pressed_key()
    if key == "ENTER":
        next_question()
    elif key:
        guess(key)


# =============================================================================
# Teile der Seite, die sich selbst auffrischen
# =============================================================================

@st.fragment(run_every="1s")
def timer():
    if check_clock():
        st.rerun()  # ganze Seite neu zeichnen
    seconds_left = max(0, math.ceil(s.deadline - time.time()))
    st.html(timer_html(seconds_left, round(s.deadline - s.question_started)))


@st.fragment(run_every="2s")
def race():
    """Wer ist wie weit? Merkt auch, wenn das Duell vorbei ist."""
    rooms.still_here(db, s.player_id)
    rooms.settle(db, s.room, GOAL)
    if round_over():
        st.rerun()
    racers = [
        (name, solved, lives, f"{score} P", player_id == s.player_id)
        for player_id, name, score, solved, _, lives in rooms.players_in(db, s.room)
    ]
    st.html(race_html(racers, GOAL, MAX_LIVES))


@st.fragment(run_every="1s")
def team():
    """Koop: zeigt die Züge des Teampartners, sobald sie passieren."""
    rooms.still_here(db, s.player_id)
    pull_team()
    if round_over() or snapshot() != s.seen:
        st.rerun()
    looks = rooms.looks(db, s.room)
    st.html('<div style="display:flex;justify-content:center;gap:24px">' + "".join(
        f'<div style="text-align:center;width:90px">{lobby.figure_html(looks[player_id], 56)}{escape(name)}</div>'
        for player_id, name, *_ in rooms.players_in(db, s.room)) + "</div>")
    st.html(race_html([("TEAM", solved_count(), s.lives, f"{s.score} P", True)], GOAL, MAX_LIVES))


@st.fragment(run_every="1s")
def waiting_room():
    """Die Lobby: 1/2, bis beide da sind, dann läuft der Countdown."""
    rooms.still_here(db, s.player_id)
    players = rooms.players_in(db, s.room)
    if len(players) < 2 and rooms.start_time(db, s.room):
        rooms.cancel_start(db, s.room)
    start_at = rooms.try_start(db, s.room)
    if start_at and time.time() >= start_at:
        if s.mode == "coop":
            begin_team()
        else:
            start_question()
        st.rerun()
    looks = rooms.looks(db, s.room)
    st.html(lobby.banner_html(f"SPIELER {len(players)}/2", "#2ecc71" if len(players) == 2 else "#fff"))
    st.html(lobby.slots_html([(name, True, player_id == s.player_id, looks[player_id])
                              for player_id, name, *_ in players]))
    if start_at:
        st.html(lobby.banner_html(f"Start in {max(1, math.ceil(start_at - time.time()))} ..."))
    else:
        st.caption("Warte auf die zweite Person. Sie muss in deiner Welt nur die Quiznight betreten.")


@st.fragment(run_every="3s")
def presence():
    """Lebenszeichen, solange man in einem Gebäude ist, und leere Lobbys wegräumen."""
    if "player_id" in s:
        rooms.still_here(db, s.player_id)
    ensure_world()
    worlds.cleanup(db)


@st.fragment(run_every="2s")
def waiting_hint():
    """Im Quiz-Menü: zeigt, wenn jemand aus der Welt auf dich wartet."""
    waiting = worlds.waiting_quiz(db, s.world)
    if waiting:
        title = "Koop" if waiting[1] == "coop" else "Duell"
        if st.button(f"{title}: 1/2 wartet. Mitmachen!", key="join_waiting", type="primary", width="stretch"):
            join_waiting()
            st.rerun()


def show_toasts():
    for text in s.get("toasts", []):
        st.toast(text)
    s.toasts = []


# =============================================================================
# Die Bildschirme
# =============================================================================

def name_screen():
    st.write("Willkommen! Erstelle deine Figur und entdecke die Welt von Pippop.")
    with st.form("nick_form", border=False):
        st.text_input("Dein Spitzname", key="nick_input", max_chars=15)
        st.form_submit_button("Weiter", type="primary", on_click=set_nick, width="stretch")


def design_screen():
    st.html(lobby.banner_html("DEINE FIGUR"))
    st.html(lobby.figure_html(s.look, 150))
    for part, (title, _) in avatar.PARTS.items():
        with st.container(horizontal=True, wrap=False, vertical_alignment="center", key=f"row_{part}"):
            st.button("<", key=f"prev_{part}", on_click=change_look, args=(part, -1))
            st.html(f'<div style="text-align:center;line-height:1.1">{title}<br>'
                    f'<span style="color:#ffd93b">{avatar.option_name(s.look, part)}</span></div>')
            st.button(">", key=f"next_{part}", on_click=change_look, args=(part, 1))
    st.button("Fertig", key="done", on_click=finish_design, type="primary", width="stretch")


@st.fragment(run_every="1s")
def live_world():
    """Die Welt, jede Sekunde mit den neuesten Positionen der Mitspieler."""
    ensure_world()
    worlds.cleanup(db)
    friends = [v for v in worlds.visitors(db, s.world) if v[0] != s.visitor]
    waiting = worlds.waiting_quiz(db, s.world)
    world.world(s.nick, s.look, world_entered, moved, friends, {"quiz": "1/2"} if waiting else {})
    if s.get("place") or "nick" not in s or not s.get("designed"):
        st.rerun()  # ein Gebäude wurde betreten: ganze Seite wechseln


def world_screen():
    st.html(lobby.world_style_html())
    components.kopieren(s.world, invite_url())
    live_world()
    with st.form("join_form", border=False):
        st.text_input("Code eines Freundes", key="friend_code", max_chars=4)
        st.form_submit_button("In seine Welt", on_click=join_world, width="stretch")
    if "error" in s:
        st.error(s.error)
    with st.expander("Schnellreise"):
        st.button("Quiznight", key="go_quiz", on_click=enter_building, args=("quiz",), width="stretch")
        st.button("Boutique", key="go_boutique", on_click=open_designer, width="stretch")
        st.button("Rekorde", key="go_records", on_click=go, args=("records",), width="stretch")


def records_screen():
    st.html(lobby.banner_html("REKORDE"))
    for mode, title in records.MODES.items():
        st.html(lobby.table_html(title, records.best(db, mode)))


def building_screen():
    """Gebäude, die erst in den nächsten Ausbaustufen öffnen."""
    title, text = {
        "jump": ("JUMP WORLD", "Hier entsteht ein Jump-and-Run mit Leveln, Hindernissen und Geheimnissen."),
        "prison": ("PRISON BREAK", "Hier entsteht eine Ausbruchs-Geschichte mit Rätseln und Entscheidungen."),
    }[s.place]
    st.html(lobby.banner_html(title, "#fff"))
    st.html(lobby.banner_html("BAUSTELLE"))
    st.write(text)


def menu_screen():
    st.html(lobby.banner_html("QUIZNIGHT", "#fff"))
    st.html(lobby.hello_html(s.nick, s.look))
    invite = st.query_params.get("raum")
    if invite:
        st.html(lobby.banner_html(f"Einladung: Raum {invite}", "#fff"))
        st.button("Beitreten", key="join", on_click=join_duel, type="primary", width="stretch")
        st.button("Einladung ignorieren", key="ignore", on_click=ignore_invite, width="stretch")
        return
    waiting_hint()
    st.button("Einzelspieler", key="solo", on_click=play_solo, type="primary", width="stretch")
    st.button("Mehrspieler: Duell", key="multi", on_click=create_duel, type="primary", width="stretch")
    st.button("Mehrspieler: Koop", key="coop", on_click=create_duel, args=("coop",), type="primary", width="stretch")
    st.button("Zurück in die Welt", key="back", on_click=go, args=(None,), width="stretch")


def lobby_screen():
    st.html(lobby.banner_html(f"RAUM {s.room}", "#fff"))
    if s.mode == "coop":
        st.caption("Koop: Ihr ratet zusammen am selben Wort und teilt euch Herz und Punkte.")
    waiting_room()
    st.write("Zum Einladen:")
    components.kopieren(s.world, invite_url())
    st.button("Lobby verlassen", key="leave", on_click=leave, width="stretch")


def game_screen():
    word, topic, rarity, question = current()
    st.html(lobby.game_style_html(topic))
    show_toasts()
    over = question_over()
    s.shown, s.seen = s.number, snapshot()

    if s.mode == "coop":
        team()
    elif s.mode == "multi":
        race()
    else:
        st.html(race_html([(s.nick, solved_count(), s.lives, f"{s.score} P", True)], GOAL, MAX_LIVES))

    combo = combo_multiplier(s.streak)
    st.html(
        '<div style="display:flex;gap:10px;align-items:center">'
        f"{heart_html(s.lives, s.prev_lives, MAX_LIVES, size=6)}"
        '<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px">'
        + stats_html([("Punkte", s.score), ("Im Topf", 0 if s.failed else s.pot)])
        + stats_html([("Combo", f"x{combo}" + (" FEUER" if combo >= 3 else ""))])
        + "</div></div>"
    )

    with st.container(key="card"):
        st.html(
            f'<div style="display:flex;gap:12px;align-items:center">{icon_html(topic, size=5)}'
            f'<div><div style="font-size:17px;opacity:.8">Frage {s.number + 1} · {TOPIC_NAMES[topic]} · '
            f'{RARITY_NAMES[rarity]} (x{rarity})</div><div style="font-size:19px">{question}</div></div></div>'
        )
        st.html(word_html(word, s.guessed, reveal=over))
        if not over:
            timer()

    if s.message:
        st.info(s.message)

    if over:
        if is_won(word, s.guessed):
            st.success(f"Richtig: {word}!")
        elif s.timed_out:
            st.error(f"Zeit abgelaufen: 0 Punkte. Die Antwort war {word}.")
        else:
            st.error(f"0 Punkte. Die Antwort war {word}.")
        st.button("Nächste Frage (Enter)", key="next", on_click=next_question, type="primary", width="stretch")
    else:
        with st.container(key="keys", gap="xxsmall"):
            for row in KEY_ROWS:
                with st.container(horizontal=True, wrap=False, gap="xxsmall"):
                    for letter in row:
                        st.button(letter, key=f"letter_{letter}", on_click=guess, args=(letter,),
                                  disabled=letter in s.guessed, width="stretch")
        with st.form("solve_form", clear_on_submit=True, border=False):
            st.text_input("Ganzes Wort raten", key="answer")
            st.form_submit_button(f"Lösen (falsch = −{WRONG_ANSWER_COST} Leben)", on_click=solve, width="stretch")

    components.tasten(key_pressed)
    st.button("Runde abbrechen", key="quit", on_click=leave, type="tertiary")


def figure(name, look, place, me):
    """Ein Eintrag fürs Siegerpodest."""
    rows, colors = avatar.pixels(look)
    return {"name": name, "place": place, "rows": rows, "colors": colors, "me": me}


def podium_players(won_by):
    """Wer steht wo auf dem Podest? Sieger auf Platz 1, der andere auf Platz 2."""
    players = []
    looks = rooms.looks(db, s.room)
    for player_id, name, _, _ in rooms.all_seats(db, s.room):
        place = 1 if won_by and player_id == won_by[0] else 2
        if not any(p["place"] == place for p in players):
            players.append(figure(name, looks[player_id], place, player_id == s.player_id))
    if not any(p["me"] for p in players):  # wer schon weg ist, steht trotzdem drauf
        players.append(figure(s.nick, s.look, 2, True))
    return players


def team_podium():
    """Koop: beide stehen als Team auf dem Podest (wer zusieht, auf Platz 1)."""
    looks = rooms.looks(db, s.room)
    others = [seat for seat in rooms.all_seats(db, s.room) if seat[0] != s.player_id]
    players = [figure(s.nick, s.look, 1, True)]
    players += [figure(name, looks[player_id], 2, False) for player_id, name, *_ in others[:1]]
    return players


def result_screen():
    show_toasts()
    if not s.get("recorded"):
        records.add(db, s.nick, s.mode, s.score)
        s.recorded = True
    if s.mode == "multi":
        won_by = rooms.winner(db, s.room)
        i_won = bool(won_by) and won_by[0] == s.player_id
        title = "DU HAST GEWONNEN!" if i_won else f"{won_by[1] if won_by else 'Niemand'} GEWINNT"
        components.podium(title, podium_players(won_by), confetti=i_won)
        if won_by and won_by[2] == "weg":
            st.caption("Entschieden, weil die andere Person das Spiel verlassen hat.")
    elif s.mode == "coop":
        won = solved_count() >= GOAL
        components.podium("TEAM-SIEG!" if won else "SPIEL VORBEI", team_podium(), confetti=won)
        if not won:
            st.caption("Dein Teampartner hat das Spiel verlassen.")
    else:
        components.podium("GESCHAFFT!", [figure(s.nick, s.look, 1, True)], confetti=True)

    fastest = f"{s.fastest:.1f} s" if s.fastest is not None else "–"
    st.html(stats_html([("Punkte", s.score), ("Richtig", f"{solved_count()}/{GOAL}"),
                        ("Verpasst", s.results.count(False))]))
    st.html(stats_html([("Beste Combo", s.best_streak), ("Schnellste", fastest)]))
    st.button("Revanche" if s.mode == "multi" else "Nochmal spielen", key="rematch",
              on_click=rematch, type="primary", width="stretch")
    st.button("Zum Quiz-Menü", key="leave", on_click=leave, width="stretch")


# =============================================================================
# Welcher Bildschirm ist dran?
# =============================================================================

# Ist der Raum verschwunden (z. B. nach einem Neustart des Servers), zurück ins Menü
if "player_id" in s and not rooms.room_exists(db, s.room):
    leave()

s.setdefault("look", avatar.DEFAULT)
ready_for_world = "nick" in s and s.get("designed")
if ready_for_world:
    s.setdefault("place", None)
    ensure_world()
    st.query_params["welt"] = s.world  # so findet man nach dem Neuladen zurück
in_game = "player_id" in s and s.started
if in_game and s.mode == "coop":
    pull_team()
playing = in_game and not round_over()
components.musik("spiel" if playing else "sieg" if in_game else "menu")
s.setdefault("place", None)
invited = "raum" in st.query_params
in_world = "nick" in s and s.get("designed") and "player_id" not in s and not s.place and not invited
if playing:
    game_screen()
elif in_world:
    world_screen()
else:
    if ready_for_world:
        presence()
    st.html(lobby.style_html())
    with st.container(key="lobby"):
        if not in_game:
            st.html(lobby.title_html())
        if "nick" not in s:
            name_screen()
        elif not s.get("designed"):
            design_screen()
        elif "player_id" not in s and s.place == "records" and not invited:
            records_screen()
            st.button("Zurück in die Welt", key="back", on_click=go, args=(None,), width="stretch")
        elif "player_id" not in s and s.place in ("jump", "prison") and not invited:
            building_screen()
            st.button("Zurück in die Welt", key="back", on_click=go, args=(None,), width="stretch")
        elif "player_id" not in s:
            menu_screen()
        elif not s.started:
            lobby_screen()
        else:
            result_screen()
        if "error" in s:
            st.error(s.error)
