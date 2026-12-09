"""Das Aussehen: bewegte Pixel-Hintergründe, Titel und Spieler-Plätze.

Alles ist selbst aus kleinen Rechtecken gezeichnet, es gibt keine Bilddateien.
"""

from html import escape
from urllib.parse import quote

from my_first_app import avatar


def rect(x, y, width, height, color):
    return f"<rect x='{x}' y='{y}' width='{width}' height='{height}' fill='{color}'/>"


def svg_url(width, height, parts, fit="xMidYMax slice"):
    """Macht aus Rechtecken ein Bild, das man als CSS-Hintergrund benutzen kann."""
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' "
        f"preserveAspectRatio='{fit}' shape-rendering='crispEdges'>{''.join(parts)}</svg>"
    )
    return "data:image/svg+xml," + quote(svg)


def blink(x, y, size, color, seconds, delay=0):
    """Ein Pixel, das an- und ausgeht (Sterne, Lichter)."""
    return (f"<rect x='{x}' y='{y}' width='{size}' height='{size}' fill='{color}'>"
            f"<animate attributeName='opacity' values='1;.1;1' dur='{seconds}s' begin='-{delay}s' "
            f"repeatCount='indefinite'/></rect>")


def drift(parts, seconds, start, end):
    """Lässt eine Gruppe von Rechtecken von links nach rechts wandern."""
    return (f"<g>{''.join(parts)}<animateTransform attributeName='transform' type='translate' "
            f"from='{start} 0' to='{end} 0' dur='{seconds}s' repeatCount='indefinite'/></g>")


def firework(x, y, color, delay):
    """Eine Rakete, die in acht Richtungen platzt."""
    sparks = ""
    for dx, dy in [(0, -9), (6, -6), (9, 0), (6, 6), (0, 9), (-6, 6), (-9, 0), (-6, -6)]:
        sparks += (
            f"<rect x='{x}' y='{y}' width='1.5' height='1.5' fill='{color}' opacity='0'>"
            f"<animateTransform attributeName='transform' type='translate' values='0 0;{dx} {dy};{dx} {dy + 3}' "
            f"keyTimes='0;.4;1' dur='3.6s' begin='{delay}s' repeatCount='indefinite'/>"
            f"<animate attributeName='opacity' values='1;1;0;0' keyTimes='0;.25;.45;1' dur='3.6s' "
            f"begin='{delay}s' repeatCount='indefinite'/></rect>"
        )
    return sparks


def stars(count, width, height):
    """Funkelnde Sterne, immer an denselben Stellen."""
    return [blink((i * 47 + 13) % width, (i * 29 + 5) % height, 1 if i % 5 else 1.6,
                  "#fff" if i % 3 else "#ffe9a8", 1.5 + i % 4 * 0.6, i % 7 * 0.4) for i in range(count)]


