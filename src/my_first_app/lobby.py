"""Die Lobby im Pixel-Stil: Paris an einem sonnigen Tag, Titel und Spieler-Plätze.

Alles ist selbst aus kleinen Rechtecken gezeichnet, es gibt keine Bilddateien.
"""

from html import escape
from urllib.parse import quote


def rect(x, y, width, height, color):
    return f"<rect x='{x}' y='{y}' width='{width}' height='{height}' fill='{color}'/>"


def svg_url(width, height, parts, fit="xMidYMax slice"):
    """Macht aus Rechtecken ein Bild, das man als CSS-Hintergrund benutzen kann."""
    svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 {width} {height}' "
        f"preserveAspectRatio='{fit}' shape-rendering='crispEdges'>{''.join(parts)}</svg>"
    )
    return "data:image/svg+xml," + quote(svg)


def paris_url():
    """160 x 100 Pixel: Himmel, Sonne, Wolken, Häuser, Eiffelturm, Park und Seine."""
    parts = []
    # Himmel in Streifen, nach unten heller
    for i, color in enumerate(["#3f9be8", "#55aaee", "#6dbaf2", "#8acbf5", "#a9dcf8", "#c9ebfb"]):
        parts.append(rect(0, i * 14, 160, 14, color))
    # Sonne
    parts += [rect(92, 2, 8, 12, "#ffd93b"), rect(90, 4, 12, 8, "#ffd93b"), rect(93, 4, 4, 4, "#fff3a0")]
    # Wolken
    for x, y in [(14, 12), (48, 24), (108, 32)]:
        parts += [rect(x, y + 3, 22, 4, "#ffffff"), rect(x + 4, y, 8, 3, "#ffffff"), rect(x + 13, y + 1, 5, 2, "#ffffff")]
    # Pariser Häuser: helle Wand, graublaues Dach, Fenster
    for x, height in [(0, 20), (17, 16), (34, 22), (112, 18), (129, 23), (146, 17)]:
        top = 82 - height
        parts += [rect(x, top, 16, height, "#f0dcb4"), rect(x + 1, top - 4, 14, 4, "#6b7f99")]
        for wy in range(top + 3, 80, 6):
            for wx in range(x + 2, x + 14, 4):
                parts.append(rect(wx, wy, 2, 3, "#5a6b85"))
    # Eiffelturm
    iron = "#5b4636"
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
    parts += [rect(66, 66, 28, 3, iron)]
    # Park, Bäume, Seine
    parts += [rect(0, 82, 160, 8, "#5cb85c"), rect(0, 90, 160, 10, "#2f7fc1")]
    for x in [6, 28, 46, 106, 124, 150]:
        parts += [rect(x + 2, 80, 2, 5, "#6e4b2a"), rect(x, 74, 6, 7, "#2e8b45"), rect(x + 1, 72, 4, 2, "#2e8b45")]
    for x, y in [(8, 93), (40, 96), (70, 92), (101, 95), (136, 93)]:
        parts.append(rect(x, y, 9, 1, "#9fd0f0"))
    return svg_url(160, 100, parts)


# Pixel-Schrift: 3 breit, 5 hoch
LETTERS = {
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
        for word, height in [("HERZSCHLAG", 48), ("QUIZ", 62)]
    )
    return f'<div role="img" aria-label="Herzschlag-Quiz">{lines}</div>'


def figure_url(shirt):
    """Eine kleine Spielfigur."""
    parts = [
        rect(2, 0, 4, 1, "#6e4b2a"), rect(2, 1, 4, 3, "#f2c49b"), rect(3, 2, 1, 1, "#222"), rect(5, 2, 1, 1, "#222"),
        rect(1, 4, 6, 4, shirt), rect(0, 4, 1, 3, shirt), rect(7, 4, 1, 3, shirt),
        rect(2, 8, 1, 2, "#334"), rect(5, 8, 1, 2, "#334"),
    ]
    return svg_url(8, 10, parts, fit="xMidYMid meet")


SHIRTS = ["#e74c3c", "#3d6db5"]


