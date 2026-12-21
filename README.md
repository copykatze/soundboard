# Soundboard – NeoTrellis 4×4 mit Feather M4 Express

Ein eigenständiges, leuchtendes Soundboard mit 16 Silikontasten, eingebautem Verstärker und Lautsprecher. Jede Taste spielt einen eigenen Sound. Ein Kippschalter schaltet eine wählbare Zusatzfunktion zu: Beat-Sequencer, Loop, zweite Sound-Bank, Leise-Modus oder MIDI-Controller.

Verwaltet wird das Board über eine Web-App im Browser, am Laptop per USB-Kabel oder am Android-Smartphone über das USB-Laufwerk des Feathers. Für die Grundfunktionen braucht es kein Handy und keinen Rechner: Die Funktion des Schalters lässt sich direkt am Gerät über den Modeselector mit Sprachansage auswählen.

---

## Inhalt

1. [Funktionen im Überblick](#funktionen-im-überblick)
2. [Hardware](#hardware)
3. [Verdrahtung](#verdrahtung)
4. [Zusammenbau und Einbaulage](#zusammenbau-und-einbaulage)
5. [Software auf dem Feather](#software-auf-dem-feather)
6. [Bedienung am Gerät](#bedienung-am-gerät)
7. [Die Web-App](#die-web-app)
8. [Verbindung: Laptop und Smartphone](#verbindung-laptop-und-smartphone)
9. [Sounds: Format, Speicher, Quellen](#sounds-format-speicher-quellen)
10. [Sicherung und Wiederherstellung](#sicherung-und-wiederherstellung)
11. [Wie Einstellungen gespeichert werden](#wie-einstellungen-gespeichert-werden)
12. [Technische Referenz: USB-Protokoll](#technische-referenz-usb-protokoll)
13. [Fehlersuche](#fehlersuche)
14. [Sicherheit und Pflege](#sicherheit-und-pflege)
15. [Ideen für später](#ideen-für-später)
16. [Quellen und Credits](#quellen-und-credits)

---

## Funktionen im Überblick

| Bereich | Funktion |
|---|---|
| **Spielen** | 16 Tasten, jede mit eigenem Sound, eigener Farbe und eigenem Namen |
| **Schalter** | Wählbare Funktion: **Beat** (Standard), Loop, Zwei Sound-Bänke, Leise, MIDI, Keine Funktion |
| **Beat-Sequencer** | Takt mit 16 Schritten, Live-Aufnahme direkt am Gerät, Tempo 40–240 BPM |
| **Modeselector** | Schalterfunktion am Gerät wählen, mit Roboter-Sprachansage |
| **Lautstärke** | Stufenlos über die App, wird dauerhaft gespeichert |
| **Web-App** | Aufnehmen, Zuschneiden, Konvertieren, Hochladen (auch mehrere Dateien), Farben, Namen, Einstellungen |
| **Sicherung** | Kompletter Gerätestand als ZIP-Datei herunterladen und wieder einspielen |
| **Einbaulage** | Tastenfeld darf gedreht eingebaut sein, die Software gleicht es aus |

---

## Hardware

### Teileliste

| Teil | Bezeichnung | Hinweis |
|---|---|---|
| Mikrocontroller | **Adafruit Feather M4 Express** (Produkt 3857) | SAMD51, 120 MHz, natives USB, 2 MB Flash für Dateien |
| Tastenfeld | **Adafruit NeoTrellis 4×4** (Produkt 3954) | 16 RGB-LEDs + Tastenmatrix, Ansteuerung über I²C (seesaw) |
| Silikontasten | **Silicone Elastomer 4×4 Button Keypad** (Produkt 1611) | |
| Gehäuse | **4×4 Trellis Enclosure + Hardware** (Produkt 4339) | Acrylgehäuse, Teil des NeoTrellis Feather M4 Kit Pack (4352) |
| Kabel | **JST 4-PH auf Stecker-Kabel** (Produkt 3955) | Verbindet Feather und NeoTrellis |
| Verstärker | **MAX98357A I2S Class-D-Verstärker** (3 W, mono) | Nachbau-Platine; Original von Adafruit: Produkt 3006 |
| Lautsprecher | Gehäuselautsprecher, 2 Treiber, ca. 100 × 44,5 × 22 mm | Mit Kabel, Stecker abgeschnitten |
| Schalter | Mini-Kippschalter, 3 Pins (Umschalter) | Von The Pi Hut |
| Kabel | USB-Kabel mit Datenleitungen (Micro-USB) | Reine Ladekabel funktionieren nicht |
| Optional | USB-C-auf-Micro-USB-OTG-Adapter | Für den Betrieb am Android-Smartphone |

### Warum ein Feather M4 und kein ESP32?

Der Feather M4 hat **natives USB** im Chip. Nur deshalb erscheint das Laufwerk `CIRCUITPY` am Mac und am Android-Smartphone, nur deshalb kann die Web-App über USB mit dem Board sprechen, und nur deshalb funktioniert der MIDI-Modus. Ein klassischer ESP32 kann das nicht. Ein **Feather ESP32-S3** wäre eine Alternative mit WLAN, Bluetooth und mehr Speicher in derselben Bauform. Der Code müsste dafür vor allem bei den I2S-Pins angepasst werden.

---

## Verdrahtung

### Übersicht

```
                 ┌──────────── Feather M4 Express ────────────┐
NeoTrellis ──JST─┤ SDA  SCL  USB(5V)  GND                      │
                 │                                             │
MAX98357A ───────┤ TX(D1)=BCLK  D10=LRC  D11=DIN  3V  GND      │
                 │                                             │
Kippschalter ────┤ D5   GND                                    │
                 └─────────────────────────────────────────────┘
MAX98357A Schraubklemme ── Lautsprecher (+ rot, − schwarz)
```

### NeoTrellis (über das JST-Kabel)

| Kabel | Feather | Funktion |
|---|---|---|
| Rot | USB (5 V) oder 3V | Stromversorgung |
| Schwarz | GND | Masse |
| Weiß | SDA | I²C-Daten |
| Grün | SCL | I²C-Takt |

Die Farben am besten einmal an der Beschriftung der NeoTrellis-Buchse gegenprüfen.

### MAX98357A (I2S-Verstärker)

| MAX98357A | Feather M4 | Hinweis |
|---|---|---|
| VIN | 3V (Lochraster-Reihe „3V“) | Mit USB (5 V) wird es lauter |
| GND | GND (Lochraster-Reihe „Gnd“) | |
| BCLK | **TX (D1)** | Bit-Takt, untere Reihe, zweiter Pin von rechts |
| LRC | **D10** | Wortauswahl, obere Reihe, beschriftet „10“ |
| DIN | **D11** | Audiodaten, obere Reihe, beschriftet „11“ |
| GAIN | offen | 9 dB. Mit GND verbunden 12 dB, mit VIN verbunden 6 dB |
| SD | offen | Falls kein Ton kommt: mit VIN verbinden |

Diese drei I2S-Pins sind beim Feather M4 fest vorgegeben und lassen sich nicht frei wählen.

### Lautsprecher

Rot an **+**, Schwarz an **−** der grünen Schraubklemme. Der Verstärker ist mono, deshalb ist nur **ein** Lautsprecher angeschlossen.

### Kippschalter

| Schalter | Feather |
|---|---|
| Mittlerer Pin | GND |
| Ein äußerer Pin | **D5** (obere Reihe, „5“) |
| Anderer äußerer Pin | frei |

Ein Widerstand ist nicht nötig, der Feather nutzt seinen internen Pull-up. Welche Seite „links“ und welche „rechts“ ist, wird in der Software festgelegt und lässt sich in der App mit **„Seiten tauschen“** umkehren.

### Belegte und freie Pins

- **Belegt:** SDA, SCL, TX (D1), D10, D11, D5, 3V, USB, GND
- **Frei** für Erweiterungen: D6, D9, D12, D13 (rote LED), A0–A5, RX, D4, MOSI, MISO, SCK

---

## Zusammenbau und Einbaulage

Den Zusammenbau beschreibt die Adafruit-Anleitung „NeoTrellis Feather Case Assembly“. Das Board ist als **„tethered“**-Variante aufgebaut, also mit Strom über USB, ohne Akku.

### Einbaulage des Tastenfelds

Die Adafruit-Anleitung baut das Tastenfeld so ein, dass die Beschriftung auf der Platine auf dem Kopf steht, also „16“ oben links bei USB oben. Damit passen die Bauteile auf der Rückseite der Platine am besten ins flache Gehäuse.

In diesem Gerät ist das Tastenfeld **um 90° gedreht** eingebaut. Die Software gleicht das über die Einstellung **Einbaulage** aus (0°, 90°, 180°, 270°). Ab Werk ist 0° eingestellt, dieses Gerät steht auf **90°**.

**Nummerierung:** Mit USB oben gesehen liegt Taste 1 immer oben links, gezählt wird zeilenweise bis 16 unten rechts:

```
        Schalter        USB
   [ 1]  [ 2]  [ 3]  [ 4]
   [ 5]  [ 6]  [ 7]  [ 8]
   [ 9]  [10]  [11]  [12]
   [13]  [14]  [15]  [16]
```

Nach jedem Umbau prüfen: Das Gehäuse muss ohne Kraft schließen, alle Tasten müssen gleich weich gehen, das JST-Kabel darf nicht gespannt oder eingeklemmt sein, und keine Lötstelle darf die Rückseite der NeoTrellis-Platine berühren.

### Lautsprecher-Befestigung (offen)

Der Lautsprecher (100 mm lang) ist länger als das Gehäuse. Mögliche 3D-Druck-Lösungen sind eine Ersatz-Seitenwand mit Halterung, ein schräger Sockel mit integriertem Lautsprecher oder ein Klemmbügel an den Befestigungslöchern des Lautsprechers (Lochabstand 36 × 91,5 mm). Wichtig ist nur, dass die Membranen frei bleiben.

---

## Software auf dem Feather

### Grundlage

- **CircuitPython 11.0.0** für den Feather M4 Express ([circuitpython.org/board/feather_m4_express](https://circuitpython.org/board/feather_m4_express/))
- **Bibliotheken** aus dem passenden Adafruit CircuitPython Library Bundle im Ordner `lib`:
  - `adafruit_neotrellis/`
  - `adafruit_seesaw/`
  - `neopixel.mpy`
  - `adafruit_pixelbuf.mpy`
- **Eingebaute Module** werden zusätzlich genutzt: `audiobusio`, `audiocore`, `audiomixer`, `usb_cdc`, `usb_midi`, `storage`, `microcontroller`, `supervisor`, `json`

### CircuitPython neu installieren

1. Reset-Knopf **zweimal schnell** drücken: Die LED leuchtet grün, und das Laufwerk `FEATHERBOOT` erscheint.
2. Die aktuelle `.uf2`-Datei von circuitpython.org auf `FEATHERBOOT` ziehen.
3. Der Feather startet neu als `CIRCUITPY`.
4. Bibliotheken und Projektdateien zurückkopieren. Am einfachsten geht das mit einer Sicherung aus der Web-App, siehe [Sicherung](#sicherung-und-wiederherstellung).

### Dateien auf dem Laufwerk `CIRCUITPY`

```
CIRCUITPY/
├── boot.py              Startdatei: USB-Datenkanal + Upload-Modus
├── code.py              Hauptprogramm (Soundboard, Schalter, Beat, Server)
├── lib/                 Bibliotheken
├── sounds/
│   ├── 0.wav … 15.wav   Sounds der Bank A (Dateinummer = interner Tastenindex)
│   ├── b/0.wav … 15.wav Sounds der Bank B (optional)
│   ├── labels.json      Seitenname, Tastennamen, eigene Farben
│   └── settings.json    Einstellungen, von der App geschrieben
├── voice/               Ansagen der Roboterstimme
│   ├── selector.wav  beat.wav  loop.wav  bank.wav
│   └── quiet.wav  midi.wav  none.wav
├── code_alt.py          Ältere Versionen (Sicherungen, werden nicht ausgeführt)
└── code_loop_backup.py
```

**Wichtig:** Die Dateinamen `0.wav` bis `15.wav` sind **interne Tastenindizes** der NeoTrellis-Platine, nicht die angezeigten Tastennummern. Welche Nummer zu welchem Index gehört, hängt von der Einbaulage ab. Die Web-App rechnet das automatisch um. Wer Dateien von Hand kopiert, findet die Zuordnung in [Technische Referenz](#technische-referenz-usb-protokoll).

### `boot.py`

Wird nur bei einem echten Neustart ausgeführt (Einstecken, Reset-Knopf, Neustart durch die App):

- aktiviert einen **zweiten USB-Seriell-Kanal** (`usb_cdc.data`) für die Web-App
- startet den **Upload-Modus**, wenn die App ihn angefordert hat. Dann darf der Feather selbst Dateien schreiben, und `CIRCUITPY` ist am Computer nur lesbar.

### `code.py`

Das Hauptprogramm übernimmt:

- Tasten, LEDs und Wiedergabe über einen Mixer mit 4 Stimmen
- Schalterfunktionen, Modeselector, Beat-Sequencer
- Einbaulage und Nummerierung
- einen kleinen **Dateiserver** über USB für die Web-App: Sounds, Einstellungen, ganzes Laufwerk für die Sicherung

### Betriebsarten

| Betriebsart | Woran erkennbar | `CIRCUITPY` am Computer |
|---|---|---|
| **Spielmodus** (normal) | Tasten leuchten in ihren Farben | beschreibbar |
| **Upload-Modus** | Leere Tasten leuchten schwach blau | nur lesbar |
| **Modeselector** | Nur die Tasten 1–6 leuchten, Sprachansage | beschreibbar |

**Upload-Modus verlassen:** In der App „Fertig“ tippen oder einmal den **Reset-Knopf** drücken.

---

## Bedienung am Gerät

### Grundbedienung

- **Taste drücken:** Der Sound der Taste spielt, die Taste blitzt weiß auf.
- **Leere Tasten** (ohne Sound) bleiben stumm.
- Ein neuer Sound unterbricht im normalen Spielmodus den vorherigen.

### Der Schalter

Der Schalter hat zwei Stellungen, mit USB oben gesehen:

- **Links** = aus / normal / Bank A
- **Rechts** = Zusatzfunktion an / Bank B

Beim Umlegen läuft ein **Lichtstreifen** in die Richtung, in die der Schalter bewegt wurde.

### Schalterfunktionen

| Nr. | Funktion | Schalter links | Schalter rechts |
|---|---|---|---|
| 1 | **Beat** (Standard) | Sounds spielen normal | Beat-Sequencer läuft |
| 2 | **Loop** | Sounds spielen einmal | Taste startet Endlosschleife, nochmal drücken stoppt; Tasten gedimmt |
| 3 | **Zwei Bänke** | Bank A (16 Sounds) | Bank B (16 weitere Sounds, eigene Farben) |
| 4 | **Leise** | normale Lautstärke | 30 % der eingestellten Lautstärke; Tasten gedimmt |
| 5 | **MIDI** | Sounds spielen | Tasten senden MIDI-Noten per USB; alle Tasten violett |
| 6 | **Keine Funktion** | – | – |

### Modeselector: Schalterfunktion ohne Handy wählen

1. Schalter nach **rechts** stellen.
2. Board einschalten oder **Reset** drücken.
3. Die Roboterstimme sagt **„Mode selector“**. Nur die Tasten 1–6 leuchten, die aktive Funktion hell, die anderen gedimmt.
4. Eine Taste 1–6 drücken: Die Funktion wird angesagt und ist sofort gewählt. Umentscheiden ist beliebig oft möglich.
5. Schalter nach **links**: Das Board wechselt in den Spielmodus, der Schalter hat jetzt die gewählte Funktion.

| Taste | Farbe | Funktion |
|---|---|---|
| 1 | Magenta | Beat |
| 2 | Orange | Loop |
| 3 | Cyan | Zwei Bänke |
| 4 | Grün | Leise |
| 5 | Violett | MIDI |
| 6 | Grau | Keine Funktion |

Der Modeselector startet **nur beim echten Einschalten oder Reset**, nicht wenn die App Dateien speichert oder den Feather neu startet.

### Beat-Sequencer

Ein Takt besteht aus **16 Schritten** (Sechzehntel), die in Schleife ablaufen.

1. **Starten:** Schalterfunktion „Beat“ wählen, dann den Schalter nach **rechts**. Ein graues **Lauflicht** wandert im Takt über die Tasten 1 bis 16, also einmal pro Takt durchs ganze Raster.
2. **Aufnehmen:** Im Rhythmus auf Tasten tippen. Der Sound spielt sofort und wird auf den **nächstgelegenen Schritt** gesetzt. Ab der nächsten Runde wiederholt er sich, und jeder Schlag blitzt weiß auf. So entsteht der Beat Schicht für Schicht.
3. **Einen Sound löschen:** Taste **1 Sekunde halten**. Die Taste wird rot, und alle Schläge dieses Sounds sind gelöscht.
4. **Alles löschen:** Eine Taste **3 Sekunden halten**. Alle Tasten werden rot, der Beat ist leer.
5. **Stoppen:** Schalter nach **links**. Das Muster wird dauerhaft gespeichert und bleibt auch nach dem Ausschalten erhalten.

**Anzeige im Beat:** Sounds mit Schlägen leuchten hell, belegte Tasten ohne Schläge gedimmt, leere Tasten aus.

**Grenzen dieser Version:** 1 Takt, bis zu 4 gleichzeitige Sounds, nur Bank A, kein Metronom. Das Muster wird erst beim Stoppen gespeichert. Wird im laufenden Beat der Strom getrennt, gehen die letzten Änderungen verloren.

**Tempo:** wird in der App eingestellt, Standard 100 BPM.

### MIDI-Modus

Am Mac, PC oder Tablet meldet sich der Feather als MIDI-Gerät. Im MIDI-Modus mit Schalter rechts senden die Tasten Noten auf **Kanal 1**: Taste 1 = Note 36 (C2), Taste 2 = Note 37 und so weiter bis Taste 16 = Note 51. Das passt zu den üblichen Drum-Pads in GarageBand oder Ableton.

---

## Die Web-App

Die Web-App ist eine einzelne Datei `index.html` und läuft in **Chrome** (Mac, PC, Android). Safari und Firefox können keine USB-Geräte ansprechen.

### Bereitstellung über GitHub Pages

Für Chrome auf dem Smartphone muss die App unter einer **https-Adresse** laufen, sonst sind USB- und Mikrofonzugriff gesperrt.

1. Auf github.com ein **öffentliches** Repository anlegen, z. B. `soundboard`.
2. **„Add file“ → „Upload files“**: `index.html` hochladen, „Commit changes“.
3. **Settings → Pages:** Source „Deploy from a branch“, Branch `main`, Ordner `/ (root)`, Save.
4. Nach 1–2 Minuten ist die App erreichbar unter `https://DEINNAME.github.io/soundboard/`.
5. Am Smartphone in Chrome über das Menü **„Zum Startbildschirm hinzufügen“** wählen.

**Updates:** neue `index.html` genauso hochladen. GitHub Pages hält alte Versionen bis zu 10 Minuten im Zwischenspeicher. Die geladene Version steht unten unter „Verbindung & Protokoll“ als **App-Version**.

Am Mac kann die App auch **lokal** laufen: `index.html` per Doppelklick in Chrome öffnen. Als Claude-Artefakt funktioniert sie nicht, weil dort USB, Mikrofon und Downloads gesperrt sind.

### Aufbau der Oberfläche

| Bereich | Inhalt |
|---|---|
| **Kopf** | Seitenname (antippen oder Stift zum Ändern, Standard „Soundboard“), Verbindungsstatus |
| **Hinweisfeld** | Status, Fehler, rote Warnung bei Verbindungsverlust mit „Jetzt neu verbinden“ |
| **Bank-Reiter** | Nur bei „Zwei Bänke“: „Bank A · Schalter links“ / „Bank B · Schalter rechts“ |
| **Raster** | 16 Tasten wie am Gerät, mit Nummer, Name, Länge, Dateigröße, Farbe; USB-Markierung am Rand |
| **Werkzeuge** | Drehen ↻, Lautstärke ändern, Schalter, Einbaulage, Mehrere Dateien hochladen |
| **Speicher** | Balken und Text, wie viel Platz die Sounds belegen und wie viel frei ist |
| **Taste bearbeiten** | Name, Farbe, Sound anhören/bearbeiten/löschen, Aufnehmen, Datei wählen, Editor, „An N senden“ |
| **Sicherung** | Sicherung herunterladen / einspielen |
| **Verbindung & Protokoll** | Verbindungsart, Protokoll zur Fehlersuche, App-Version |

### Funktionen im Detail

**Sound für eine Taste erstellen**

1. Taste im Raster antippen.
2. **Aufnehmen** (Mikrofon, max. 15 s) oder **Datei wählen** (MP3, M4A, WAV, OGG, FLAC …).
3. Die App schneidet **Stille automatisch ab**, **normalisiert** die Lautstärke und **blendet aus**.
4. Feinschliff: Anfang und Ende mit Schiebern, Lautstärke ±12 dB, Normalisieren und Ausblenden ein/aus, „Stille abschneiden“.
5. **Vorschau** anhören.
6. **„An N senden“**: Der Knopf zeigt die Tastennummer und hat die Tastenfarbe. Alternativ **„WAV herunterladen“**.

**Mehrere Dateien auf einmal**

1. **„Mehrere Dateien hochladen“**, alle Dateien auswählen (Android: lange auf die erste Datei tippen, dann die weiteren antippen).
2. Die Vorschau zeigt, welche Datei auf welche Taste kommt. Sortiert wird nach Dateinamen, mit `01_…`, `02_…` lässt sich die Reihenfolge steuern.
3. Optionen: **Ab Taste …**, **Nur leere Tasten füllen**, **Dateinamen als Tastennamen**. Führende Nummern werden aus den Namen entfernt.
4. **„Alle ans Board senden“**. Der Fortschritt erscheint direkt unter dem Knopf.

**Farben:** 16 Farbfelder, eigener Farbwähler oder „Standard“. Über das USB-Kabel leuchtet die Taste am Board sofort in der neuen Farbe. „Farbe speichern“ macht sie dauerhaft. Bank B startet mit den Standardfarben in umgekehrter Reihenfolge.

**Ansicht drehen:** „Drehen ↻“ dreht nur die Darstellung in der App in 90°-Schritten. Die **USB-Markierung** zeigt, wo der Anschluss liegt. Gespeichert wird das im Browser.

**Lautstärke:** „Lautstärke ändern“ öffnet einen Regler (5–100 %) mit „Übernehmen“ und „Abbrechen“. Über das USB-Kabel wirkt die Lautstärke sofort, beim Schieben gleich hörbar, ohne Neustart. Über das Laufwerk lädt der Feather danach kurz neu (ca. 2 s). Ansagen der Roboterstimme laufen immer mit mindestens 40 %.

**Schalter:** Funktion wählen (Beat, Loop, Zwei Bänke, Leise, MIDI, Keine Funktion) mit Erklärung und Anzeige, was links und rechts bewirkt. Bei „Beat“ gibt es einen **Tempo-Regler** (60–180 BPM). Weitere Optionen:

- **„Seiten tauschen“** wirkt sofort, „Abbrechen“ setzt es zurück.
- Über das USB-Kabel zeigt die App live an, wie der Schalter gerade steht.

**Einbaulage:** 0°, 90°, 180° oder 270° wählen. Das Raster zeigt die Wirkung sofort, „Übernehmen“ speichert aufs Board.

---

## Verbindung: Laptop und Smartphone

Die App kennt **zwei Wege** zum Board:

| | Über das Laufwerk | Über das USB-Kabel (seriell) |
|---|---|---|
| **Knopf** | „Feather-Laufwerk wählen“ | „Per USB-Kabel verbinden“ |
| **Geeignet für** | Android-Smartphone (auch Mac/PC) | Mac/PC mit Chrome |
| **Technik** | Ordnerzugriff des Browsers auf `CIRCUITPY` | Web Serial bzw. WebUSB über den zweiten USB-Kanal |
| **Änderungen wirken** | nach kurzem Neuladen des Feathers (ca. 2 s) | sofort (Lautstärke, Schalter, Farben, Tempo, Einbaulage); Sounds über den Upload-Modus |
| **Live-Anzeige Schalter** | nein | ja |
| **Freier Speicher** | geschätzt | exakt |

### Am Laptop (Mac/PC) über das USB-Kabel

1. Feather per USB anschließen, `index.html` in Chrome öffnen.
2. **„Per USB-Kabel verbinden“**: Chrome zeigt zwei Ports. Den mit **„CDC2“ bzw. „data“** im Namen wählen. Beim falschen Port meldet sich die App.
3. Zum Speichern wechselt das Board automatisch in den **Upload-Modus** (leere Tasten schwach blau). Danach **„Fertig – zurück zum Spielmodus“** tippen.

### Am Android-Smartphone über das Laufwerk

1. Feather per **OTG-Adapter** anschließen. Das Handy versorgt das Board mit Strom.
2. App öffnen, **„Feather-Laufwerk wählen“**.
3. Im Auswahlfenster den **obersten Ordner** des Laufwerks (Feather M4 Express) wählen und den Zugriff erlauben. Nur dann sind auch Code und Bibliotheken für die Sicherung erreichbar. Wird nur `sounds` gewählt, verwaltet die App nur Sounds und Einstellungen.
4. Das Board muss im **Spielmodus** sein, nicht im Upload-Modus. Im Zweifel Reset drücken.

Die USB-Kabel-Verbindung (WebUSB) funktioniert am Android-Smartphone nicht zuverlässig. Der Weg über das Laufwerk ist dort die richtige Wahl. Android legt auf dem Laufwerk einen Ordner `LOST.DIR` an, der harmlos ist.

### Verbindung verloren

Die App zeigt einen **roten Hinweis** mit **„Jetzt neu verbinden“**. Über das USB-Kabel sucht sie das Board automatisch wieder. Über das Laufwerk erscheint erneut die Ordnerauswahl.

---

## Sounds: Format, Speicher, Quellen

### Format auf dem Board

**WAV, mono, 16 Bit, 22050 Hz.** Die Web-App wandelt jede Datei automatisch in dieses Format um. Dateien in anderem Format spielen zwar, aber ohne Lautstärkeregelung und nicht im Beat.

Manuelle Umwandlung, z. B. mit ffmpeg:

```bash
ffmpeg -i eingabe.mp3 -ac 1 -ar 22050 -sample_fmt s16 0.wav
```

### Speicher

- Der Feather hat **2 MB** Flash für Dateien, für Sounds bleiben etwa **1,5 MB**.
- 1 Sekunde Sound braucht etwa **43 KB**, insgesamt passen also rund **35 Sekunden** über beide Bänke.
- Kurze Sounds unter 2 Sekunden sind ideal. Die App warnt, wenn es zu viel wird.

### Kostenlose Sound-Quellen

| Quelle | Hinweis |
|---|---|
| [Pixabay Sound Effects](https://pixabay.com/sound-effects/) | Freie Nutzung, kein Konto für den Download nötig |
| [Freesound](https://freesound.org) | Riesige Community-Sammlung; kostenloses Konto; Lizenz je Sound prüfen (CC0 vs. Namensnennung) |
| [Mixkit](https://mixkit.co/free-sound-effects/) | Kleine, saubere, thematisch sortierte Auswahl |
| [BBC Sound Effects](https://sound-effects.bbcrewind.co.uk) | Archivaufnahmen, nur privat und für Bildung |
| SampleRadar (MusicRadar) | Kostenlose Drum- und Instrumenten-Samples, gut für den Beat |

Lizenzbedingungen können sich ändern. Bei öffentlicher Nutzung beim jeweiligen Sound nachsehen.

---

## Sicherung und Wiederherstellung

Im Bereich **„Sicherung“** der Web-App.

### Sicherung herunterladen

Erstellt `soundboard_JJJJ-MM-TT_HH-MM.zip` (Datum und Uhrzeit des Geräts). Enthalten sind:

- alle Sounds beider Bänke, Namen, Farben, Seitenname
- `code.py`, `boot.py`, der Ordner `lib`, die Ansagen in `voice`
- die **aktuellen Einstellungen** (Lautstärke, Schalterfunktion, Seiten tauschen, Tempo, Einbaulage), auch wenn das Board sie nur intern gespeichert hat
- `soundboard-backup.json` mit Datum, Name und Dateianzahl

Systemdateien von macOS und Android (`._*`, `.fseventsd`, `LOST.DIR`, `boot_out.txt` …) werden weggelassen.

### Sicherung einspielen

1. **„Sicherung einspielen“**, ZIP-Datei wählen.
2. Die App zeigt den Inhalt: Datum, Name, Anzahl Sounds, ob Code enthalten ist.
3. Optionen (vorausgewählt): **Auch Code und Bibliotheken einspielen**, **Sounds löschen, die nicht in der Sicherung sind** (exakter Stand).
4. **„Jetzt einspielen“**. Der Feather startet danach mit dem gesicherten Stand.

Reihenfolge beim Einspielen: aufräumen, Sounds, Namen und Einstellungen, zuletzt Code. Zum Packen lädt die App beim ersten Mal die Bibliothek JSZip aus dem Internet (cdnjs).

**Tipp:** Vor größeren Änderungen und vor einem CircuitPython-Update immer eine Sicherung ziehen. Nach einer Neuinstallation von CircuitPython genügt es, die Sicherung über die App einzuspielen.

**Achtung:** Eine alte Sicherung spielt auch alten Code ein. Passen App-Version und Board-Code nicht zusammen, fehlen eventuell Funktionen.

---

## Wie Einstellungen gespeichert werden

### Dateien

| Datei | Inhalt | Schreibt |
|---|---|---|
| `sounds/labels.json` | `title`, Tastennamen `"0"…"15"`, `colors`, `b` (Bank B mit Namen und Farben) | App |
| `sounds/settings.json` | `volume`, `switch`, `swap`, `bpm`, `mount` | App (über das Laufwerk), Sicherung |

Beispiel `labels.json`:

```json
{
  "title": "Soundboard",
  "colors": { "12": "#00ff00" },
  "12": "Insekt",
  "b": { "colors": {}, "3": "Trommel" }
}
```

### Interner Speicher (nvm)

Was über das USB-Kabel oder den Modeselector eingestellt wird, speichert der Feather in seinem internen, dauerhaften Speicher (`microcontroller.nvm`). Er kann dafür nicht auf sein eigenes Laufwerk schreiben, solange der Computer es eingebunden hat.

| Byte | Bedeutung |
|---|---|
| 0 | Upload-Modus beim nächsten Start (1) |
| 1 | Lautstärke in Prozent |
| 2 | Prüfsumme der zuletzt übernommenen `settings.json` |
| 3 | Schalterfunktion (0 loop, 1 bank, 2 quiet, 3 midi, 4 none, 5 beat) |
| 5 | Seiten tauschen (1) |
| 6 | Neustart durch die App (unterdrückt den Modeselector) |
| 7 | Tempo in BPM |
| 8 | Einbaulage (Viertelumdrehungen gegen den Uhrzeigersinn) |
| 16–47 | Beat-Muster: je Taste 16 Bit (Bit n = Schritt n) |

**Regel:** Ändert sich `settings.json` (erkannt an der Prüfsumme), übernimmt der Feather beim nächsten Start die darin enthaltenen Werte in den internen Speicher. Sonst gelten die intern gespeicherten Werte. So funktionieren beide Wege, ohne sich gegenseitig zu überschreiben.

**Bekannte Eigenheit:** Wird eine Einstellung am Gerät (Modeselector) oder über das USB-Kabel geändert, zeigt die App über das Laufwerk eventuell noch den alten Wert aus `settings.json` an.

---

## Technische Referenz: USB-Protokoll

Die App spricht mit dem Board über den zweiten USB-Seriell-Kanal (`usb_cdc.data`). Die Befehle sind Textzeilen, Antworten beginnen mit `OK`, `ERR`, `PONG` oder `READY`.

| Befehl | Antwort | Zweck |
|---|---|---|
| `PING` | `PONG normal\|upload` | Verbindung prüfen |
| `LIST` | `OK frei modus lautst schalter swap stellung bpm mount`, dann `name größe` je Datei, `END` | Sounds und Status |
| `GET name` | `OK größe` + Daten | Sound/Datei aus `sounds` lesen |
| `PUT name größe` | `READY`, Daten senden, `OK` | Datei in `sounds` schreiben (Upload-Modus) |
| `DEL name` | `OK` | Datei in `sounds` löschen (Upload-Modus) |
| `VOL 0.80` | `OK` | Lautstärke sofort |
| `SWITCH beat\|loop\|bank\|quiet\|midi\|none` | `OK` | Schalterfunktion sofort |
| `SWAP 0\|1` | `OK` | Seiten tauschen |
| `STATE` | `OK links\|rechts modus` | Schalterstellung |
| `BPM 100` | `OK` | Tempo |
| `MOUNT 0-3` | `OK` | Einbaulage |
| `COLOR [bank] index rrggbb` | `OK` | Tastenfarbe live |
| `FLIST` | `OK frei`, dann `F größe /pfad` je Datei, `END` | Ganzes Laufwerk auflisten |
| `FGET /pfad` | `OK größe` + Daten | Beliebige Datei lesen |
| `FPUT größe /pfad` | `READY`, Daten, `OK` | Beliebige Datei schreiben (Upload-Modus) |
| `FDEL /pfad` | `OK` | Beliebige Datei löschen (Upload-Modus) |
| `UPLOAD` | `OK`, Neustart | In den Upload-Modus wechseln |
| `EXIT` | `OK`, Neustart | Zurück in den Spielmodus |

Dateinamen in `sounds`: `0.wav` … `15.wav`, `b/0.wav` … `b/15.wav`, `labels.json`, `settings.json`.

**Zuordnung interner Index zu Tastennummer bei Einbaulage 90°** (dieses Gerät):

```
Nummer:  1  2  3  4  5  6  7  8  9 10 11 12 13 14 15 16
Index:  12  8  4  0 13  9  5  1 14 10  6  2 15 11  7  3
```

Bei Einbaulage 0° gilt: Index = 16 − Nummer.

---

## Fehlersuche

| Problem | Lösung |
|---|---|
| Kein Laufwerk am Computer | Anderes USB-Kabel (Datenkabel!), anderer Anschluss; Reset drücken |
| `CIRCUITPY` ist schreibgeschützt | Board ist im Upload-Modus: in der App „Fertig“ oder Reset drücken |
| Laufwerk heißt „CIRCUITPY 1“ | Auswerfen, abstecken, neu einstecken |
| Kein Ton | Verkabelung BCLK/LRC/DIN prüfen; SD-Pin mit VIN verbinden; Lautstärke in der App prüfen |
| NeoTrellis dunkel, Fehler `No I2C device at 0x2E` | JST-Stecker richtig in der Buchse? SDA/SCL vertauscht? |
| App: „Keine Antwort vom Board“ | Anderen Port wählen (CDC2/data); nach neuer `boot.py` einmal Reset |
| App findet Board am Handy nicht per Kabel | Am Handy den Weg „Feather-Laufwerk wählen“ nutzen |
| Änderung in der App wirkt nicht | App-Version unten prüfen (GitHub-Zwischenspeicher bis 10 min); Seite neu laden |
| Rote Fehlermeldung in der App | Text notieren, Protokoll unter „Verbindung & Protokoll“ ansehen |
| Schalter wirkt verkehrt herum | In der App beim Schalter „Seiten tauschen“ |
| Tastennummern passen nicht zur Lage | In der App „Einbaulage“ anpassen |
| Modeselector kommt nicht | Schalter muss beim **Einschalten/Reset** rechts stehen |
| Beat holpert | Weniger gleichzeitige Sounds, kürzere Sounds, Tempo prüfen |
| Sound zu leise trotz 100 % | Verstärker-VIN an USB (5 V) statt 3V; GAIN-Pin mit GND verbinden (+12 dB, nicht zu laut übersteuern) |
| Fehlermeldungen von CircuitPython sehen | Serielle Konsole in Mu oder [code.circuitpython.org](https://code.circuitpython.org) |

---

## Sicherheit und Pflege

- **Strom:** Über USB stehen etwa 500 mA zur Verfügung. Die LED-Helligkeit ist deshalb auf 25 % begrenzt. Volle Helligkeit aller 16 LEDs plus Verstärker kann das überschreiten.
- **Am Smartphone** versorgt das Handy das Board und zieht dabei etwas Akku. Das ist unproblematisch.
- **Kurzschlüsse vermeiden:** Lötstellen und Klemmen dürfen keine anderen Platinen berühren, besonders nach dem Zusammenbau mit gedrehtem Tastenfeld.
- **Dateien nicht während des Schreibens abstecken.** Laufwerk am Computer vorher auswerfen.
- **Regelmäßig sichern**, vor allem vor Updates.

---

## Ideen für später

- **Beat-Erweiterungen:** Pattern-Editor in der App (Raster Sounds × Schritte), mehrere Takte und Muster, Swing, Metronom, Beat auch mit Bank B, MIDI-Clock-Ausgabe
- **Synth-Modus** mit `synthio`: Tasten als Noten einer Tonleiter, Arpeggiator
- **Akku-Betrieb:** LiPo-Akku (JST-PH) am Feather, Ein/Aus-Schalter zwischen EN und GND. Dafür wäre ein zweiter Schalter nötig, weil der vorhandene schon belegt ist.
- **Lautsprecher-Halterung** aus dem 3D-Drucker
- **Eigene Ansagen:** WAV-Dateien in `voice` durch eigene Aufnahmen ersetzen (gleicher Name, 22050 Hz mono 16 Bit)
- **Mehr Speicher/Funk:** Umstieg auf Feather ESP32-S3

Das ausführliche Konzept zum Beat-Modus steht in `Konzept Beat-Modus.md`.

---

## Quellen und Credits

- [Adafruit NeoTrellis – Learning Guide](https://learn.adafruit.com/adafruit-neotrellis)
- [NeoTrellis Feather Case Assembly](https://learn.adafruit.com/neotrellis-feather-case-assembly)
- [NeoTrellis Sound Board](https://learn.adafruit.com/neotrellis-soundboard)
- [Trellis M4 Beat Sequencers](https://learn.adafruit.com/trellis-m4-beat-sequencer)
- [16-Step Drum Sequencer](https://learn.adafruit.com/16-step-drum-sequencer) und [picostepseq von Tod Kurt](https://github.com/todbot/picostepseq)
- [CircuitPython](https://circuitpython.org) und Adafruit CircuitPython Libraries (MIT-Lizenz)
- [JSZip](https://stuk.github.io/jszip/) für die ZIP-Sicherung (MIT/GPLv3)
- Roboterstimme erzeugt mit [eSpeak NG](https://github.com/espeak-ng/espeak-ng) und Ringmodulation
- Test-Sounds (Tonleiter, Drums) synthetisch erzeugt

---

*Stand: Dezember 2026 · Board-Code mit Beat-Sequencer, Modeselector und Einbaulage · Web-App 5.3*
