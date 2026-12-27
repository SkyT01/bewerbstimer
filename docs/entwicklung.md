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

78 Tests (Stand 2026-12-27), am Mac ca. 2 s, am Pi 2B einige Sekunden.

| Datei | Prüft |
|---|---|
| `test_run_controller.py` | gültiger Lauf, Mindestzeit (Grenze genau 10 s), Abbruch während des Befehls, Startton AUS, Knöpfe im falschen Zustand, Druck nach Befehlsende vor dem Timer, Abschneiden auf ms |
| `test_debounce.py` | erste Flanke zählt, Prellen, langes Halten mit Flattern, `rearm_ms`; aufgezeichnete Flanken aus Phase 1 (`tests/data/`) |
| `test_rating.py` | Grenzen `T − m`, `T + m`, Mittelwert, Listenfarbe bei `T` |
| `test_results.py` | Bestzeit/Mittel mit Fehlern und Löschungen (E17), Lauf-Nummern, CSV schreiben/einlesen, abgerissene letzte Zeile, Übungsnummer mit Lücken (E20), Schreibfehler, Prüfung der Datenpartition (O18) |
| `test_config.py` | fehlende/ungültige Datei, falsche Typen, unbekannte Werte, Bereiche, Startbefehle, Vorlage `deploy/config.toml` fehlerfrei |
| `test_session.py` | ganzer Ablauf mit Tönen und Datei, Markierung des letzten Laufs (E21), Sperren während des Laufs, Neustart = neue Übung, fehlende WAVs, Speicherfehler, Audio-Latenz |
| `test_sound.py` | WAV-Dauer, unlesbare Dateien, Einsammeln beendeter Ton-Prozesse |
| `test_time_display.py` | Teil-Neuzeichnen der großen Zeit deckt alle geänderten Pixel ab |

Zusätzlich: `tools/ui_mockup.py` (Bildschirmfotos aller Zustände) und
`tools/pi_env_check.py` (Pakete, Gruppen, Schriften am Pi).

## 4. Auf den Pi bringen

Während der Entwicklung direkt vom Mac (Koffer: Host `bwgtime.local`):

```sh
rsync -av --exclude .venv --exclude tmp --exclude .DS_Store --exclude .git --exclude __pycache__ ./ bwg@bwgtime.local:zeitnehmung/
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

Im Betrieb nur über Git (`git pull` + `deploy/install.sh`), damit der Stand
auf dem Pi immer einem Commit entspricht.

## 5. GitHub-Repository

Privat unter <https://github.com/SkyT01/bewerbstimer> (E24). Lizenz: MIT für
Code und Doku, nicht für die Assets (siehe [LICENSE](../LICENSE)).

Vom Mac: `git push` nach jedem Commit, der auf den Koffer soll. Anmeldung über
die GitHub-CLI (`gh auth login`, HTTPS, „Authenticate Git“ = ja); ein
Passwort nimmt GitHub für Git nicht an.

### Zugang für den Pi (Deploy-Key, nur Lesen)

Einmal pro SD-Karte, am Pi als Benutzer `bwg`:

```sh
ssh-keygen -t ed25519 -N "" -C "bwgtime deploy key" -f ~/.ssh/bewerbstimer
cat ~/.ssh/bewerbstimer.pub
```

Den ausgegebenen Schlüssel (eine Zeile, beginnt mit `ssh-ed25519`) auf GitHub
eintragen: Repository → Settings → Deploy keys → Add deploy key, Titel
`bwgtime`, **„Allow write access“ nicht anhaken**.

Dann am Pi `~/.ssh/config` anlegen:

```
Host github-bewerbstimer
    HostName github.com
    User git
    IdentityFile ~/.ssh/bewerbstimer
    IdentitiesOnly yes
```

und klonen:

```sh
git clone git@github-bewerbstimer:SkyT01/bewerbstimer.git ~/zeitnehmung
```

Beim ersten Mal fragt SSH nach dem Fingerabdruck von github.com; mit den
offiziellen Werten vergleichen (GitHub-Doku „GitHub's SSH key fingerprints“),
dann `yes`. Updates danach: `cd ~/zeitnehmung`, `git pull`,
`sudo ./deploy/install.sh`.

Neue SD-Karte oder Schlüssel verloren: alten Deploy-Key auf GitHub löschen,
neuen erzeugen.

### Hinweise

- Commits laufen mit `stefanroebl@gmail.com` (lokal gesetzt mit
  `git config user.email`).
- Für die Übergabe weitere Admins im Repository eintragen (O10).
- Assets (WAV ca. 30 MB, PNG ca. 3 MB) werden normal eingecheckt; Git LFS ist
  nicht nötig. SD-Images, Zugangsdaten und WLAN-Passwörter **nie** einchecken.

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
