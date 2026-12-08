"""Herzschlag-Quiz: das Hauptprogramm. Starten mit: uv run streamlit run main.py

Ablauf: Spitzname → Menü → (Lobby) → Spiel → Ergebnis mit Siegerpodest.
"""

import math
import random
import time
from datetime import date

import streamlit as st

from my_first_app import components, database, lobby, profiles, rooms
from my_first_app.hangman import (
    EXTRA_SECONDS,
    GOAL,
    JOKERS,
    MAX_LIVES,
    RARITY_NAMES,
    SECONDS_PER_QUESTION,
    TIMEOUT_COST,
    WRONG_ANSWER_COST,
    answer_bonus,
    coins_for,
    combo_multiplier,
    hidden_letters,
    is_won,
    letter_points,
    normalize,
    speed_bonus,
)
from my_first_app.heart import heart_html
from my_first_app.pixels import TOPIC_NAMES, icon_html, medal_html, race_html, stats_html, timer_html, word_html

# Hier läuft das Spiel im Internet (wichtig für den Einladungs-Link)
PUBLIC_URL = "https://quizroulette-2nasv6q8yh5tubqrvfevu6.streamlit.app"
KEY_ROWS = ["QWERTZUIOP", "ASDFGHJKL", "YXCVBNM"]  # deutsche Tastatur

st.set_page_config(page_title="Herzschlag-Quiz", layout="centered")
db = database.connect()
s = st.session_state


# =============================================================================
# Was bei einem Klick passiert (Callbacks). Sie laufen, BEVOR die Seite neu
# gezeichnet wird.
# =============================================================================

def set_nick():
    name = s.nick_input.strip()
    if not name:
        s.error = "Bitte gib einen Spitznamen ein."
        return
    s.nick = name
    s.pop("error", None)
    profiles.load(db, name)  # legt das Profil beim ersten Mal an


def change_nick():
    leave()
    s.pop("nick", None)


def enter_room(code, mode):
    """In einen Raum setzen und alles für eine neue Runde zurücksetzen."""
    player_id = rooms.join_room(db, code, s.nick)
    if player_id is None:
        s.error = "Dieser Raum ist voll oder das Spiel läuft schon."
        return False
    s.pop("error", None)
    s.update(
        player_id=player_id, room=code, mode=mode, number=0, score=0, streak=0, best_streak=0,
        lives=MAX_LIVES, prev_lives=MAX_LIVES, lowest_lives=MAX_LIVES, results=[], mistakes=0,
        fastest=None, rare_solved=0, coins_earned=0, shield=False, started=False, rewarded=False,
        toasts=[], message="",
    )
    return True


def play_solo():
    if enter_room(rooms.create_room(db), "solo"):
        start_question()


def play_daily():
    # Das Datum als Startwert: alle bekommen heute dieselben Fragen
    if enter_room(rooms.create_room(db, seed=date.today().isoformat()), "daily"):
        start_question()


def create_duel():
    code = rooms.create_room(db)
    if enter_room(code, "multi"):
        st.query_params["raum"] = code


def join_duel():
    code = st.query_params.get("raum", "")
    if not rooms.room_exists(db, code):
        st.query_params.clear()
        s.error = "Diesen Raum gibt es nicht mehr. Erstelle einfach ein neues Duell."
        return
    enter_room(code, "multi")


def ignore_invite():
    st.query_params.clear()


def rematch():
    """Neue Runde: im Duell mit derselben Person, sonst alleine."""
    mode = s.mode
    rooms.leave_room(db, s.player_id)
    if mode == "multi":
        code = rooms.rematch_room(db, s.room)
        if enter_room(code, "multi"):
            st.query_params["raum"] = code
    elif mode == "daily":
        play_daily()
    else:
        play_solo()


def leave():
    """Raum verlassen und zurück ins Menü. Der Spitzname bleibt."""
    if "player_id" in s:
        rooms.leave_room(db, s.player_id)
    nick = s.get("nick")
    s.clear()
    if nick:
        s.nick = nick
    st.query_params.clear()


def toggle_ready():
    rooms.set_ready(db, s.player_id, s.player_id not in rooms.ready_players(db))