def slots_html(players):
    """Zwei Plätze. players: [(Name, bereit?, bist du es?, Level), ...]"""
    boxes = ""
    for number, shirt in enumerate(SHIRTS):
        taken = number < len(players)
        name, is_ready, is_me, level = players[number] if taken else ("frei ...", False, False, 0)
        status = "BEREIT" if is_ready else "nicht bereit" if taken else "wartet"
        border = "#2ecc71" if is_ready else "#fff"
        figure = figure_url(shirt if taken else "#555")
        boxes += (
            f'<div style="flex:1;min-width:0;text-align:center;padding:8px;font-family:monospace;'
            f'border:4px {"solid" if taken else "dashed"} {border};background:rgba(0,0,0,.2)">'
            f'<div style="font-size:11px;opacity:.7">SPIELER {number + 1}{" (DU)" if is_me else ""}</div>'
            f'<div style="height:60px;margin:6px 0;background:url(&quot;{figure}&quot;) center/contain no-repeat;'
            f'opacity:{1 if taken else 0.35}"></div>'
            f'<div style="font-weight:bold;overflow:hidden;white-space:nowrap">{escape(name)}</div>'
            f'<div style="font-size:11px;opacity:.75">{f"Level {level}" if taken else "&nbsp;"}</div>'
            f'<div style="margin-top:4px;font-size:12px;font-weight:bold;color:{"#2ecc71" if is_ready else "#aaa"}">'
            f"{status}</div></div>"
        )
    return f'<div style="display:flex;gap:10px">{boxes}</div>'


def profile_html(name, level, rank, xp, needed, coins, wins, games):
    """Die Spieler-Karte im Menü."""
    blocks = 20
    filled = int(blocks * xp / max(needed, 1))
    bar = "".join(
        f'<div style="flex:1;height:10px;background:{"#ffd93b" if i < filled else "#3a3a5a"}"></div>'
        for i in range(blocks)
    )
    return (
        f'<div style="display:flex;gap:12px;align-items:center;font-family:monospace;border:3px solid #fff;'
        f'background:rgba(0,0,0,.25);padding:10px">'
        f'<div style="width:48px;height:60px;flex:none;background:url(&quot;{figure_url(SHIRTS[0])}&quot;) '
        f'center/contain no-repeat"></div>'
        f'<div style="flex:1;min-width:0">'
        f'<div style="font-weight:bold;font-size:16px;overflow:hidden;white-space:nowrap">{escape(name)}</div>'
        f'<div style="font-size:12px;color:#ffd93b">Level {level} · {escape(rank)}</div>'
        f'<div style="display:flex;gap:2px;margin:5px 0">{bar}</div>'
        f'<div style="font-size:11px;opacity:.8">{xp}/{needed} XP · {coins} Münzen · {wins} Siege · {games} Runden</div>'
        f"</div></div>"
    )


def achievements_html(achievements, unlocked, medal_html):
    """Alle Erfolge mit Medaille: farbig, wenn freigeschaltet."""
    rows = "".join(
        f'<div style="display:flex;gap:10px;align-items:center;margin:6px 0;opacity:{1 if key in unlocked else .55}">'
        f"{medal_html(title, key in unlocked)}"
        f'<div style="font-family:monospace"><b>{escape(title)}</b><br>'
        f'<span style="font-size:12px">{escape(text)}</span></div></div>'
        for key, title, text in achievements
    )
    return f"<div>{rows}</div>"


def banner_html(text, color="#ffd93b"):
    """Große Pixel-Meldung, z. B. für Countdown und Sieg."""
    return (
        f'<div style="text-align:center;font:bold 30px monospace;color:{color};'
        f'text-shadow:3px 3px 0 #000;padding:6px 0">{escape(text)}</div>'
    )


def style_html():
    """Hintergrundbild und eckiger Pixel-Look, nur für die Lobby."""
    return f"""<style>
  .stApp {{ background:url("{paris_url()}") center bottom / cover no-repeat; }}
  header[data-testid="stHeader"] {{ background:transparent; }}
  .st-key-lobby {{
    background:rgba(20,24,48,.92); border:4px solid #fff; box-shadow:8px 8px 0 #000; padding:24px;
    max-width:460px; margin:0 auto; font-family:monospace;
  }}
  .st-key-lobby button, .st-key-lobby input, .st-key-lobby [data-baseweb] {{ border-radius:0 !important; }}
  @media (max-width: 640px) {{
    .block-container {{ padding:3rem .6rem 1rem; }}
    .st-key-lobby {{ padding:14px; box-shadow:4px 4px 0 #000; }}
  }}
</style>"""


def game_style_html():
    """Nachthimmel, eckige Knöpfe und eine Tastatur, die aufs Handy passt."""
    return """<style>
  .stApp { background:linear-gradient(#0d1030, #1d1440); }
  header[data-testid="stHeader"] { background:transparent; }
  .block-container { max-width:520px; padding:3rem .6rem 2rem; }
  .stApp button, .stApp input { border-radius:0 !important; }
  .st-key-card { background:rgba(255,255,255,.06); border:3px solid #fff; box-shadow:5px 5px 0 #000; padding:12px; }
  .st-key-keys div, .st-key-jokers div { min-width:0; }
  .st-key-jokers button { min-height:44px; padding:0 4px; font-size:13px; }
  .st-key-keys button { min-width:0; min-height:46px; padding:0; font-weight:bold; touch-action:manipulation; }
</style>"""
