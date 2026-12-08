"""Die Allgemeinwissen-Fragen: (Antwort, Thema, Seltenheit, Frage).

Seltenheit: 1 = bekannt, 2 = selten, 3 = sehr selten (gibt mehr Punkte).
Antworten ohne Ä, Ö, Ü, ß und Leerzeichen, damit die Knöpfe A bis Z reichen.
Diese Liste kommt beim ersten Start in die Datenbank (Tabelle "questions").
"""

QUESTIONS = [
    ("CANBERRA", "erde", 1, "Wie heißt die Hauptstadt von Australien?"),
    ("OTTAWA", "erde", 1, "Wie heißt die Hauptstadt von Kanada?"),
    ("DONAU", "erde", 2, "Welcher Fluss fließt durch die meisten Länder?"),
    ("BAIKALSEE", "erde", 2, "Wie heißt der tiefste See der Erde?"),
    ("ANTARKTIS", "erde", 2, "Welches Gebiet ist die größte Wüste der Erde?"),
    ("ULAANBAATAR", "erde", 3, "Wie heißt die Hauptstadt der Mongolei?"),
    ("THIMPHU", "erde", 3, "Wie heißt die Hauptstadt von Bhutan?"),
    ("MERKUR", "weltraum", 1, "Welcher Planet ist der kleinste im Sonnensystem?"),
    ("TITAN", "weltraum", 2, "Wie heißt der größte Mond des Saturn?"),
    ("STICKSTOFF", "chemie", 1, "Welches Gas ist in der Luft am häufigsten?"),
    ("WOLFRAM", "chemie", 2, "Welches Element hat das Symbol W?"),
    ("ANTIMON", "chemie", 3, "Welches Element hat das Symbol Sb?"),
    ("SCHNABELTIER", "natur", 1, "Welches Säugetier mit Schnabel legt Eier?"),
    ("KRAKE", "natur", 2, "Welches Tier hat drei Herzen und acht Arme?"),
    ("VIVALDI", "kunst", 2, "Wer komponierte die Vier Jahreszeiten?"),
    ("MUNCH", "kunst", 2, "Wer malte das Bild Der Schrei?"),
    ("GUTENBERG", "geschichte", 1, "Wer erfand in Europa den Buchdruck mit beweglichen Lettern?"),
    ("POMPEJI", "geschichte", 1, "Welche Stadt begrub der Vesuv im Jahr 79?"),
    ("ARISTOTELES", "geschichte", 2, "Welcher Philosoph unterrichtete Alexander den Großen?"),
    ("ZLOTY", "geschichte", 2, "Wie heißt die Währung in Polen?"),
    ("NAIROBI", "erde", 1, "Wie heißt die Hauptstadt von Kenia?"),
    ("KILIMANDSCHARO", "erde", 1, "Wie heißt der höchste Berg Afrikas?"),
    ("WELLINGTON", "erde", 2, "Wie heißt die Hauptstadt von Neuseeland?"),
    ("ASTANA", "erde", 3, "Wie heißt die Hauptstadt von Kasachstan?"),
    ("JUPITER", "weltraum", 1, "Welcher Planet ist der größte im Sonnensystem?"),
    ("VENUS", "weltraum", 2, "Welcher Planet ist der heißeste im Sonnensystem?"),
    ("GANYMED", "weltraum", 3, "Wie heißt der größte Mond im Sonnensystem?"),
    ("QUECKSILBER", "chemie", 1, "Welches Metall ist bei Zimmertemperatur flüssig?"),
    ("DIAMANT", "chemie", 1, "Welches ist das härteste natürliche Mineral?"),
    ("BLAUWAL", "natur", 1, "Welches ist das größte heute lebende Tier?"),
    ("GEPARD", "natur", 1, "Welches ist das schnellste Landtier?"),
    ("AXOLOTL", "natur", 3, "Welcher Lurch aus Mexiko kann ganze Beine nachwachsen lassen?"),
    ("MICHELANGELO", "kunst", 1, "Wer bemalte die Decke der Sixtinischen Kapelle?"),
    ("BEETHOVEN", "kunst", 1, "Wer vertonte in seiner Neunten die Ode an die Freude?"),
    ("KAFKA", "kunst", 2, "Wer schrieb die Erzählung Die Verwandlung?"),
    ("HAMMURABI", "geschichte", 3, "Welcher König von Babylon ist für seine Gesetze berühmt?"),
]
