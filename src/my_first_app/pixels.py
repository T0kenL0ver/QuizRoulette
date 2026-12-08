"""Kleine Pixel-Bilder für die Themen und der Zeitbalken (HTML)."""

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
