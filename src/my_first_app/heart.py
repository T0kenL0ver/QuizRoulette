"""Ein anatomisches Pixel-Herz mit Animationen (HTML + CSS, kein JavaScript).

- Das Herz schlägt. Je weniger Leben, desto schneller und blasser.
- Bei einem Fehler zerfällt ein Teil der Pixel und fällt herunter.
- Bei einem gelösten Fall wachsen Pixel grün leuchtend wieder nach.
- Darunter läuft eine EKG-Linie. Ohne Leben wird sie zur roten Nulllinie.
"""

import random
from urllib.parse import quote

# Das Bild als Text: jedes Zeichen ist ein Pixel. Du kannst es selbst ändern!
PIXEL_ART = [
    "......a..a..a.......",
    "......a..a..a.......",
    "..bb..aaaaaaaa......",
    "..bb.aaaaaaaaaa.....",
    "..bb.aa......aa.....",
    "..bb.aa.bbbbbbbbbb..",
    "..bb.aabbbbbbbbbbb..",
    "..bb.aabb....aa.....",
    ".oooooobbooooaaoo...",
    "orrrrrrbbrrrrrrrro..",
    "orhhrrrrpprrrrrrdro.",
    "orhrrrrrprrrrrrrdro.",
    "orhrrrrpprrrrpprddo.",
    ".orrrrrprrrrppdrddo.",
    ".orrrrrprrrpprrdddo.",
    "..orrrrpprprrrrddo..",
    "..orrrrrpprrrrddo...",
    "...orrrrrprrrddo....",
    "....oorrrrrddoo.....",
    "......oooooo........",
]

# Welche Farbe zu welchem Zeichen gehört ("." ist leer)
COLORS = {
    "o": "#5a0f0f",  # dunkler Rand
    "r": "#c0392b",  # Herzmuskel
    "d": "#922b21",  # Schatten
    "h": "#ec7063",  # Glanzlicht
    "a": "#e74c3c",  # Aorta (Schlagader)
    "b": "#3d6db5",  # Venen und Lungenarterie
    "p": "#f5b7b1",  # Herzkranzgefäße
}

PIXEL_SIZE = 11  # Pixel-Größe in Bildschirm-Pixeln


def pixel_groups(max_lives):
    """Teilt alle Herz-Pixel in gleich große Gruppen auf: eine Gruppe pro Leben.

    Die Reihenfolge ist zufällig, aber immer gleich (fester Startwert 7),
    damit bei jedem Fehler dieselben Pixel zerfallen.
    """
    pixels = [
        (row, col)
        for row, line in enumerate(PIXEL_ART)
        for col, char in enumerate(line)
        if char != "."
    ]
    random.Random(7).shuffle(pixels)
    return [pixels[i::max_lives] for i in range(max_lives)]


