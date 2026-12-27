# Änderungsprotokoll

Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/).
Versionen der neuen App beginnen bei 2.0.0, um sie vom Altsystem (V1.x) zu
unterscheiden.

## [Unveröffentlicht]

### Hinzugefügt
- Dokumentation: Fotos vom Koffer, Übersichtsschema, Verdrahtungsplan der
  Buzzer-Buchsen (`docs/img/`), Stromversorgung über Powerbank und Laden,
  Übergabe-Faltblatt A4→A5 (`docs/uebergabe/`).
- Phase 4: Datenpartition `/data` (ext4, eigene Partition), schreibgeschütztes
  System per `deploy/overlay.sh on|off|status` (`overlayroot=tmpfs:recurse=0`,
  damit `/data` direkt auf die Karte schreibt), Warnbanner bei fehlender oder
  flüchtiger Datenpartition. Stromausfall-Test am Koffer bestanden.
- Phase 3: Kiosk-Dienst `deploy/zeitnehmung.service` (Benutzer `timer`,
  cage, Neustart nach Absturz), `deploy/install.sh` (App nach
  `/opt/zeitnehmung`, Konfiguration nach `/etc/zeitnehmung` ohne lokale
  Änderungen zu überschreiben, Daten in `/data/zeitnehmung`, Touch-Regel).
  71 Unit-Tests.
- Timer-App Phase 2 (`app/`): Oberfläche 1024×600 (helles, kontrastreiches
  Design, Schrift Barlow unter OFL in `assets/fonts/`), Zeitenliste in zwei
  Spalten, Löschen mit Rückfrage; Kernlogik ohne Qt (Entprellung,
  Zustandsautomat, Bewertung, CSV-Ereignisprotokoll mit fsync, Übungsnummer,
  Konfiguration mit Standardwerten); Ton über `aplay`; Buzzer über gpiozero.
- 60 Unit-Tests (`tests/`), Konfigurationsvorlage `deploy/config.toml`.
- Feedback-Töne `applause.wav`, `bad.wav`, `anton.wav` und Wappen aus V1.13.
- Projektplan (`PLAN.md`) auf Basis der Analyse des SD-Karten-Backups.
- Hardwaretest-Skripte Phase 1 (`phase1/`): Display, Audio, Buzzer, Touch.
- Vollständige Projektdokumentation (`docs/`), Kurzanleitung für den Koffer.
- Aktuelle Startbefehle in `assets/audio/`:
  `4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav` und
  `4.3.038_AID_FLA_Bronze_Silber_Start_Aktiv_Staffel_synchron.wav`
  (aus MP3 umgewandelt), Herkunft in `assets/audio/QUELLEN.md`.
- `tools/trim_start_sound.py`: schneidet Startbefehle nach dem letzten Wort ab.
  Beide neuen Startbefehle zugeschnitten (LFLB −0,700 s, Staffel −1,364 s),
  Originale in `assets/audio/original/`.
- Hardwaretest Phase 1 am Koffer (2026-12-27): Raspbian 13 trixie Lite auf
  32-GB-Karte; Display nur mit `video=HDMI-A-1:1024x600M@60D`; Ton über
  `plughw:CARD=Headphones`; Touch `0eef:0005` per udev-Regel deaktiviert;
  Buzzer-Verkabelung bestätigt. Bluetooth-Stick entfernt.
- Warnung „Datenpartition fehlt“, wenn `/data` nicht eingehängt ist
  (`storage.mount_point`, O18).

### Entfernt
- Knopf USB-EXPORT (E22): wurde nie gebraucht; die Zeiten bleiben auf der
  SD-Karte. Das Feld für den Startbefehl ist dafür breiter.

### Geändert
- `audio_latency_ms` = 30 (Standard und Vorlage), gemessen am Pi 2B (O4).
- Test-Unit `zeitnehmung-dev@.service` beendet beim Start den Kiosk-Dienst.
- Buzzer-Entprellung: statt fester Sperrzeit Neu-Scharfschalten nach 500 ms
  durchgehend HIGH (`rearm_ms`), Zeitstempel = erste Flanke.

### Entschieden (Details in `docs/entscheidungen.md`)
- E16 „Startton AUS“ bleibt; E17 Mittelwert mit allen Läufen, Bestzeit ohne
  Fehler-Läufe; E18 alle alten Startbefehle übernehmen; E19 kein Datum;
  E20 jeder App-Start = neue Übung (`uebung_000N.csv`), kein Button
  „Neue Übung“, Export einmal pro Saison; E21 letzter Lauf automatisch
  markiert; E22 kein USB-Export; E23 Kiosk-Benutzer.

## Altsystem (Referenz)

| Version | Zeitraum | Bemerkung |
|---|---|---|
| V1.1 – V1.9 | 2016–2017 | Java-Versionen, Details nicht dokumentiert |
| V1.10 Kuppelcup | 2017 | Sonderversion Kuppelcup |
| V1.12 Kuppelcup18 | 2018 | Sonderversion Kuppelcup 2018 |
| V1.13 | 2018–2020 | Letzte genutzte Version, siehe [Altsystem](docs/altsystem.md) |
| GEMEINDE | 2017 | Variante mit Wandsensoren und Lampen, nicht mehr genutzt |
| NODE | 2016–2017 | Node.js/Browser-Experiment |
