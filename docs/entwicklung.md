# Entwicklung

## 1. Grundregeln

- Quellcode, Kommentare, Commit-Nachrichten: **Englisch**.
  Dokumentation für die Gruppe: Deutsch.
- Python 3.11+ (Pi OS liefert 3.11 oder neuer), nur Pakete, die es auf dem Pi
  auch per `apt` gibt (keine pip-Abhängigkeiten auf dem Pi; für ARMv7 gibt es
  kaum fertige Wheels).
- Logik ohne Qt und ohne Hardware testbar halten (siehe
  [Architektur](architektur.md)).
- Einfach vor clever: Das System soll in 5 Jahren noch jemand verstehen.

## 2. Arbeitsumgebung am Mac

```sh
cd zeitnehmung_neu
python3 -m venv .venv
.venv/bin/pip install gpiozero PyQt5 pytest
```

- GPIO am Mac: gpiozero `MockFactory`, Buzzer per Leertaste.
  Beispiel: `.venv/bin/python3 phase1/buzzer_test.py --mock`
- WAV-Infos ohne Wiedergabe: `python3 phase1/audio_test.py --dry-run <ordner>`
- Temporäre Dateien in `tmp/` (wird von Git ignoriert).

### App am Mac starten

```sh
.venv/bin/python3 app/main.py --config deploy/config.toml --data-dir tmp/data --no-gpio
```

- Fenster 1024×600 wie am Koffer. **Leertaste** = Buzzer, Maus wie am Koffer.
- Ton über `afplay` (am Pi: `aplay` mit `audio.device` aus der Konfiguration).
- Zeiten landen in `tmp/data/uebung_000N.csv`; jeder Start = neue Übung.
- Bildschirmfotos aller Zustände ohne Logik (Design-Prüfung):
  `.venv/bin/python3 tools/ui_mockup.py` → `tmp/mockup/`

## 3. Tests

```sh
.venv/bin/python3 -m pytest tests          # am Mac
python3 -m pytest -q tests                 # am Pi (python3-pytest aus apt)
```

86 Tests (Stand 2026-12-27), am Mac ca. 3 s, am Pi 2B einige Sekunden.

| Datei | Prüft |
|---|---|
| `test_run_controller.py` | gültiger Lauf, Mindestzeit (Grenze genau 10 s), Abbruch während des Befehls, Startton AUS, Knöpfe im falschen Zustand, Druck nach Befehlsende vor dem Timer, Abschneiden auf ms |
| `test_debounce.py` | erste Flanke zählt, Prellen, langes Halten mit Flattern, `rearm_ms`; aufgezeichnete Flanken aus Phase 1 (`tests/data/`) |
| `test_rating.py` | Grenzen `T − m`, `T + m`, Mittelwert, Listenfarbe bei `T` |
| `test_results.py` | Bestzeit/Mittel mit Fehlern und Löschungen (E17), Lauf-Nummern, CSV schreiben/einlesen, abgerissene letzte Zeile, Übungsnummer mit Lücken (E20), Schreibfehler |
| `test_config.py` | fehlende/ungültige Datei, falsche Typen, unbekannte Werte, Bereiche, Startbefehle, Vorlage `deploy/config.toml` fehlerfrei |
| `test_session.py` | ganzer Ablauf mit Tönen und Datei, Markierung des letzten Laufs (E21), Sperren während des Laufs, Neustart = neue Übung, fehlende WAVs, Speicherfehler, Audio-Latenz |
| `test_sound.py` | WAV-Dauer, unlesbare Dateien, Einsammeln beendeter Ton-Prozesse |
| `test_time_display.py` | Teil-Neuzeichnen der großen Zeit deckt alle geänderten Pixel ab |
| `test_export.py` | Export-Ordner zählt hoch, lesbare Tabellen (Zeit abgeschnitten, Fehler, Startbefehl-Name), Übersicht, Rohdaten, Excel-Format (BOM, CRLF) |
| `test_usb_export.py` | Ablauf mit nachgebautem Helfer: Einhängen, Schreiben, Aushängen; kein Stick, Helfer fehlt, Schreib- und Aushängefehler |

Zusätzlich: `tools/ui_mockup.py` (Bildschirmfotos aller Zustände) und
`tools/pi_env_check.py` (Pakete, Gruppen, Schriften am Pi).

## 4. Auf den Pi bringen

Während der Entwicklung direkt vom Mac (Koffer: Host `bwgtime.local`):

```sh
rsync -av --exclude .venv --exclude tmp --exclude .DS_Store --exclude .git --exclude __pycache__ ./ <benutzer>@bwgtime.local:zeitnehmung/
```

