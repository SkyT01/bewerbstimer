# Bedienungsanleitung

Gilt für das neue System ab Version 2.0. Stand: Phase 3 (2026-12-27) – die
App startet beim Einschalten automatisch. Abweichungen zum Altsystem V1.13
sind jeweils angegeben.

## 1. Inbetriebnahme

1. Buzzer-Kabel, USB-Maus und Lautsprecher anschließen (siehe
   [Hardware](hardware.md)).
2. Netzteil anstecken. Der Raspberry Pi startet direkt in die Zeitnehmung
   (Vollbild, kein Desktop). Stürzt die App
   ab, startet sie nach wenigen Sekunden von selbst neu (neue Übung, die
   bisherigen Zeiten sind gespeichert).
3. Der Touchscreen ist **absichtlich deaktiviert** (er löste früher
   Geisterklicks aus). Bedienung mit der Maus; eine USB-Tastatur ist optional
   (Leertaste = Buzzer).

*Altsystem:* Desktop startete, die App wurde über `start_JAVA.sh` gestartet.

## 2. Bildschirmaufbau

```
+--------------------------------------------------------------------+
| BEWERBSGRUPPE RAINBACH | ÜBUNG 13                 [ BEREIT ]        |
+-------------------------------------------+------------------------+
| LAUFZEIT                          LAUF 07 | BESTZEIT  MITTEL LÄUFE |
|                                           |  36,64    39,72    7   |
|   36,64                                   +------------------------+
|                                           | LAUF ZEIT | LAUF ZEIT  |
|                                           | ▌07 36,64 | ▌06 37,92  |
| [GUT] −3,36 zur Zielzeit · neue Bestzeit  | ▌05 40,31 | ▌04 38,74  |
| +---------------------------------------+ | ▌03 39,55 F| ...       |
| |              START                    | |                        |
| +---------------------------------------+ | [FEHLER]  [LÖSCHEN]    |
+-------------------------------------------+------------------------+
| [Wappen  Startbefehl 1/9  >]  STARTTON [EIN|AUS] | ZIELZEIT 40 s ==o== | [USB-EXPORT] |
+--------------------------------------------------------------------+
```

| Bereich | Inhalt |
|---|---|
| Kopfzeile | Übungsnummer; rechts das **Statusfeld**: BEREIT (grau), ACHTUNG (gelb, Startbefehl läuft), LÄUFT (rot), ZEIT (Farbe der Bewertung) |
| Links | große Laufzeit, Bewertung des letzten Laufs, großer **Aktionsknopf** |
| Rechts | Bestzeit, Mittelwert, Anzahl Läufe; Zeitenliste in zwei Spalten; FEHLER, LÖSCHEN |
| Unten | Startbefehl (Wappen), Startton EIN/AUS, Zielzeit, USB-Export |
| Gelbe Leiste unter der Kopfzeile | erscheint nur bei Problemen (z. B. „Buzzer nicht verfügbar“, „Speichern fehlgeschlagen“) |

Zeitformat: Sekunden,Hundertstel (z. B. `38,12`). Die Hundertstel werden
abgeschnitten, nicht gerundet (wie im Altsystem).

## 3. Ablauf eines Laufs

| Zustand | Statusfeld | Aktionsknopf | Buzzer / Knopf / Leertaste bewirkt |
|---|---|---|---|
| **Bereit** | BEREIT oder ZEIT | START (schwarz) | Startbefehl wird abgespielt |
| **Startbefehl** | ACHTUNG | ABBRECHEN (gelb) | **Lauf abgebrochen**, zurück zu Bereit |
| **Läuft** | LÄUFT | STOP (rot) | Zeit gestoppt |
| **Ergebnis** | ZEIT (grün/rot/…) | START | nächster Lauf |

- Während des Startbefehls zeigt ein gelber Balken unter der Zeit, wie viel
  vom Befehl schon gesagt ist. **Die Zeit startet genau am Ende des
  Befehls.**
- Der Buzzer ist entprellt: Ein Druck zählt einmal, auch bei langem Halten.
  Ein neuer Druck wird erst erkannt, wenn der Taster eine halbe Sekunde
  losgelassen war.
- Läufe unter der Mindestzeit (Standard 10 s) werden verworfen; die Anzeige
  meldet „Lauf unter 10 s verworfen“.
- **Startton AUS** (unten, E16): Die Zeit startet sofort beim Drücken, ohne
  Befehl. **EIN** schaltet den Befehl wieder ein.
- Während eines Laufs sind Zeitenliste, Zielzeit, Startbefehl und Startton
  gesperrt.

*Altsystem:* Der Start-Knopf während eines Laufs startete einen zweiten
Timer; ein Druck während des Befehls war undefiniert.

## 4. Bewertung und Töne

Die Zielzeit wird mit dem Schieberegler eingestellt (15–60 s, Standard 40 s).

| Anzeige | Bedingung (Standard) | Ton |
|---|---|---|
| **GUT** (grün) | Zeit < Zielzeit − 3 s | Applaus |
| **ZU LANGSAM** (rot) | Zeit > Zielzeit + 3 s | „Buh“ (bad.wav) |
| **BESSER ALS MITTEL** (schwarz) | im Band ± 3 s und unter dem Mittelwert | „Anton“ |
| **ZIELBEREICH** (grau) | im Band ± 3 s, nicht unter dem Mittelwert | kein Ton |