def heart_html(lives, prev_lives, max_lives):
    """Baut das Herz als HTML.

    lives: Leben jetzt. prev_lives: Leben vor dem letzten Zug.
    Daran sehen wir, ob gerade Pixel zerfallen oder nachwachsen sollen.
    """
    lost_now = max_lives - lives  # so viele Gruppen fehlen jetzt
    lost_before = max_lives - prev_lives  # so viele fehlten vorher

    # Für jedes Pixel festlegen, was es tut: normal, weg, fallen oder heilen
    state = {}
    for index, group in enumerate(pixel_groups(max_lives)):
        if index < min(lost_now, lost_before):
            kind = "gone"
        elif index < lost_now:
            kind = "fall"  # gerade verloren
        elif index < lost_before:
            kind = "heal"  # gerade zurückgewonnen
        else:
            kind = "alive"
        for pixel in group:
            state[pixel] = kind

    cells = []
    rng = random.Random(1)  # für die Flugbahn der fallenden Pixel
    for row, line in enumerate(PIXEL_ART):
        for col, char in enumerate(line):
            if char == ".":
                cells.append('<div class="px"></div>')
                continue
            kind = state[(row, col)]
            style = f"background:{COLORS[char]};"
            if kind in ("fall", "heal"):
                style += (
                    f"--dx:{rng.randint(-60, 60)}px;--dy:{rng.randint(80, 180)}px;"
                    f"--r:{rng.randint(-200, 200)}deg;--delay:{rng.random() * 0.5:.2f}s;"
                )
            cells.append(f'<div class="px {kind}" style="{style}"></div>')

    beat = 0.4 + 0.15 * lives  # Sekunden pro Herzschlag: weniger Leben = schneller
    saturation = 0.35 + 0.65 * lives / max_lives  # weniger Leben = blasser
    label = f"Pixel-Herz, {lives} von {max_lives} Leben übrig"

    # Die EKG-Linie ist ein kleines SVG-Bild, das als Hintergrund durchläuft
    if lives > 0:
        line = "M0 30 L40 30 L48 22 L56 30 L64 30 L70 40 L78 5 L86 50 L92 30 L110 30 L118 24 L128 30 L200 30"
        color = "#2ecc71"
    else:
        line = "M0 30 L200 30"  # Nulllinie
        color = "#e74c3c"
    ecg_svg = (
        f"<svg xmlns='http://www.w3.org/2000/svg' viewBox='0 0 200 60'>"
        f"<path d='{line}' fill='none' stroke='{color}' stroke-width='2.5' stroke-linejoin='round'/></svg>"
    )
    ecg_image = "data:image/svg+xml," + quote(ecg_svg)
    ecg_class = "ecg" if lives > 0 else "ecg flat"

    return f"""
<style>
  .heart-box {{ display:flex; flex-direction:column; align-items:center; gap:10px; padding:10px 0; }}
  .heart {{
    display:grid; grid-template-columns:repeat(20, {PIXEL_SIZE}px); grid-auto-rows:{PIXEL_SIZE}px;
    animation: beat {beat:.2f}s ease-in-out infinite;
    filter: saturate({saturation:.2f}) drop-shadow(0 0 10px rgba(231,76,60,{saturation * 0.6:.2f}));
  }}
  .heart .px {{ width:{PIXEL_SIZE}px; height:{PIXEL_SIZE}px; }}
  .heart .gone {{ visibility:hidden; }}
  .heart .fall {{ animation: fall 1.4s var(--delay) cubic-bezier(.3,.6,.6,1) forwards; }}
  .heart .heal {{ animation: heal 0.9s var(--delay) ease-out both; }}
  @keyframes beat {{
    0%, 45%, 100% {{ transform:scale(1); }}
    10% {{ transform:scale(1.08); }}
    25% {{ transform:scale(1.03); }}
  }}
  @keyframes fall {{
    0% {{ transform:none; opacity:1; }}
    15% {{ transform:translateY(-8px); background:#fff3b0; box-shadow:0 0 6px #ffd54f; }}
    100% {{ transform:translate(var(--dx), var(--dy)) rotate(var(--r)) scale(.3); opacity:0; }}
  }}
  @keyframes heal {{
    0% {{ transform:scale(0); background:#7dffb0; box-shadow:0 0 10px #7dffb0; }}
    60% {{ transform:scale(1.5); background:#7dffb0; box-shadow:0 0 10px #7dffb0; }}
    100% {{ transform:scale(1); }}
  }}
  .ecg {{
    width:200px; height:60px;
    background:url("{ecg_image}") repeat-x 0 0 / 200px 60px;
    animation: ecg-run {beat:.2f}s linear infinite;
  }}
  .ecg.flat {{ animation:none; }}
  @keyframes ecg-run {{ from {{ background-position-x:0; }} to {{ background-position-x:-200px; }} }}
  @media (prefers-reduced-motion: reduce) {{
    .heart, .ecg, .heart .heal {{ animation:none; }}
    .heart .fall {{ animation:none; visibility:hidden; }}
  }}
</style>
<div class="heart-box" role="img" aria-label="{label}">
  <div class="heart">{"".join(cells)}</div>
  <div class="{ecg_class}"></div>
</div>
"""
