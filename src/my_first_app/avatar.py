"""Die Spielfigur: Frisur, Haarfarbe, T-Shirt und Hose zum Aussuchen.

Eine Figur wird als Text gespeichert, z. B. "1,0,2,3" (je eine Auswahl-Nummer).
"""

# Die ersten vier Zeilen sind der Kopf, je Frisur anders. h=Haare s=Haut k=Augen
HAIR_STYLES = [
    ("Kurz", ["........", "..hhhh..", ".hssssh.", ".skssks."]),
    ("Lang", ["..hhhh..", ".hhhhhh.", "hhsssshh", "hskssksh"]),
    ("Igel", [".h.hh.h.", "..hhhh..", ".hssssh.", ".skssks."]),
    ("Irokese", ["...hh...", "...hh...", ".sshhss.", ".skssks."]),
    ("Zopf", ["..hhhh..", ".hhhhhhh", ".hsssshh", ".skssks."]),
    ("Glatze", ["........", "..ssss..", ".ssssss.", ".skssks."]),
    ("Kappe", ["..cccc..", ".cccccc.", ".hsssscc", ".skssks."]),
]
# Der Körper: t=T-Shirt p=Hose b=Schuhe
BODY = [".ssssss.", "..ssss..", ".tttttt.", "tttttttt", "s.tttt.s", "..pppp..", "..p..p..", "..p..p..", ".bb..bb."]

HAIR_COLORS = [("Braun", "#7a4a22"), ("Schwarz", "#1d1a1a"), ("Blond", "#f4d35e"), ("Rot", "#d1481f"),
               ("Pink", "#ff5dd0"), ("Blau", "#3d9be8")]
SHIRT_COLORS = [("Rot", "#e74c3c"), ("Blau", "#3d6db5"), ("Grün", "#2ecc71"), ("Gelb", "#f1c40f"),
                ("Lila", "#9b59b6"), ("Weiß", "#ecf0f1"), ("Orange", "#e67e22"), ("Türkis", "#1abc9c")]
PANTS_COLORS = [("Jeans", "#34558b"), ("Schwarz", "#222831"), ("Beige", "#c8a873"), ("Grün", "#4a6b3a"),
                ("Rot", "#a93226"), ("Grau", "#8d99ae")]

# Reihenfolge = Reihenfolge im gespeicherten Text
PARTS = {"frisur": ("Frisur", HAIR_STYLES), "farbe": ("Haarfarbe", HAIR_COLORS),
         "shirt": ("T-Shirt", SHIRT_COLORS), "hose": ("Hose", PANTS_COLORS)}
DEFAULT = "0,0,0,0"


def indexes(look):
    return [int(number) for number in (look or DEFAULT).split(",")]


def change(look, part, step):
    """Mit den Pfeilen eine Auswahl weiter (+1) oder zurück (-1). Am Ende geht es vorne weiter."""
    chosen = indexes(look)
    position = list(PARTS).index(part)
    chosen[position] = (chosen[position] + step) % len(PARTS[part][1])
    return ",".join(str(number) for number in chosen)


def option_name(look, part):
    return PARTS[part][1][indexes(look)[list(PARTS).index(part)]][0]


def pixels(look):
    """(Zeilen, Farben) der Figur."""
    style, hair, shirt, pants = indexes(look)
    colors = {"h": HAIR_COLORS[hair][1], "s": "#f2c49b", "k": "#222222", "t": SHIRT_COLORS[shirt][1],
              "p": PANTS_COLORS[pants][1], "b": "#111111", "c": SHIRT_COLORS[shirt][1], "y": "#ffd93b"}
    return HAIR_STYLES[style][1] + BODY, colors
