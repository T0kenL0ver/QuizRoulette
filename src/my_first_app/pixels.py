"""Kleine Pixel-Anzeigen (HTML): Themen-Bilder, Zeitbalken, Wort-Kacheln, Rennen."""

from html import escape

# Jedes Zeichen ist ein Pixel, "." ist leer
ICONS = {
    "erde": ["...bbbb...", ".bbggbbbb.", ".bgggbbgb.", "bbggbbbggb", "bbbgbbgggb",
             "bbbbbbbggb", "bgbbbbbbbb", ".ggbbbbgb.", ".bbbbbggb.", "...bbbb..."],
    "weltraum": ["..........", "...oooo...", "..oooooo..", "..oooooo.y", "yyooooooyy",
                 "yyyyyyyyy.", "..yyyooo..", "..oooooo..", "...oooo...", ".........."],
    "chemie": ["...wwww...", "....ww....", "....ww....", "....ww....", "...w..w...",
               "..w....w..", "..wggggw..", ".wggwgggw.", ".wggggggw.", ".wwwwwwww."],
    "natur": ["......ggg.", "....ggggg.", "...gggsgg.", "..gggsggg.", "..ggsgggg.",
              ".ggsgggg..", ".gsgggg...", ".sgggg....", ".s........", "s........."],
    "kunst": ["....wwwwww", "....wwwwww", "....w....w", "....w....w", "....w....w",
              "....w....w", "..www..www", ".wwww.wwww", ".www..www.", ".........."],
    "geschichte": ["yyyyyyyyyy", ".yyyyyyyy.", "..y.y.y.y.", "..y.y.y.y.", "..y.y.y.y.",
                   "..y.y.y.y.", "..y.y.y.y.", "..y.y.y.y.", ".yyyyyyyy.", "yyyyyyyyyy"],
    "sport": ["...wwww...", ".wwwkkwww.", ".wwkkkkww.", "wwwwkkwwww", "wkwwwwwwkw",
              "wkkwwwwkkw", "wwwwkkwwww", ".wwwkkwww.", ".wwwwwwww.", "...wwww..."],
    "technik": ["....yy....", "....yy....", ".wwwwwwww.", ".wbbwwbbw.", ".wbbwwbbw.",
                ".wwwwwwww.", ".wwrrrrww.", ".wwwwwwww.", "..ww..ww..", "..ww..ww.."],
    "koerper": ["..rr..rr..", ".rrrrrrrr.", "rrrwrrrrrr", "rrwrrrrrrr", "rrrrrrrrrr",
                ".rrrrrrrr.", "..rrrrrr..", "...rrrr...", "....rr....", ".........."],
    "musik": ["....pppppp", "....pppppp", "....p....p", "....p....p", "....p....p",
              "....p....p", "..ppp..ppp", ".pppp.pppp", ".ppp..ppp.", ".........."],
    "film": ["kwkwkwkwkw", "wkwkwkwkwk", "yyyyyyyyyy", "yyyyyyyyyy", "yykkkkkkyy",
             "yyyyyyyyyy", "yykkkkyyyy", "yyyyyyyyyy", "yyyyyyyyyy", ".........."],
    "essen": [".....g....", "....gg....", "..rrnrrr..", ".rrrrrrrr.", "rrwrrrrrrr",
              "rwrrrrrrrr", "rrrrrrrrrr", ".rrrrrrrr.", ".rrrrrrrr.", "..rr..rr.."],
    "tiere": ["..oo..oo..", ".oooooooo.", "..........", "oo......oo", "oo.oooo.oo",
              "..oooooo..", ".oooooooo.", ".oooooooo.", "..oo..oo..", ".........."],
    "sprache": [".wwwwwwww.", "wwwwwwwwww", "wwbbwwbbww", "wwwwwwwwww", "wwbbbbbwww",
                "wwwwwwwwww", ".wwwwwwww.", "..www.....", "..ww......", "..w......."],
    "mythos": ["....ww....", "....ww....", "....ww....", "....ww....", "....ww....",
               "....ww....", "..yyyyyy..", "....nn....", "....nn....", "...yyyy..."],
}

COLORS = {"p": "#ff5dd0", "n": "#8a5a2b", "b": "#3d6db5", "g": "#2ecc71", "o": "#e67e22", "y": "#f1c40f", "w": "#ecf0f1",
          "s": "#1e8449", "k": "#222222", "r": "#e74c3c"}

TOPIC_NAMES = {"erde": "Erde", "weltraum": "Weltraum", "chemie": "Wissenschaft", "natur": "Natur",
               "kunst": "Kunst", "geschichte": "Geschichte", "sport": "Sport", "technik": "Technik",
               "koerper": "Körper", "musik": "Musik", "film": "Film und Serien", "essen": "Essen",
               "tiere": "Tiere", "sprache": "Sprache und Bücher", "mythos": "Mythen"}

