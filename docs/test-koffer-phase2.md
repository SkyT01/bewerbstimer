# Test am Koffer: App Phase 2

Erster Test der neuen App auf dem Pi 2B im Koffer. Die App läuft dabei noch
aus dem Home-Verzeichnis (`~/zeitnehmung`), **nicht** als fester Kiosk-Dienst
(das folgt in Phase 3). Voraussetzung: Pi eingerichtet wie in
[Installation](installation.md) Abschnitte 1–4 (Phase 1 erledigt).

Host `bwgtime.local`, Benutzer `sroebl`. Befehle mit „Mac“ im Projektordner am
Mac, alle anderen am Pi (per SSH).

## 1. Dateien übertragen (Mac)

Erst Probelauf (`-n`), Dateiliste prüfen, dann echt:

```sh
rsync -avn --exclude .venv --exclude tmp --exclude .DS_Store --exclude .git --exclude __pycache__ ./ sroebl@bwgtime.local:zeitnehmung/
rsync -av  --exclude .venv --exclude tmp --exclude .DS_Store --exclude .git --exclude __pycache__ ./ sroebl@bwgtime.local:zeitnehmung/
```

## 2. Pakete und Umgebung (Pi)

```sh
sudo apt update
sudo apt install python3-pyqt5 cage python3-pytest
cd ~/zeitnehmung
python3 tools/pi_env_check.py
python3 -m pytest -q tests
```

Erwartet: `RESULT: all OK` und alle Tests grün (prüft auch, dass die Python-
Version des Pi zum Code passt).

## 3. App mit cage starten (Pi, Zielaufbau)

```sh
sudo cp ~/zeitnehmung/deploy/zeitnehmung-dev@.service /etc/systemd/system/
sudo systemctl daemon-reload
sudo systemctl start zeitnehmung-dev@sroebl
journalctl -u zeitnehmung-dev@sroebl -n 40 --no-pager
```

Die App erscheint auf dem Koffer-Bildschirm. Prüfen:

| Nr. | Prüfung | Erwartet |
|---|---|---|
| A1 | Startzeit (vom `systemctl start` bis Bild) | wenige Sekunden |
| A2 | Darstellung | wie Screenshots: Schrift Barlow, kein Banner (gelb) oben |
| A3 | Maus, Mauszeiger | Zeiger sichtbar, Buttons reagieren |
| A4 | Touch | Berührung wirkt **nicht** |
| A5 | START mit Startton | Startbefehl über Lautsprecher, Fortschrittsbalken, Zeit startet am Ende |
| A6 | Laufende Zeit | Ziffern laufen flüssig, springen nicht seitlich |
| A7 | Buzzer (Hand-Kurzschluss bzw. echter Buzzer) | startet/stoppt, ein Druck zählt einmal |
| A8 | Ergebnis | Feedback-Ton, Zeit in der Liste markiert |
| A9 | FEHLER, LÖSCHEN (mit Rückfrage), Zielzeit, Startbefehl wechseln | wirkt sofort |
| A10 | Abbruch während Startbefehl | Ton verstummt, „Lauf abgebrochen“ |

CPU-Last, **während die Zeit läuft** (zweites SSH-Fenster):

```sh
top -b -n 2 -d 3 -o %CPU | tail -n 15
vcgencmd measure_temp
```

Zeiten-Datei und Log ansehen, dann beenden:

```sh
cat ~/zeitnehmung/data/uebung_*.csv
journalctl -u zeitnehmung-dev@sroebl -n 40 --no-pager
sudo systemctl stop zeitnehmung-dev@sroebl
sudo systemctl start getty@tty1
```

## 4. Nur falls cage nicht geht oder ruckelt: ohne cage (eglfs)

```sh
cd ~/zeitnehmung
QT_QPA_PLATFORM=eglfs python3 app/main.py --kiosk --config deploy/config.toml --data-dir data
```

Beenden mit Strg+C im SSH-Fenster. Gleiche Prüfungen A2–A10, besonders A3/A4
(Mauszeiger, Touch-Regel unter eglfs).

## 5. Ergebnisse

| Punkt | Ergebnis |
|---|---|
| `pi_env_check.py` / Tests | 2026-12-27: alles OK (Python 3.13.5, PyQt 5.15.11, Qt 5.15.15, Kernel 6.18.65 armv7l, Schrift Barlow geladen); 64 Tests grün in 2,7 s |
| Startzeit, Darstellung (A1, A2) | 2026-12-27: App erscheint, Darstellung wie Screenshots |
| Maus / Touch (A3, A4) | 2026-12-27: OK |
| Ablauf Lauf, Buzzer, Töne (A5–A10) | 2026-12-27: alles funktioniert, Buzzer (Hand-Kurzschluss) und Töne OK |
| CPU-Last läuft / Ruhe, Temperatur | 2026-12-27, Zeit läuft (vor Optimierung): gesamt 80 % Leerlauf; `python3` 52 % eines Kerns, `cage` 18 %, `systemd-journald` 5,6 % (durch cage-Debug `-D`, inzwischen entfernt). Temperatur bei 130-s-Lauf stabil 50–52,5 °C. Keine Zombie-Prozesse mehr. Danach: nur geänderte Ziffern neu zeichnen, cage ohne `-D`: `python3` 40 %, `cage` 12 %, journald unauffällig, gesamt 86 % Leerlauf. |
| cage oder eglfs? | **cage** (Zielaufbau) funktioniert; eglfs nicht getestet |
| Auffälligkeiten | Erster Start der Test-Unit endete sofort ohne Ausgabe (keine PAM-Sitzung im Log), zweiter Start mit `deploy/run-dev.sh` lief. Ursache offen, in Phase 3 beim Kiosk-Dienst prüfen. Die `echo`-Zeilen von `run-dev.sh` fehlen im Journal. |
