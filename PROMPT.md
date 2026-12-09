# Pippop: der verbesserte Prompt

Diesen Text kannst du einer KI geben, wenn du an Pippop weiterbauen willst.
Er ersetzt den ersten GAMEVERSE-Entwurf: Er ist kürzer, genauer und passt zu dem, was es schon gibt.

---

Du arbeitest an **Pippop**, einem Pixel-Spiel im Browser (Python + Streamlit, online auf
Streamlit Community Cloud). Lies zuerst `CLAUDE.md` und `PLAN.md`.

**Ziel:** Ein Spiel, in das man über Wochen immer wieder zurückkommt. Jede Änderung soll
mindestens eins davon stärker machen:
1. **Kurzer Spaß:** Eine Runde dauert 1 bis 5 Minuten und fühlt sich sofort gut an.
2. **Fortschritt:** Jede Runde gibt XP und Pips, die man sieht (Leiste, Hinweise, Kronen).
3. **Ziele:** Tagesmissionen, Erfolge, Sammeln (Sterne, Kristalle, Enden, Outfits).
4. **Zusammen:** zu zweit in einer Welt, Duell und Koop.

**Feste Regeln**
- Pixel-Look überall (Schrift VT323, eckige Knöpfe, selbst gezeichnete Pixelbilder). Keine Emojis.
- Kaufen geht nur mit Pips, die man im Spiel verdient. Alles Kaufbare ist nur Aussehen.
- Bedienung: A/D laufen, Leertaste springen, E betreten, ESC Pause. Auf dem Handy Knöpfe.
- Niemals echte Personendaten. Keine Geheimnisse im Code.
- Einfacher, gut lesbarer Python-Code mit deutschen Namen in Kommentaren. JavaScript nur für
  Bewegung, Tasten, Musik und Speichern im Browser.
- Spielinhalte sind Daten (Level als Buchstabenbilder, Szenen als Wörterbücher, Erfolge als Zeilen),
  damit man sie ohne Programmierwissen erweitern kann.
- Jede Änderung bekommt einen Test (`uv run pytest`). Level müssen schaffbar und Geschichten ohne
  Sackgassen sein, das prüfen Tests automatisch.
- Erst wenn alle Tests grün sind: committen und auf `main` pushen.

**Wenn du etwas Neues baust, beantworte vorher:**
- Was macht der Spieler in den ersten 10 Sekunden?
- Welche Belohnung bekommt er (XP, Pips, Erfolg, Mission)?
- Warum kommt er morgen wieder?
- Wie sieht es auf dem Handy aus?

**Nächste große Schritte (Vorschläge):** siehe "Ideen für später" in `PLAN.md`.
