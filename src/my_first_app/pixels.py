"""Kleine Pixel-Anzeigen (HTML): Bilder, Zeitbalken, Wort-Kacheln, Punktestand."""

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
}

COLORS = {"b": "#3d6db5", "g": "#2ecc71", "o": "#e67e22", "y": "#f1c40f", "w": "#ecf0f1", "s": "#1e8449"}


def icon_html(name, size=9):
    """Ein Pixel-Bild als HTML-Raster."""
    cells = "".join(
        f'<div style="background:{COLORS.get(char, "transparent")}"></div>'
        for row in ICONS[name]
        for char in row
    )
    return (
        f'<div role="img" aria-label="Pixel-Bild: {name}" style="display:grid;'
        f'grid-template-columns:repeat(10,{size}px);grid-auto-rows:{size}px">{cells}</div>'
    )


def timer_html(seconds_left, total):
    """Zeitbalken aus 30 Pixel-Blöcken. Wird zum Ende hin rot."""
    blocks = 30
    filled = -(-blocks * seconds_left // total)  # aufrunden
    color = "#2ecc71" if seconds_left > total / 2 else "#f1c40f" if seconds_left > 10 else "#e74c3c"
    cells = "".join(
        f'<div style="flex:1;height:14px;background:{color if i < filled else "#444"}"></div>'
        for i in range(blocks)
    )
    return (
        f'<div style="font-family:monospace">ZEIT: {seconds_left} s</div>'
        f'<div style="display:flex;gap:3px">{cells}</div>'
    )


def word_html(word, guessed, reveal=False):
    """Eine Kachel pro Buchstabe. Passt auch auf schmale Handys."""
    tiles = ""
    for letter in word:
        found = letter in guessed
        shown = letter if found or reveal else "&nbsp;"
        color = "#2ecc71" if found else "#e74c3c" if reveal else "#fff"
        tiles += (
            f'<div style="width:min(34px,6vw);height:42px;border-bottom:5px solid {color};color:{color};'
            f'font:bold min(28px,5.5vw)/38px monospace;text-align:center">{shown}</div>'
        )
    label = " ".join(letter if letter in guessed or reveal else "_" for letter in word)
    return f'<div role="img" aria-label="{label}" style="display:flex;flex-wrap:wrap;gap:4px;justify-content:center">{tiles}</div>'


def stats_html(items):
    """Mehrere Werte nebeneinander, auch auf dem Handy: [(Name, Wert), ...]."""
    boxes = "".join(
        f'<div style="flex:1;min-width:0;border:3px solid #fff;padding:4px;text-align:center;font-family:monospace">'
        f'<div style="font-size:11px;opacity:.75;overflow:hidden;white-space:nowrap">{escape(str(name))}</div>'
        f'<div style="font-size:20px;font-weight:bold">{escape(str(value))}</div></div>'
        for name, value in items
    )
    return f'<div style="display:flex;gap:8px">{boxes}</div>'


def race_html(racers, goal):
    """Das Wettrennen: pro Spieler eine Leiste. racers: [(Name, richtige, Status), ...]"""
    lanes = ""
    for number, (name, solved, status) in enumerate(racers):
        color = ["#e74c3c", "#3d9be8"][number % 2]
        blocks = "".join(
            f'<div style="flex:1;height:12px;background:{color if i < solved else "#3a3a5a"}"></div>' for i in range(goal)
        )
        lanes += (
            f'<div style="display:flex;align-items:center;gap:8px;font:13px monospace;margin:3px 0">'
            f'<div style="width:90px;overflow:hidden;white-space:nowrap">{escape(name)}</div>'
            f'<div style="flex:1;display:flex;gap:3px">{blocks}</div>'
            f'<div style="width:64px;text-align:right">{escape(status)}</div></div>'
        )
    return lanes