Daneben steht der Abstand zur Zielzeit und zur Bestzeit (bzw. „neue
Bestzeit“).

**Farbbalken in der Zeitenliste**: grün = Zeit ≤ Zielzeit, rot = über der
Zielzeit, blau = Fehler markiert. Die Farbe richtet sich nach der aktuell
eingestellten Zielzeit, die Töne nach dem ±3-s-Band – beides wie im
Altsystem.

## 5. Zeitenliste

- **Reihenfolge**: neuester Lauf oben links, dann von links nach rechts und
  nach unten. 14 Läufe sind ohne Blättern sichtbar, ältere mit dem
  **Mausrad**.
- **Markierung** (E21): Nach jedem Lauf ist dieser Lauf automatisch
  markiert (schwarz hinterlegt). Ein anderer Lauf wird durch Anklicken
  markiert. Es ist immer genau ein Lauf markiert.
- **Fehler markieren**: direkt nach dem Lauf einfach **FEHLER** klicken
  (der Lauf ist ja schon markiert). Der Lauf bekommt ein blaues **F**. Bei
  einem markierten Fehler-Lauf heißt der Knopf **FEHLER AUFHEBEN**.
  (*Altsystem:* Rechtsklick)
- **Zeit löschen**: Lauf markieren, **LÖSCHEN**, Rückfrage mit **LÖSCHEN**
  bestätigen (oder ABBRECHEN). (*Altsystem:* Doppelklick oder 3 s halten,
  ohne Rückfrage)
- **Bestzeit**: schnellste Zeit ohne Fehler-Markierung („–“, wenn alle Läufe
  Fehler sind).
- **Mittelwert**: Durchschnitt **aller** Läufe, auch der als Fehler
  markierten (E17, wie im Altsystem). Eine Fehler-Markierung ändert also nur
  die Bestzeit, nicht den Mittelwert.
- Alle Zeiten werden sofort gespeichert.
- **Übungsnummer** (E20): Jedes Einschalten beginnt eine neue Übung („Übung
  1“, „Übung 2“, …, oben links). Ein Neustart mitten in der Übung zählt als
  neue Übung, die Zeiten der vorigen bleiben gespeichert. Einschalten ohne
  gültigen Lauf erzeugt keine leere Übung. Einen Knopf „Neue Übung“ gibt es
  nicht.

## 6. Startbefehl wählen

Auf das Feld mit dem Wappen unten links klicken; es wechselt zum nächsten
Befehl („Startbefehl 2 / 9“). Die Liste der Befehle steht in der
Konfigurationsdatei (siehe [Wartung](wartung.md#neuen-startbefehl-hinzufügen)).
Ist Startton AUS, erscheint das Feld blass.

## 7. Zeiten exportieren

1. USB-Stick (FAT32 oder exFAT, wie neu gekauft) anstecken.
2. **USB-EXPORT** klicken (nicht während eines Laufs möglich). Es erscheint
   „USB-Export läuft …“.
3. Meldung abwarten, z. B. „12 Übungen → export_003 – Stick abziehen“. Der
   Stick ist dann bereits ausgehängt und kann sofort abgezogen werden.

Auf dem Stick entsteht bei jedem Export ein **neuer** Ordner
`zeitnehmung/export_001`, `export_002`, … (nichts wird überschrieben):

| Datei | Inhalt |
|---|---|
| `uebersicht.csv` | eine Zeile pro Übung: Läufe, davon mit Fehler, Bestzeit ohne Fehler, Mittelwert |
| `uebung_0001.csv`, … | alle Läufe einer Übung: Lauf, Zeit, Fehler, Startbefehl, Zielzeit |
| `rohdaten/` | die Originaldateien der SD-Karte (für die Technik) |

Die Dateien öffnen sich direkt in Excel (Dezimalkomma). Sie haben kein Datum
(der Pi hat keine Uhr, E19); die Übungsnummer ist fortlaufend. Gedacht ist
ein Export pro Saison (E20). Die Dateien bleiben danach auf der SD-Karte.

| Meldung | Bedeutung |
|---|---|
| Kein USB-Stick gefunden (FAT32/exFAT) | Stick nicht erkannt oder anders formatiert (z. B. NTFS) |
| Export fehlgeschlagen (Stick voll oder defekt?) | Schreiben ging nicht; anderen Stick versuchen |
| Stick nicht abziehen – Auswerfen fehlgeschlagen | Technik verständigen oder Koffer ausschalten, dann abziehen |

## 8. Ausschalten

Netzstecker ziehen. Die Zeiten werden sofort gespeichert. Ab Phase 4 ist das
System zusätzlich schreibgeschützt, dann ist hartes Ausschalten auch für das
Betriebssystem sicher (wird in Phase 4 getestet). *Altsystem:* hartes
Ausschalten konnte die SD-Karte beschädigen, Zeiten gingen verloren.
