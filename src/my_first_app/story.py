"""Prison Break: eine Geschichte zum Selberentscheiden, in vier Kapiteln mit fünf Enden.

Jede Szene ist ein Wörterbuch:
    text      was passiert
    art       welches Bild gezeigt wird (siehe ART)
    choices   die Knöpfe, gebaut mit c("Text", "nächste_szene", need=..., unless=..., give=..., flag=...)
              need:   nur möglich, wenn man diesen Gegenstand oder dieses Wissen hat
              unless: verschwindet, sobald man es hat
              give:   man bekommt einen Gegenstand   flag: man merkt sich etwas
    checkpoint=True   hier beginnt ein Kapitel; wer erwischt wird, macht hier weiter
    caught=True       erwischt! (nur ein Knopf: nochmal versuchen)
    code=(Lösung, richtig, falsch)   ein Zahlenschloss
    ending="..."      eines der Enden (siehe ENDINGS)

Der Test `test_every_story_ending_can_be_reached` probiert alle Wege aus.
"""

from html import escape

from my_first_app import lobby

CHAPTERS = {1: "Die Zelle", 2: "Der Zellenblock", 3: "Hof und Wäscherei", 4: "Die Mauer"}
ITEMS = ["Löffel", "Draht", "Taschenlampe", "Schlüsselkarte", "Beweisfoto", "Seil", "Uniform", "Fährschlüssel"]
OTTO = "6,1,0,0,6,0,1"  # Ottos Aussehen: Glatze, Sträflingskleidung

# Enden: Kennung -> (Titel, kurze Beschreibung)
ENDINGS = {
    "unschuld": ("Freispruch", "Du hast bewiesen, dass du unschuldig bist."),
    "tunnel": ("Der Maulwurf", "Mit einem Löffel durch die Wand."),
    "waesche": ("Saubere Sache", "Im Wäschewagen hinaus, dank Otto."),
    "dach": ("Über den Dächern", "Am Seil in die Freiheit."),
    "faehre": ("Kapitän Otto", "Ein geheimes Ende: zusammen über das Meer."),
}


def c(text, to, need=None, unless=None, give=None, flag=None):
    return {"text": text, "to": to, "need": need, "unless": unless, "give": give, "flag": flag}


