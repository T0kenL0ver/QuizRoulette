"""Die Spielregeln. Hier ist kein Streamlit drin, nur reines Python."""

ALPHABET = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"

GOAL = 5  # so viele richtige Antworten braucht man zum Sieg
SECONDS_PER_QUESTION = 45
MAX_LIVES = 6
TIMEOUT_COST = 2  # Leben, wenn die Zeit abläuft
MAX_COMBO = 5
XRAY_COST = 30  # Punkte für Röntgen
DIAGNOSIS_BONUS = 25  # Punkte pro noch verdecktem Buchstaben
WRONG_ANSWER_COST = 2  # Leben bei falsch geratenem Wort
RARITY_NAMES = {1: "bekannt", 2: "selten", 3: "sehr selten"}


def letter_value(letter):
    """Je seltener ein Buchstabe im Deutschen ist, desto mehr ist er wert."""
    if letter in "ENISRATDH":
        return 10
    if letter in "ULCGMOBWFK":
        return 20
    return 40  # Z, P, V, J, Y, X, Q


def show_word(word, guessed):
    """Zeigt erratene Buchstaben, sonst einen Strich. Beispiel: 'T _ T _ _'."""
    return " ".join(letter if letter in guessed else "_" for letter in word)


def wrong_letters(word, guessed):
    """Alle geratenen Buchstaben, die NICHT im Wort sind."""
    return [letter for letter in guessed if letter not in word]


def hidden_letters(word, guessed):
    """Buchstaben des Wortes, die noch nicht erraten sind (jeder nur einmal)."""
    return sorted({letter for letter in word if letter not in guessed})


def is_won(word, guessed):
    """Gelöst, wenn jeder Buchstabe des Wortes erraten wurde."""
    return all(letter in guessed for letter in word)


def combo_multiplier(streak):
    """Treffer hintereinander: 0 → x1, 1 → x2, ... höchstens x5."""
    return min(streak + 1, MAX_COMBO)


def letter_points(word, letter, streak, rarity):
    """Buchstabenwert x Vorkommen x Combo x Seltenheit der Frage."""
    return letter_value(letter) * word.count(letter) * combo_multiplier(streak) * rarity


def answer_bonus(word, guessed, rarity):
    """Bonus fürs ganze Wort: pro verdeckter Stelle, mal Seltenheit."""
    return DIAGNOSIS_BONUS * rarity * sum(1 for letter in word if letter not in guessed)


def normalize(text):
    """Macht aus einer Eingabe wie ' Złoty ' oder 'Kräke' reine Buchstaben A bis Z."""
    text = text.strip().upper()
    for old, new in [("Ä", "AE"), ("Ö", "OE"), ("Ü", "UE"), ("Ł", "L"), ("ß", "SS"), (" ", ""), ("-", "")]:
        text = text.replace(old, new)
    return text
