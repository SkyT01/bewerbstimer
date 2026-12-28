# Zeitnehmungskoffer – Bewerbsgruppe Rainbach

Zeitnehmung für das Training der Feuerwehr-Bewerbsgruppe Rainbach: Ein
Raspberry Pi im Koffer spielt den Angriffsbefehl ab, startet danach die Zeit
und stoppt sie per Buzzer. Die Zeiten werden auf einem 7"-Bildschirm angezeigt,
bewertet (gut/schlecht, Bestzeit, Mittelwert) und mit Tönen kommentiert.

Dieses Repository enthält den **Neuaufbau** des Systems (Python/PyQt5 auf
aktuellem Raspberry Pi OS) und die Dokumentation des Altsystems (Java V1.13 auf
Raspbian Jessie, 2015–2020).

![Bildschirm der Zeitnehmung nach einem Lauf](docs/img/app_screenshot.png)

*Die Oberfläche (1024×600) nach einem Lauf: links die große Laufzeit mit
Bewertung gegen die Zielzeit und der START/STOP-Knopf, rechts Bestzeit,
Mittelwert und die Zeitenliste (grün = unter Zielzeit, rot = darüber, blaues F
= Fehler), unten Startbefehl, Startton EIN/AUS und Zielzeit. Beispieldaten,
erzeugt mit `tools/ui_mockup.py`.*

| | |
|---|---|
| ![Koffer offen im Betrieb](docs/img/koffer_offen.jpg) | ![Kofferinneres](docs/img/koffer_innen.jpg) |
| Im Betrieb: Bildschirm im Deckel, Zeitnehmung bereit | Unterteil: Maus, Lautsprecher, Raspberry Pi, Powerbank |
| ![Koffer geschlossen](docs/img/koffer_aussen.jpg) | ![Buzzer-Buchsen](docs/img/koffer_buchsen.jpg) |
| Koffer geschlossen | Seitenplatte mit zwei Buchsen für die Buzzer |

### Aufbau

![Schema: Komponenten und Verbindungen](docs/img/schema_uebersicht.svg)

Die Powerbank versorgt den Raspberry Pi, der Pi versorgt Bildschirm, Maus und
WLAN-Stick. Der Lautsprecher hängt analog am Klinkenausgang (kein Bluetooth,
damit der Startbefehl ohne Verzögerung kommt). Die Buzzer werden an einer
der beiden Buchsen seitlich angesteckt (parallel, GPIO BCM 24). Details,
Verdrahtungsplan und Ersatzteile: [Hardware](docs/hardware.md).

## Projektstatus

| Phase | Inhalt | Status |
|---|---|---|
| 0 | Altsystem sichern (SD-Karten-Image) | erledigt (2026-12-26) |
| 1 | Hardwaretest am Koffer (Skripte in `phase1/`) | erledigt (2026-12-27): Display, Ton, Touch, Buzzer-Verkabelung, Neustart OK; offen: Buzzer messen, sobald verfügbar |
| 2 | Neue Timer-App (am Mac entwickelt) | erledigt (2026-12-27): läuft am Koffer, Buzzer und Töne OK |
| 3 | Kiosk-Betrieb am Pi (systemd + cage) | erledigt (2026-12-27): läuft am Koffer, Autostart ca. 55 s; offen nur B11 (Wartungskonsole Strg+Alt+F2) |
| 4 | Härtung (Read-only-Root, Datenpartition) | erledigt (2026-12-27): Datenpartition `/data`, Read-only-Root mit `deploy/overlay.sh`, Stromausfall-Test bestanden |
| 5 | Praxistest beim Training | geplant |

### Stand und nächste Schritte (2026-12-27)

- Die SD-Karte im Koffer ist neu aufgesetzt nach
  [Installation](docs/installation.md) (Raspbian 13 trixie, Host `bwgtime`,
  Admin `bwg`, Kiosk-Benutzer `timer`, Datenpartition `/data`,
  schreibgeschütztes System per `deploy/overlay.sh`).
- App: 78 Unit-Tests, Zeitnahme, Startbefehle, Bewertung und Zeitenliste am
  Koffer geprüft ([Test Phase 2](docs/test-koffer-phase2.md),
  [Test Phase 3](docs/test-koffer-phase3.md)). Stromausfall-Test bestanden.
- Kein USB-Export (E22); die Zeiten bleiben auf der SD-Karte.
- Alle Entscheidungen bis E25 und die offenen Punkte stehen in
  [Entscheidungen](docs/entscheidungen.md). Offen sind nur noch O3 (Buzzer
  messen), O10 (weitere Admins) und B11 (Wartungskonsole).
- **Version 2.0.0** (Tag `v2.0.0`, 2026-12-27, siehe
  [Änderungsprotokoll](CHANGELOG.md)). Nächste Schritte: Image der fertigen
  Karte auf das OneDrive der Feuerwehr Rainbach, Praxistest beim Training
  (Phase 5).

## Dokumentation

