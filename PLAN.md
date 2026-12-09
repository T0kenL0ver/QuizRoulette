# Pippop: Konzept und Plan

## Die Idee in einem Satz
Eine kleine Pixel-Stadt, in der du mit deiner eigenen Figur herumläufst, Freunde triffst und in
Gebäuden verschiedene Spiele spielst. Alles zahlt auf **einen** gemeinsamen Fortschritt ein.

## Warum man immer wieder spielt (Spielschleife)
1. **Jeden Tag:** drei neue Missionen am Missionsbrett und ein Bonus für Tage am Stück (bis Tag 7).
2. **Jede Runde:** XP und Pips aus Quiznight, Jump World und Prison Break.
3. **Langfristig:** 18 Erfolge, 18 Kronen, 8 Kristalle, 5 Story-Enden, 30 Sterne, Level ohne Ende.
4. **Belohnung, die man sieht:** freischaltbare Outfits und Zubehör (nur Aussehen, kein Pay-to-win).
5. **Zusammen:** zwei Spieler teilen eine Welt per Code, spielen Duell oder Koop.

## Technik
Wir bleiben bei Python und Streamlit (läuft online, du lernst Python).
JavaScript nur dort, wo Python im Browser nicht reicht: Bewegung mit 60 Bildern pro Sekunde
(`world.py`, `jump.py`), Tasten und Musik (`components.py`) und Speichern im Browser.

**Speichern:** Der Spielstand (Level, Pips, Erfolge, Fortschritt) liegt im Browser (localStorage).
Der Online-Server vergisst seine Datenbank bei jedem Neustart. Darum stehen dort nur Dinge, die
kurz leben dürfen: Quiz-Räume, gemeinsame Welten und die Rekordlisten.

## Die Welt: drei Orte
| Ort | Gebäude | Besonderes |
|---|---|---|
| Altstadt | Quiznight, Boutique, Missionsbrett, Rekorde | Brunnen, Riesenrad |
| Hafen | Jump World, Fähre zum Knast | Meer, Gefängnisinsel, Leuchtturm |
| Sternenpark | Sternwarte (Erfolge) | Polarlicht, Sternschnuppen |

Am linken und rechten Rand geht es zum nächsten Ort. Jeder Ort hat 10 Sterne.
Alle Sterne eines Ortes: Feuerwerk, "ALLE STERNE!" und Bonus-Pips.

## Die Spiele
- **Quiznight** (`hangman.py`, `rooms.py`): Galgenraten mit 329 Fragen. Einzeln, Duell, Koop.
- **Jump World** (`jump.py`): 6 Level in 3 Welten (Wiese, Höhle, Himmel). Münzen, geheime
  Kristalle, Gegner, Sprungpilze, bewegliche Plattformen, Zwischenstationen. Drei Kronen pro Level.
  Level sind Buchstabenbilder, ein Test prüft, ob man sie schaffen kann.
- **Prison Break** (`story.py`): Geschichte mit 4 Kapiteln, 45 Szenen, 8 Gegenständen,
  Zahlenschloss, Schleichen (Erwischt = Kapitel nochmal) und 5 Enden. Ein Test probiert alle Wege aus.

## Aufbau
| Datei | Aufgabe |
|---|---|
| `main.py` | Bildschirme und Wechsel zwischen den Orten |
| `profile.py` | Level, Pips, Erfolge, Missionen, Freischalten |
| `world.py` | begehbare Welt mit Karten (JavaScript) |
| `jump.py` | Jump World: Level und Spielfeld (JavaScript) |
| `story.py` | Prison Break: Szenen, Regeln, Bilder |
| `avatar.py` | Figur und Outfits (gemeinsam für alle Spiele) |
| `hangman.py`, `rooms.py`, `questions*.py` | Quiznight |
| `worlds.py` | gemeinsame Welt, 1/2-Anzeige, Aufräumen |
| `records.py`, `database.py` | Rekorde und Datenbank |
| `lobby.py`, `pixels.py`, `heart.py` | Aussehen |
| `components.py` | Musik, Tastatur, Podest, Speichern im Browser |

## So baust du selbst weiter
- **Neues Jump-Level:** in `jump.py` ein Buchstabenbild an `LEVELS` anhängen. `uv run pytest` sagt,
  ob es schaffbar ist.
- **Neue Story-Szene:** in `story.py` einen Eintrag in `SCENES` schreiben und mit `c(...)` verbinden.
- **Neues Outfit:** in `avatar.py` an `OUTFITS` anhängen, optional in `profile.LOCKS` sperren.
- **Neuer Erfolg oder neue Mission:** eine Zeile in `profile.ACHIEVEMENTS` oder `profile.QUESTS`.
- **Neuer Ort:** in `world.py` einen Eintrag in `MAPS` und ein Bild in `backgrounds`.

## Ideen für später
- Mehr Jump-Level (Welt 4: Fabrik), Zeitrennen mit Geist des eigenen Rekords.
- Prison Break Teil 2 (Hafen-Krimi mit Kommissar Knut).
- Wöchentliche Herausforderung mit eigener Bestenliste.
- Haustier, das einem in der Welt folgt.
