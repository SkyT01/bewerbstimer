# Test am Koffer: Kiosk-Betrieb Phase 3

Prüft Installation, Autostart und Neustart nach Absturz auf dem Pi 2B im
Koffer. Voraussetzung: Phase-2-Test erledigt
([Test Phase 2](test-koffer-phase2.md)), Pakete `python3-pyqt5` und `cage`
installiert.

Host `bwgtime.local`, Benutzer `sroebl`. Befehle mit „Mac“ im Projektordner am
Mac, alle anderen am Pi (per SSH). Ergebnisse unten in Abschnitt 6 eintragen.

## 1. Dateien übertragen (Mac)

```sh
rsync -avn --exclude .venv --exclude tmp --exclude .DS_Store --exclude .git --exclude __pycache__ --exclude data ./ sroebl@bwgtime.local:zeitnehmung/
rsync -av  --exclude .venv --exclude tmp --exclude .DS_Store --exclude .git --exclude __pycache__ --exclude data ./ sroebl@bwgtime.local:zeitnehmung/
```

## 2. Tests und Installation (Pi)

```sh
cd ~/zeitnehmung
python3 -m pytest -q tests
sudo systemctl stop zeitnehmung-dev@sroebl
sudo ./deploy/install.sh
```

Erwartet: alle Tests grün; `install.sh` endet mit `install: done`, ohne
`ERROR`. Die Ausgabe bitte komplett aufheben (B1).

Prüfen:

```sh
id timer
cat /opt/zeitnehmung/VERSION
ls -l /etc/zeitnehmung /data/zeitnehmung
systemctl is-enabled zeitnehmung getty@tty1
```

Erwartet: `timer` in den Gruppen `gpio audio video input render`;
`zeitnehmung` = `enabled`, `getty@tty1` = `disabled`.

## 3. Start von Hand (Pi)

```sh
sudo systemctl start zeitnehmung
sleep 10
systemctl status zeitnehmung --no-pager
journalctl -b -t zeitnehmung --no-pager -n 40
```

| Nr. | Prüfung | Erwartet |
|---|---|---|
| B2 | App erscheint | wie in Phase 2; Kopfzeile „Übung 1“ (neues Datenverzeichnis) |
| B3 | Kein Banner | kein gelber Hinweis (Konfiguration, Töne, Buzzer OK) |
| B4 | Lauf mit Buzzer und Startbefehl | wie A5–A8 in Phase 2 |
| B5 | Datei geschrieben | `ls -l /data/zeitnehmung` zeigt `uebung_0001.csv`, Besitzer `timer` |
| B6 | Touch | Berührung wirkt **nicht** (O5, Funktionstest mit Oberfläche) |

## 4. Neustart nach Absturz (Pi)

```sh
sudo pkill -f '^/usr/bin/python3 /opt/zeitnehmung/app/main.py'
sleep 6
systemctl status zeitnehmung --no-pager
```

| Nr. | Prüfung | Erwartet |
|---|---|---|
| B7 | App kommt von selbst wieder | nach wenigen Sekunden, Kopfzeile „Übung 2“ (E20) |
| B8 | Zeiten der Übung 1 | `/data/zeitnehmung/uebung_0001.csv` unverändert vorhanden |

## 5. Autostart beim Einschalten

Netzstecker ziehen, wieder anstecken. Zeit messen vom Anstecken bis die App
bedienbar ist.

| Nr. | Prüfung | Erwartet |
|---|---|---|
| B9 | App startet ohne Eingriff | kein Login, kein Desktop, kein blinkender Cursor |
| B10 | Startzeit | Sekunden eintragen (für Kurzanleitung, dort „ca. 1 Minute“) |
| B11 | Wartungskonsole | USB-Tastatur: Strg+Alt+F2 zeigt Login, Strg+Alt+F1 zurück zur App |

Danach per SSH (Fehler beim ersten Start, offen aus Phase 2):

```sh
journalctl -b -u zeitnehmung --no-pager -n 20
journalctl -b -t zeitnehmung --no-pager -n 40
```

## 6. Ergebnisse

| Nr. | Ergebnis | Bemerkung |
|---|---|---|
| B1 | OK | `install.sh` lief durch (2026-12-27) |
| B2 | OK | App erscheint unter Benutzer `timer` |
| B3 | OK nach Korrektur | Zuerst „Buzzer nicht verfügbar“: lgpio legt Hilfsdateien (`.lgd-nfy*`) im Arbeitsverzeichnis an, `/opt/zeitnehmung` ist für `timer` nicht beschreibbar; gpiozero fiel still auf sysfs zurück (`Errno 22`). Behoben mit `LG_WD=/run/zeitnehmung` und `GPIOZERO_PIN_FACTORY=lgpio` im Dienst |
| B4 | OK | Lauf mit Buzzer |
| B5 | OK | `uebung_0001.csv` nach dem ersten gültigen Lauf |
| B6 | OK | Berührung ohne Wirkung, Maus geht (O5 erledigt) |
| B7 | OK | Neustart von selbst; „Übung 2“, sobald Übung 1 einen Lauf hat (ohne Lauf wieder „Übung 1“, wie vorgesehen) |
| B8 | OK | |
| B9 | OK | Kaltstart ohne Eingriff; der Fehlstart aus Phase 2 trat nicht auf |
| B10 | OK | ca. 55 s vom Einstecken bis bedienbar |
| B11 | offen | |

Beobachtungen:

- App-Log nicht unter `journalctl -u zeitnehmung`: `PAMName=login` verschiebt
  die Prozesse in eine Login-Sitzung. Seit `SyslogIdentifier=zeitnehmung`:
  `journalctl -b -t zeitnehmung`. Das erklärt auch die fehlenden Zeilen der
  Test-Unit in Phase 2.
- cage wählt 1024x600 mit **43 Hz** (vom Panel „bevorzugt“), nicht die 60 Hz
  aus `cmdline.txt` (gilt nur für die Textkonsole). Ohne Einfluss auf die
  Messung; Ziffern sahen in Phase 2 sauber aus. Nur bei unruhiger Anzeige
  nachgehen (`wlr-randr`).
- Harmlos im Log: `Cannot find Xwayland binary` (kein X11 nötig),
  `Wayland does not support QWindow::requestActivate()`.

## 7. Zurück zur Test-Unit (falls nötig)

```sh
sudo systemctl start zeitnehmung-dev@sroebl     # stops the kiosk service
sudo systemctl start zeitnehmung                # back to kiosk
```
