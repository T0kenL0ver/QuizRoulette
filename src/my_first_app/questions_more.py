"""Noch mehr Fragen, nach Themen sortiert. Format pro Zeile: ANTWORT|Seltenheit|Frage"""

BLOCKS = {
"musik": """
GITARRE|1|Welches Instrument hat meistens sechs Saiten und ein Schallloch?
SCHLAGZEUG|1|Wie nennt man Trommeln und Becken, die eine Person zusammen spielt?
MOZART|1|Wer komponierte die Oper Die Zauberflöte?
BEETHOVEN|1|Wer komponierte die Ode an die Freude?
BEATLES|1|Welche Band aus Liverpool sang Yesterday?
DIRIGENT|1|Wie heißt die Person, die ein Orchester leitet?
FLOETE|1|Mit welchem Instrument lockte der Rattenfänger von Hameln die Kinder an?
HARFE|1|Welches große Saiteninstrument wird gezupft und steht aufrecht auf dem Boden?
VIVALDI|2|Wer komponierte Die vier Jahreszeiten?
OKTAVE|2|Wie heißt das Intervall zwischen zwei Tönen mit gleichem Namen?
METRONOM|2|Welches Gerät gibt beim Üben den Takt vor?
SAXOPHON|2|Welches Instrument erfand Adolphe Sax?
DUDELSACK|1|Welches Blasinstrument mit Luftsack gilt als typisch schottisch?
SOPRAN|2|Wie heißt die höchste Stimmlage beim Gesang?
FORTE|2|Welches italienische Wort bedeutet in Noten laut?
BOLERO|2|Wie heißt das berühmte Orchesterstück von Ravel mit immer gleichem Rhythmus?
SITAR|3|Welches indische Saiteninstrument machte Ravi Shankar weltweit bekannt?
THEREMIN|3|Welches Instrument spielt man, ohne es zu berühren?
SMETANA|3|Wer komponierte Die Moldau?
DIDGERIDOO|2|Welches lange Blasinstrument stammt von den Ureinwohnern Australiens?
FAGOTT|3|Welches tiefe Holzblasinstrument spielt in Peter und der Wolf den Großvater?
REGGAE|2|Mit welcher Musikrichtung wurde Bob Marley berühmt?
TANGO|1|Welcher Tanz stammt aus Argentinien und Uruguay?
WALZER|1|Welcher Tanz im Dreivierteltakt ist typisch für Wien?
""",
"film": """
SHREK|1|Welcher grüne Oger lebt in einem Sumpf?
SIMBA|1|Wie heißt der junge Löwe in Der König der Löwen?
NEMO|1|Wie heißt der kleine Clownfisch, den sein Vater sucht?
TITANIC|1|In welchem Film sinkt ein Luxusschiff nach einem Zusammenstoß mit einem Eisberg?
HOGWARTS|1|Wie heißt die Zauberschule von Harry Potter?
YODA|1|Wie heißt der kleine grüne Jedi-Meister?
BATMAN|1|Welcher Held beschützt Gotham City?
ELSA|1|Wie heißt die Eiskönigin im Disney-Film?
SPIELBERG|2|Wer führte Regie bei Der weiße Hai und Jurassic Park?
HITCHCOCK|2|Welcher Regisseur drehte Psycho und Die Vögel?
GOLLUM|1|Welche Figur nennt den Ring ihren Schatz?
MATRIX|2|In welchem Film wählt Neo zwischen einer roten und einer blauen Pille?
PIXAR|2|Welches Studio drehte Toy Story?
OSCAR|1|Wie heißt der berühmteste Filmpreis aus Hollywood?
SPRINGFIELD|1|In welcher Stadt leben die Simpsons?
PANDORA|2|Wie heißt der Mond, auf dem der Film Avatar spielt?
WAKANDA|2|Aus welchem erfundenen Land stammt Black Panther?
CHAPLIN|2|Welcher Stummfilmstar spielte den Tramp mit Melone und Stock?
INCEPTION|2|In welchem Film von Christopher Nolan steigen Diebe in Träume ein?
METROPOLIS|3|Wie heißt der berühmte Stummfilm von Fritz Lang aus dem Jahr 1927?
TATOOINE|3|Auf welchem Wüstenplaneten wuchs Luke Skywalker auf?
KUBRICK|3|Wer führte Regie bei 2001: Odyssee im Weltraum?
GODZILLA|1|Welches Riesenmonster aus Japan zerstört gern Tokio?
HOBBIT|1|Welche Art von Wesen ist Frodo?
TOTORO|3|Wie heißt der große Waldgeist aus dem Anime von Hayao Miyazaki?
""",
"essen": """
SUSHI|1|Welches japanische Gericht besteht aus gesäuertem Reis, oft mit rohem Fisch?
PAELLA|1|Wie heißt die spanische Reispfanne mit Safran?
KAKAO|1|Aus welchen Bohnen wird Schokolade hergestellt?
HONIG|1|Was stellen Bienen aus Nektar her?
SAFRAN|2|Welches Gewürz aus Krokusfäden gilt als das teuerste?
TOFU|1|Wie heißt der Quark aus Sojabohnen?
AVOCADO|1|Welche Frucht ist die Hauptzutat von Guacamole?
KICHERERBSE|2|Aus welcher Hülsenfrucht wird Hummus gemacht?
BASILIKUM|1|Welches Kraut ist die Hauptzutat von grünem Pesto?
PARMESAN|1|Wie heißt der harte italienische Reibekäse aus der Region um Parma?
KIMCHI|2|Wie heißt der scharf eingelegte Kohl aus Korea?
VANILLE|2|Welches Gewürz wird aus den Schoten einer Orchidee gewonnen?
WASABI|2|Wie heißt die scharfe grüne Paste zum Sushi?
MARZIPAN|1|Welche Süßigkeit besteht vor allem aus Mandeln und Zucker?
MOZZARELLA|1|Welcher weiche Käse gehört traditionell auf die Pizza Margherita?
BAGUETTE|1|Wie heißt das lange, dünne Weißbrot aus Frankreich?
GAZPACHO|2|Wie heißt die kalte spanische Gemüsesuppe?
INGWER|1|Welche scharfe Knolle steckt in Ginger Ale?
DURIAN|3|Welche stachelige Frucht aus Asien ist wegen ihres Geruchs berüchtigt?
KURKUMA|2|Welches Gewürz gibt Curry seine gelbe Farbe?
AGAVE|3|Aus welcher Pflanze wird Tequila gebrannt?
BORSCHTSCH|2|Wie heißt die rote Suppe aus Roter Bete?
PRALINE|1|Wie nennt man ein kleines gefülltes Stück Schokolade?
QUINOA|3|Welches Korn aus den Anden wird auch Inkareis genannt?
CROISSANT|1|Welches französische Gebäck aus Blätterteig hat die Form eines Hörnchens?
""",
"tiere": """
GIRAFFE|1|Welches Landtier ist das höchste?
ELEFANT|1|Welches Landtier ist das schwerste?
GEPARD|1|Welches Landtier läuft auf kurzen Strecken am schnellsten?
BLAUWAL|1|Welches ist das größte Tier der Erde?
PINGUIN|1|Welcher Vogel trägt einen Frack und kann nicht fliegen, aber gut tauchen?
KOALA|1|Welches Beuteltier frisst vor allem Eukalyptusblätter?
FLEDERMAUS|1|Welches Säugetier kann aktiv fliegen?
OKTOPUS|1|Welches Meerestier hat drei Herzen und acht Arme?
KOLIBRI|1|Welcher winzige Vogel kann rückwärts fliegen?
FAULTIER|1|Welches Tier bewegt sich so langsam, dass Algen im Fell wachsen?
KAMEL|1|Welches Wüstentier speichert Fett in seinen Höckern?
AXOLOTL|2|Welcher mexikanische Lurch kann ganze Beine nachwachsen lassen?
SCHNABELTIER|2|Welches Säugetier mit Entenschnabel legt Eier?
NARWAL|2|Welcher Wal trägt einen langen gedrehten Stoßzahn?
OKAPI|3|Welcher Verwandte der Giraffe hat gestreifte Beine?
QUOKKA|3|Welches kleine australische Beuteltier scheint immer zu lächeln?
PANGOLIN|3|Wie heißt das Schuppentier mit anderem Namen?
FLAMINGO|1|Welcher rosa Vogel steht gern auf einem Bein?
IGEL|1|Welches heimische Tier rollt sich zu einer Stachelkugel zusammen?
BIBER|1|Welches Nagetier baut Dämme in Flüssen?
TAPIR|2|Welches Tier mit kurzem Rüssel ist mit dem Nashorn verwandt?
KOMODOWARAN|2|Wie heißt die größte lebende Echse?
SEEPFERDCHEN|1|Bei welchen Fischen tragen die Männchen den Nachwuchs aus?
ALBATROS|2|Welcher Seevogel hat die größte Flügelspannweite?
NASHORN|1|Welcher schwere Dickhäuter trägt ein Horn im Gesicht?
ERDMAENNCHEN|1|Welche kleinen Raubtiere aus der Kalahari halten aufrecht Wache?
WOMBAT|3|Welches Tier macht würfelförmigen Kot?
MAULWURF|1|Welches Tier gräbt Gänge und wirft Erdhügel auf?
""",
"sprache": """
GOETHE|1|Wer schrieb den Faust?
SHAKESPEARE|1|Wer schrieb Romeo und Julia?
SCHILLER|2|Wer schrieb das Drama Wilhelm Tell?
KAFKA|2|Wer schrieb Die Verwandlung?
GRIMM|1|Welche Brüder sammelten Märchen wie Hänsel und Gretel?
ROWLING|1|Wer erfand Harry Potter?
TOLKIEN|2|Wer schrieb Der Herr der Ringe?
ORWELL|2|Wer schrieb den Roman 1984?
DUDEN|1|Wie heißt das bekannteste deutsche Rechtschreibwörterbuch?
PALINDROM|2|Wie nennt man ein Wort, das vorwärts und rückwärts gleich gelesen wird?
ANAGRAMM|2|Wie nennt man ein Wort aus den umgestellten Buchstaben eines anderen?
METAPHER|2|Wie heißt ein sprachliches Bild ohne das Wort wie?
SHERLOCK|1|Wie lautet der Vorname des Detektivs Holmes?
PINOCCHIO|1|Welcher Holzfigur wächst beim Lügen die Nase?
MANDARIN|2|Welche Sprache hat die meisten Muttersprachler?
ESPERANTO|2|Wie heißt die bekannteste künstlich geschaffene Weltsprache?
HIEROGLYPHEN|1|Wie nennt man die Bilderschrift der alten Ägypter?
KYRILLISCH|2|In welcher Schrift wird Russisch geschrieben?
CERVANTES|3|Wer schrieb Don Quijote?
DOSTOJEWSKI|3|Wer schrieb Schuld und Sühne?
HOMER|2|Welchem Dichter wird die Ilias zugeschrieben?
LINDGREN|1|Wer schrieb Pippi Langstrumpf?
MOMO|2|Welches Mädchen kämpft bei Michael Ende gegen die grauen Herren?
HAIKU|2|Wie heißt die japanische Gedichtform mit drei kurzen Zeilen?
EPILOG|2|Wie nennt man das Nachwort am Ende eines Stücks?
SWAHILI|3|Aus welcher afrikanischen Sprache stammt das Wort Safari?
""",
"mythos": """
ZEUS|1|Wer ist der oberste Gott der alten Griechen?
POSEIDON|1|Wie heißt der griechische Gott des Meeres?
HADES|1|Wer herrscht in der griechischen Sage über die Unterwelt?
ATHENE|2|Welche griechische Göttin der Weisheit sprang aus dem Kopf ihres Vaters?
THOR|1|Welcher nordische Gott schwingt den Hammer Mjölnir?
ODIN|1|Welcher nordische Göttervater opferte ein Auge für Weisheit?
LOKI|1|Wer ist der listige Unruhestifter der nordischen Sagen?
MEDUSA|1|Wessen Blick verwandelte Menschen in Stein?
HERKULES|1|Welcher Held musste zwölf schwere Arbeiten erledigen?
PEGASUS|1|Wie heißt das geflügelte Pferd der griechischen Sage?
MINOTAURUS|2|Welches Wesen mit Stierkopf lebte im Labyrinth auf Kreta?
IKARUS|1|Wer flog mit Flügeln aus Wachs zu nah an die Sonne?
PHOENIX|1|Welcher Vogel steigt aus seiner Asche neu auf?
EXCALIBUR|2|Wie heißt das Schwert von König Artus?
ANUBIS|2|Welcher ägyptische Totengott hat den Kopf eines Schakals?
SPHINX|1|Welches Wesen stellte Ödipus ein Rätsel?
WALHALLA|2|Wie heißt die Halle der gefallenen Krieger in der nordischen Sage?
ACHILLES|1|Welcher Held war nur an der Ferse verwundbar?
SISYPHOS|2|Wer muss ewig einen Stein den Berg hinaufrollen?
ZERBERUS|2|Wie heißt der dreiköpfige Hund, der die Unterwelt bewacht?
MERLIN|1|Wie heißt der Zauberer an König Artus' Hof?
YGGDRASIL|3|Wie heißt der Weltenbaum der nordischen Sagen?
FENRIR|3|Wie heißt der riesige Wolf der nordischen Sagen?
PROMETHEUS|2|Wer brachte den Menschen laut Sage das Feuer?
NARZISS|2|Wer verliebte sich in sein eigenes Spiegelbild?
GILGAMESCH|3|Welcher König ist Held des ältesten großen Epos aus Mesopotamien?
""",
"erde": """
PARIS|1|In welcher Stadt steht der Louvre?
TOKIO|1|Wie heißt die Hauptstadt von Japan?
OSLO|1|Wie heißt die Hauptstadt von Norwegen?
LISSABON|1|Wie heißt die Hauptstadt von Portugal?
KAIRO|1|Wie heißt die Hauptstadt von Ägypten?
HELSINKI|1|Wie heißt die Hauptstadt von Finnland?
ANKARA|2|Wie heißt die Hauptstadt der Türkei?
BRASILIA|2|Wie heißt die Hauptstadt von Brasilien?
HANOI|2|Wie heißt die Hauptstadt von Vietnam?
RABAT|3|Wie heißt die Hauptstadt von Marokko?
VADUZ|3|Wie heißt der Hauptort von Liechtenstein?
ZUGSPITZE|1|Wie heißt der höchste Berg Deutschlands?
VENEDIG|1|Welche italienische Stadt ist für Gondeln und Kanäle berühmt?
VESUV|2|Welcher Vulkan verschüttete Pompeji?
BOSPORUS|2|Welche Meerenge teilt Istanbul?
GIBRALTAR|2|Wie heißt die Meerenge zwischen Spanien und Marokko?
MISSISSIPPI|2|Welcher große Fluss mündet bei New Orleans ins Meer?
""",
"weltraum": """
URANUS|2|Welcher Planet dreht sich fast auf der Seite liegend?
GALAXIE|1|Wie nennt man eine riesige Ansammlung von Milliarden Sternen?
ANDROMEDA|2|Wie heißt die große Nachbargalaxie der Milchstraße?
KOMET|1|Welcher Himmelskörper bekommt in Sonnennähe einen Schweif?
ARMSTRONG|1|Wer betrat als erster Mensch den Mond?
GAGARIN|2|Wer flog als erster Mensch ins All?
SUPERNOVA|2|Wie nennt man die gewaltige Explosion eines Sterns?
TITAN|2|Wie heißt der größte Mond des Saturn?
GANYMED|3|Wie heißt der größte Mond im Sonnensystem?
HUBBLE|2|Welches berühmte Weltraumteleskop startete 1990?
""",
"chemie": """
SAUERSTOFF|1|Welches Gas brauchen wir zum Atmen?
DIAMANT|1|Welche Form des Kohlenstoffs ist extrem hart und funkelt?
QUECKSILBER|2|Welches Metall ist bei Zimmertemperatur flüssig?
HELIUM|1|Welches Gas macht Ballons leicht und die Stimme hoch?
EINSTEIN|1|Wer entwickelte die Relativitätstheorie?
NEWTON|1|Wem fiel der Legende nach ein Apfel auf den Kopf?
CURIE|2|Wer erhielt als erste Frau einen Nobelpreis?
PHOTOSYNTHESE|1|Wie nennt man den Vorgang, bei dem Pflanzen mit Licht Zucker herstellen?
NEUTRON|2|Welches Teilchen im Atomkern ist elektrisch neutral?
WOLFRAM|3|Welches Metall hat den höchsten Schmelzpunkt?
""",
"natur": """
MAMMUTBAUM|2|Zu welcher Baumart gehören die gewaltigsten Bäume Kaliforniens?
BAMBUS|1|Welches Gras kann an einem Tag fast einen Meter wachsen?
KAKTUS|1|Welche stachelige Pflanze speichert Wasser in der Wüste?
KORALLE|2|Welche Tiere bauen mit ihren Kalkskeletten Riffe?
TSUNAMI|1|Wie heißt die Riesenwelle nach einem Seebeben?
POLARLICHT|1|Wie nennt man das grüne Leuchten am Himmel im hohen Norden?
RAFFLESIA|3|Welche Pflanze hat die größte Einzelblüte der Welt?
""",
"kunst": """
PICASSO|1|Wer malte das Antikriegsbild Guernica?
DALI|2|Wer malte die zerfließenden Uhren?
MONET|2|Wer malte die berühmten Seerosen?
MICHELANGELO|1|Wer bemalte die Decke der Sixtinischen Kapelle?
GAUDI|2|Welcher Architekt entwarf die Sagrada Familia?
ORIGAMI|1|Wie heißt die japanische Kunst des Papierfaltens?
MOSAIK|1|Wie nennt man ein Bild aus vielen kleinen Steinchen?
KLIMT|2|Wer malte Der Kuss mit viel Blattgold?
""",
"geschichte": """
NAPOLEON|1|Welcher französische Kaiser verlor die Schlacht bei Waterloo?
KOLUMBUS|1|Wer erreichte 1492 Amerika?
KLEOPATRA|1|Welche ägyptische Königin war mit Julius Cäsar verbündet?
PYRAMIDEN|1|Welche Bauwerke dienten in Gizeh als Königsgräber?
WIKINGER|1|Wie nennt man die Seefahrer aus dem Norden mit ihren Drachenbooten?
GUTENBERG|1|Wer erfand in Europa den Buchdruck mit beweglichen Lettern?
AZTEKEN|2|Welches Volk gründete die Stadt Tenochtitlan?
HANSE|2|Wie hieß der mittelalterliche Bund norddeutscher Kaufleute?
MAGELLAN|2|Wessen Expedition umsegelte als erste die Welt?
""",
"sport": """
MARATHON|1|Wie heißt der Lauf über rund 42 Kilometer?
WIMBLEDON|1|Welches Tennisturnier wird auf Rasen in London gespielt?
JUDO|1|Welche japanische Kampfsportart bedeutet sanfter Weg?
BIATHLON|2|Welche Wintersportart verbindet Langlauf und Schießen?
CURLING|2|Bei welchem Sport wird vor einem Stein das Eis gewischt?
BRASILIEN|1|Welches Land wurde am häufigsten Fußball-Weltmeister der Männer?
GOLF|1|Bei welchem Sport gibt es ein Birdie und ein Handicap?
FECHTEN|1|In welcher Sportart kämpft man mit Florett, Degen oder Säbel?
""",
"technik": """
INTERNET|1|Wie heißt das weltweite Netz, das Computer miteinander verbindet?
ROBOTER|1|Welches Wort für Maschinenmenschen stammt aus einem tschechischen Theaterstück?
DYNAMIT|1|Welchen Sprengstoff erfand Alfred Nobel?
ZEPPELIN|2|Nach welchem Grafen ist ein starres Luftschiff benannt?
ALGORITHMUS|2|Wie nennt man eine genaue Schritt-für-Schritt-Anleitung für den Computer?
ZUSE|3|Wer baute mit der Z3 einen der ersten Computer?
BLUETOOTH|2|Welcher Funkstandard ist nach einem dänischen König benannt?
""",
"koerper": """
HERZ|1|Welcher Muskel pumpt das Blut durch den Körper?
LUNGE|1|Mit welchem Organ nehmen wir Sauerstoff auf?
NIERE|1|Welches paarige Organ filtert das Blut und bildet Urin?
HAUT|1|Welches ist das größte Organ des Menschen?
INSULIN|2|Welches Hormon senkt den Blutzucker?
PUPILLE|1|Wie heißt die schwarze Öffnung in der Mitte des Auges?
ZWERCHFELL|2|Welcher Muskel ist der wichtigste für die Atmung?
""",
}


def more_questions():
    """Gibt die Fragen als Liste (Antwort, Thema, Seltenheit, Frage) zurück."""
    rows = []
    for topic, block in BLOCKS.items():
        for line in block.strip().splitlines():
            answer, rarity, question = line.split("|")
            rows.append((answer, topic, int(rarity), question))
    return rows