def start_question():
    """Buchstaben leeren und die Uhr starten."""
    s.started = True
    s.guessed = []
    s.prev_lives = s.lives
    s.message = ""
    s.timed_out = False
    s.question_started = time.time()
    s.deadline = time.time() + SECONDS_PER_QUESTION


def next_question():
    if round_over() or not question_over():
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
    return s.lives <= 0 or s.timed_out or is_won(current()[0], s.guessed)


def round_over():
    """Im Duell: sobald es einen Sieger gibt. Alleine: Ziel erreicht oder K.O."""
    if s.mode == "multi" and rooms.winner(db, s.room):
        return True
    return s.lives <= 0 or solved_count() >= GOAL


def save():
    """Fortschritt speichern und im Duell prüfen, ob es vorbei ist."""
    if question_over() and len(s.results) == s.number:
        word, _, rarity, _ = current()
        solved = is_won(word, s.guessed)
        s.results.append(solved)
        if solved:
            took = time.time() - s.question_started
            s.fastest = took if s.fastest is None else min(s.fastest, took)
            s.rare_solved += rarity == 3
            coins = coins_for(rarity)
            s.coins_earned += coins
            profiles.add_coins(db, s.nick, coins)
            s.toasts.append(f"+{coins} Münzen")
    done = solved_count() >= GOAL or s.lives <= 0
    rooms.save_progress(db, s.player_id, s.score, solved_count(), s.lives, done)
    if s.mode == "multi":
        rooms.settle(db, s.room, GOAL)


def finish_move(prev_lives):
    """Nach jedem Zug: Gelöst? Dann Tempo-Bonus und das Herz ist wieder voll."""
    s.prev_lives = prev_lives
    if s.lives > 0:
        s.lowest_lives = min(s.lowest_lives, s.lives)
    word, _, rarity, _ = current()
    if s.lives > 0 and is_won(word, s.guessed):
        bonus = speed_bonus(s.deadline - time.time(), rarity)
        s.score += bonus
        s.toasts.append(f"Tempo-Bonus +{bonus}")
        s.lives = MAX_LIVES
    save()


def time_is_up():
    """True, wenn nichts mehr geht: Runde vorbei oder die Zeit ist abgelaufen."""
    if round_over():
        return True
    if question_over() or time.time() < s.deadline:
        return False
    s.prev_lives = s.lives
    s.lives = max(0, s.lives - TIMEOUT_COST)
    if s.lives > 0:
        s.lowest_lives = min(s.lowest_lives, s.lives)
    s.streak = 0
    s.mistakes += 1
    s.timed_out = True
    s.message = ""
    save()
    return True


def hit(points):
    s.score += points
    s.streak += 1
    s.best_streak = max(s.best_streak, s.streak)


def guess(letter):
    """Einen Buchstaben raten."""
    if time_is_up() or question_over() or letter in s.guessed:
        return
    word, _, rarity, _ = current()
    prev = s.lives
    s.guessed.append(letter)
    s.message = ""
    if letter in word:
        hit(letter_points(word, letter, s.streak, rarity))
    elif s.shield:
        s.shield = False
        s.message = "Das Schild hat den Fehler abgefangen."
    else:
        s.lives -= 1
        s.streak = 0
        s.mistakes += 1
    finish_move(prev)


def solve():
    """Das ganze Wort raten."""
    answer = normalize(s.answer)
    if not answer or time_is_up() or question_over():
        return
    word, _, rarity, _ = current()
    prev = s.lives
    if answer == word:
        bonus = answer_bonus(word, s.guessed, rarity)
        s.guessed.extend(hidden_letters(word, s.guessed))
        hit(bonus)
        s.message = f"Volltreffer! +{bonus} Bonus-Punkte."
    else:
        s.lives = max(0, s.lives - WRONG_ANSWER_COST)
        s.streak = 0
        s.mistakes += 1
        s.message = f"{answer} ist falsch. Das kostet {WRONG_ANSWER_COST} Leben."
    finish_move(prev)


