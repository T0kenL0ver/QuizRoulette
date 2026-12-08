# Pippop: Konzept und Plan

## Entscheidung zur Technik
Die Idee nennt Godot 4. Wir bleiben vorerst bei Python und Streamlit: Die Online-App läuft schon,
das Quiz mit Mehrspieler ist fertig, und du lernst Python. Nur Bewegung und Musik sind JavaScript.
Wenn Jump World oder Prison Break dafür zu groß werden, ist ein Umstieg auf Godot eine eigene
Entscheidung (neues Programm, neue Sprache, anderes Hosting).

## Die Welt
Eine Straße bei Sonnenuntergang, von links nach rechts:
Mimi, Quiznight, Boutique, Brunnen, Jump World, Prison Break (Turm mit Suchscheinwerfer), Rekorde.
Dazu Riesenrad, Ballon, Vögel, Bewohner mit Sprechblasen, Kisten zum Springen und zehn Sterne.

## Figur und Outfits
`avatar.py` ist ein Baukasten mit Schichten: Körper, Beine (3 Bilder zum Laufen), Frisur, Outfit,
Zubehör. Welt, Menü, Lobby und Podest benutzen dieselbe Figur. Outfits sind rein optisch.

## Aufbau
| Datei | Aufgabe |
|---|---|
| `main.py` | Bildschirme und Wechsel zwischen den Gebäuden |
| `world.py` | begehbare Welt |
| `avatar.py` | Figur und Outfits (gemeinsam für alle Modi) |
| `hangman.py`, `rooms.py`, `questions*.py` | nur Quiznight |
| `worlds.py` | gemeinsame Welt, 1/2-Anzeige, Aufräumen |
| `records.py`, `database.py` | gemeinsames Speichern |
| `lobby.py`, `pixels.py`, `heart.py` | Aussehen |
| `components.py` | Musik, Tastatur, Podest |

Ein neuer Modus bekommt eine eigene Datei und ein Gebäude. So bleiben die anderen unberührt.

## Reihenfolge
1. **Fertig:** Figur, Welt, Bewegung, Gebäude, Outfits.
2. **Größtenteils fertig:** Quiznight mit Einzel, Duell, Koop und Rekorden. Offen: Kategorie und Schwierigkeit wählen.
3. Jump World: Level, Hindernisse, Sammelobjekte, Rekorde.
4. Prison Break: Kapitel, Rätsel, Gegenstände, mehrere Enden.
5. Fortschritt: XP, Level, Erfolge, freischaltbare Outfits. (Dafür braucht es dauerhaften Speicher:
   Die Datenbank bei Streamlit Cloud wird bei jedem Neustart geleert.)
6. Feinschliff und Veröffentlichung.