SCENES = {
    # ---------- Kapitel 1: Die Zelle ----------
    "start": {
        "chapter": 1, "art": "zelle", "checkpoint": True,
        "text": "Ein Klirren weckt dich. Gitterstäbe. Eine harte Pritsche. Du bist im Turm von Pippop, "
                "dem Gefängnis der Stadt. Gestern Nacht wurde die Goldene Krone aus dem Museum gestohlen, "
                "und irgendwer hat sie in deinen Rucksack gesteckt. Kommissar Knut hat dich sofort festgenommen. "
                "Aber du warst es nicht!",
        "choices": [c("Dich in der Zelle umsehen", "zelle"), c("Laut nach der Wache rufen", "rufen")],
    },
    "rufen": {
        "chapter": 1, "art": "zelle",
        "text": "\"WAAACHE!\" Ein Wärter schlägt mit dem Schlagstock gegen die Gitter. \"Ruhe! Frühstück gibt es "
                "um sieben.\" Auf der oberen Pritsche brummt jemand verschlafen.",
        "choices": [c("Dich in der Zelle umsehen", "zelle"), c("Wer liegt da oben?", "otto")],
    },
    "zelle": {
        "chapter": 1, "art": "zelle",
        "text": "Eine Pritsche, ein Waschbecken, ein winziges Fenster. Aus dem alten Bettgestell steht ein langer "
                "Draht. Oben schnarcht jemand so laut, dass die Gitter zittern.",
        "choices": [c("Den Draht herausbiegen", "draht", unless="Draht", give="Draht"),
                    c("Den Schnarcher wecken", "otto")],
    },
    "draht": {
        "chapter": 1, "art": "zelle",
        "text": "Mit etwas Ruckeln löst sich ein Stück Draht. Biegsam und stabil. Damit könnte man vielleicht ein "
                "Schloss knacken ...",
        "choices": [c("Den Schnarcher wecken", "otto")],
    },
    "otto": {
        "chapter": 1, "art": "zelle", "otto": True,
        "text": "Ein riesiger Mann mit Glatze blinzelt dich an. \"Ich bin Otto. Sitze seit elf Jahren hier, "
                "wegen Taschendiebstahl. Den hab ich übrigens wirklich gemacht.\" Er grinst. \"Und du? "
                "Du siehst nicht aus wie ein Verbrecher.\"",
        "choices": [c("Ihm die Wahrheit erzählen", "otto_ehrlich"), c("Nichts sagen", "otto_kalt")],
    },
    "otto_ehrlich": {
        "chapter": 1, "art": "zelle", "otto": True,
        "text": "Otto hört genau zu. \"Die Goldene Krone? Komisch. Direktor Graf hat letzte Woche damit geprahlt, "
                "dass er bald sehr reich ist.\" Er kratzt sich am Kopf. \"Wenn du hier raus willst, "
                "brauchst du Freunde. Und einen Beweis.\"",
        "choices": [c("Zum Frühstück", "fruehstueck")],
    },
    "otto_kalt": {
        "chapter": 1, "art": "zelle", "otto": True,
        "text": "Otto zuckt mit den Schultern und dreht sich zur Wand. \"Wie du willst.\"",
        "choices": [c("Zum Frühstück", "fruehstueck")],
    },
    "fruehstueck": {
        "chapter": 1, "art": "kantine", "otto": True,
        "text": "Frühstück im Speisesaal: graue Pampe auf Blechtellern. Neben deinem Teller liegt ein Löffel. "
                "Otto sitzt ganz allein. Ihm hat keiner Brot gegeben.",
        "choices": [c("Den Löffel in den Ärmel schieben", "loeffel", unless="Löffel", give="Löffel"),
                    c("Otto dein Brot geben", "brot", unless="otto_freund", flag="otto_freund"),
                    c("Zurück in die Zelle", "nacht")],
    },
    "loeffel": {
        "chapter": 1, "art": "kantine",
        "text": "Der Löffel verschwindet in deinem Ärmel. Keiner hat etwas gesehen ... hoffentlich.",
        "choices": [c("Weiter", "fruehstueck")],
    },
    "brot": {
        "chapter": 1, "art": "kantine", "otto": True,
        "text": "Otto starrt dich an, dann lacht er laut. \"Du bist in Ordnung!\" Leise sagt er: \"Merk dir eins: "
                "Um Mitternacht wechseln die Wachen. Dann ist der Gang drei Minuten lang leer.\"",
        "flag": "tipp",
        "choices": [c("Weiter", "fruehstueck")],
    },
    # ---------- Kapitel 2: Der Zellenblock ----------
    "nacht": {
        "chapter": 2, "art": "nacht", "checkpoint": True,
        "text": "Nacht. Der Mond scheint durch das Fenster. Draußen klappern Schritte. Wenn du etwas tun willst, "
                "dann jetzt.",
        "choices": [c("Mit dem Draht das Schloss knacken", "schloss", need="Draht"),
                    c("Mit dem Löffel hinter dem Waschbecken graben", "graben", need="Löffel", unless="tunnel"),
                    c("Schlafen und auf den Hofgang warten", "hof")],
    },
    "graben": {
        "chapter": 2, "art": "nacht", "flag": "tunnel",
        "text": "Kratz, kratz. Stunde um Stunde. Hinter dem Waschbecken wird der Putz weich. Das wird ein Tunnel! "
                "Ein Poster von Pippop versteckt das Loch. Fertig ist er noch lange nicht.",
        "choices": [c("Mit dem Draht das Schloss knacken", "schloss", need="Draht"),
                    c("Schlafen und auf den Hofgang warten", "hof")],
    },
    "schloss": {
        "chapter": 2, "art": "gang",
        "text": "Klick! Die Zellentür schwingt auf. Vor dir liegt der lange Gang. Links ein Wachraum mit Licht, "
                "rechts eine dunkle Abstellkammer. Schritte kommen näher!",
        "choices": [c("Sofort losrennen", "erwischt_gang"), c("In der Tür abwarten", "gang"),
                    c("Bis Mitternacht warten, wie Otto gesagt hat", "gang_frei", need="tipp")],
    },
    "erwischt_gang": {
        "chapter": 2, "art": "erwischt", "caught": True,
        "text": "\"HALT!\" Eine Taschenlampe blendet dich. Zwei Wachen bringen dich zurück in die Zelle. "
                "Das war zu schnell.",
    },
    "gang": {
        "chapter": 2, "art": "gang",
        "text": "Die Wache schlurft vorbei, ohne dich zu sehen. Puh. Der Gang ist frei.",
        "choices": [c("In die Abstellkammer", "kammer"), c("Zum Wachraum schleichen", "wachraum")],
    },
    "gang_frei": {
        "chapter": 2, "art": "gang",
        "text": "Punkt Mitternacht: Wachwechsel. Der Gang ist völlig leer. Otto hatte recht!",
        "choices": [c("In die Abstellkammer", "kammer"), c("Zum Wachraum schleichen", "wachraum"),
                    c("Zum Büro des Direktors", "buero_tuer")],
    },
    "gang2": {
        "chapter": 2, "art": "gang",
        "text": "Der Gang ist ruhig. Irgendwo tropft ein Wasserhahn. Wohin jetzt?",
        "choices": [c("In die Abstellkammer", "kammer"), c("Zum Wachraum schleichen", "wachraum"),
                    c("Zum Büro des Direktors", "buero_tuer"), c("Zurück in die Zelle und schlafen", "hof")],
    },
    "kammer": {
        "chapter": 2, "art": "kammer", "flag": "zettel",
        "text": "Besen, Eimer, alte Kisten. Auf einem Regal liegt eine Taschenlampe. An der Wand klebt ein Zettel: "
                "\"Büro Graf: Code ist das Geburtsjahr vom Chef. NICHT vergessen! Gruß, der Hausmeister\"",
        "choices": [c("Die Taschenlampe nehmen", "kammer_lampe", unless="Taschenlampe", give="Taschenlampe"),
                    c("Zurück in den Gang", "gang2")],
    },
    "kammer_lampe": {
        "chapter": 2, "art": "kammer",
        "text": "Du knipst die Taschenlampe kurz an. Sie funktioniert. Schnell wieder aus!",
        "choices": [c("Zurück in den Gang", "gang2")],
    },
    "wachraum": {
        "chapter": 2, "art": "wachraum", "flag": "geburtsjahr",
        "text": "Durch die Glasscheibe siehst du einen Wärter schlafen. Auf dem Tisch: eine Schlüsselkarte, "
                "eine volle Kaffeetasse und eine Geburtstagskarte mit Grafs Foto: \"Alles Gute zum Geburtstag, "
                "Chef! Jahrgang 1971 ist der beste!\" Im Raum ist es stockdunkel.",
        "choices": [c("Im Dunkeln zur Karte tasten", "erwischt_tasse", unless="Schlüsselkarte"),
                    c("Mit der Taschenlampe zur Karte leuchten", "karte", need="Taschenlampe", unless="Schlüsselkarte"),
                    c("Zurück in den Gang", "gang2")],
    },
    "erwischt_tasse": {
        "chapter": 2, "art": "erwischt", "caught": True,
        "text": "KLIRR! Im Dunkeln stößt du die Kaffeetasse um. Der Wärter springt auf und drückt den Alarmknopf. "
                "Hättest du nur Licht gehabt ...",
    },
    "karte": {
        "chapter": 2, "art": "wachraum", "give": "Schlüsselkarte",
        "text": "Du schnappst dir die Schlüsselkarte. Der Wärter murmelt etwas von Kuchen und schläft weiter.",
        "choices": [c("Zurück in den Gang", "gang2")],
    },
    "buero_tuer": {
        "chapter": 2, "art": "buero_tuer", "code": ("1971", "buero", "buero_falsch"),
        "text": "Eine schwere Holztür: DIREKTOR GRAF. Daneben ein Zahlenschloss mit vier Ziffern.",
        "choices": [c("Zurück in den Gang", "gang2")],
    },
    "buero_falsch": {
        "chapter": 2, "art": "buero_tuer",
        "text": "Biep! Falsch. Ein rotes Licht blinkt. Vielleicht steht der Code irgendwo geschrieben?",
        "choices": [c("Nochmal versuchen", "buero_tuer"), c("Zurück in den Gang", "gang2")],
    },
    "buero": {
        "chapter": 2, "art": "buero", "give": "Beweisfoto",
        "text": "Das Büro des Direktors: dicke Teppiche, ein Aquarium, ein Tresor. Auf dem Schreibtisch liegt ein "
                "Foto: Graf, grinsend, mit der Goldenen Krone auf dem Kopf. Aufgenommen gestern Nacht! "
                "Du steckst es ein.",
        "choices": [c("In den Tresor schauen", "tresor", unless="krone_gesehen"),
                    c("Schnell zurück in die Zelle", "hof")],
    },
    "tresor": {
        "chapter": 2, "art": "buero", "flag": "krone_gesehen",
        "text": "Der Tresor ist nicht abgeschlossen. Darin funkelt die Goldene Krone! Graf hat sie selbst "
                "gestohlen und dir untergeschoben.",
        "choices": [c("Die Krone mitnehmen", "erwischt_alarm"), c("Alles so lassen und zurück in die Zelle", "hof")],
    },
    "erwischt_alarm": {
        "chapter": 2, "art": "erwischt", "caught": True,
        "text": "Kaum hebst du die Krone an, heult eine Sirene los. Der Tresor hatte eine Alarmanlage. "
                "Jetzt sieht es so aus, als wolltest du sie wieder stehlen!",
    },
    # ---------- Kapitel 3: Hof und Wäscherei ----------
    "hof": {
        "chapter": 3, "art": "hof", "checkpoint": True,
        "text": "Hofgang. Die Sonne brennt. Hohe Mauern, Stacheldraht, oben auf dem Turm ein Wachposten. "
                "In der Ecke trainieren Häftlinge, hinten dampft die Wäscherei.",
        "choices": [c("Zu den Sportlern", "sport"), c("In die Wäscherei", "waescherei"),
                    c("Zu Otto an die Mauer", "otto_hof", need="otto_freund"),
                    c("Zu Otto an die Mauer", "otto_kalt_hof", unless="otto_freund"),
                    c("Es wird Abend: Zeit für den Ausbruch", "mauer")],
    },
    "sport": {
        "chapter": 3, "art": "sport",
        "text": "Ein Muskelprotz namens Rocky stemmt Gewichte. \"Du willst das Kletterseil aus der Turnhalle? "
                "Gewinn gegen mich im Armdrücken. Oder du gibst mir einen Monat lang deinen Pudding.\"",
        "choices": [c("Armdrücken!", "verloren", unless="Seil"),
                    c("Den Pudding versprechen", "seil", unless="Seil", give="Seil"),
                    c("Zurück auf den Hof", "hof")],
    },
    "verloren": {
        "chapter": 3, "art": "sport",
        "text": "Rocky drückt deinen Arm auf den Tisch, bevor du \"Pippop\" sagen kannst. Alle lachen.",
        "choices": [c("Weiter", "sport")],
    },
    "seil": {
        "chapter": 3, "art": "sport",
        "text": "Rocky grinst. \"Deal.\" Unter seinem Handtuch zieht er ein langes, festes Seil hervor.",
        "choices": [c("Zurück auf den Hof", "hof")],
    },
    "waescherei": {
        "chapter": 3, "art": "waescherei",
        "text": "Riesige Waschmaschinen rumpeln. An der Tür steht ein Wäschewagen, gleich wird er zum "
                "Lieferwagen hinausgeschoben. An einem Haken hängen alte Wärter-Uniformen.",
        "choices": [c("Eine Uniform nehmen", "uniform", unless="Uniform", give="Uniform"),
                    c("Die Taschen der Uniformen durchsuchen", "taschen", unless="Fährschlüssel"),
                    c("In den Wäschewagen klettern", "wagen", need="otto_freund"),
                    c("In den Wäschewagen klettern", "erwischt_wagen", unless="otto_freund"),
                    c("Zurück auf den Hof", "hof")],
    },
    "uniform": {
        "chapter": 3, "art": "waescherei",
        "text": "Die Uniform ist zwei Nummern zu groß. Mit hochgekrempelten Ärmeln geht es aber.",
        "choices": [c("Weiter", "waescherei")],
    },
    "taschen": {
        "chapter": 3, "art": "waescherei", "give": "Fährschlüssel",
        "text": "In einer alten Jacke klimpert etwas: ein rostiger Schlüssel mit Anhänger. "
                "\"FÄHRE. Nur für Personal.\"",
        "choices": [c("Weiter", "waescherei")],
    },
    "erwischt_wagen": {
        "chapter": 3, "art": "erwischt", "caught": True,
        "text": "Du kauerst unter der Wäsche. Ein Wärter stochert mit dem Stock hinein. \"Na, wen haben wir denn "
                "da?\" Allein schafft man das nicht. Jemand müsste die Wache ablenken ...",
    },
    "wagen": {
        "chapter": 3, "art": "waescherei", "otto": True,
        "text": "Otto zwinkert dir zu und dreht eine Waschmaschine voll auf. SCHAUM! Überall Schaum! "
                "Alle Wachen rennen hin. Niemand prüft den Wäschewagen, als er hinausrollt ...",
        "choices": [c("Ganz still liegen bleiben", "ende_waesche")],
    },
    "otto_kalt_hof": {
        "chapter": 3, "art": "hof", "otto": True,
        "text": "Otto ignoriert dich. \"Jetzt brauchst du mich, was?\" Vielleicht warst du nicht nett genug.",
        "choices": [c("Dich entschuldigen und ihm deinen Nachtisch geben", "otto_versoehnt", flag="otto_freund"),
                    c("Zurück auf den Hof", "hof")],
    },
    "otto_versoehnt": {
        "chapter": 3, "art": "hof", "otto": True,
        "text": "Otto brummt, dann klopft er dir auf die Schulter. \"Schon gut. Wir sitzen im selben Boot.\"",
        "choices": [c("Weiter", "otto_hof")],
    },
    "otto_hof": {
        "chapter": 3, "art": "hof", "otto": True,
        "text": "Otto flüstert: \"Ich hab gehört, du willst raus. Nimm mich mit. Elf Jahre sind genug. "
                "Hinter der Mauer liegt der Anleger der Personalfähre. Wer einen Schlüssel hat und wie ein "
                "Wärter aussieht, ist in zehn Minuten im Hafen.\"",
        "choices": [c("Otto mitnehmen", "otto_mit", unless="otto_mit", flag="otto_mit"),
                    c("Zurück auf den Hof", "hof")],
    },
    "otto_mit": {
        "chapter": 3, "art": "hof", "otto": True,
        "text": "Otto strahlt. \"Abgemacht, Partner!\"",
        "choices": [c("Zurück auf den Hof", "hof")],
    },
    # ---------- Kapitel 4: Die Mauer ----------
    "mauer": {
        "chapter": 4, "art": "mauer", "checkpoint": True,
        "text": "Abend. Morgen früh ist die große Kontrolle, dann fliegt alles auf. Heute Nacht musst du es "
                "schaffen. Wie willst du hier raus?",
        "choices": [c("Kommissar Knut den Beweis zeigen", "knut", need="Beweisfoto"),
                    c("Durch den Tunnel hinter dem Waschbecken", "tunnel", need="tunnel"),
                    c("Aufs Dach und am Seil hinunter", "dachtuer", need="Seil"),
                    c("Mit Otto zur Fähre", "steg", need="otto_mit"),
                    c("Zurück auf den Hof", "hof")],
    },
    "knut": {
        "chapter": 4, "art": "buero",
        "text": "Du verlangst Kommissar Knut. Er kommt, müde und schlecht gelaunt. Du legst ihm das Foto hin. "
                "Knut wird blass. \"Das ... ist Graf. Mit der Krone.\"",
        "choices": [c("Ihm sagen, wo die Krone versteckt ist", "ende_unschuld", need="krone_gesehen"),
                    c("Ihm nur das Foto geben", "knut_zweifel", unless="krone_gesehen")],
    },
    "knut_zweifel": {
        "chapter": 4, "art": "buero",
        "text": "Knut runzelt die Stirn. \"Ein Foto allein beweist nichts. Wo ist die Krone jetzt?\" Er geht. "
                "Du hättest im Büro genauer hinschauen sollen.",
        "choices": [c("Einen anderen Weg suchen", "mauer")],
    },
    "tunnel": {
        "chapter": 4, "art": "tunnel",
        "text": "Nacht für Nacht hast du gegraben. Heute bricht der Löffel durch: frische Luft! "
                "Der Tunnel endet ... genau neben dem Hundezwinger. Der Wachhund schnarcht.",
        "choices": [c("Ganz langsam vorbeikriechen", "ende_tunnel"), c("Schnell rennen", "erwischt_hund")],
    },
    "erwischt_hund": {
        "chapter": 4, "art": "erwischt", "caught": True,
        "text": "WUFF! WUFF! Der Hund ist sofort wach. Scheinwerfer gehen an. Zurück in die Zelle.",
    },
    "dachtuer": {
        "chapter": 4, "art": "dach",
        "text": "Die Treppe führt zur Tür aufs Dach. Daneben ein Kartenleser mit rotem Licht.",
        "choices": [c("Die Schlüsselkarte durchziehen", "dach", need="Schlüsselkarte"),
                    c("Die Tür aufbrechen", "erwischt_dach"), c("Zurück", "mauer")],
    },
    "erwischt_dach": {
        "chapter": 4, "art": "erwischt", "caught": True,
        "text": "KRACH! Die Tür hält, aber der Lärm weckt den ganzen Turm. Ohne Karte geht das nicht.",
    },
    "dach": {
        "chapter": 4, "art": "dach",
        "text": "Wind pfeift über das Dach. Unten glitzern die Lichter von Pippop. Der Suchscheinwerfer dreht "
                "langsam seine Runden. Du knotest das Seil am Geländer fest.",
        "choices": [c("Warten, bis das Licht vorbei ist, dann abseilen", "ende_dach"),
                    c("Sofort abseilen", "erwischt_licht")],
    },
    "erwischt_licht": {
        "chapter": 4, "art": "erwischt", "caught": True,
        "text": "Mitten an der Mauer erwischt dich der Scheinwerfer. \"DA HÄNGT JEMAND!\" Geduld wäre besser gewesen.",
    },
    "steg": {
        "chapter": 4, "art": "steg", "otto": True,
        "text": "Ihr schleicht zum Anleger. Dort schaukelt die kleine Personalfähre. Ein Wärter bewacht den Steg.",
        "choices": [c("In der Uniform ganz ruhig vorbeigehen", "steg2", need="Uniform"),
                    c("Vorbeischleichen", "erwischt_steg"), c("Zurück zur Mauer", "mauer")],
    },
    "erwischt_steg": {
        "chapter": 4, "art": "erwischt", "caught": True,
        "text": "Die Holzbretter knarren. \"Wer da?\" Der Wärter leuchtet euch direkt ins Gesicht. Zurück in die Zelle.",
    },
    "steg2": {
        "chapter": 4, "art": "steg", "otto": True,
        "text": "\"'n Abend, Kollege.\" Der Wärter nickt dir zu. Otto versteckt sich unter einer Plane im Boot. "
                "Der Motor der Fähre ist abgeschlossen.",
        "choices": [c("Mit dem Fährschlüssel starten", "ende_faehre", need="Fährschlüssel"),
                    c("Mit dem Draht kurzschließen", "erwischt_motor", need="Draht"),
                    c("Leise zurück zur Mauer", "mauer")],
    },
    "erwischt_motor": {
        "chapter": 4, "art": "erwischt", "caught": True,
        "text": "Funken sprühen, der Motor heult auf und geht wieder aus. Der Wärter dreht sich um. So klappt das nicht.",
    },
    # ---------- Enden ----------
    "ende_unschuld": {
        "chapter": 4, "art": "frei", "ending": "unschuld",
        "text": "Am nächsten Morgen öffnet Knut den Tresor vor Zeugen. Direktor Graf wird abgeführt, die Krone "
                "kommt zurück ins Museum. Knut entschuldigt sich bei dir. Du gehst durch das Haupttor, ganz "
                "offiziell, und Otto winkt dir vom Fenster aus zu. Das beste Ende!",
    },
    "ende_tunnel": {
        "chapter": 4, "art": "frei", "ending": "tunnel",
        "text": "Du kriechst am schnarchenden Hund vorbei, über die Wiese, bis zum Hafen. Die Sonne geht auf. "
                "Frei! Aber jetzt bist du für immer auf der Flucht ...",
    },
    "ende_waesche": {
        "chapter": 4, "art": "frei", "ending": "waesche",
        "text": "Der Wagen rumpelt in den Lieferwagen. An der ersten Ampel springst du heraus, mitten in der "
                "Altstadt. Otto hat dich gerettet. Eines Tages holst du ihn da raus.",
    },
    "ende_dach": {
        "chapter": 4, "art": "frei", "ending": "dach",
        "text": "Das Licht gleitet vorbei. Meter für Meter seilst du dich ab und landest weich in einem "
                "Heuhaufen. Über den Dächern von Pippop geht die Sonne auf.",
    },
    "ende_faehre": {
        "chapter": 4, "art": "frei", "ending": "faehre", "otto": True,
        "text": "Der Motor tuckert los. Otto lacht wie ein Kind, als die Lichter vom Hafen näherkommen. "
                "\"Elf Jahre, und jetzt das!\" Ihr seid frei. Zusammen.",
    },
}


