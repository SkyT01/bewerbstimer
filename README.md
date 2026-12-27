# Zeitnehmungskoffer – Bewerbsgruppe Rainbach

Zeitnehmung für das Training der Feuerwehr-Bewerbsgruppe Rainbach: Ein
Raspberry Pi im Koffer spielt den Angriffsbefehl ab, startet danach die Zeit
und stoppt sie per Buzzer. Die Zeiten werden auf einem 7"-Bildschirm angezeigt,
bewertet (gut/schlecht, Bestzeit, Mittelwert) und mit Tönen kommentiert.

Dieses Repository enthält den **Neuaufbau** des Systems (Python/PyQt5 auf
aktuellem Raspberry Pi OS) und die Dokumentation des Altsystems (Java V1.13 auf
Raspbian Jessie, 2015–2020).

## Projektstatus

| Phase | Inhalt | Status |
|---|---|---|
| 0 | Altsystem sichern (SD-Karten-Image) | erledigt (2026-12-26) |
| 1 | Hardwaretest am Koffer (Skripte in `phase1/`) | erledigt (2026-12-27): Display, Ton, Touch, Buzzer-Verkabelung, Neustart OK; offen: Pilztaster messen, sobald verfügbar |
| 2 | Neue Timer-App (am Mac entwickelt) | erledigt (2026-12-27): läuft am Koffer, Buzzer und Töne OK |
| 3 | Kiosk-Betrieb am Pi (systemd + cage) | fast erledigt (2026-12-27): läuft am Koffer, Autostart ca. 55 s; offen: B11 |
| 4 | Härtung (Read-only-Root, Datenpartition) | geplant |
| 5 | Praxistest beim Training | geplant |

Abschnitte, die sich auf noch nicht gebaute Teile beziehen, sind in der
Dokumentation mit **[geplant]** markiert.

### Stand und nächste Schritte (2026-12-27)

- Der Pi im Koffer ist eingerichtet wie in [Installation](docs/installation.md)
  Abschnitte 1–4 beschrieben (Raspbian 13 trixie, Display-Eintrag in
  `cmdline.txt`, Touch-Regel). Phase-1-Skripte liegen dort in `~/zeitnehmung`.
- Alle Entscheidungen bis E23 stehen in
  [Entscheidungen](docs/entscheidungen.md); offen sind O3, O4, O7, O8, O10,
  O11, O14.
- **Phase 2 erledigt** (2026-12-27): Oberfläche (helles Design für den
  Einsatz im Freien), Kernlogik mit Tests, App läuft unter cage auf dem Pi 2B
  (CPU 40 % eines Kerns, 52 °C, siehe [Test Phase 2](docs/test-koffer-phase2.md)),
  alle neun Startbefehle mit 44,1 kHz am Koffer angehört, Audio-Latenz 30 ms
  (O4).
- **Phase 3 läuft** (Freigabe 2026-12-27). Gebaut und am Mac getestet
  (71 Tests): Kiosk-Dienst `zeitnehmung.service`, `deploy/install.sh` (E23).
  Kein USB-Export (E22). Test am Koffer 2026-12-27
  ([Test Phase 3](docs/test-koffer-phase3.md)): Installation, Autostart
  (ca. 55 s), Neustart nach Absturz, Buzzer, Touch aus: OK. **Offen:**
  Wartungskonsole Strg+Alt+F2 (B11).
- Sobald die Pilztaster verfügbar sind: `phase1/buzzer_test.py` damit
  wiederholen (O3).

## Dokumentation

| Dokument | Für wen | Inhalt |
|---|---|---|
| [Kurzanleitung](docs/kurzanleitung.md) | alle | 1 Seite zum Ausdrucken, liegt im Koffer |
| [Bedienungsanleitung](docs/bedienung.md) | Gruppe | Einschalten, Lauf starten, Zeitenliste, Ausschalten |
| [Hardware & Verkabelung](docs/hardware.md) | Technik | Kofferinhalt, Pinbelegung, Buzzer, Ersatzteile |
| [Installation](docs/installation.md) | Technik | SD-Karte von Grund auf neu aufsetzen |
| [Wartung & Fehlerbehebung](docs/wartung.md) | Technik | Updates, Zeiten sichern, Backup, Probleme lösen |
| [Architektur](docs/architektur.md) | Entwicklung | Aufbau der neuen App, Zeitmessung, Konfiguration |
| [Entwicklung](docs/entwicklung.md) | Entwicklung | Arbeiten am Mac, Tests, Git/GitHub, Releases |
| [Entscheidungen & offene Punkte](docs/entscheidungen.md) | alle | Was wurde entschieden, was ist noch zu klären |
| [Altsystem V1.13](docs/altsystem.md) | Technik | Dokumentation des alten Java-Systems |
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
phase1/              Hardwaretest-Skripte (Display, Audio, Buzzer, Touch)
app/                 Timer-App (Python, PyQt5), Einstieg app/main.py
assets/audio/        Startbefehle (zugeschnitten) und Feedback-Töne, Herkunft in QUELLEN.md
assets/audio/original/  Unveränderte Originale der Startbefehle
assets/fonts/        Schrift Barlow (SIL Open Font License)
assets/img/          Wappen (PNG)
tools/               Startbefehle zuschneiden, UI-Bildschirmfotos, Pi-Umgebungsprüfung
deploy/              install.sh, Kiosk-Dienst, Konfigurationsvorlage, Test-Unit
tests/               Unit-Tests (pytest), Testdaten in tests/data/
```

## Übergabe mit dem Koffer

Bei Übergabe an eine neue verantwortliche Person:

1. Kurzanleitung ausgedruckt (laminiert) im Koffer.
2. Admin-Zugang zum GitHub-Repository (öffentlich, E24) übertragen oder ergänzt.
3. Ersatz-SD-Karte mit aktuellem Image im Koffer, beschriftet mit Datum und
   Version (siehe [Wartung](docs/wartung.md#sd-karte-sichern-und-wiederherstellen)).
4. Alte SD-Karte (Altsystem V1.13) beschriftet aufbewahrt, nicht überschreiben.
5. Zugangsdaten (Benutzer, Passwort, ggf. WLAN) **nicht im Repository**,
   sondern separat übergeben.

## Rechte

Öffentliches Repository der Bewerbsgruppe Rainbach
(<https://github.com/SkyT01/bewerbstimer>), Entscheidung der Gruppe vom
2026-12-27 (E24). Die Angriffsbefehl-Aufnahmen und Wappen in `assets/audio/`
und `assets/img/` stammen von Dritten; die Rechte bleiben bei den jeweiligen
Urhebern (Herkunft in [QUELLEN](assets/audio/QUELLEN.md)). Sie liegen hier nur
für den Betrieb der Zeitnehmung. Wer Rechte an einer Datei hat und sie nicht
veröffentlicht sehen möchte: bitte über GitHub melden, die Datei wird dann
entfernt. Schrift Barlow: SIL Open Font License (`assets/fonts/OFL.txt`).

Code und Dokumentation: MIT-Lizenz, siehe [LICENSE](LICENSE). Die Lizenz gilt
nicht für `assets/audio/`, `assets/img/` und `assets/fonts/`.
