"""Die Spielfigur als Baukasten: Körper, Frisur, Outfit und Zubehör liegen als Schichten übereinander.

Alle Teile von Pippop (Welt, Quiz, Podest) benutzen dieselbe Figur.
Gespeichert wird sie als Text, z. B. "1,0,2,3,4,0,0" (je eine Auswahl-Nummer).
Jede Figur ist 12 Pixel breit und 18 Pixel hoch.
"""

WIDTH, HEIGHT = 12, 18

# Grundkörper: (ab welcher Zeile, Zeilen). s=Haut k=Augen m=Mund t=Oberteil p=Hose b=Schuhe
BODY = (3, ["...ssssss...", "..ssssssss..", "..ssksskss..", "..ssssssss..", "...ssmmss...", ".....ss.....",
            ".tttttttttt.", "tttttttttttt", "tt.tttttt.tt", "ss.tttttt.ss", "...pppppp..."])
# Beine für die Laufanimation: stehen, Schritt 1, Schritt 2
LEGS = [
    ["...pp..pp...", "...pp..pp...", "...pp..pp...", "..bbb..bbb.."],
    ["..pp....pp..", "..pp....pp..", ".pp......pp.", ".bbb....bbb."],
    ["....pppp....", "....pppp....", "....pp.pp...", "...bbb.bbb.."],
]

HAIR_STYLES = [  # (Name, ab Zeile, Zeilen)  h=Haare
    ("Kurz", 2, ["...hhhhhh...", "..hhhhhhhh..", "..hh....hh.."]),
    ("Lang", 2, ["...hhhhhh...", "..hhhhhhhh..", ".hhh....hhh.", ".hh......hh.", ".hh......hh.",
                 ".hh......hh.", ".hh......hh.", ".hh......hh."]),
    ("Igel", 1, ["..h.h..h.h..", "..hhhhhhhh..", "..hhhhhhhh.."]),
    ("Irokese", 0, [".....hh.....", ".....hh.....", ".....hh.....", ".....hh.....", ".....hh....."]),
    ("Zopf", 2, ["...hhhhhh...", "..hhhhhhhh..", "..hh....hhhh", "..........hh", "..........hh", "..........h."]),
    ("Locken", 1, ["..hh.hh.hh..", ".hhhhhhhhhh.", ".hhhhhhhhhh.", ".hh......hh.", ".h........h."]),
    ("Glatze", 0, []),
    ("Afro", 0, ["...hhhhhh...", ".hhhhhhhhhh.", "hhhhhhhhhhhh", "hhh......hhh", "hh........hh"]),
    ("Dutt", 0, [".....hh.....", "....hhhh....", "...hhhhhh...", "..hh....hh.."]),
]