# ---------- Spiellogik ----------

def fresh(old=None):
    """Neues Spiel. Was man schon gesehen und erreicht hat, bleibt."""
    old = old or {}
    state = {"scene": "start", "items": [], "flags": [], "checkpoint": None,
             "seen": list(old.get("seen", [])), "endings": list(old.get("endings", []))}
    arrive(state, "start")
    return state


def has(state, thing):
    return thing in state["items"] or thing in state["flags"]


def scene(state):
    return SCENES[state["scene"]]


def options(state):
    """Die Knöpfe der aktuellen Szene: [(Nummer, Text, möglich?)].

    Fehlt ein Gegenstand, ist der Knopf sichtbar aber gesperrt. Fehlendes Wissen versteckt den Knopf.
    """
    result = []
    for number, choice in enumerate(scene(state).get("choices", [])):
        if choice["unless"] and has(state, choice["unless"]):
            continue
        need = choice["need"]
        if need and not has(state, need):
            if need in ITEMS:
                result.append((number, f"{choice['text']} (fehlt: {need})", False))
            continue
        result.append((number, choice["text"], True))
    return result


def arrive(state, to):
    """In eine Szene gehen. Gibt zurück: (neue Szene?, neues Ende oder None)."""
    state["scene"] = to
    here = SCENES[to]
    if here.get("give") and here["give"] not in state["items"]:
        state["items"].append(here["give"])
    if here.get("flag") and here["flag"] not in state["flags"]:
        state["flags"].append(here["flag"])
    if here.get("checkpoint"):
        state["checkpoint"] = {"scene": to, "items": list(state["items"]), "flags": list(state["flags"])}
    new_scene = to not in state["seen"]
    if new_scene:
        state["seen"].append(to)
    new_ending = None
    if here.get("ending") and here["ending"] not in state["endings"]:
        new_ending = here["ending"]
        state["endings"].append(new_ending)
    return new_scene, new_ending


