# Kurzanleitung Zeitnehmung

*Zum Ausdrucken. Gehört in den Koffer.* **[geplant]** – gilt für das neue
System ab Version 2.0. Für das Altsystem siehe [altsystem.md](altsystem.md).

## Aufbauen

1. Koffer öffnen, Buzzer-Kabel anstecken, Maus anstecken.
2. Netzteil anstecken. Der Pi startet von selbst, nach ca. 1 Minute erscheint
   die Zeitnehmung. Kein Einschaltknopf nötig.

## Lauf

| Was | Wie |
|---|---|
| Startbefehl wählen | Auf das Wappen oben links klicken (wechselt durch) |
| Lauf starten | **Buzzer drücken** oder **Start** klicken (oder Leertaste) |
| | → Angriffsbefehl wird abgespielt, **nach dem Befehl läuft die Zeit** |
| Lauf stoppen | **Buzzer drücken** oder **Stop** klicken (oder Leertaste) |
| Abbrechen | Buzzer/Stop **während des Befehls** → Lauf verworfen |
| Ohne Befehl starten | Button **Startton EIN/AUS** oben rechts auf AUS → Zeit startet sofort |

- Läufe unter **10 s** werden ignoriert (Fehlauslösung).
- Töne danach: **Applaus** = gut, **Buh** = schlecht, **„Anton“** = besser als
  der Mittelwert.
- Grün = unter Zielzeit, Rot = über Zielzeit, Blau = Fehler markiert.

## Zeitenliste

| Was | Wie |
|---|---|
| Zielzeit einstellen | Schieberegler unten (15–60 s) |
| Fehler markieren | Zeit anklicken → **Fehler** (zählt nicht als Bestzeit) |
| Zeit löschen | Zeit anklicken → **Löschen** → bestätigen |
| Neues Training | Koffer einschalten – jedes Einschalten ist eine neue Übung |

Die Zeiten werden sofort gespeichert. Unten links steht „Übung N“. Nach einem
Neustart beginnt eine neue Übung, die alten Zeiten bleiben gespeichert.
Bestzeit zählt nur Läufe ohne Fehler, der Mittelwert zählt alle Läufe.

## Abbauen

Netzstecker ziehen. Das ist ab Version 2.0 sicher (schreibgeschütztes System).

## Wenn etwas nicht geht

| Problem | Abhilfe |
|---|---|
| Bildschirm schwarz | Netzteil prüfen, HDMI-Kabel prüfen, 1 Minute warten |
| Kein Ton | Lautsprecher-Kabel und -Lautstärke prüfen |
| Buzzer reagiert nicht | Buzzer-Stecker prüfen; Start/Stop am Bildschirm geht immer |
| App hängt | Netzstecker ziehen, 5 s warten, wieder anstecken |

Kontakt Technik: ______________________ Tel.: ______________________