Danach den Kiosk-Dienst aktualisieren (kopiert nach `/opt`, startet neu):

```sh
cd ~/zeitnehmung
sudo ./deploy/install.sh
```

Zum schnellen Probieren ohne Installation die Test-Unit
(`sudo systemctl start zeitnehmung-dev@<benutzer>`, siehe
[Test am Koffer](test-koffer-phase2.md) Abschnitt 3). Sie beendet den
Kiosk-Dienst; danach `sudo systemctl start zeitnehmung`.

USB-Export am Mac ohne Stick: `--export-dir tmp/export` an `app/main.py`
anhängen, die Dateien landen dann in diesem Ordner.

Im Betrieb nur über Git (`git pull` + `deploy/install.sh`), damit der Stand
auf dem Pi immer einem Commit entspricht.

## 5. GitHub-Repository anlegen

Noch nicht erledigt. Vorgehen:

1. Auf GitHub ein **privates** Repository anlegen, z. B.
   `zeitnehmung-rainbach`, unter einem Konto oder einer Organisation der
   Gruppe (nicht nur einem Privatkonto, damit die Übergabe möglich bleibt).
2. Lokal:
   ```sh
   cd zeitnehmung_neu
   git init -b main
   git add .
   git status                 # check: no .venv, no images, no secrets
   git commit -m "Initial project documentation and Phase 1 scripts"
   git remote add origin git@github.com:<org>/zeitnehmung-rainbach.git
   git push -u origin main
   ```
3. Mindestens zwei Personen der Gruppe als Admin eintragen.
4. Assets (WAV ca. 50 MB vor, ca. 30 MB nach Entfernen der Duplikate; PNG
   ca. 3 MB) werden normal eingecheckt; Git LFS ist bei der
   Größe nicht nötig. SD-Images **nie** einchecken (`.gitignore`).

## 6. Branches und Releases

- `main` = lauffähiger Stand, der auf dem Koffer läuft.
- Änderungen in Feature-Branches, Merge nach Test am Koffer.
- Release: Version in `CHANGELOG.md`, Git-Tag `v2.x.y`, danach neues
  SD-Image als Ersatzkarte.
- Versionierung: `MAJOR.MINOR.PATCH`; neue App startet bei 2.0.0.

## 7. Assets übernehmen (Phase 2)

Quelle: `Timer_V1.13/audio` und `Timer_V1.13/img` aus dem Backup.
Die neuen Standard-Startbefehle liegen bereits in `assets/audio/` (Herkunft
und Prüfsummen in [QUELLEN.md](../assets/audio/QUELLEN.md)). Herkunft jeder
weiteren übernommenen Datei dort ebenfalls eintragen.
Doppelte Dateien nicht übernehmen:

| Behalten | Duplikat (weglassen) |
|---|---|
| `2016_Angriffsbefehl_LUX.wav` | `LUX.wav` |
| `Angriffsbefehl-OOE.wav` | `OOE.wav` |
| `Angriff_Lasberg.wav` | `Lasberg.wav` |
| `Angriffsbefehl-WKC.wav` | `WKC.wav` |
| `Angriffsbefehl_Loeschangriff_BBL_Niedermayr_2018_v02.wav` | Variante mit „ö“ im Namen |
| `4.3.038_AID_FLA_Bronze_Silber_Angriffsbefehl_LFLB.wav` (bereits in `assets/audio/`) | `Angriffsbefehl_ooe_19.wav` (tonidentisch) |

Alle sechs Paare sind per SHA-256 (bzw. PCM-Daten beim LFLB-Paar) als
identisch bestätigt (2026-12-26).
`Angriffsbefehl_ooe_19.mp3` ist die MP3-Fassung der gleichnamigen WAV und wird
ebenfalls nicht übernommen. Nicht genutzt in V1.13, aber vorhanden:
`special.wav` („Didi Special“, deaktiviert).

Dateinamen ohne Umlaute und Leerzeichen. **Alle Startbefehle mit 44,1 kHz**
(erledigt 2026-12-27, Befehl und Begründung in
[QUELLEN.md](../assets/audio/QUELLEN.md#einheitlich-441-khz)): erst umwandeln,
dann zuschneiden.

Startbefehle müssen mit dem letzten Wort enden (E14). Vor der Übernahme mit
`tools/trim_start_sound.py` zuschneiden; welche alten Dateien das betrifft,
steht in [QUELLEN.md](../assets/audio/QUELLEN.md#alte-startbefehle-aus-v113).
