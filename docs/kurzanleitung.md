# Kurzanleitung Zeitnehmung

*Zum Ausdrucken. Gehört in den Koffer.* Gilt für das neue System ab
Version 2.0. Für das Altsystem siehe [altsystem.md](altsystem.md).

## Aufbauen

1. Koffer öffnen, Buzzer-Kabel anstecken, Maus anstecken.
2. Lautsprecher einschalten: nur leichtes Rauschen hörbar, kein Ton (einen
   Ton gibt es nur beim Ausschalten).
3. Netzteil anstecken. Der Pi startet von selbst, nach ca. 1 Minute erscheint
   die Zeitnehmung. Kein Einschaltknopf nötig.

## Lauf

| Was | Wie |
|---|---|
| Startbefehl wählen | Feld mit dem Wappen **unten links** anklicken (wechselt durch) |
| Lauf starten | **Buzzer drücken** oder **START** klicken (oder Leertaste) |
| | → Angriffsbefehl wird abgespielt (gelber Balken), **nach dem Befehl läuft die Zeit** |
| Lauf stoppen | **Buzzer drücken** oder **STOP** klicken (oder Leertaste) |
| Abbrechen | Buzzer/**ABBRECHEN** **während des Befehls** → Lauf verworfen |
| Ohne Befehl starten | Unten **STARTTON AUS** → Zeit startet sofort beim Drücken |

- Läufe unter **10 s** werden verworfen (Fehlauslösung).
- Töne danach: **Applaus** = gut, **Buh** = zu langsam, **„Anton“** = besser
  als der Mittelwert.
- Balken in der Liste: grün = unter Zielzeit, rot = über Zielzeit,
  blau mit **F** = Fehler.

## Zeitenliste

| Was | Wie |
|---|---|
| Zielzeit einstellen | Schieberegler unten (15–60 s) |
| Fehler eintragen | **Direkt nach dem Lauf FEHLER klicken** (der letzte Lauf ist schon markiert) |
| Fehler entfernen | Lauf anklicken → **FEHLER AUFHEBEN** |
| Zeit löschen | Lauf anklicken → **LÖSCHEN** → nochmal **LÖSCHEN** |
| Ältere Läufe sehen | Mausrad über der Liste |
| Neues Training | Koffer einschalten – jedes Einschalten ist eine neue Übung |

Die Zeiten werden sofort gespeichert. Oben links steht „Übung N“. Nach einem
Neustart beginnt eine neue Übung, die alten Zeiten bleiben gespeichert.
Bestzeit zählt nur Läufe ohne Fehler, der Mittelwert zählt alle Läufe.

## Abbauen

Netzstecker ziehen, Lautsprecher ausschalten (Ton beim Ausschalten ist
normal). Die Zeiten sind dann schon gespeichert.

## Wenn etwas nicht geht

| Problem | Abhilfe |
|---|---|
| Bildschirm schwarz | Netzteil prüfen, HDMI-Kabel prüfen, 1 Minute warten |
| Gelbe Leiste oben | Text lesen; „Buzzer nicht verfügbar“: Stecker prüfen, START/STOP am Bildschirm geht immer; „Datenpartition fehlt“ oder „… nur im Arbeitsspeicher“: Zeitnahme geht, Zeiten werden aber nicht gespeichert – Technik verständigen |
| Kein Ton | Lautsprecher eingeschaltet (leichtes Rauschen)? Kabel und Lautstärke prüfen |
| Buzzer reagiert nicht | Buzzer-Stecker prüfen; START/STOP am Bildschirm geht immer |
| App hängt | Netzstecker ziehen, 5 s warten, wieder anstecken |

Kontakt Technik: ______________________ Tel.: ______________________
