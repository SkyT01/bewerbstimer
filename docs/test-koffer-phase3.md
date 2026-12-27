# Test am Koffer: Kiosk-Betrieb Phase 3

Prüft Installation, Autostart, Neustart nach Absturz und USB-Export auf dem
Pi 2B im Koffer. Voraussetzung: Phase-2-Test erledigt
([Test Phase 2](test-koffer-phase2.md)), Pakete `python3-pyqt5` und `cage`
installiert.

Host `bwgtime.local`, Benutzer `sroebl`. Befehle mit „Mac“ im Projektordner am
Mac, alle anderen am Pi (per SSH). Ergebnisse unten in Abschnitt 7 eintragen.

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
ls -l /etc/zeitnehmung /data/zeitnehmung /usr/local/sbin/zeitnehmung-usb /etc/sudoers.d/zeitnehmung
systemctl is-enabled zeitnehmung getty@tty1
```

Erwartet: `timer` in den Gruppen `gpio audio video input render`;
`zeitnehmung` = `enabled`, `getty@tty1` = `disabled`.

## 3. Start von Hand (Pi)

```sh
sudo systemctl start zeitnehmung
sleep 10
systemctl status zeitnehmung --no-pager
journalctl -u zeitnehmung -b --no-pager -n 40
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
journalctl -u zeitnehmung -b --no-pager -n 40
```

## 6. USB-Export

Stick FAT32 (oder exFAT) anstecken, nach ein paar Läufen **USB-EXPORT**
klicken.

| Nr. | Prüfung | Erwartet |
|---|---|---|
| B12 | Meldung | „USB-Export läuft …“, dann „N Übungen → export_001 – Stick abziehen“ |
| B13 | Stick ausgehängt | `findmnt /run/zeitnehmung-usb` zeigt nichts |
| B14 | Inhalt am Mac/PC | `zeitnehmung/export_001/` mit `uebersicht.csv`, `uebung_000N.csv`, `rohdaten/` |
| B15 | Excel | Tabellen öffnen sich mit Spalten, Zeiten mit Komma, Umlaute korrekt |
| B16 | Zweiter Export | neuer Ordner `export_002`, `export_001` unverändert |
| B17 | Ohne Stick | „Kein USB-Stick gefunden (FAT32/exFAT)“ |
| B18 | Export während Zeitnahme | Knopf während des Laufs gesperrt |

Bei Problemen:

```sh
journalctl -u zeitnehmung -b --no-pager -n 40
lsblk -f
ls -l /dev/disk/by-id/
sudo -u timer sudo -n /usr/local/sbin/zeitnehmung-usb mount
sudo -u timer sudo -n /usr/local/sbin/zeitnehmung-usb unmount
```

## 7. Ergebnisse

| Nr. | Ergebnis | Bemerkung |
|---|---|---|
| B1 | | |
| B2 | | |
| B3 | | |
| B4 | | |
| B5 | | |
| B6 | | |
| B7 | | |
| B8 | | |
| B9 | | |
| B10 | | |
| B11 | | |
| B12 | | |
| B13 | | |
| B14 | | |
| B15 | | |
| B16 | | |
| B17 | | |
| B18 | | |

## 8. Zurück zur Test-Unit (falls nötig)

```sh
sudo systemctl start zeitnehmung-dev@sroebl     # stops the kiosk service
sudo systemctl start zeitnehmung                # back to kiosk
```