def paris_url():
    """160 x 100 Pixel: Paris bei Sonnenuntergang, mit Sternen, Feuerwerk und Boot."""
    parts = []
    sky = ["#12083a", "#241052", "#43186b", "#6d2177", "#a52f74", "#d94a64", "#f47a4f", "#ffb04a"]
    for i, color in enumerate(sky):
        parts.append(rect(0, i * 10.5, 160, 11, color))
    parts += stars(45, 160, 40)
    # Große Sonne mit Streifen
    for y, half in enumerate([6, 10, 13, 15, 17, 18, 19, 20, 20, 20]):
        parts.append(rect(80 - half, 48 + y * 3, half * 2, 2 if y > 4 else 3, "#ffd93b" if y < 5 else "#ff9a3c"))
    parts += [firework(30, 22, "#ff5fa2", 0), firework(128, 16, "#5ff2ff", 1.2), firework(110, 40, "#ffe45f", 2.4)]
    # Wolken ziehen vorbei
    for y, seconds, x in [(14, 60, 0), (30, 90, 60), (44, 75, 110)]:
        cloud = [rect(x, y + 3, 24, 3, "#b8508a"), rect(x + 5, y, 10, 3, "#d9709a")]
        parts.append(drift(cloud, seconds, -x - 30, 190 - x))
    # Häuser als Silhouetten mit leuchtenden Fenstern
    for number, (x, height) in enumerate([(0, 24), (17, 18), (34, 27), (112, 21), (129, 29), (146, 19)]):
        top = 82 - height
        parts += [rect(x, top, 16, height, "#1c1236"), rect(x + 1, top - 4, 14, 4, "#2d1b4e")]
        for row, wy in enumerate(range(top + 3, 80, 6)):
            for column, wx in enumerate(range(x + 2, x + 14, 4)):
                if (number + row + column) % 5 == 0:
                    parts.append(blink(wx, wy, 2, "#ffd93b", 4, row + column))
                else:
                    parts.append(rect(wx, wy, 2, 3, "#ffb347" if (row * 3 + column + number) % 3 else "#3a2a5e"))
    # Eiffelturm
    iron = "#170d2b"
    parts += [rect(79, 14, 2, 8, iron), rect(78, 22, 4, 12, iron), rect(76, 34, 8, 3, iron)]
    for step in range(15):  # oberer Teil wird nach unten breiter
        y = 37 + step
        parts += [rect(76 - step // 3, y, 3, 1, iron), rect(81 + step // 3, y, 3, 1, iron)]
        if step % 4 == 0:
            parts.append(rect(78 - step // 3, y, 4 + 2 * (step // 3), 1, iron))
    parts.append(rect(68, 52, 24, 4, iron))
    for step in range(26):  # die vier Füße spreizen sich
        y = 56 + step
        parts += [rect(70 - step // 2, y, 5, 1, iron), rect(85 + step // 2, y, 5, 1, iron)]
    parts += [rect(66, 66, 28, 3, iron), blink(79, 11, 2, "#ff3b3b", 1)]
    for i, (x, y) in enumerate([(79, 24), (77, 35), (83, 42), (72, 53), (86, 53), (68, 67), (91, 67), (64, 76), (95, 76)]):
        parts.append(blink(x, y, 1.4, "#fff6b0", 1.2, i * 0.3))
    # Ufer, Seine mit Spiegelungen und ein Boot
    parts += [rect(0, 82, 160, 6, "#140b28"), rect(0, 88, 160, 12, "#1b2a6b")]
    for i in range(22):
        parts.append(blink(58 + (i * 17) % 44, 89 + (i * 5) % 10, 1.5, "#ffb04a", 1.4, i * 0.2))
    boat = [rect(0, 93, 18, 3, "#0b0618"), rect(4, 90, 9, 3, "#e74c3c"), rect(6, 91, 2, 1, "#ffd93b")]
    parts.append(drift(boat, 26, -20, 170))
    return svg_url(160, 100, parts)


def space_url(accent):
    """Der Hintergrund beim Spielen: Weltall, Sternschnuppe und eine Neon-Stadt."""
    parts = []
    for i, color in enumerate(["#05031a", "#0a0626", "#100a33", "#170e40", "#22124d"]):
        parts.append(rect(0, i * 40, 100, 41, color))
    parts += stars(60, 100, 170)
    comet = [rect(0, 30, 6, 1, "#8ad8ff"), rect(6, 30, 2, 1.4, "#fff")]
    parts.append(drift(comet, 7, -40, 240))
    for i in range(10):
        x, height = i * 10, 12 + (i * 7) % 19
        parts += [rect(x, 200 - height, 9, height, "#0b0620"), rect(x, 200 - height, 9, 0.8, accent)]
        for row in range(3, height - 2, 4):
            parts.append(blink(x + 2 + (i + row) % 4, 200 - height + row, 1.2, accent, 3, i + row * 0.3))
    return svg_url(100, 200, parts)


# Pixel-Schrift: 3 breit, 5 hoch
LETTERS = {
    "P": "111101111100100", "O": "111101101101111",
    "H": "101101111101101", "E": "111100110100111", "R": "110101110101101", "Z": "111001010100111",
    "S": "111100111001111", "C": "111100100100111", "L": "100100100100111", "A": "010101111101101",
    "G": "111100101101111", "Q": "111101101111001", "U": "101101101101111", "I": "111010010010111",
}


def word_url(word):
    parts = []
    for number, letter in enumerate(word):
        for i, bit in enumerate(LETTERS[letter]):
            if bit == "1":
                x, y = number * 4 + i % 3, i // 3
                parts.append(rect(x + 0.35, y + 0.35, 1, 1, "#000000"))  # Schatten
                parts.append(rect(x, y, 1, 1, "#ffd93b"))
    return svg_url(len(word) * 4, 6, parts, fit="xMidYMid meet")


def title_html():
    lines = "".join(
        f'<div style="height:{height}px;background:url(&quot;{word_url(word)}&quot;) center/contain no-repeat"></div>'
        for word, height in [("PIPPOP", 70)]
    )
    return f'<div role="img" aria-label="Pippop">{lines}</div>'


def figure_url(look):
    """Die Spielfigur als Bild."""
    rows, colors = avatar.pixels(look)
    parts = [rect(x, y, 1, 1, colors[char]) for y, row in enumerate(rows) for x, char in enumerate(row) if char != "."]
    return svg_url(avatar.WIDTH, avatar.HEIGHT, parts, fit="xMidYMid meet")


def figure_html(look, height=130):
    """Die Figur groß, hüpfend (für den Designer und das Menü)."""
    return (
        "<style>@keyframes hop{50%{transform:translateY(-8px)}}</style>"
        f'<div style="height:{height}px;animation:hop .8s steps(3) infinite;'
        f'background:url(&quot;{figure_url(look)}&quot;) center/contain no-repeat"></div>'
    )


def hello_html(name, look):
    """Begrüßung im Menü."""
    return (f'<div style="text-align:center">{figure_html(look, 90)}'
            f'<div style="font-size:24px;margin-top:6px">Hallo {escape(name)}!</div></div>')


def slots_html(players):
    """Zwei Plätze. players: [(Name, bereit?, bist du es?, Figur), ...]"""
    boxes = ""
    for number in range(2):
        taken = number < len(players)
        name, is_ready, is_me, look = players[number] if taken else ("frei ...", False, False, avatar.DEFAULT)
        status = "BEREIT" if is_ready else "nicht bereit" if taken else "wartet"
        border = "#2ecc71" if is_ready else "#fff"
        figure = figure_url(look)
        boxes += (
            f'<div style="flex:1;min-width:0;text-align:center;padding:8px;'
            f'border:4px {"solid" if taken else "dashed"} {border};background:rgba(0,0,0,.2)">'
            f'<div style="font-size:15px;opacity:.7">SPIELER {number + 1}{" (DU)" if is_me else ""}</div>'
            f'<div style="height:80px;margin:6px 0;background:url(&quot;{figure}&quot;) center/contain no-repeat;'
            f'opacity:{1 if taken else 0.35}"></div>'
            f'<div style="font-weight:bold;overflow:hidden;white-space:nowrap">{escape(name)}</div>'
            f'<div style="margin-top:4px;font-size:16px;font-weight:bold;color:{"#2ecc71" if is_ready else "#aaa"}">'
            f"{status}</div></div>"
        )
    return f'<div style="display:flex;gap:10px">{boxes}</div>'


def banner_html(text, color="#ffd93b"):
    """Große Pixel-Meldung, z. B. für Countdown und Sieg."""
    return (
        f'<div style="text-align:center;font-size:34px;font-weight:bold;color:{color};'
        f'text-shadow:3px 3px 0 #000;padding:6px 0">{escape(text)}</div>'
    )


# Knöpfe wie in alten Videospielen: eckig, mit Schatten, beim Drücken sinken sie ein
BUTTONS = """
  .stApp button, .stApp input { border-radius:0 !important; }
  .stApp [data-testid^="stBaseButton-primary"], .stApp [data-testid^="stBaseButton-secondary"] {
    border:3px solid #fff; box-shadow:0 5px 0 #000; text-shadow:2px 2px 0 rgba(0,0,0,.5);
  }
  .stApp [data-testid^="stBaseButton-primary"] { background:linear-gradient(#ff5d7a, #d92b52); }
  .stApp [data-testid^="stBaseButton"]:active:not(:disabled) { transform:translateY(4px); box-shadow:0 1px 0 #000; }
  header[data-testid="stHeader"] { background:transparent; }
"""


def style_html(wide=False):
    """Hintergrund und Rahmen für Menü, Lobby und Ergebnis. wide: breiter Kasten (Geschichte, Erfolge)."""
    width = 720 if wide else 460
    return f"""<style>{BUTTONS}
  .stApp {{ background:url("{paris_url()}") center bottom / cover no-repeat; }}
  [class*="st-key-row_"] > div:nth-child(2) {{ flex:1; }}
  [class*="st-key-row_"] button {{ min-width:56px; font-size:26px; }}
  .st-key-lobby {{
    background:rgba(18,10,45,.9); border:4px solid #fff; padding:24px; max-width:{width}px; margin:0 auto;
    box-shadow:0 0 0 4px #ff3d81, 0 0 0 8px #000, 0 0 34px 10px rgba(255,61,129,.55);
  }}
  @media (max-width: 640px) {{
    .block-container {{ padding:3rem .9rem 1rem; }}
    .st-key-lobby {{ padding:14px; }}
  }}
</style>"""


def world_style_html():
    """Breiter Bildschirm für die begehbare Welt."""
    return f"""<style>{BUTTONS}
  .stApp {{ background:#120a2d; }}
  .block-container {{ max-width:1000px; padding:3rem .7rem 1rem; }}
</style>"""


def table_html(title, rows):
    """Eine kleine Bestenliste: [(Name, Punkte), ...]."""
    lines = "".join(
        f'<div style="display:flex;justify-content:space-between"><span>{place}. {escape(name)}</span>'
        f"<span>{score} P</span></div>"
        for place, (name, score) in enumerate(rows, 1)
    ) or '<div style="opacity:.6">Noch keine Einträge.</div>'
    return f'<div style="border:3px solid #fff;padding:8px"><div style="color:#ffd93b">{escape(title)}</div>{lines}</div>'


# Jedes Thema hat seine eigene Neon-Farbe
ACCENTS = {
    "erde": "#3dd6ff", "weltraum": "#b88cff", "chemie": "#4dff9a", "natur": "#a6ff4d", "kunst": "#ff8ad8",
    "geschichte": "#ffc94d", "sport": "#ffffff", "technik": "#4dfff0", "koerper": "#ff5d6c",
    "musik": "#ff5dd0", "film": "#ffe14d", "essen": "#ff9a3d", "tiere": "#7dff7a", "sprache": "#7aa8ff",
    "mythos": "#ffd27a",
}


def game_style_html(topic):
    """Der Spiel-Bildschirm. Die Farbe wechselt mit dem Thema der Frage."""
    accent = ACCENTS[topic]
    return f"""<style>{BUTTONS}
  .stApp {{ background:url("{space_url(accent)}") center bottom / cover no-repeat fixed; }}
  .block-container {{ max-width:520px; padding:3rem .9rem 2rem; }}
  .st-key-card {{
    background:rgba(10,6,34,.88); border:3px solid {accent}; padding:12px;
    box-shadow:0 0 0 3px #000, 0 0 22px 4px {accent}88;
  }}
  .st-key-keys div {{ min-width:0; }}
  .st-key-keys button {{ min-width:0; min-height:46px; padding:0; font-size:24px; touch-action:manipulation; }}
</style>"""


# --- Fortschritt anzeigen ---

def bar_html(have, need, color="#2ecc71", height=12):
    """Ein Pixel-Balken, z. B. für XP oder Missionen."""
    percent = 0 if not need else min(100, round(have / need * 100))
    return (f'<div style="height:{height}px;border:2px solid #fff;background:#12082a">'
            f'<div style="height:100%;width:{percent}%;background:{color}"></div></div>')


def hud_html(name, level, xp_in, need, pips, quests_done, quests_total, streak):
    """Die Leiste über der Welt: Name, Level mit XP-Balken, Pips, Missionen, Tage am Stück."""
    def cell(text, color="#fff", size=20):
        return f'<span style="white-space:nowrap;color:{color};font-size:{size}px">{text}</span>'

    return (
        '<div style="display:flex;flex-wrap:wrap;gap:6px 16px;align-items:center;font-size:20px;'
        'background:#12082a;border:3px solid #fff;box-shadow:0 0 0 3px #000;padding:6px 10px">'
        + cell(escape(name), "#ffd93b") + cell(f"LEVEL {level}")
        + f'<div style="flex:1;min-width:90px">{bar_html(xp_in, need)}</div>'
        + cell(f"{xp_in}/{need} XP", "#bfb3e6", 16) + cell(f"{pips} PIPS", "#5ff2ff")
        + cell(f"MISSIONEN {quests_done}/{quests_total}") + cell(f"TAG {streak}", "#ff8a4c") + "</div>"
    )


def crowns_html(count, total=3, size=4):
    """Kronen als Pixelbild: gold = geschafft, grau = noch offen."""
    rows = ["y..y..y", "yy.yy.yy"[:7], "yyyyyyy", "yyyyyyy"]
    crowns = ""
    for number in range(total):
        color = "#ffd93b" if number < count else "#4a4466"
        parts = [rect(x, y, 1, 1, color) for y, row in enumerate(rows) for x, char in enumerate(row) if char == "y"]
        crowns += (f'<div style="width:{7 * size}px;height:{4 * size}px;background:url(&quot;'
                   f'{svg_url(7, 4, parts, fit="xMidYMid meet")}&quot;) center/contain no-repeat"></div>')
    return f'<div style="display:inline-flex;gap:{size}px;vertical-align:middle">{crowns}</div>'


def card_html(title, text, done, extra="", color="#ffd93b"):
    """Ein Kästchen für Erfolge und Missionen."""
    border, opacity = (color, 1) if done else ("#6b6290", 0.75)
    mark = "GESCHAFFT" if done else ""
    return (f'<div style="border:3px solid {border};padding:6px 10px;margin:6px 0;opacity:{opacity};'
            f'background:rgba(10,6,34,.7)"><div style="display:flex;justify-content:space-between;gap:8px">'
            f'<span style="color:{color if done else "#fff"}">{escape(title)}</span>'
            f'<span style="color:#7be08a">{mark}</span></div>'
            f'<div style="font-size:17px;opacity:.85">{escape(text)}</div>{extra}</div>')