# Outfits sind rein optisch: (Name, Oberteil, Hose, [(ab Zeile, Zeilen), ...], gestreift?)
# w=weiß r=rot y=gelb g=grau n=dunkelblau o=orange z=Leuchtstreifen
OUTFITS = [
    ("Eigene Sachen", None, None, [], False),
    ("Arzt", "#f4f7fb", "#7fb3d5", [(9, ["....g..g....", "....g..g....", ".....gg.....", "........r...", ".......rrr.."])], False),
    ("Baggerfahrer", "#e67e22", "#34558b", [(1, ["....yyyy....", "...yyyyyy...", "..yyyyyyyy..", ".yyyyyyyyyy."]),
                                            (11, ["...zzzzzz..."])], False),
    ("Polizei", "#22386b", "#1b2338", [(1, ["...nnnnnn...", "..nnnyynnn..", "..nnnnnnnn..", ".kkkkkkkkkk."]),
                                       (10, [".......yy...", ".......y....", "", "...kkkkkk..."])], False),
    ("Feuerwehr", "#2f2f38", "#2f2f38", [(1, ["....rrrr....", "...rryyrr...", "..rrrrrrrr..", ".rrrrrrrrrr."]),
                                         (11, ["...zzzzzz..."]), (15, ["...zz..zz..."])], False),
    ("Astronaut", "#e9edf5", "#e9edf5", [(1, ["...wwwwww...", "..w......w..", ".w........w.", ".w........w.",
                                              ".w........w.", ".w........w.", ".w........w.", "..w......w..",
                                              "..wwwwwwww..", "....bbbb....", "....rggy...."])], False),
    ("Gefangener", "#e9e9e9", "#e9e9e9", [(2, ["...wkwkwk...", "..kkkkkkkk.."])], True),
    ("Sportler", "#d63031", "#2d3436", [(4, ["..wwwwwwww.."]), (10, [".....ww.....", "......w.....", ".....www...."])], False),
    ("Business", "#2d3142", "#2d3142", [(9, ["....wrrw....", ".....rr.....", ".....rr.....", ".....rr....."])], False),
    # Ab hier: Outfits zum Freischalten (siehe profile.LOCKS)
    ("Ninja", "#1d1d26", "#1d1d26", [(2, ["...jjjjjj...", "..jjjjjjjj..", "..rrrrrrrrrr"]),
                                     (6, ["..jjjjjjjj..", "...jjjjjj..."])], False),
    ("Pirat", "#c0392b", "#2d3436", [(0, ["....kkkk....", "..kkkkkkkk..", ".kkkkwkkkkk.", "kkkkkkkkkkkk"]),
                                     (5, ["...kkk......"]), (13, ["..yyyyyyyy.."])], False),
    ("Ritter", "#9aa3b5", "#6b7280", [(0, [".....rr.....", "...gggggg...", "..gggggggg..", "..gggggggg..",
                                           "..gg.gg.gg..", "..gggggggg..", "..gg....gg.."]),
                                      (10, [".....rr.....", "...rrrrrr...", ".....rr....."])], False),
    ("Koch", "#ffffff", "#2d3436", [(0, ["...wwwwww...", "..wwwwwwww..", "..wwwwwwww..", "...wwwwww..."]),
                                    (9, ["....rrrr...."]), (11, [".....kk.....", "", ".....kk....."])], False),
    ("Zauberer", "#3b2a8a", "#3b2a8a", [(0, ["......n.....", ".....nnn....", "....nnyn....", "...nnnnnn...",
                                             ".nnnnnnnnnn."]), (7, ["...wwwwww...", "....wwww....", ".....ww....."]),
                                        (12, ["...y....y..."])], False),
    ("Roboter", "#b0b8c8", "#7f8a9c", [(1, [".....r......", ".....g......", "..gggggggg..", "..gggggggg..",
                                            "..gzggggzg..", "..gggggggg..", "..grrrrrrg.."]),
                                       (10, ["....yzry...."])], False),
    ("Detektiv", "#8a6a3a", "#4a3a28", [(1, ["...uuuuuu...", "..uuuuuuuu..", "uuuuuuuuuuuu"]),
                                        (9, ["....tkkt...."])], False),
    ("Taucher", "#1f6f8b", "#1f6f8b", [(1, ["..........y.", "..........y.", "..........y.", "..gggggggg..",
                                            "..gqkqqkqg..", "..gggggggg.."]), (17, [".yyyy..yyyy."])], False),
]

EXTRAS = [  # (Name, ab Zeile, Zeilen)
    ("Nichts", 0, []),
    ("Brille", 5, ["...kkkkkk..."]),
    ("Sonnenbrille", 5, ["..kkkkkkkk..", "...kk..kk..."]),
    ("Kopfhörer", 2, ["...gggggg...", "..g......g..", ".g........g.", ".rr......rr.", ".rr......rr."]),
    ("Kappe", 2, ["...cccccc...", "..cccccccc..", "..cccccccccc"]),
    ("Partyhut", 0, [".....yy.....", ".....rr.....", "....yyyy....", "...rrrrrr..."]),
    ("Krone", 1, ["..y..yy..y..", "..yy.yy.yy..", "..yyyryyyy.."]),
    ("Schal", 8, ["....rrrr....", "...rrrrrr...", "........rr..", "........rr.."]),
    ("Augenklappe", 5, ["...kkk......"]),
    ("Heiligenschein", 0, ["..yyyyyyyy.."]),
    ("Zylinder", 0, ["...kkkkkk...", "...kkkkkk...", "...krrrrk...", ".kkkkkkkkkk."]),
    ("Blumenkranz", 2, ["..ryrgryrg.."]),
]