def choose(state, number):
    """Einen Knopf drücken."""
    choice = scene(state)["choices"][number]
    if choice["give"] and choice["give"] not in state["items"]:
        state["items"].append(choice["give"])
    if choice["flag"] and choice["flag"] not in state["flags"]:
        state["flags"].append(choice["flag"])
    return arrive(state, choice["to"])


def try_code(state, text):
    """Eine Zahl am Zahlenschloss eingeben."""
    answer, right, wrong = scene(state)["code"]
    return arrive(state, right if text.strip() == answer else wrong)


def retry(state):
    """Nach dem Erwischtwerden: zurück zum Anfang des Kapitels, mit den Sachen von damals."""
    saved = state["checkpoint"] or {"scene": "start", "items": [], "flags": []}
    state["items"] = list(saved["items"])
    state["flags"] = list(saved["flags"])
    state["scene"] = saved["scene"]


def chapter_name(state):
    number = scene(state)["chapter"]
    return f"KAPITEL {number}: {CHAPTERS[number].upper()}"


# ---------- Bilder (160 x 90 Pixel, aus Rechtecken) ----------

R = lobby.rect


def _bars(x0, x1, y0, y1, color="#5b6070"):
    return [R(x, y0, 2, y1 - y0, color) for x in range(x0, x1, 9)] + [R(x0, y0, x1 - x0, 2, color)]