| Dokument | Für wen | Inhalt |
|---|---|---|
| [Übergabe-Faltblatt](docs/uebergabe/uebergabe_a5.html) | alle | A4 doppelseitig, auf A5 gefaltet: Funktionen, Kurzanleitung, Kontakt; liegt im Koffer |
| [Kurzanleitung](docs/kurzanleitung.md) | alle | 1 Seite zum Ausdrucken |
| [Bedienungsanleitung](docs/bedienung.md) | Gruppe | Einschalten, Lauf starten, Zeitenliste, Ausschalten |
| [Hardware & Verkabelung](docs/hardware.md) | Technik | Fotos, Schema, Verdrahtungsplan, Pinbelegung, Stromversorgung, Ersatzteile |
| [Installation](docs/installation.md) | Technik | SD-Karte von Grund auf neu aufsetzen |
| [Wartung & Fehlerbehebung](docs/wartung.md) | Technik | Updates (Overlay aus/ein), Zeiten sichern, Backup, Probleme lösen |
| [Architektur](docs/architektur.md) | Entwicklung | Aufbau der neuen App, Zeitmessung, Konfiguration |
| [Entwicklung](docs/entwicklung.md) | Entwicklung | Arbeiten am Mac, Tests, Git/GitHub, Releases |
| [Entscheidungen & offene Punkte](docs/entscheidungen.md) | alle | Was wurde entschieden, was ist noch zu klären |
| [Altsystem V1.13](docs/altsystem.md) | Technik | Dokumentation des alten Java-Systems |
| [Archiv Altsystem](legacy/README.md) | Technik | Alle Java-Versionen V1.1–V1.13, [Pakete und Konfiguration](legacy/system/README.md) |
| [Hardwaretest Phase 1](phase1/README.md) | Technik | Ablauf und Skripte für den ersten Test am Koffer |
| [Test am Koffer Phase 2](docs/test-koffer-phase2.md) | Technik | App am Koffer testen, Ergebnisse (CPU, Temperatur) |
| [Test am Koffer Phase 3](docs/test-koffer-phase3.md) | Technik | Installation, Autostart, Absturz-Neustart |
| [Projektplan](PLAN.md) | Entwicklung | Ursprünglicher Plan (englisch) |
| [Änderungsprotokoll](CHANGELOG.md) | alle | Versionen und Änderungen |

## Repository-Struktur

```
README.md            Diese Übersicht
CHANGELOG.md         Änderungsprotokoll
PLAN.md              Projektplan (englisch)
docs/                Dokumentation (deutsch)
docs/img/            Bildschirmfoto der App, Fotos vom Koffer, Schema, Verdrahtungsplan
docs/uebergabe/      Übergabe-Faltblatt (HTML zum Drucken)
phase1/              Hardwaretest-Skripte (Display, Audio, Buzzer, Touch)
legacy/              Archiv des Altsystems: alle Java-Versionen, Paketliste, Konfiguration
app/                 Timer-App (Python, PyQt5), Einstieg app/main.py
assets/audio/        Startbefehle (zugeschnitten) und Feedback-Töne, Herkunft in QUELLEN.md
assets/audio/original/  Unveränderte Originale der Startbefehle
assets/fonts/        Schrift Barlow (SIL Open Font License)
assets/img/          Wappen (PNG)
tools/               Startbefehle zuschneiden, UI-Bildschirmfotos, Pi-Umgebungsprüfung
deploy/              install.sh, overlay.sh, Kiosk-Dienst, Konfigurationsvorlage, Test-Unit
tests/               Unit-Tests (pytest), Testdaten in tests/data/
```

## Übergabe mit dem Koffer

Übergeben wird **nur der Koffer, so wie er ist**, mit dem
[Übergabe-Faltblatt](docs/uebergabe/uebergabe_a5.html) darin.

- Das aktuelle System (Programm, Konfiguration, Installations- und
  Wartungsanleitung) liegt in diesem Repository, ebenso das Archiv des alten
  Java-Systems mit allen Versionen, Paketliste und Konfiguration
  ([legacy/](legacy/README.md)). Damit lässt sich eine SD-Karte
  jederzeit neu aufsetzen ([Installation](docs/installation.md)).
- Das Repository ist öffentlich (E24), Lesen und Klonen ohne Konto.
  Schreibrechte beim Kontakt anfragen; weitere Admins der Gruppe ergänzen
  (O10).
- Zugangsdaten (Pi-Login, WLAN) stehen **nicht im Repository**, sondern sind
  beim Kontakt erhältlich.

## Rechte

Öffentliches Repository der Bewerbsgruppe Rainbach
(<https://github.com/SkyT01/bewerbstimer>, E24). Die Angriffsbefehl-Aufnahmen,
Töne und Wappen in `assets/audio/` und `assets/img/` stammen aus öffentlich
zugänglichen Quellen; die Rechte bleiben bei den jeweiligen Urhebern (Herkunft
in [QUELLEN](assets/audio/QUELLEN.md)). Sie sind für die private Nutzung durch
die Bewerbsgruppe enthalten. Schrift Barlow: SIL Open Font License
(`assets/fonts/OFL.txt`).

Code und Dokumentation: MIT-Lizenz, siehe [LICENSE](LICENSE). Die Lizenz gilt
nicht für `assets/audio/`, `assets/img/` und `assets/fonts/`.
