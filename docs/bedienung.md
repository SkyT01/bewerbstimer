# Bedienungsanleitung

Gilt für das neue System ab Version 2.0. **[geplant]**: Die App ist noch
nicht gebaut; dieses Dokument beschreibt das Zielverhalten und wird mit der
Umsetzung (Phase 2/3) aktualisiert. Abweichungen zum Altsystem V1.13 sind
jeweils angegeben.

## 1. Inbetriebnahme

1. Buzzer-Kabel, USB-Maus und Lautsprecher anschließen (siehe
   [Hardware](hardware.md)).
2. Netzteil anstecken. Der Raspberry Pi startet automatisch direkt in die
   Zeitnehmung (Vollbild, kein Desktop). Startzeit ca. 1 Minute.
3. Der Touchscreen ist **absichtlich deaktiviert** (er löste früher
   Geisterklicks aus). Bedienung nur mit der Maus.

*Altsystem:* Desktop startete, die App wurde über `start_JAVA.sh` am Desktop
gestartet.

## 2. Bildschirmaufbau

```
+-------------------------------------------------------------+
| [Wappen]           23,45               [Startton EIN/AUS]   |
|  Startbefehl       laufende Zeit                            |
+--------+------------------------------------------+---------+
|        |  38,12  41,07  39,55  ...                |         |
| START  |  (Zeitenliste, Farbe = Bewertung)        |  STOP   |
|        |                                          |         |
+--------+------------------------------------------+---------+
| Best: 38,12   Mittel: 39,58   Zielzeit [====|====] 40 s     |
| Übung 12      [Fehler]  [Löschen]  [Export USB]             |
+-------------------------------------------------------------+
```

Zeitformat: Sekunden,Hundertstel (z. B. `38,12`).

## 3. Ablauf eines Laufs

| Zustand | Anzeige | Buzzer / Start / Stop / Leertaste |
|---|---|---|
| **Bereit** | letzte Zeit | Buzzer, Start oder Leertaste → Startbefehl wird abgespielt |
| **Startbefehl** | „Achtung …“ | Buzzer, Stop oder Leertaste → **Lauf abgebrochen**, zurück zu Bereit |
| **Läuft** | Zeit zählt | Buzzer, Stop oder Leertaste → Zeit gestoppt |
| **Ergebnis** | gestoppte Zeit | Ton je nach Bewertung, dann Bereit |

- Die Zeit startet genau am Ende des Angriffsbefehls.
- Der Buzzer ist entprellt: Ein Druck zählt nur einmal. Nach einem Druck wird
  der Buzzer für kurze Zeit ignoriert (Wert aus Phase-1-Test, siehe
  [Entscheidungen](entscheidungen.md)).
- Start-Knopf während eines laufenden Laufs hat **keine** Wirkung (im
  Altsystem startete er einen zweiten Timer).
- Läufe unter der Mindestzeit (Standard 10 s) werden verworfen.
- **Startton AUS** (Button oben rechts, E16): Die Zeit startet sofort beim
  Drücken, ohne Befehl. Nochmal klicken = Startton wieder EIN.

## 4. Bewertung und Töne

Die Zielzeit wird mit dem Schieberegler eingestellt (15–60 s, Standard 40 s).

| Ergebnis | Bedingung (Standard) | Ton | Farbe in der Liste |
|---|---|---|---|
| Gut | Zeit < Zielzeit − 3 s | Applaus | grün |
| Schlecht | Zeit > Zielzeit + 3 s | „Buh“ (bad.wav) | rot |
| Dazwischen, besser als Mittelwert | Zielzeit ± 3 s und < Mittelwert | „Anton“ | grün/rot je nach Zielzeit |
| Dazwischen | sonst | kein Ton | grün/rot je nach Zielzeit |
| Fehler markiert | manuell | – | blau |

Die Farbe in der Liste richtet sich nur nach der Zielzeit (grün ≤ Zielzeit,
rot > Zielzeit), die Töne nach dem ±3-s-Band. Beides ist wie im Altsystem.

## 5. Zeitenliste

- **Bestzeit**: schnellste Zeit ohne Fehler-Markierung.
- **Mittelwert**: Durchschnitt **aller** Läufe, auch der als Fehler
  markierten (wie im Altsystem). Die Fehleranzahl wird nicht notiert, die
  Laufzeit zählt trotzdem.
- **Fehler markieren**: Zeit anklicken, dann **Fehler**. Nochmal = Markierung
  entfernen. (*Altsystem:* Rechtsklick)
- **Zeit löschen**: Zeit anklicken, dann **Löschen** und bestätigen.
  (*Altsystem:* Doppelklick oder 3 s gedrückt halten, ohne Rückfrage)
- Alle Zeiten werden sofort auf der SD-Karte gespeichert.
- **Übungsnummer** (E20): Jedes Einschalten des Koffers beginnt eine neue
  Übung („Übung 1“, „Übung 2“, …), die Nummer steht unten links. Wird während
  einer Übung neu gestartet, zählt das als neue Übung – die Zeiten der
  vorigen Übung bleiben gespeichert. Die Nummer wird erst beim ersten
  gültigen Lauf vergeben, Einschalten ohne Lauf erzeugt keine leere Übung.
  Einen Knopf „Neue Übung“ gibt es nicht.

## 6. Startbefehl wählen

Auf das Wappen oben links klicken; es wechselt zum nächsten Befehl. Die Liste
der Befehle steht in der Konfigurationsdatei (siehe
[Architektur](architektur.md#konfiguration)). Neue Befehle: WAV-Datei und
Wappen kopieren, eine Zeile in der Konfiguration ergänzen.

## 7. Zeiten exportieren **[geplant]**

1. USB-Stick (FAT32) anstecken.
2. **Export USB** klicken. Alle gespeicherten Übungen werden als CSV-Dateien
   (`uebung_0001.csv`, `uebung_0002.csv`, … – ohne Datum, der Pi hat keine
   Uhr) auf den Stick geschrieben.
3. Meldung „Export fertig“ abwarten, dann Stick abziehen.

Die CSV-Dateien lassen sich mit Excel oder Numbers öffnen. Gedacht ist ein
Export pro Saison (E20). Die Dateien bleiben danach auf der SD-Karte.

## 8. Ausschalten

Netzstecker ziehen. Ab Version 2.0 ist das System schreibgeschützt und die
Zeiten werden sofort gespeichert, daher ist hartes Ausschalten sicher (wird in
Phase 4 getestet). *Altsystem:* hartes Ausschalten konnte die SD-Karte
beschädigen, Zeiten gingen verloren.