HAIR_COLORS = [("Braun", "#7a4a22"), ("Schwarz", "#1d1a1a"), ("Blond", "#f4d35e"), ("Rot", "#d1481f"),
               ("Pink", "#ff5dd0"), ("Blau", "#3d9be8")]
SHIRT_COLORS = [("Rot", "#e74c3c"), ("Blau", "#3d6db5"), ("Grün", "#2ecc71"), ("Gelb", "#f1c40f"),
                ("Lila", "#9b59b6"), ("Weiß", "#ecf0f1"), ("Orange", "#e67e22"), ("Türkis", "#1abc9c")]
PANTS_COLORS = [("Jeans", "#34558b"), ("Schwarz", "#222831"), ("Beige", "#c8a873"), ("Grün", "#4a6b3a"),
                ("Rot", "#a93226"), ("Grau", "#8d99ae")]
SKIN_COLORS = [("Hell", "#f6cfae"), ("Mittel", "#e0a878"), ("Gebräunt", "#b97a4f"), ("Dunkel", "#7c4a2d")]

# Reihenfolge = Reihenfolge im gespeicherten Text
PARTS = {"frisur": ("Frisur", HAIR_STYLES), "farbe": ("Haarfarbe", HAIR_COLORS),
         "shirt": ("T-Shirt", SHIRT_COLORS), "hose": ("Hose", PANTS_COLORS), "outfit": ("Outfit", OUTFITS),
         "extra": ("Zubehör", EXTRAS), "haut": ("Haut", SKIN_COLORS)}
DEFAULT = "0,0,0,0,0,0,0"


def indexes(look):
    """Die Auswahl-Nummern. Ältere, kürzere Figuren werden mit 0 aufgefüllt."""
    numbers = [int(number) for number in (look or DEFAULT).split(",")]
    return numbers + [0] * (len(PARTS) - len(numbers))


def change(look, part, step):
    """Mit den Pfeilen eine Auswahl weiter (+1) oder zurück (-1). Am Ende geht es vorne weiter."""
    chosen = indexes(look)
    position = list(PARTS).index(part)
    chosen[position] = (chosen[position] + step) % len(PARTS[part][1])
    return ",".join(str(number) for number in chosen)


def option_name(look, part):
    return PARTS[part][1][indexes(look)[list(PARTS).index(part)]][0]


def paint(grid, start, rows):
    """Eine Schicht auf die Figur malen; "." lässt durchscheinen."""
    for y, row in enumerate(rows, start):
        for x, char in enumerate(row):
            if char != ".":
                grid[y][x] = char


def frames(look):
    """(drei Bilder für die Laufanimation, Farben). Jedes Bild ist eine Liste von Zeilen."""
    style, hair, shirt, pants, outfit, extra, skin = indexes(look)
    _, top, bottom, layers, striped = OUTFITS[outfit]
    colors = {
        "s": SKIN_COLORS[skin][1], "k": "#1a1a22", "m": "#a8433f", "h": HAIR_COLORS[hair][1],
        "t": top or SHIRT_COLORS[shirt][1], "p": bottom or PANTS_COLORS[pants][1], "b": "#17171f",
        "c": SHIRT_COLORS[shirt][1], "w": "#ffffff", "r": "#e74c3c", "y": "#ffd93b", "g": "#8d99ae",
        "n": "#1f2f66", "o": "#e67e22", "z": "#e8ff5a", "j": "#2b2b33", "u": "#5a3a1e", "q": "#9be7ff",
    }
    pictures = []
    for legs in LEGS:
        grid = [["."] * WIDTH for _ in range(HEIGHT)]
        paint(grid, *BODY)
        paint(grid, 14, legs)
        if striped:  # jede zweite Zeile der Kleidung dunkel
            for y in range(9, HEIGHT, 2):
                grid[y] = ["j" if char in "tp" else char for char in grid[y]]
        paint(grid, HAIR_STYLES[style][1], HAIR_STYLES[style][2])
        for start, rows in layers:
            paint(grid, start, rows)
        paint(grid, EXTRAS[extra][1], EXTRAS[extra][2])
        pictures.append(["".join(row) for row in grid])
    return pictures, colors


def pixels(look):
    """(Zeilen, Farben) der stehenden Figur."""
    pictures, colors = frames(look)
    return pictures[0], colors