def use_joker(kind):
    """Joker gegen Münzen einsetzen."""
    if time_is_up() or question_over():
        return
    name, _, cost = JOKERS[kind]
    if kind == "shield" and s.shield:
        return
    if not profiles.spend(db, s.nick, cost):
        s.message = "Nicht genug Münzen. Löse Fragen, um mehr zu verdienen."
        return
    s.toasts.append(f"{name} eingesetzt (−{cost} Münzen)")
    if kind == "xray":
        s.guessed.append(random.choice(hidden_letters(current()[0], s.guessed)))
        finish_move(s.lives)
    elif kind == "time":
        s.deadline += EXTRA_SECONDS
    else:
        s.shield = True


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
    if time_is_up():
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
        (name, solved, lives, "K.O." if done and solved < GOAL else f"{score} P", player_id == s.player_id)
        for player_id, name, score, solved, done, lives in rooms.players_in(db, s.room)
    ]
    st.html(race_html(racers, GOAL, MAX_LIVES))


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
    st.html(lobby.slots_html([
        (name, player_id in ready, player_id == s.player_id,
         profiles.level_info(profiles.load(db, name)["xp"])[0])
        for player_id, name, *_ in players
    ]))
    if start_at:
        st.html(lobby.banner_html(f"Start in {max(1, math.ceil(start_at - time.time()))} ..."))
        return
    if len(players) < 2:
        st.caption("Warte auf die zweite Person ...")
    i_am_ready = s.player_id in ready
    st.button(
        "Doch nicht bereit" if i_am_ready else "Ich bin bereit!",
        key="ready", on_click=toggle_ready, type="secondary" if i_am_ready else "primary", width="stretch",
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


def show_toasts():
    for text in s.get("toasts", []):
        st.toast(text)
    s.toasts = []


# =============================================================================
# Die Bildschirme
# =============================================================================

def name_screen():
    st.write(f"Das Pixel-Quiz-Duell: Wer zuerst {GOAL} Begriffe errät, gewinnt.")
    with st.form("nick_form", border=False):
        st.text_input("Dein Spitzname", key="nick_input", max_chars=15)
        st.form_submit_button("Weiter", type="primary", on_click=set_nick, width="stretch")


def menu_screen():
    profile = profiles.load(db, s.nick)
    level, xp, needed = profiles.level_info(profile["xp"])
    st.html(lobby.profile_html(s.nick, level, profiles.rank_name(level), xp, needed,
                               profile["coins"], profile["wins"], profile["games"]))

    invite = st.query_params.get("raum")
    if invite:
        st.html(lobby.banner_html(f"Einladung: Raum {invite}", "#fff"))
        st.button("Beitreten", key="join", on_click=join_duel, type="primary", width="stretch")
        st.button("Einladung ignorieren", key="ignore", on_click=ignore_invite, width="stretch")
        return

    st.button("Duell erstellen (zu zweit)", key="multi", on_click=create_duel, type="primary", width="stretch")
    st.button("Einzelspieler", key="solo", on_click=play_solo, width="stretch")
    today = profiles.daily_score(db, s.nick, date.today().isoformat())
    label = f"Tagesquiz (heute: {today} Punkte)" if today is not None else "Tagesquiz: +100 XP Bonus"
    st.button(label, key="daily", on_click=play_daily, width="stretch",
              help=f"Jeden Tag neue Fragen, für alle gleich. Deine Serie: {profile['daily_streak']} Tage.")

    unlocked = profiles.unlocked(db, s.nick)
    with st.expander(f"Erfolge ({len(unlocked)}/{len(profiles.ACHIEVEMENTS)})"):
        st.html(lobby.achievements_html(profiles.ACHIEVEMENTS, unlocked, medal_html))
    with st.expander("So geht's"):
        st.markdown(
            "- Rate den Begriff Buchstabe für Buchstabe. Seltene Buchstaben (Q, X, Z ...) bringen mehr.\n"
            "- Treffer hintereinander geben eine **Combo** bis x5. Schnell lösen gibt einen **Tempo-Bonus**.\n"
            f"- Falscher Buchstabe −1 Leben, falsches Wort −{WRONG_ANSWER_COST}, Zeit um −{TIMEOUT_COST}.\n"
            "- Jede richtige Antwort füllt dein Herz wieder auf und gibt **Münzen**.\n"
            "- Münzen kaufen **Joker**: Röntgen, Zeit+ und Schild.\n"
            "- Im Duell gewinnt, wer zuerst 5 richtig hat oder als Letzter noch Leben hat.\n"
            "- Am Computer kannst du einfach tippen. Enter geht zur nächsten Frage."
        )
    st.button(f"Nicht {s.nick}? Namen ändern", key="rename", on_click=change_nick, type="tertiary")


def lobby_screen():
    st.html(lobby.banner_html(f"RAUM {s.room}", "#fff"))
    waiting_room()
    invite_link()
    st.button("Lobby verlassen", key="leave", on_click=leave, width="stretch")


def game_screen():
    st.html(lobby.game_style_html())
    show_toasts()
    word, topic, rarity, question = current()
    over = question_over()
    profile = profiles.load(db, s.nick)

    if s.mode == "multi":
        race()
    else:
        st.html(race_html([(s.nick, solved_count(), s.lives, f"{s.score} P", True)], GOAL, MAX_LIVES))

    combo = combo_multiplier(s.streak)
    st.html(
        '<div style="display:flex;gap:10px;align-items:center">'
        f"{heart_html(s.lives, s.prev_lives, MAX_LIVES, size=6)}"
        '<div style="flex:1;min-width:0;display:flex;flex-direction:column;gap:6px">'
        + stats_html([("Punkte", s.score), ("Münzen", profile["coins"])])
        + stats_html([("Combo", f"x{combo}" + (" FEUER" if combo >= 3 else "")),
                      ("Schild", "AN" if s.shield else "aus")])
        + "</div></div>"
    )

    with st.container(key="card"):
        st.html(
            f'<div style="display:flex;gap:12px;align-items:center">{icon_html(topic, size=5)}'
            f'<div><div style="font:12px monospace;opacity:.75">Frage {s.number + 1} · {TOPIC_NAMES[topic]} · '
            f"{RARITY_NAMES[rarity]} (x{rarity})</div><b>{question}</b></div></div>"
        )
        st.html(word_html(word, s.guessed, reveal=over))
        if not over:
            timer()

    if s.message:
        st.info(s.message)

    if over:
        if is_won(word, s.guessed):
            st.success(f"Richtig: {word}! Dein Herz ist wieder voll.")
        elif s.timed_out:
            st.error(f"Zeit abgelaufen. Die Antwort war {word}.")
        else:
            st.error(f"Die Antwort war {word}.")
        st.button("Nächste Frage (Enter)", key="next", on_click=next_question, type="primary", width="stretch")
    else:
        with st.container(key="keys", gap="xxsmall"):
            for row in KEY_ROWS:
                with st.container(horizontal=True, wrap=False, gap="xxsmall"):
                    for letter in row:
                        st.button(letter, key=f"letter_{letter}", on_click=guess, args=(letter,),
                                  disabled=letter in s.guessed, width="stretch")
        with st.container(key="jokers", horizontal=True, wrap=False, gap="xsmall"):
            for kind, (name, text, cost) in JOKERS.items():
                st.button(f"{name} {cost}", key=f"joker_{kind}", on_click=use_joker, args=(kind,),
                          help=f"{text} (kostet {cost} Münzen)", width="stretch",
                          disabled=profile["coins"] < cost or (kind == "shield" and s.shield))
        with st.form("solve_form", clear_on_submit=True, border=False):
            st.text_input("Ganzes Wort raten", key="answer")
            st.form_submit_button(f"Lösen (falsch = −{WRONG_ANSWER_COST} Leben)", on_click=solve, width="stretch")

    components.tasten(key_pressed)
    st.button("Runde abbrechen", key="quit", on_click=leave, type="tertiary")


def reward():
    """Ergebnis einmal ins Profil eintragen."""
    won_by = rooms.winner(db, s.room) if s.mode == "multi" else None
    won = (won_by[0] == s.player_id) if won_by else (s.mode != "multi" and solved_count() >= GOAL)
    return profiles.record_game(db, s.nick, {
        "mode": s.mode, "won": won, "reason": won_by[2] if won_by else "",
        "solved": solved_count(), "mistakes": s.mistakes, "best_combo": s.best_streak,
        "fastest": s.fastest, "rare_solved": s.rare_solved, "score": s.score, "lowest_lives": s.lowest_lives,
    })


def podium_players(won_by):
    """Wer steht wo auf dem Podest? Sieger auf Platz 1, der andere auf Platz 2."""
    players = []
    for player_id, name, _, _ in rooms.all_seats(db, s.room):
        place = 1 if won_by and player_id == won_by[0] else 2
        if not any(p["place"] == place for p in players):
            players.append({"name": name, "place": place, "shirt": lobby.SHIRTS[place - 1],
                            "me": player_id == s.player_id})
    if not any(p["me"] for p in players):  # wer schon weg ist, steht trotzdem drauf
        players.append({"name": s.nick, "place": 2, "shirt": lobby.SHIRTS[1], "me": True})
    return players


def result_screen():
    show_toasts()
    if not s.rewarded:
        s.summary = reward()
        s.rewarded = True
    summary = s.summary

    if s.mode == "multi":
        won_by = rooms.winner(db, s.room)
        i_won = bool(won_by) and won_by[0] == s.player_id
        title = "DU HAST GEWONNEN!" if i_won else f"{won_by[1] if won_by else 'Niemand'} GEWINNT"
        components.podium(title, podium_players(won_by), confetti=i_won)
        reason = won_by[2] if won_by else ""
        if reason == "ko":
            st.caption("Entschieden durch K.O.: Nur noch eine Person hatte Leben.")
        elif reason == "weg":
            st.caption("Entschieden, weil die andere Person das Spiel verlassen hat.")
    elif solved_count() >= GOAL:
        components.podium("GESCHAFFT!", [{"name": s.nick, "place": 1, "shirt": lobby.SHIRTS[0], "me": True}],
                          confetti=True)
    else:
        st.html(lobby.banner_html("K.O.", "#e74c3c"))
        st.html(heart_html(0, 0, MAX_LIVES, size=7))

    fastest = f"{s.fastest:.1f} s" if s.fastest is not None else "–"
    st.html(stats_html([("Richtig", f"{solved_count()}/{GOAL}"), ("Fehler", s.mistakes),
                        ("Beste Combo", s.best_streak), ("Schnellste", fastest)]))
    st.html(stats_html([("Punkte", s.score), ("XP", f"+{summary['xp']}"),
                        ("Münzen", f"+{s.coins_earned + summary['coins']}")]))

    profile = summary["profile"]
    level, xp, needed = profiles.level_info(profile["xp"])
    if summary["level_after"] > summary["level_before"]:
        st.html(lobby.banner_html(f"LEVEL UP! Level {level}", "#2ecc71"))
    st.html(lobby.profile_html(s.nick, level, profiles.rank_name(level), xp, needed,
                               profile["coins"], profile["wins"], profile["games"]))
    if s.mode == "daily":
        st.caption(f"Tagesquiz-Serie: {profile['daily_streak']} Tage"
                   + (" (+100 XP Tagesbonus)" if summary["first_daily"] else " (heute schon gezählt)"))

    titles = {key: (title, text) for key, title, text in profiles.ACHIEVEMENTS}
    for key in summary["new"]:
        title, text = titles[key]
        st.html(
            '<div style="display:flex;gap:10px;align-items:center;border:3px solid #ffd93b;padding:8px;'
            f'font-family:monospace">{medal_html(title, True, 5)}<div><b>NEUER ERFOLG: {title}</b><br>'
            f'<span style="font-size:12px">{text}</span></div></div>'
        )

    st.button("Revanche" if s.mode == "multi" else "Nochmal spielen", key="rematch",
              on_click=rematch, type="primary", width="stretch")
    st.button("Hauptmenü", key="leave", on_click=leave, width="stretch")


# =============================================================================
# Welcher Bildschirm ist dran?
# =============================================================================

# Ist der Raum verschwunden (z. B. nach einem Neustart des Servers), zurück ins Menü
if "player_id" in s and not rooms.room_exists(db, s.room):
    leave()

in_game = "player_id" in s and s.started
if in_game and not round_over():
    game_screen()
else:
    st.html(lobby.style_html())
    with st.container(key="lobby"):
        if not in_game:
            st.html(lobby.title_html())
        if "nick" not in s:
            name_screen()
        elif "player_id" not in s:
            menu_screen()
        elif not s.started:
            lobby_screen()
        else:
            result_screen()
        if "error" in s:
            st.error(s.error)
