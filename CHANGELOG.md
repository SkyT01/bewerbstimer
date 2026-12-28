# Änderungsprotokoll

Format angelehnt an [Keep a Changelog](https://keepachangelog.com/de/).
Versionen der neuen App beginnen bei 2.0.0, um sie vom Altsystem (V1.x) zu
unterscheiden.

## [Unveröffentlicht]

### Dokumentation
- Repository ist öffentlich (E24): Hinweise auf „privat“ entfernt, Rechte der
  Assets neu formuliert (öffentlich zugängliche Quellen, private Nutzung).
- Pi klont per HTTPS ohne Deploy-Key (Installation, Entwicklung); Umstellung
  bestehender Karten beschrieben.
- Kontakt in Kurzanleitung und Übergabe-Faltblatt: E-Mail statt Telefonnummer.
- README: Bildschirmfoto der App (`docs/img/app_screenshot.png`) vor den
  Kofferfotos.

## [2.0.0] – 2026-12-27

Neuaufbau der Zeitnehmung: neue App, neues Betriebssystem, kioskartiger
Betrieb, stromausfallsicher. Ersetzt das Java-Altsystem V1.13.

### App (`app/`, Python 3 / PyQt5)
- Oberfläche 1024×600, hell und kontrastreich für den Einsatz im Freien,
  Schrift Barlow (OFL); Bedienung mit Maus, Buzzer oder Leertaste.
- Lauf: Startbefehl, Zeit startet genau am Ende des Befehls
  (WAV-Dauer + gemessene Audio-Latenz 30 ms); Abbruch während des Befehls;
  „Startton AUS“ startet sofort; Läufe unter 10 s werden verworfen.
- 9 Startbefehle mit Wappen, Liste in `config.toml`; die beiden aktuellen
  Befehle (LFLB, Staffel) nach dem letzten Wort zugeschnitten.
- Bewertung gegen einstellbare Zielzeit (15–60 s) mit Tönen; Bestzeit ohne
  Fehler-Läufe, Mittelwert über alle Läufe (wie im Altsystem).
- Zeitenliste in zwei Spalten, letzter Lauf automatisch markiert, Fehler mit
  einem Klick, Löschen mit Rückfrage.
- Jeder Start = neue Übung; jede Zeit sofort als CSV gespeichert (fsync).
- Buzzer über gpiozero/lgpio (BCM 24), Entprellung mit Neu-Scharfschalten
  nach 500 ms.
- Warnbalken bei Problemen: Buzzer nicht verfügbar, Speichern
  fehlgeschlagen, Datenpartition fehlt oder liegt nur im Arbeitsspeicher.
- 78 Unit-Tests (`tests/`).

### System (`deploy/`)
- Raspberry Pi OS 13 „trixie“ auf dem Pi 2B; Display per
  `video=HDMI-A-1:1024x600M@60D`; Touch per udev-Regel deaktiviert.
- Kiosk-Dienst `zeitnehmung.service` (cage, Benutzer `timer`, Neustart nach
  Absturz), App startet ca. 55 s nach dem Einschalten.
- `install.sh`: App nach `/opt/zeitnehmung`, Konfiguration nach
  `/etc/zeitnehmung` (lokale Änderungen bleiben erhalten), Daten nach
  `/data/zeitnehmung`.
- Eigene Datenpartition `/data`; schreibgeschütztes System per
  `overlay.sh on|off|status` (`overlayroot=tmpfs:recurse=0`).
  Stromausfall-Test bestanden.

### Dokumentation
- Bedienungsanleitung, Kurzanleitung, Übergabe-Faltblatt (A4 → A5),
  Hardware mit Fotos, Schema und Verdrahtungsplan, Installation von Grund auf,
  Wartung, Architektur, Entscheidungen (E1–E25).
- Archiv des Altsystems in `legacy/`: alle Java-Versionen V1.1–V1.13 und
  GEMEINDE, Startskripte, Paketliste und Konfiguration.

### Bewusst nicht übernommen
- Kein USB-Export (E22), keine Uhrzeit (E19), keine GoPro-Steuerung,
  keine Gruppenwahl, Touch bleibt aus.

## Altsystem (Referenz)

| Version | Zeitraum | Bemerkung |
|---|---|---|
| V1.1 – V1.9, V1.11 | 2016–2017 | Java-Versionen, archiviert in `legacy/java/` |
| V1.10 Kuppelcup | 2017 | Sonderversion Kuppelcup |
| V1.12 Kuppelcup18 | 2018 | Sonderversion Kuppelcup 2018 |
| V1.13 | 2020–2026 | Letzte genutzte Version, siehe [Altsystem](docs/altsystem.md) |
| GEMEINDE | 2017 | Variante mit Wandsensoren und Lampen, nicht mehr genutzt |
| NODE | 2016–2017 | Node.js/Browser-Version, nicht archiviert |