def grid_html(rows, colors, size, label):
    """Ein beliebiges Pixel-Bild als HTML-Raster."""
    cells = "".join(
        f'<div style="background:{colors.get(char, "transparent")}"></div>' for row in rows for char in row
    )
    return (
        f'<div role="img" aria-label="{escape(label)}" style="display:grid;flex:none;'
        f'grid-template-columns:repeat({len(rows[0])},{size}px);grid-auto-rows:{size}px">{cells}</div>'
    )


def icon_html(name, size=9):
    """Das Pixel-Bild eines Themas."""
    return grid_html(ICONS[name], COLORS, size, f"Thema: {TOPIC_NAMES[name]}")


def timer_html(seconds_left, total):
    """Zeitbalken aus 30 Pixel-Blöcken. Wird zum Ende hin gelb und dann rot."""
    blocks = 30
    filled = min(blocks, -(-blocks * seconds_left // max(total, 1)))  # aufrunden
    color = "#2ecc71" if seconds_left > 20 else "#f1c40f" if seconds_left > 10 else "#e74c3c"
    blink = "animation:blink .5s steps(1) infinite;" if seconds_left <= 10 else ""
    cells = "".join(
        f'<div style="flex:1;height:12px;background:{color if i < filled else "#3a3a5a"}"></div>'
        for i in range(blocks)
    )
    return (
        "<style>@keyframes blink{50%{opacity:.35}}</style>"
        f'<div style="display:flex;justify-content:space-between;font-weight:bold;font-size:15px;{blink}color:{color}">'
        f"<span>ZEIT</span><span>{seconds_left} s</span></div>"
        f'<div style="display:flex;gap:2px;margin-top:3px">{cells}</div>'
    )


def word_html(word, guessed, reveal=False):
    """Eine Kachel pro Buchstabe. Passt auch auf schmale Handys."""
    tiles = ""
    for letter in word:
        found = letter in guessed
        shown = letter if found or reveal else "&nbsp;"
        color = "#2ecc71" if found else "#e74c3c" if reveal else "#fff"
        tiles += (
            f'<div style="width:min(32px,6.2vw);height:40px;border-bottom:5px solid {color};color:{color};'
            f'font-weight:bold;font-size:min(28px,5.6vw);line-height:36px;text-align:center">{shown}</div>'
        )
    label = " ".join(letter if letter in guessed or reveal else "_" for letter in word)
    return (
        f'<div role="img" aria-label="{label}" style="display:flex;flex-wrap:wrap;gap:4px;'
        f'justify-content:center;margin:6px 0">{tiles}</div>'
    )


def stats_html(items):
    """Mehrere Werte nebeneinander, auch auf dem Handy: [(Name, Wert), ...]."""
    boxes = "".join(
        f'<div style="flex:1;min-width:0;border:3px solid #fff;background:rgba(0,0,0,.25);padding:4px 2px;'
        f'text-align:center;">'
        f'<div style="font-size:15px;opacity:.75;overflow:hidden;white-space:nowrap">{escape(str(name))}</div>'
        f'<div style="font-size:24px;font-weight:bold;white-space:nowrap">{escape(str(value))}</div></div>'
        for name, value in items
    )
    return f'<div style="display:flex;gap:6px">{boxes}</div>'


def lives_html(lives, max_lives, size=6):
    """Kleine Lebens-Blöcke, z. B. für den Gegner."""
    return "".join(
        f'<span style="display:inline-block;width:{size}px;height:{size}px;margin-right:1px;'
        f'background:{"#e74c3c" if i < lives else "#444"}"></span>'
        for i in range(max_lives)
    )


def race_html(racers, goal, max_lives):
    """Das Wettrennen: pro Spieler eine Leiste.

    racers: [(Name, richtige, Leben, Status, bist du es?), ...]
    """
    lanes = ""
    for number, (name, solved, lives, status, is_me) in enumerate(racers):
        color = ["#e74c3c", "#3d9be8"][number % 2]
        blocks = "".join(
            f'<div style="flex:1;height:14px;background:{color if i < solved else "#3a3a5a"}"></div>'
            for i in range(goal)
        )
        lanes += (
            f'<div style="display:flex;align-items:center;gap:8px;font-size:17px;margin:4px 0">'
            f'<div style="width:84px;overflow:hidden;white-space:nowrap;font-weight:{"bold" if is_me else "normal"}">'
            f'{escape(name)}<br>{lives_html(lives, max_lives, 5)}</div>'
            f'<div style="flex:1;display:flex;gap:3px">{blocks}'
            f'<div style="width:14px;height:14px;background:#ffd93b"></div></div>'
            f'<div style="width:54px;text-align:right">{escape(status)}</div></div>'
        )
    return f'<div aria-label="Rennen bis {goal} richtige">{lanes}</div>'