def _art_zelle(night=False):
    wall, floor = ("#1d2033", "#14151f") if night else ("#5a5f73", "#3a3d4c")
    parts = [R(0, 0, 160, 90, wall), R(0, 70, 160, 20, floor)]
    parts += [R(x, y, 14, 1, "#00000033") for y in range(8, 70, 9) for x in range((y // 9 % 2) * 7, 160, 14)]
    parts += [R(66, 10, 24, 16, "#0d1030" if night else "#9fd6ff")] + _bars(66, 92, 10, 26, "#2a2d3a")
    if night:
        parts += [R(80, 13, 5, 5, "#fff6c8"), R(60, 26, 36, 44, "#fff6c814")]
    parts += [R(8, 50, 40, 6, "#7a5a3a"), R(8, 56, 3, 14, "#4a3420"), R(45, 56, 3, 14, "#4a3420"),
              R(10, 46, 12, 5, "#e9e9e9"), R(8, 28, 40, 5, "#7a5a3a"), R(8, 33, 3, 23, "#4a3420"),
              R(45, 33, 3, 23, "#4a3420"), R(122, 46, 16, 6, "#c9ced8"), R(128, 52, 4, 18, "#9aa0ad")]
    parts += _bars(100, 160, 0, 90, "#2a2d3a")
    return parts


def _art_kantine():
    parts = [R(0, 0, 160, 90, "#6b6f5a"), R(0, 66, 160, 24, "#4a4c3d"), R(0, 30, 160, 3, "#8a8e74")]
    for x in (14, 86):
        parts += [R(x, 56, 60, 5, "#8a6a42"), R(x + 4, 61, 3, 9, "#5a4428"), R(x + 53, 61, 3, 9, "#5a4428")]
        parts += [R(x + 8 + i * 16, 52, 10, 4, "#c9ced8") for i in range(3)]
        parts += [R(x + 10 + i * 16, 51, 6, 2, "#9a9f86") for i in range(3)]
    parts += [R(30, 50, 1, 4, "#eef1f6"), R(60, 8, 40, 14, "#2a2d22"), R(64, 12, 32, 6, "#ffd93b")]
    return parts


def _art_gang():
    parts = [R(0, 0, 160, 90, "#2b2e40"), R(0, 70, 160, 20, "#1b1d29")]
    for x in range(6, 160, 38):
        parts += [R(x, 24, 24, 46, "#3d4157")] + _bars(x, x + 24, 24, 70, "#5b6070")
    parts += [R(0, 0, 160, 6, "#1b1d29"), R(76, 6, 8, 4, "#ffe9a8"), R(60, 10, 40, 60, "#ffe9a80d")]
    return parts


def _art_kammer():
    parts = [R(0, 0, 160, 90, "#2a2230"), R(0, 72, 160, 18, "#1a1520")]
    for y in (30, 50):
        parts += [R(90, y, 60, 3, "#6b4a2a")]
    parts += [R(96, 22, 12, 8, "#8a5a2b"), R(120, 42, 16, 8, "#5a7a8a"), R(100, 44, 10, 6, "#ffd93b"),
              R(20, 40, 3, 32, "#a87a4a"), R(14, 66, 16, 6, "#c9a36a"), R(40, 58, 14, 14, "#7f8a9c"),
              R(58, 20, 18, 14, "#f0e6c8"), R(60, 23, 14, 1, "#555"), R(60, 26, 10, 1, "#555"),
              R(60, 29, 12, 1, "#555")]
    return parts


def _art_wachraum():
    parts = [R(0, 0, 160, 90, "#1b1f2e"), R(0, 70, 160, 20, "#12141f"), R(30, 14, 100, 40, "#0b0d16"),
             R(30, 14, 100, 2, "#5b6070"), R(30, 52, 100, 2, "#5b6070"), R(50, 46, 60, 6, "#6b4a2a"),
             R(58, 38, 10, 8, "#e74c3c"), R(60, 34, 6, 4, "#f6cfae"), R(84, 42, 6, 4, "#eef1f6"),
             R(96, 43, 8, 3, "#5ff2ff"), R(70, 43, 6, 3, "#ffd93b")]
    return parts


def _art_buero(door=False):
    if door:
        return [R(0, 0, 160, 90, "#3a2a22"), R(0, 72, 160, 18, "#2a1d16"), R(56, 14, 44, 58, "#6b3f22"),
                R(60, 18, 36, 24, "#7d4a28"), R(60, 46, 36, 22, "#7d4a28"), R(64, 26, 28, 6, "#ffd93b"),
                R(104, 36, 12, 18, "#1a1a22"), R(106, 38, 8, 4, "#5ff2ff"), R(106, 44, 2, 2, "#fff"),
                R(110, 44, 2, 2, "#fff"), R(106, 48, 2, 2, "#fff"), R(110, 48, 2, 2, "#fff"), R(92, 46, 3, 6, "#ffd93b")]
    return [R(0, 0, 160, 90, "#4a2a2a"), R(0, 68, 160, 22, "#8a2a3a"), R(0, 68, 160, 2, "#ffd93b"),
            R(10, 20, 40, 26, "#1f6f8b"), R(12, 22, 36, 22, "#5ff2ff55"), R(20, 30, 4, 2, "#ff8a4c"),
            R(34, 36, 4, 2, "#ffd93b"), R(60, 50, 60, 6, "#6b3f22"), R(64, 56, 4, 12, "#4a2a16"),
            R(112, 56, 4, 12, "#4a2a16"), R(80, 44, 12, 6, "#f0e6c8"), R(128, 34, 24, 34, "#5b6070"),
            R(132, 38, 16, 26, "#3d4157"), R(138, 48, 4, 4, "#ffd93b"), R(136, 42, 8, 4, "#ffd93b")]


def _art_hof():
    parts = [R(0, 0, 160, 50, "#7cc4ff"), R(0, 0, 160, 14, "#5fb4ff"), R(130, 6, 10, 10, "#ffe45f"),
             R(0, 30, 160, 42, "#9a9fae"), R(0, 72, 160, 18, "#c9a36a")]
    parts += [R(x, 26, 2, 4, "#5b6070") for x in range(0, 160, 6)] + [R(0, 28, 160, 1, "#5b6070")]
    parts += [R(10, 6, 20, 66, "#6b7080"), R(6, 2, 28, 6, "#4a4e63"), R(16, 10, 8, 6, "#ffe66a"),
              R(120, 52, 30, 20, "#8a8e9a"), R(124, 46, 22, 6, "#6b7080"), R(130, 40, 4, 8, "#c9ced8"),
              R(132, 36, 6, 4, "#eef1f6"), R(60, 64, 18, 2, "#555"), R(58, 60, 4, 8, "#333"), R(76, 60, 4, 8, "#333")]
    return parts


def _art_sport():
    parts = [R(0, 0, 160, 90, "#5a4a6a"), R(0, 70, 160, 20, "#3a2f48"), R(30, 20, 100, 4, "#8a7aa8")]
    parts += [R(20, 56, 40, 4, "#999"), R(16, 50, 6, 16, "#222"), R(58, 50, 6, 16, "#222"),
              R(100, 54, 40, 6, "#8a5a2b"), R(104, 60, 3, 10, "#5a3a1e"), R(133, 60, 3, 10, "#5a3a1e"),
              R(80, 10, 3, 60, "#c9a36a"), R(76, 66, 12, 4, "#c9a36a")]
    return parts


def _art_waescherei():
    parts = [R(0, 0, 160, 90, "#6aa0b0"), R(0, 70, 160, 20, "#3f6670")]
    for x in (8, 42, 76):
        parts += [R(x, 34, 28, 36, "#e9edf5"), R(x + 6, 42, 16, 16, "#2f7fc1"), R(x + 9, 45, 10, 10, "#9fd6ff"),
                  R(x + 3, 37, 4, 2, "#e74c3c")]
    parts += [R(116, 48, 34, 20, "#8a8e9a"), R(118, 42, 30, 8, "#fff"), R(122, 68, 4, 4, "#222"),
              R(140, 68, 4, 4, "#222"), R(118, 8, 3, 30, "#555"), R(124, 12, 10, 22, "#22386b"),
              R(138, 12, 10, 22, "#22386b")]
    parts += [R(10 + i * 30, 6 + i % 2 * 4, 6, 6, "#ffffff66") for i in range(4)]
    return parts


def _art_mauer():
    parts = [R(0, 0, 160, 90, "#1a1240"), R(0, 50, 160, 40, "#2a2238")]
    parts += [R((i * 37) % 160, (i * 13) % 40, 1, 1, "#fff") for i in range(30)]
    parts += [R(0, 30, 160, 44, "#4a4e63")] + [R(x, 28, 2, 3, "#888") for x in range(0, 160, 5)]
    parts += [R(x, y, 18, 1, "#3a3d4f") for y in range(36, 74, 8) for x in range((y // 8 % 2) * 9, 160, 18)]
    parts += [R(110, 4, 22, 70, "#5b6078"), R(106, 0, 30, 6, "#31344a"), R(116, 8, 10, 6, "#ffe66a"),
              R(40, 14, 70, 16, "#fff6c81a"), R(0, 74, 160, 16, "#1b1d29")]
    return parts


def _art_tunnel():
    parts = [R(0, 0, 160, 90, "#2a1a10"), R(20, 20, 120, 60, "#140c07"), R(30, 30, 100, 44, "#0a0604")]
    parts += [R((i * 23) % 140 + 10, (i * 17) % 60 + 10, 3, 2, "#4a3020") for i in range(24)]
    parts += [R(72, 6, 16, 12, "#7cc4ff"), R(74, 8, 4, 4, "#fff")]
    return parts


def _art_dach():
    parts = [R(0, 0, 160, 90, "#0d0b2a")] + [R((i * 31) % 160, (i * 11) % 50, 1, 1, "#fff") for i in range(40)]
    parts += [R(0, 60, 160, 30, "#2a1c46")]
    parts += [R(x, 60 - (x * 7) % 24, 14, (x * 7) % 24 + 4, "#1b1238") for x in range(0, 160, 16)]
    parts += [R(x + 4, 66, 2, 2, "#ffb347") for x in range(0, 160, 11)]
    parts += [R(0, 54, 70, 6, "#5b6078"), R(0, 50, 70, 2, "#888"), R(62, 40, 2, 14, "#888"),
              R(64, 44, 1, 40, "#c9a36a"), R(100, 0, 26, 90, "#fff6c812")]
    return parts


def _art_steg():
    parts = [R(0, 0, 160, 50, "#1a1240"), R(0, 50, 160, 40, "#123a5a")]
    parts += [R((i * 29) % 160, (i * 7) % 40, 1, 1, "#fff") for i in range(30)]
    parts += [R((i * 41) % 150, 56 + i * 5 % 30, 8, 1, "#5ff2ff55") for i in range(14)]
    parts += [R(0, 58, 70, 4, "#6b4a2a"), R(10, 62, 3, 20, "#4a3420"), R(50, 62, 3, 20, "#4a3420"),
              R(84, 54, 56, 10, "#e9edf5"), R(90, 46, 26, 8, "#ffffff"), R(94, 48, 6, 4, "#5ff2ff"),
              R(84, 62, 56, 3, "#e74c3c"), R(140, 20, 4, 30, "#888"), R(132, 14, 20, 6, "#ffe66a")]
    return parts


def _art_frei():
    parts = [R(0, i * 7, 160, 7, color) for i, color in
             enumerate(["#2d1664", "#4e1f75", "#7d2a7c", "#b53d73", "#e45d5e", "#ff8a4c", "#ffb85a", "#ffd27a"])]
    parts += [R(66, 44, 28, 14, "#ffe45f"), R(70, 40, 20, 4, "#ffe45f"), R(0, 56, 160, 34, "#3ec45a"),
              R(0, 56, 160, 3, "#7be08a"), R(120, 30, 20, 26, "#4a4e63"), R(126, 24, 8, 6, "#31344a")]
    parts += [lobby.firework(30 + i * 34, 16 + i % 2 * 8, ["#ffd93b", "#5ff2ff", "#ff5dd0", "#fff"][i % 4], i * 0.6)
              for i in range(4)]
    return parts


def _art_erwischt():
    return [R(0, 0, 160, 90, "#3a0a12"), R(0, 70, 160, 20, "#1a0408"), R(60, 0, 40, 90, "#ffe9a822"),
            lobby.blink(74, 6, 12, "#ff2a3a", 0.6), R(72, 4, 16, 2, "#555")] + _bars(0, 160, 0, 90, "#1a1a22")


ART = {
    "zelle": _art_zelle, "nacht": lambda: _art_zelle(night=True), "kantine": _art_kantine, "gang": _art_gang,
    "kammer": _art_kammer, "wachraum": _art_wachraum, "buero_tuer": lambda: _art_buero(door=True),
    "buero": _art_buero, "hof": _art_hof, "sport": _art_sport, "waescherei": _art_waescherei,
    "mauer": _art_mauer, "tunnel": _art_tunnel, "dach": _art_dach, "steg": _art_steg, "frei": _art_frei,
    "erwischt": _art_erwischt,
}


def scene_html(state, look):
    """Das Bild der Szene mit deiner Figur (und Otto, wenn er dabei ist)."""
    here = scene(state)
    background = lobby.svg_url(160, 90, ART[here["art"]](), fit="xMidYMid slice")
    people = f'<div style="width:64px;height:96px;background:url(&quot;{lobby.figure_url(look)}&quot;) center/contain no-repeat"></div>'
    if here.get("otto"):
        people += (f'<div style="width:72px;height:108px;background:url(&quot;{lobby.figure_url(OTTO)}&quot;) '
                   f'center/contain no-repeat;transform:scaleX(-1)"></div>')
    return (f'<div style="position:relative;aspect-ratio:16/8;max-height:340px;width:100%;border:4px solid #fff;'
            f'box-shadow:0 0 0 4px #ff3d81,0 0 0 8px #000;background:#000 url(&quot;{background}&quot;) '
            f'center/cover;image-rendering:pixelated">'
            f'<div style="position:absolute;left:0;right:0;bottom:4%;display:flex;justify-content:center;'
            f'align-items:flex-end;gap:18px">{people}</div>'
            f'<div style="position:absolute;left:8px;top:4px;font-size:20px;color:#ffd93b;'
            f'text-shadow:2px 2px 0 #000">{escape(chapter_name(state))}</div></div>')
